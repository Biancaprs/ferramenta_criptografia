#!/usr/bin/env python3
"""Validação cruzada (Etapa 2): executa T02–T08 na ferramenta de outro grupo.

Uso (na raiz do NOSSO repositório):
    python validacao/validar.py --avaliada "COMANDO DA FERRAMENTA AVALIADA" --repo-avaliado CAMINHO

Exemplos de --avaliada (o mesmo comando documentado no README do grupo avaliado):
    "python C:/caminho/grupo-avaliado/seguranca.py"
    "java -jar C:/caminho/grupo-avaliado/seguranca.jar"

Para cada teste, grava em docs/evidencias_etapa2/ o comando executado, a saída
padrão, a saída de erro e o código de saída. Gera também resumo.md com a
tabela de estados (AP/RE/BL). Não modifica a ferramenta avaliada.
"""

import argparse
import datetime
import hashlib
import os
import platform
import shlex
import shutil
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOSSA = [sys.executable, os.path.join(RAIZ, "src", "seguranca.py")]

# Documento fictício usado em todos os testes (sem dados pessoais)
DOCUMENTO = (
    "INSTITUTO FICTICIO DE ENSINO\n"
    "DECLARACAO DE MATRICULA - DOCUMENTO DE TESTE\n"
    "Declaramos, para fins de teste, que Fulano de Tal (pessoa ficticia)\n"
    "esta matriculado no curso de Exemplo, turno noturno.\n"
).encode("utf-8")


class Validacao:
    def __init__(self, avaliada, saida, trabalho):
        self.avaliada = avaliada
        self.saida = saida
        self.trab = trabalho
        self.resultados = {}  # id -> (estado, observação)
        self.log_atual = None

    # ---------------------------------------------------------------- execução
    def rodar(self, cmd, rotulo=""):
        """Executa um comando, registra tudo no log do teste atual e devolve o resultado."""
        env = dict(os.environ, PYTHONIOENCODING="utf-8")
        try:
            r = subprocess.run(cmd, capture_output=True, cwd=self.trab, env=env, timeout=120)
            out = r.stdout.decode("utf-8", "replace")
            err = r.stderr.decode("utf-8", "replace")
            code = r.returncode
        except FileNotFoundError as e:
            out, err, code = "", f"[não foi possível executar: {e}]", None
        except subprocess.TimeoutExpired:
            out, err, code = "", "[tempo esgotado: 120 s]", None
        out, err = self._limpar(out), self._limpar(err)
        exibido = " ".join(self._exibir(c) for c in cmd)
        self.log_atual.append(
            f"\n$ {exibido}" + (f"    # {rotulo}" if rotulo else "") +
            (f"\n{out.rstrip()}" if out.strip() else "") +
            (f"\n[stderr] {err.rstrip()}" if err.strip() else "") +
            f"\n[código de saída: {code}]"
        )
        return code, out, err

    def ava(self, *args, rotulo=""):
        return self.rodar(self.avaliada + list(args), rotulo)

    def nossa(self, *args, rotulo=""):
        return self.rodar(NOSSA + list(args), rotulo)

    def _limpar(self, t):
        """Remove caminhos locais (que expõem o nome de usuário do computador)."""
        for base, novo in ((self.trab, "."), (RAIZ, "<nosso-repo>"),
                           (os.path.dirname(sys.executable), "<python>"),
                           (os.path.expanduser("~"), "~")):
            for forma in {base, base.replace("\\", "/"), base.replace("/", "\\")}:
                t = t.replace(forma + os.sep, "" if novo == "." else novo + os.sep)
                t = t.replace(forma + "/", "" if novo == "." else novo + "/")
                t = t.replace(forma, novo)
        return t

    def _exibir(self, c):
        c = str(c)
        if c == sys.executable:
            return "python"
        c = c.replace(RAIZ + os.sep, "")
        c = self._limpar(c)
        return f'"{c}"' if " " in c else c

    def nota(self, texto):
        self.log_atual.append(f"\n# {texto}")

    def teste(self, tid, titulo, esperado, funcao):
        self.log_atual = [f"{tid} — {titulo}", f"Resultado esperado: {esperado}", "=" * 70]
        try:
            estado, obs = funcao()
        except Exception as e:  # erro do próprio roteiro de teste => bloqueado
            estado, obs = "BL", f"impedimento na execução do teste: {e}"
        self.log_atual.append(f"\n{'=' * 70}\nESTADO: {estado} — {obs}")
        nome = f"{tid}.txt"
        with open(os.path.join(self.saida, nome), "w", encoding="utf-8") as f:
            f.write("\n".join(self.log_atual) + "\n")
        self.resultados[tid] = (estado, obs, nome)
        print(f"{tid}: {estado} — {obs}")

    def p(self, nome):
        return os.path.join(self.trab, nome)


