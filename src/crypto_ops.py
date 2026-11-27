import hashlib
import hmac
import os
import re

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

HASH_RE = re.compile(r"^[0-9a-fA-F]{64}$")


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
