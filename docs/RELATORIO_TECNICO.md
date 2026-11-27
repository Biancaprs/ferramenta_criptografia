# Relatório Técnico - Etapa 1

## 1. Identificação

| Item | Valor |
|---|---|
| Integrantes | Bianca Peres; Arlana Braga |
| Turma | Turma V |
| Linguagem | Python 3 |
| Repositório | https://github.com/Biancaprs/ferramenta_criptografia |
| Versão avaliada | tag `v1.0-entrega` |

## 2. Descrição da Solução

**Bibliotecas:** `cryptography` (PyCA) para Ed25519 e serialização PEM; `hashlib` (biblioteca padrão) para SHA-256; `pytest` para os testes.

**Organização do código:**

- `src/crypto_ops.py`: operações criptográficas e validação de arquivos e chaves. Erros esperados geram `ToolError` com mensagem em português.
- `src/seguranca.py`: interface de linha de comando (argparse), saída no terminal e códigos de saída.
- `tests/test_seguranca.py` e `tests/test_extras.py`: testes automatizados que executam a CLI como um processo externo.

**Decisões técnicas:**

- Arquivos sempre lidos em modo binário. O hash é calculado em blocos de 64 KB, permitindo arquivos grandes.
- A assinatura Ed25519 é aplicada sobre os bytes originais, sem pré-hash (Ed25519 puro, RFC 8032).
- Chave privada em PEM PKCS#8 sem senha e chave pública em PEM SubjectPublicKeyInfo, conforme o contrato. Em sistemas POSIX a chave privada é criada com permissão 0600.
- `keygen` não sobrescreve chaves existentes sem `--force`.
- `check` valida o formato da referência (64 hexadecimais) e compara em tempo constante (`hmac.compare_digest`).
- `verify` rejeita assinaturas com tamanho diferente de 64 bytes antes de verificar.
- Códigos de saída: 0 sucesso, 1 verificação falhou, 2 erro. Um erro nunca resulta em "válida".

## 3. Funcionalidades Implementadas

| Req. | Descrição | Implementação |
|---|---|---|
| R01 | Gerar par de chaves Ed25519 | `keygen` → `generate_keypair` |
| R02 | Calcular SHA-256 | `hash` → `sha256_file` |
| R03 | Comparar com referência | `check` → `check_hash` |
| R04 | Assinar com chave privada | `sign` → `sign_file` |
| R05 | Verificar com chave pública | `verify` → `verify_file` |
| R06 | Rejeitar assinaturas inválidas | `verify` retorna `ASSINATURA INVÁLIDA` e código 1 para arquivo alterado, assinatura adulterada, chave pública diferente ou tamanho incorreto |

Erros tratados: arquivo inexistente, caminho que é diretório, diretório de destino inexistente, hash de referência mal formatado, chave corrompida, chave de outro algoritmo, chave pública usada no `sign`, chave privada usada no `verify`, chave com senha e argumentos inválidos.

## 4. Testes Realizados

Execução: `python -m pytest` (32 testes, todos aprovados: 26 em `tests/test_seguranca.py` e 6 em `tests/test_extras.py`). Evidências em [evidencias/resultado_pytest.txt](evidencias/resultado_pytest.txt) e [evidencias/resultado_demo.txt](evidencias/resultado_demo.txt).

| ID | Teste | Esperado | Obtido | Testes automatizados |
|---|---|---|---|---|
| TI01 | SHA-256 de um arquivo | Hash correto | Hash correto (inclui vetor "abc") | `test_ti01_*` |
| TI02 | Modificar arquivo e comparar | Divergência | `HASH DIVERGENTE`, código 1 | `test_ti02_*` |
| TI03 | Gerar par de chaves | PEM válidos | PKCS#8 e SPKI carregados como Ed25519 | `test_ti03_*` |
| TI04 | Assinar e verificar original | Válida | `ASSINATURA VÁLIDA`, código 0, 64 bytes | `test_ti04_*` |
| TI05 | Alterar arquivo após assinar | Inválida | `ASSINATURA INVÁLIDA`, código 1 | `test_ti05_*` |
| TI06 | Verificar com outra chave pública | Inválida | `ASSINATURA INVÁLIDA`, código 1 | `test_ti06_outra_chave_publica` |
| Extra | Vetor 1 da RFC 8032 | Assinatura idêntica | Idêntica | `test_vetor_rfc8032` |
| Extra | Casos de erro | Código 2 e mensagem clara | Conforme esperado | `test_erro_*` e demais |
| Extra | Arquivo vazio e grande (3 MB), referência com espaços, arquivo binário, assinatura de outro documento e assinatura vazia | Hash correto; válida só para o documento original | Conforme esperado | `tests/test_extras.py` |

## 5. Análise Técnica e Conclusão

**Limitações:** chave privada armazenada sem senha (exigência do contrato de interoperabilidade); não há vínculo entre chave pública e identidade (sem certificados X.509 ou ICP); sem carimbo de tempo, então não é possível provar quando o documento foi assinado; sem revogação de chaves; o arquivo é carregado inteiro na memória para assinar/verificar, o que limita arquivos muito grandes.

**1. Por que um hash SHA-256 isolado não comprova a autoria de um documento?**
O hash é calculado sem nenhum segredo: qualquer pessoa pode alterar o documento e calcular um novo hash. Ele só mostra que o conteúdo coincide com o hash de referência. Garante integridade se a referência vier de uma fonte confiável, mas não diz quem produziu o documento.

**2. Qual é a função das chaves pública e privada na assinatura digital?**
A chave privada, mantida em sigilo pelo signatário, gera a assinatura; só quem a possui consegue produzir assinaturas válidas. A chave pública, distribuída livremente, permite que qualquer pessoa verifique a assinatura sem conseguir criar novas. Isso garante autenticidade, integridade e não repúdio.

**3. Por que a alteração de um documento assinado invalida sua assinatura?**
A assinatura Ed25519 é calculada sobre os bytes exatos do documento. Qualquer alteração, até de um único bit, muda os valores usados na verificação, e a equação de verificação deixa de ser satisfeita com a assinatura original. Produzir uma nova assinatura válida exigiria a chave privada.

**4. Quais cuidados adicionais seriam necessários para utilizar a solução em produção?**
Proteger a chave privada (senha, HSM ou cofre de chaves, controle de acesso); vincular a chave pública à instituição por certificado digital (ICP-Brasil ou AC própria); usar carimbo de tempo confiável; ter política de rotação e revogação de chaves; distribuir chaves públicas por canal autenticado; registrar logs de auditoria das assinaturas; manter dependências atualizadas e auditadas.

**Conclusão:** a ferramenta atende aos requisitos R01 a R06 e ao contrato de interoperabilidade, com testes automatizados cobrindo TI01 a TI06, o vetor oficial da RFC 8032 e os principais casos de erro.