def bytes_de(caminho):
    with open(caminho, "rb") as f:
        return f.read()


# ==================================================================== testes

def t02(v):
    doc = v.p("documento.txt")
    ref = hashlib.sha256(bytes_de(doc)).hexdigest()
    v.nota(f"Hash de referência calculado de forma independente (Python hashlib): {ref}")
    code, out, _ = v.ava("hash", doc)
    obtido = out.strip().splitlines()[-1].strip() if out.strip() else ""
    if code is None:
        return "BL", "a ferramenta não pôde ser executada"
    if obtido == ref:
        return "AP", "hash idêntico à referência independente, 64 hex minúsculos"
    if obtido.lower() == ref:
        return "RE", "hash correto, mas não está em minúsculas como exige o contrato"
    return "RE", f"hash diferente da referência (obtido: {obtido!r})"


def t03(v):
    doc = v.p("documento.txt")
    mod = v.p("documento_modificado.txt")
    original = hashlib.sha256(bytes_de(doc)).hexdigest()
    c1, _, _ = v.ava("check", doc, original, rotulo="arquivo original: deve conferir")
    dados = bytearray(bytes_de(doc))
    dados[0] ^= 0x01  # altera 1 byte
    with open(mod, "wb") as f:
        f.write(dados)
    v.nota(f"Byte 0 alterado: hash após modificação = {hashlib.sha256(dados).hexdigest()}")
    c2, out2, _ = v.ava("check", mod, original, rotulo="arquivo modificado: deve divergir")
    if c1 is None:
        return "BL", "a ferramenta não pôde ser executada"
    if c1 != 0:
        return "RE", f"o arquivo original não conferiu com o próprio hash (código {c1})"
    if c2 == 0:
        return "RE", "arquivo modificado foi aceito como correspondente (código 0)"
    return "AP", f"original conferiu (código 0); modificado divergiu (código {c2})"


def t04(v):
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

    priv, pub = v.p("ava_priv.pem"), v.p("ava_pub.pem")
    code, _, _ = v.ava("keygen", priv, pub)
    if not (os.path.isfile(priv) and os.path.isfile(pub)):
        return "RE", f"arquivos de chave não foram gerados (código {code})"
    dp, du = bytes_de(priv), bytes_de(pub)
    problemas = []
    if not dp.lstrip().startswith(b"-----BEGIN PRIVATE KEY-----"):
        problemas.append("chave privada não está em PEM PKCS#8")
    if not du.lstrip().startswith(b"-----BEGIN PUBLIC KEY-----"):
        problemas.append("chave pública não está em PEM SubjectPublicKeyInfo")
    try:
        kp = serialization.load_pem_private_key(dp, password=None)
        ku = serialization.load_pem_public_key(du)
        v.nota(f"Tipo da chave privada: {type(kp).__name__}; pública: {type(ku).__name__}")
        if not isinstance(kp, Ed25519PrivateKey) or not isinstance(ku, Ed25519PublicKey):
            problemas.append("as chaves não são Ed25519")
        elif kp.public_key().public_bytes_raw() != ku.public_bytes_raw():
            problemas.append("a chave pública não corresponde à privada")
        else:
            v.nota("A chave pública corresponde à chave privada.")
    except Exception as e:
        problemas.append(f"chave não pôde ser carregada por biblioteca independente: {e}")
    v.nota("Cabeçalhos: " + dp.splitlines()[0].decode(errors="replace") + " / " +
           du.splitlines()[0].decode(errors="replace"))
    if code != 0:
        problemas.append(f"keygen terminou com código {code}")
    return ("RE", "; ".join(problemas)) if problemas else (
        "AP", "PKCS#8 e SubjectPublicKeyInfo válidos, Ed25519, par correspondente")


