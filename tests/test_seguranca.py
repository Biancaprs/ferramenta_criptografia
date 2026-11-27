import hashlib
import os
import subprocess
import sys

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

CLI = os.path.join(os.path.dirname(__file__), "..", "src", "seguranca.py")
CONTEUDO = (
    "INSTITUTO FICTICIO DE ENSINO\n"
    "Certificamos que Fulano de Tal concluiu o curso de Exemplo com carga horaria de 40h.\n"
).encode("utf-8")


def run(*args):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run(
        [sys.executable, CLI, *map(str, args)],
        capture_output=True, text=True, encoding="utf-8", env=env,
    )
    return r.returncode, r.stdout, r.stderr


@pytest.fixture
def doc(tmp_path):
    p = tmp_path / "certificado.txt"
    p.write_bytes(CONTEUDO)
    return p


@pytest.fixture
def chaves(tmp_path):
    priv, pub = tmp_path / "priv.pem", tmp_path / "pub.pem"
    code, _, _ = run("keygen", priv, pub)
    assert code == 0
    return priv, pub


def test_ti01_hash_correto(doc):
    code, out, _ = run("hash", doc)
    assert code == 0
    assert out.strip() == hashlib.sha256(CONTEUDO).hexdigest()


def test_ti01_hash_vetor_conhecido(tmp_path):
    p = tmp_path / "abc.txt"
    p.write_bytes(b"abc")
    _, out, _ = run("hash", p)
    assert out.strip() == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


def test_ti01_check_confere(doc):
    code, out, _ = run("check", doc, hashlib.sha256(CONTEUDO).hexdigest())
    assert code == 0
    assert "HASH CONFERE" in out


def test_ti01_check_aceita_maiusculas(doc):
    code, _, _ = run("check", doc, hashlib.sha256(CONTEUDO).hexdigest().upper())
    assert code == 0


def test_ti02_arquivo_modificado_diverge(doc):
    original = hashlib.sha256(CONTEUDO).hexdigest()
    doc.write_bytes(CONTEUDO.replace(b"40h", b"400h"))
    code, out, _ = run("check", doc, original)
    assert code == 1
    assert "HASH DIVERGENTE" in out


def test_ti02_alteracao_de_um_byte(doc):
    original = hashlib.sha256(CONTEUDO).hexdigest()
    doc.write_bytes(CONTEUDO + b"\n")
    code, _, _ = run("check", doc, original)
    assert code == 1


def test_ti03_pem_validos(chaves):
    priv, pub = chaves
    priv_pem, pub_pem = priv.read_bytes(), pub.read_bytes()
    assert priv_pem.startswith(b"-----BEGIN PRIVATE KEY-----")
    assert pub_pem.startswith(b"-----BEGIN PUBLIC KEY-----")
    chave_priv = serialization.load_pem_private_key(priv_pem, password=None)
    chave_pub = serialization.load_pem_public_key(pub_pem)
    assert isinstance(chave_priv, Ed25519PrivateKey)
    assert isinstance(chave_pub, Ed25519PublicKey)
    assert chave_priv.public_key().public_bytes_raw() == chave_pub.public_bytes_raw()


def test_ti03_keygen_nao_sobrescreve(chaves):
    priv, pub = chaves
    antes = priv.read_bytes()
    code, _, err = run("keygen", priv, pub)
    assert code == 2
    assert "já existe" in err
    assert priv.read_bytes() == antes


def test_ti04_assinatura_valida(doc, chaves, tmp_path):
    priv, pub = chaves
    sig = tmp_path / "certificado.sig"
    code, _, _ = run("sign", doc, priv, sig)
    assert code == 0
    assert len(sig.read_bytes()) == 64
    code, out, _ = run("verify", doc, pub, sig)
    assert code == 0
    assert "ASSINATURA VÁLIDA" in out


def test_ti04_assinatura_sem_prehash(doc, chaves, tmp_path):
    priv, _ = chaves
    sig = tmp_path / "certificado.sig"
    run("sign", doc, priv, sig)
    chave = serialization.load_pem_private_key(priv.read_bytes(), password=None)
    assert sig.read_bytes() == chave.sign(CONTEUDO)


def test_ti05_arquivo_alterado_apos_assinatura(doc, chaves, tmp_path):
    priv, pub = chaves
    sig = tmp_path / "certificado.sig"
    run("sign", doc, priv, sig)
    doc.write_bytes(CONTEUDO.replace(b"Fulano", b"Ciclano"))
    code, out, _ = run("verify", doc, pub, sig)
    assert code == 1
    assert "ASSINATURA INVÁLIDA" in out
    assert "ASSINATURA VÁLIDA" not in out


