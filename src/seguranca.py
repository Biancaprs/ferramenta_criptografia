import argparse
import sys

import crypto_ops
from crypto_ops import ToolError

OK = 0
FALHA = 1
ERRO = 2


def cmd_keygen(args):
    crypto_ops.generate_keypair(args.chave_privada, args.chave_publica, args.force)
    print("Par de chaves Ed25519 gerado.")
    print(f"Chave privada (PKCS#8): {args.chave_privada}")
    print(f"Chave pública (SPKI)  : {args.chave_publica}")
    return OK


def cmd_hash(args):
    print(crypto_ops.sha256_file(args.arquivo))
    return OK


def cmd_check(args):
    ok, calculado, ref = crypto_ops.check_hash(args.arquivo, args.hash_referencia)
    print(f"Hash calculado : {calculado}")
    print(f"Hash referência: {ref}")
    if ok:
        print("HASH CONFERE: o arquivo corresponde à referência.")
        return OK
    print("HASH DIVERGENTE: o arquivo NÃO corresponde à referência.")
    return FALHA


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        print(f"ERRO: argumentos inválidos: {message}", file=sys.stderr)
        sys.exit(ERRO)


def build_parser():
    parser = Parser(prog="seguranca", description="Hash SHA-256 e assinatura digital Ed25519.")
    sub = parser.add_subparsers(dest="comando", metavar="COMANDO", parser_class=Parser)
    sub.required = True

    p = sub.add_parser("keygen", help="gera um par de chaves Ed25519 em PEM")
    p.add_argument("chave_privada")
    p.add_argument("chave_publica")
    p.add_argument("--force", action="store_true", help="sobrescreve arquivos existentes")
    p.set_defaults(func=cmd_keygen)

    p = sub.add_parser("hash", help="calcula o SHA-256 de um arquivo")
    p.add_argument("arquivo")
    p.set_defaults(func=cmd_hash)

    p = sub.add_parser("check", help="compara o SHA-256 de um arquivo com um hash de referência")
    p.add_argument("arquivo")
    p.add_argument("hash_referencia")
    p.set_defaults(func=cmd_check)

    return parser


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass

    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except ToolError as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return ERRO


if __name__ == "__main__":
    sys.exit(main())