def _assinar_avaliada(v):
    doc, priv = v.p("documento.txt"), v.p("ava_priv.pem")
    sig = v.p("ava_assinatura.sig")
    if not os.path.isfile(priv):
        v.ava("keygen", priv, v.p("ava_pub.pem"), rotulo="gera chaves para o teste")
    if not os.path.isfile(sig):
        v.ava("sign", doc, priv, sig)
    return sig


def t05(v):
    from cryptography.hazmat.primitives import serialization

    doc, pub = v.p("documento.txt"), v.p("ava_pub.pem")
    sig = _assinar_avaliada(v)
    if not os.path.isfile(sig):
        return "RE", "o arquivo de assinatura não foi gerado"
    tam = len(bytes_de(sig))
    v.nota(f"Tamanho do arquivo de assinatura: {tam} bytes")
    try:  # confirmação independente: Ed25519 puro sobre os bytes originais
        serialization.load_pem_public_key(bytes_de(pub)).verify(bytes_de(sig), bytes_de(doc))
        v.nota("Confirmação independente (biblioteca cryptography): assinatura Ed25519 válida sobre os bytes originais.")
        independente = True
    except Exception as e:
        v.nota(f"Confirmação independente falhou: {e}")
        independente = False
    code, _, _ = v.ava("verify", doc, pub, sig)
    if tam != 64:
        return "RE", f"assinatura com {tam} bytes (o contrato exige 64)"
    if code != 0:
        return "RE", f"verify rejeitou a assinatura do documento original (código {code})"
    if not independente:
        return "RE", "a ferramenta aceitou, mas a assinatura não é Ed25519 puro sobre os bytes originais"
    return "AP", "assinatura de 64 bytes aceita (código 0) e confirmada de forma independente"


def t06(v):
    doc, pub = v.p("documento.txt"), v.p("ava_pub.pem")
    sig = _assinar_avaliada(v)
    alterado = v.p("documento_alterado.txt")
    dados = bytearray(bytes_de(doc))
    dados[-2] ^= 0x01  # altera 1 byte, mantém a assinatura original
    with open(alterado, "wb") as f:
        f.write(dados)
    v.nota("Documento alterado em 1 byte (penúltimo); assinatura original mantida.")
    code, out, _ = v.ava("verify", alterado, pub, sig)
    if code is None:
        return "BL", "a ferramenta não pôde ser executada"
    if code == 0:
        return "RE", "assinatura de documento alterado foi aceita como válida (código 0)"
    return "AP", f"assinatura rejeitada (código {code})"


def t07(v):
    doc = v.p("documento.txt")
    sig = _assinar_avaliada(v)
    outra_priv, outra_pub = v.p("ava_outra_priv.pem"), v.p("ava_outra_pub.pem")
    v.ava("keygen", outra_priv, outra_pub, rotulo="gera um segundo par de chaves")
    if not os.path.isfile(outra_pub):
        return "BL", "não foi possível gerar o segundo par de chaves"
    code, _, _ = v.ava("verify", doc, outra_pub, sig, rotulo="verifica com a chave pública que NÃO corresponde")
    if code == 0:
        return "RE", "assinatura aceita com chave pública não correspondente (código 0)"
    return "AP", f"assinatura rejeitada (código {code})"


def t08(v):
    doc = v.p("documento.txt")
    priv, pub, sig = v.p("nossa_priv.pem"), v.p("nossa_pub.pem"), v.p("nossa_assinatura.sig")
    v.nota("Artefatos produzidos pela ferramenta do GRUPO AVALIADOR:")
    c1, _, _ = v.nossa("keygen", priv, pub)
    c2, _, _ = v.nossa("sign", doc, priv, sig)
    if c1 != 0 or c2 != 0 or not os.path.isfile(sig):
        return "BL", "a ferramenta do grupo avaliador não produziu os artefatos (limitação nossa)"
    v.nota(f"Assinatura gerada: {len(bytes_de(sig))} bytes. Chave pública: PEM SubjectPublicKeyInfo.")
    v.nota("Verificação na ferramenta do GRUPO AVALIADO (mesmo arquivo, assinatura e chave pública):")
    code, _, _ = v.ava("verify", doc, pub, sig)
    if code is None:
        return "BL", "a ferramenta avaliada não pôde ser executada"
    if code != 0:
        return "RE", f"assinatura válida produzida por outra ferramenta foi rejeitada (código {code})"
    # Contraprova: no sentido inverso (informativo, não altera o estado do T08)
    v.nota("Contraprova informativa: assinatura da ferramenta avaliada verificada pela nossa ferramenta:")
    _assinar_avaliada(v)
    v.nossa("verify", doc, v.p("ava_pub.pem"), v.p("ava_assinatura.sig"))
    return "AP", "assinatura da nossa ferramenta aceita pela ferramenta avaliada (código 0)"


