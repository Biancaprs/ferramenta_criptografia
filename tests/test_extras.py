import hashlib
import os
import subprocess
import sys

import pytest

CLI = os.path.join(os.path.dirname(__file__), "..", "src", "seguranca.py")


def run(*args):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run(
        [sys.executable, CLI, *map(str, args)],
        capture_output=True, text=True, encoding="utf-8", env=env,
    )
    return r.returncode, r.stdout, r.stderr


@pytest.fixture
def chaves(tmp_path):
    priv, pub = tmp_path / "priv.pem", tmp_path / "pub.pem"
    assert run("keygen", priv, pub)[0] == 0
    return priv, pub


def test_hash_arquivo_vazio(tmp_path):
    vazio = tmp_path / "vazio.txt"
    vazio.write_bytes(b"")
    code, out, _ = run("hash", vazio)
    assert code == 0
    assert out.strip() == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"


def test_hash_arquivo_grande(tmp_path):
    dados = os.urandom(3 * 1024 * 1024 + 17)
    grande = tmp_path / "grande.bin"
    grande.write_bytes(dados)
    _, out, _ = run("hash", grande)
    assert out.strip() == hashlib.sha256(dados).hexdigest()


def test_check_com_espacos_na_referencia(tmp_path):
    doc = tmp_path / "declaracao.txt"
    doc.write_bytes(b"Declaracao ficticia de matricula.")
    ref = "  " + hashlib.sha256(doc.read_bytes()).hexdigest() + "  "
    code, _, _ = run("check", doc, ref)
    assert code == 0


def test_assinar_arquivo_binario(tmp_path, chaves):
    priv, pub = chaves
    binario = tmp_path / "historico.bin"
    binario.write_bytes(bytes(range(256)) * 10)
    sig = tmp_path / "historico.sig"
    assert run("sign", binario, priv, sig)[0] == 0
    code, out, _ = run("verify", binario, pub, sig)
    assert code == 0
    assert "ASSINATURA VÁLIDA" in out


def test_assinatura_de_outro_documento(tmp_path, chaves):
    priv, pub = chaves
    doc_a = tmp_path / "certificado_a.txt"
    doc_b = tmp_path / "certificado_b.txt"
    doc_a.write_bytes(b"Certificado ficticio A")
    doc_b.write_bytes(b"Certificado ficticio B")
    sig_a = tmp_path / "a.sig"
    run("sign", doc_a, priv, sig_a)
    code, out, _ = run("verify", doc_b, pub, sig_a)
    assert code == 1
    assert "ASSINATURA INVÁLIDA" in out


def test_assinatura_vazia(tmp_path, chaves):
    _, pub = chaves
    doc = tmp_path / "doc.txt"
    doc.write_bytes(b"Documento ficticio")
    sig = tmp_path / "vazia.sig"
    sig.write_bytes(b"")
    code, out, _ = run("verify", doc, pub, sig)
    assert code == 1
    assert "ASSINATURA VÁLIDA" not in out
