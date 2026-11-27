import hashlib
import hmac
import os
import re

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