# ==================================================================== principal

def ambiente(repo_avaliado):
    linhas = [
        f"Data/hora: {datetime.datetime.now().astimezone():%Y-%m-%d %H:%M:%S %z}",
        f"Sistema operacional: {platform.platform()}",
        f"Python (roteiro e nossa ferramenta): {platform.python_version()}",
    ]
    try:
        import cryptography
        linhas.append(f"cryptography: {cryptography.__version__}")
    except ImportError:
        pass
    for rotulo, pasta in (("Repositório avaliado", repo_avaliado), ("Nosso repositório", RAIZ)):
        if pasta and os.path.isdir(os.path.join(pasta, ".git")):
            def g(*a):
                return subprocess.run(["git", "-C", pasta, *a], capture_output=True, text=True).stdout.strip()
            linhas.append(f"{rotulo}: {g('remote', 'get-url', 'origin')}")
            linhas.append(f"  commit: {g('rev-parse', 'HEAD')}")
            linhas.append(f"  tag(s) no commit: {g('tag', '--points-at', 'HEAD') or '(nenhuma)'}")
    return linhas


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--avaliada", required=True, help="comando da ferramenta avaliada, entre aspas")
    ap.add_argument("--repo-avaliado", default="", help="pasta do clone do repositório avaliado")
    ap.add_argument("--saida", default=os.path.join(RAIZ, "docs", "evidencias_etapa2"))
    a = ap.parse_args()

    avaliada = [c.strip('"') for c in shlex.split(a.avaliada, posix=(os.name != "nt"))]
    if avaliada and avaliada[0] in ("python", "python3", "py"):
        avaliada[0] = sys.executable  # usa o mesmo Python do ambiente preparado
    os.makedirs(a.saida, exist_ok=True)
    trabalho = os.path.join(a.saida, "_trabalho")
    shutil.rmtree(trabalho, ignore_errors=True)
    os.makedirs(trabalho)
    with open(os.path.join(trabalho, "documento.txt"), "wb") as f:
        f.write(DOCUMENTO)

    v = Validacao(avaliada, a.saida, trabalho)
    amb = ambiente(a.repo_avaliado)
    with open(os.path.join(a.saida, "ambiente.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(amb) + f"\nComando da ferramenta avaliada: {v._limpar(a.avaliada)}\n")
    print("\n".join(amb), "\n")

    v.teste("T02", "SHA-256 com hash de referência conhecido", "hash correspondente", lambda: t02(v))
    v.teste("T03", "Modificar arquivo e comparar com hash original", "divergência identificada", lambda: t03(v))
    v.teste("T04", "Gerar par de chaves Ed25519", "chaves válidas nos formatos exigidos", lambda: t04(v))
    v.teste("T05", "Assinar e verificar o arquivo original", "assinatura válida", lambda: t05(v))
    v.teste("T06", "Alterar o arquivo após a assinatura", "assinatura rejeitada", lambda: t06(v))
    v.teste("T07", "Verificar com outra chave pública", "assinatura rejeitada", lambda: t07(v))
    v.teste("T08", "Interoperabilidade: assinatura da nossa ferramenta", "assinatura válida", lambda: t08(v))

    with open(os.path.join(a.saida, "resumo.md"), "w", encoding="utf-8") as f:
        f.write("| Teste | Estado | Observação | Evidência |\n|---|---|---|---|\n")
        f.write("| T01 | (preencher) | instalação conforme o README — ver `T01_instalacao.txt` | `T01_instalacao.txt` |\n")
        for tid, (estado, obs, nome) in v.resultados.items():
            f.write(f"| {tid} | {estado} | {obs} | `{nome}` |\n")
    shutil.rmtree(trabalho, ignore_errors=True)  # não versiona chaves privadas de teste
    print(f"\nEvidências gravadas em {a.saida}")
    return 0 if all(r[0] == "AP" for r in v.resultados.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
