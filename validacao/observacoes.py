#!/usr/bin/env python3
"""Testes adicionais (não obrigatórios) de robustez da ferramenta avaliada.

Uso (na raiz do nosso repositório):
    python validacao/observacoes.py --avaliada "python CAMINHO/src/seguranca.py"

Grava docs/evidencias_etapa2/observacoes_adicionais.txt. Trabalha só em uma
pasta temporária; não modifica a ferramenta avaliada.
"""

import argparse
import os
import shlex
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validar import DOCUMENTO, RAIZ, Validacao, bytes_de  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--avaliada", required=True)
    ap.add_argument("--saida", default=os.path.join(RAIZ, "docs", "evidencias_etapa2"))
    a = ap.parse_args()
    avaliada = [c.strip('"') for c in shlex.split(a.avaliada, posix=(os.name != "nt"))]
    if avaliada and avaliada[0] in ("python", "python3", "py"):
        avaliada[0] = sys.executable

    trab = os.path.join(a.saida, "_obs")
    shutil.rmtree(trab, ignore_errors=True)
    os.makedirs(trab)
    v = Validacao(avaliada, a.saida, trab)
    v.log_atual = ["Observações adicionais (testes não obrigatórios)", "=" * 70]
    doc = v.p("documento.txt")
    with open(doc, "wb") as f:
        f.write(DOCUMENTO)

    # OBS-01: sign com o próprio documento como saída
    v.nota("OBS-01 — `sign` usando o próprio documento como arquivo de saída da assinatura")
    v.ava("keygen", "priv.pem", "pub.pem")
    antes = len(bytes_de(doc))
    v.ava("sign", "documento.txt", "priv.pem", "documento.txt")
    depois = bytes_de(doc)
    perdeu = depois != DOCUMENTO
    v.nota(f"Tamanho do documento antes: {antes} bytes; depois: {len(depois)} bytes. "
           f"Conteúdo original {'PERDIDO (substituído pela assinatura)' if perdeu else 'preservado'}.")

    # OBS-02: keygen sobrescreve chaves existentes sem aviso
    v.nota("OBS-02 — `keygen` sobre arquivos de chave já existentes")
    v.ava("keygen", "k_priv.pem", "k_pub.pem", rotulo="primeira geração")
    priv1 = bytes_de(v.p("k_priv.pem"))
    v.ava("keygen", "k_priv.pem", "k_pub.pem", rotulo="segunda geração, mesmos caminhos")
    trocou = bytes_de(v.p("k_priv.pem")) != priv1
    v.nota(f"Chave privada {'SUBSTITUÍDA sem aviso ou confirmação' if trocou else 'preservada'}.")

    # Tratamento de erros (referência)
    v.nota("Tratamento de erros (verificação complementar)")
    v.ava("hash", "nao_existe.txt", rotulo="arquivo inexistente")
    v.ava("check", "k_pub.pem", "abc123", rotulo="hash de referência malformado")
    v.ava("sign", "k_pub.pem", "k_pub.pem", "x.sig", rotulo="chave pública no lugar da privada")
    v.ava("verify", "k_pub.pem", "k_priv.pem", "x.sig", rotulo="chave privada no lugar da pública")

    with open(os.path.join(a.saida, "observacoes_adicionais.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(v.log_atual) + "\n")
    shutil.rmtree(trab, ignore_errors=True)
    print(f"OBS-01 documento sobrescrito: {perdeu}")
    print(f"OBS-02 chave sobrescrita sem aviso: {trocou}")
    print("Gravado em docs/evidencias_etapa2/observacoes_adicionais.txt")


if __name__ == "__main__":
    main()