def test_ti05_assinatura_adulterada(doc, chaves, tmp_path):
    priv, pub = chaves
    sig = tmp_path / "certificado.sig"
    run("sign", doc, priv, sig)
    dados = bytearray(sig.read_bytes())
    dados[0] ^= 0x01
    sig.write_bytes(bytes(dados))
    code, out, _ = run("verify", doc, pub, sig)
    assert code == 1
    assert "ASSINATURA INVÁLIDA" in out


def test_ti06_outra_chave_publica(doc, chaves, tmp_path):
    priv, _ = chaves
    outra_priv, outra_pub = tmp_path / "outra_priv.pem", tmp_path / "outra_pub.pem"
    run("keygen", outra_priv, outra_pub)
    sig = tmp_path / "certificado.sig"
    run("sign", doc, priv, sig)
    code, out, _ = run("verify", doc, outra_pub, sig)
    assert code == 1
    assert "ASSINATURA INVÁLIDA" in out


def test_vetor_rfc8032(tmp_path):
    seed = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
    esperado = bytes.fromhex(
        "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555"
        "fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b"
    )
    chave = Ed25519PrivateKey.from_private_bytes(seed)
    priv = tmp_path / "rfc.pem"
    pub = tmp_path / "rfc.pub.pem"
    priv.write_bytes(chave.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    pub.write_bytes(chave.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))
    vazio = tmp_path / "vazio.bin"
    vazio.write_bytes(b"")
    sig = tmp_path / "vazio.sig"
    assert run("sign", vazio, priv, sig)[0] == 0
    assert sig.read_bytes() == esperado
    assert run("verify", vazio, pub, sig)[0] == 0


def test_erro_arquivo_inexistente(tmp_path):
    code, _, err = run("hash", tmp_path / "nao_existe.txt")
    assert code == 2
    assert "não encontrado" in err


def test_erro_caminho_diretorio(tmp_path):
    code, _, err = run("hash", tmp_path)
    assert code == 2
    assert "diretório" in err


def test_erro_hash_referencia_invalido(doc):
    code, _, err = run("check", doc, "abc123")
    assert code == 2
    assert "Hash de referência inválido" in err


def test_erro_check_arquivo_inexistente(tmp_path):
    code, _, _ = run("check", tmp_path / "x.txt", "0" * 64)
    assert code != 0


def test_erro_chave_publica_no_sign(doc, chaves, tmp_path):
    _, pub = chaves
    code, _, err = run("sign", doc, pub, tmp_path / "x.sig")
    assert code == 2
    assert "chave pública" in err
    assert not (tmp_path / "x.sig").exists()


def test_erro_chave_privada_no_verify(doc, chaves, tmp_path):
    priv, _ = chaves
    sig = tmp_path / "certificado.sig"
    run("sign", doc, priv, sig)
    code, out, err = run("verify", doc, priv, sig)
    assert code == 2
    assert "ASSINATURA VÁLIDA" not in out


def test_erro_chave_corrompida(doc, tmp_path):
    ruim = tmp_path / "ruim.pem"
    ruim.write_text("isto nao e uma chave")
    code, _, err = run("sign", doc, ruim, tmp_path / "x.sig")
    assert code == 2
    assert "não é uma chave privada" in err


def test_erro_chave_de_outro_algoritmo(doc, tmp_path):
    from cryptography.hazmat.primitives.asymmetric import ec
    chave = ec.generate_private_key(ec.SECP256R1())
    pem = tmp_path / "ec.pem"
    pem.write_bytes(chave.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    code, _, err = run("sign", doc, pem, tmp_path / "x.sig")
    assert code == 2
    assert "incompatível" in err


def test_assinatura_com_tamanho_errado(doc, chaves, tmp_path):
    _, pub = chaves
    sig = tmp_path / "curta.sig"
    sig.write_bytes(b"\x00" * 10)
    code, out, _ = run("verify", doc, pub, sig)
    assert code == 1
    assert "ASSINATURA INVÁLIDA" in out


def test_assinatura_inexistente(doc, chaves, tmp_path):
    _, pub = chaves
    code, out, err = run("verify", doc, pub, tmp_path / "nao_existe.sig")
    assert code == 2
    assert "ASSINATURA VÁLIDA" not in out


def test_comando_desconhecido():
    code, _, _ = run("criptografar", "x")
    assert code == 2


def test_argumentos_faltando():
    code, _, _ = run("sign", "doc.txt")
    assert code == 2
