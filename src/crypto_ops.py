import hashlib
import hmac
import os
import re

from cryptography.exceptions import InvalidSignature, UnsupportedAlgorithm
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

HASH_RE = re.compile(r"^[0-9a-fA-F]{64}$")
SIG_SIZE = 64


class ToolError(Exception):
    pass


def check_input_file(path, nome="Arquivo"):
    if not path:
        raise ToolError(f"{nome}: caminho vazio.")
    if not os.path.exists(path):
        raise ToolError(f"{nome} não encontrado: '{path}'.")
    if os.path.isdir(path):
        raise ToolError(f"{nome} inválido: '{path}' é um diretório.")


def read_bytes(path, nome="Arquivo"):
    check_input_file(path, nome)
    try:
        with open(path, "rb") as f:
            return f.read()
    except OSError as e:
        raise ToolError(f"Não foi possível ler {nome.lower()} '{path}': {e.strerror}.") from None


def sha256_file(path):
    check_input_file(path)
    h = hashlib.sha256()
    try:
        with open(path, "rb") as f:
            for bloco in iter(lambda: f.read(65536), b""):
                h.update(bloco)
    except OSError as e:
        raise ToolError(f"Não foi possível ler o arquivo '{path}': {e.strerror}.") from None
    return h.hexdigest()


def check_hash(path, referencia):
    ref = (referencia or "").strip()
    if not HASH_RE.match(ref):
        raise ToolError(
            "Hash de referência inválido: o SHA-256 deve ter 64 caracteres hexadecimais "
            f"(recebido {len(ref)})."
        )
    ref = ref.lower()
    calculado = sha256_file(path)
    return hmac.compare_digest(calculado, ref), calculado, ref


def check_output_file(path, nome, sobrescrever=False):
    if not path:
        raise ToolError(f"{nome}: caminho vazio.")
    if os.path.isdir(path):
        raise ToolError(f"{nome} inválido: '{path}' é um diretório.")
    pasta = os.path.dirname(os.path.abspath(path))
    if not os.path.isdir(pasta):
        raise ToolError(f"{nome}: diretório de destino não existe: '{pasta}'.")
    if os.path.exists(path) and not sobrescrever:
        raise ToolError(f"{nome} já existe: '{path}'. Use --force para sobrescrever.")


def write_bytes(path, dados, nome, modo=0o644):
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, "O_BINARY", 0), modo)
        with os.fdopen(fd, "wb") as f:
            f.write(dados)
    except OSError as e:
        raise ToolError(f"Não foi possível gravar {nome.lower()} '{path}': {e.strerror}.") from None


def generate_keypair(priv_path, pub_path, sobrescrever=False):
    if os.path.abspath(priv_path) == os.path.abspath(pub_path):
        raise ToolError("A chave privada e a chave pública devem ser arquivos diferentes.")
    check_output_file(priv_path, "Arquivo da chave privada", sobrescrever)
    check_output_file(pub_path, "Arquivo da chave pública", sobrescrever)

    chave = Ed25519PrivateKey.generate()
    priv_pem = chave.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    )
    pub_pem = chave.public_key().public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    write_bytes(priv_path, priv_pem, "Chave privada", 0o600)
    write_bytes(pub_path, pub_pem, "Chave pública")


def load_private_key(path):
    dados = read_bytes(path, "Arquivo da chave privada")
    if b"PUBLIC KEY" in dados:
        raise ToolError(f"'{path}' contém uma chave pública; para assinar use a chave privada.")
    try:
        chave = serialization.load_pem_private_key(dados, password=None)
    except TypeError:
        raise ToolError(f"A chave privada '{path}' está protegida por senha, o que não é suportado.") from None
    except (ValueError, UnsupportedAlgorithm):
        raise ToolError(f"'{path}' não é uma chave privada PEM PKCS#8 válida.") from None
    if not isinstance(chave, Ed25519PrivateKey):
        raise ToolError(f"Chave incompatível: '{path}' não é uma chave privada Ed25519.")
    return chave


def load_public_key(path):
    dados = read_bytes(path, "Arquivo da chave pública")
    if b"PRIVATE KEY" in dados:
        raise ToolError(f"'{path}' contém uma chave privada; para verificar use a chave pública.")
    try:
        chave = serialization.load_pem_public_key(dados)
    except (ValueError, UnsupportedAlgorithm):
        raise ToolError(f"'{path}' não é uma chave pública PEM SubjectPublicKeyInfo válida.") from None
    if not isinstance(chave, Ed25519PublicKey):
        raise ToolError(f"Chave incompatível: '{path}' não é uma chave pública Ed25519.")
    return chave


def sign_file(path, priv_path, sig_path):
    dados = read_bytes(path)
    chave = load_private_key(priv_path)
    if os.path.abspath(sig_path) in (os.path.abspath(path), os.path.abspath(priv_path)):
        raise ToolError("O arquivo de assinatura não pode sobrescrever o documento nem a chave.")
    check_output_file(sig_path, "Arquivo de assinatura", sobrescrever=True)
    assinatura = chave.sign(dados)
    write_bytes(sig_path, assinatura, "Assinatura")
    return assinatura


def verify_file(path, pub_path, sig_path):
    dados = read_bytes(path)
    chave = load_public_key(pub_path)
    assinatura = read_bytes(sig_path, "Arquivo de assinatura")
    if len(assinatura) != SIG_SIZE:
        return False, f"a assinatura deve ter {SIG_SIZE} bytes, mas o arquivo tem {len(assinatura)}"
    try:
        chave.verify(assinatura, dados)
    except InvalidSignature:
        return False, "o arquivo foi alterado, a assinatura foi adulterada ou a chave pública não corresponde"
    return True, ""
