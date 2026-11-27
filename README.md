# Ferramenta de Criptografia - Segurança da Informação

Ferramenta de linha de comando para integridade (SHA-256) e assinatura digital (Ed25519) de documentos.
Trabalho Prático - Etapa 1.

## Requisitos

- Python 3.9 ou superior
- Dependências em `requirements.txt` (`cryptography` e `pytest`)

## Instalação

```bash
git clone https://github.com/Biancaprs/ferramenta_criptografia.git
cd ferramenta_criptografia
python -m venv .venv
```

Ativar o ambiente virtual:

- Linux/macOS: `source .venv/bin/activate`
- Windows (PowerShell): `.venv\Scripts\Activate.ps1`

Instalar as dependências:

```bash
pip install -r requirements.txt
```

## Execução

Todos os comandos são executados a partir da raiz do repositório:

```bash
python src/seguranca.py <comando> [argumentos]
```

No Linux pode ser necessário usar `python3` no lugar de `python`.

## Comandos

| Comando | Uso | Saída |
|---|---|---|
| keygen | `python src/seguranca.py keygen chave_privada.pem chave_publica.pem` | Gera o par Ed25519. Privada em PEM PKCS#8, pública em PEM SubjectPublicKeyInfo |
| hash | `python src/seguranca.py hash documento.txt` | Imprime o SHA-256 (64 caracteres hexadecimais minúsculos) |
| check | `python src/seguranca.py check documento.txt HASH_REFERENCIA` | Informa se o hash confere ou diverge |
| sign | `python src/seguranca.py sign documento.txt chave_privada.pem assinatura.sig` | Grava a assinatura (arquivo binário de 64 bytes) |
| verify | `python src/seguranca.py verify documento.txt chave_publica.pem assinatura.sig` | Imprime `ASSINATURA VÁLIDA` ou `ASSINATURA INVÁLIDA` |

Opções:

- `keygen --force`: sobrescreve arquivos de chave existentes (por padrão a ferramenta recusa).
- `-h` / `--help`: ajuda geral ou de cada comando.

### Códigos de saída

| Código | Significado |
|---|---|
| 0 | Sucesso (hash confere, assinatura válida, operação concluída) |
| 1 | Verificação falhou (hash divergente, assinatura inválida) |
| 2 | Erro (arquivo inexistente, caminho inválido, chave incompatível, argumentos inválidos) |

Mensagens de erro são impressas na saída de erro com o prefixo `ERRO:`.

## Contrato de interoperabilidade

- Hash: SHA-256 em 64 caracteres hexadecimais minúsculos. O `check` também aceita referência em maiúsculas.
- Assinatura: Ed25519 aplicada diretamente aos bytes do arquivo, sem pré-hash.
- Chave pública: PEM SubjectPublicKeyInfo (`-----BEGIN PUBLIC KEY-----`).
- Chave privada: PEM PKCS#8 sem senha (`-----BEGIN PRIVATE KEY-----`).
- Assinatura: arquivo binário com exatamente 64 bytes.
- Arquivos lidos em modo binário, sem alteração de codificação ou conteúdo.

## Exemplo completo

```bash
python src/seguranca.py keygen chave_privada.pem chave_publica.pem
python src/seguranca.py hash exemplos/certificado_ficticio.txt
python src/seguranca.py check exemplos/certificado_ficticio.txt 95f95036cbd4ac7a8a685bee5fc184df44cc6197bcb654d2eeb9406c61494874
python src/seguranca.py sign exemplos/certificado_ficticio.txt chave_privada.pem assinatura.sig
python src/seguranca.py verify exemplos/certificado_ficticio.txt chave_publica.pem assinatura.sig
```

Saída esperada do `verify`:

```
ASSINATURA VÁLIDA
```

Scripts de demonstração que executam os cenários TI01 a TI06 (arquivos gerados ficam em `exemplos/saida/`, ignorada pelo Git):

```bash
bash exemplos/demo.sh                                              # Linux/macOS
powershell -ExecutionPolicy Bypass -File exemplos/demo.ps1         # Windows
```

## Testes

```bash
python -m pytest
```

São 32 testes, que executam a CLI de ponta a ponta com arquivos fictícios em diretórios temporários:

- `tests/test_seguranca.py` (26 testes): TI01 a TI06, o vetor de teste 1 da RFC 8032 e os casos de erro.
- `tests/test_extras.py` (6 testes): arquivo vazio, arquivo grande, referência com espaços, arquivo binário, assinatura de outro documento e assinatura vazia.

As saídas registradas estão em `docs/evidencias/resultado_pytest.txt` e `docs/evidencias/resultado_demo.txt`.

## Estrutura

```
ferramenta_criptografia/
├── README.md
├── requirements.txt
├── pytest.ini
├── src/
│   ├── seguranca.py         # CLI
│   └── crypto_ops.py        # operações de hash, chaves e assinatura
├── tests/
│   ├── test_seguranca.py
│   └── test_extras.py
├── exemplos/
│   ├── certificado_ficticio.txt
│   ├── demo.sh
│   └── demo.ps1
└── docs/
    ├── RELATORIO_TECNICO.md
    └── evidencias/
```

## Relatório técnico

[docs/RELATORIO_TECNICO.md](docs/RELATORIO_TECNICO.md)
