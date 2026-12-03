# Relatório de Validação Cruzada — Trabalho Prático, Etapa 2

## 6.1 Identificação

| | |
|---|---|
| **Grupo avaliador** | Grupo 10 — Arlana Braga da Silva e Bianca Peres |
| **Grupo avaliado** | Matheus Souza Lima e Luana Martins Aguiar (Turma 5) |
| **Repositório avaliado** | https://github.com/devmatheus-art/seguranca-grupo-matheus_e_luana |
| **Versão avaliada** | tag `v1.0-entrega`, commit `42c5e43daa0f48bf56ffb61b1b5d521793cc93ea` |
| **Data da execução** | 03/12/2026 |
| **Issue de comunicação** | https://github.com/devmatheus-art/seguranca-grupo-matheus_e_luana/issues/1 |

A avaliação foi feita sobre a versão oficialmente entregue (tag `v1.0-entrega`). Commits enviados ao repositório depois dessa tag não foram considerados. O código avaliado não foi modificado.

## 6.2 Ambiente de testes

| Item | T01 (instalação) | T02–T08 |
|---|---|---|
| Responsável | Bianca Peres | Arlana Braga da Silva |
| Sistema operacional | Ubuntu 26.04 LTS (WSL2) | Windows 11 (10.0.26200) |
| Python | 3.14.4 | 3.12.6 |
| Dependências | `cryptography` 51.0.0, `pytest` 9.2.0 (em `.venv`) | `cryptography` 50.0.2, `pytest` |

**Procedimento.** O T01 consistiu em clonar o repositório, executar `git checkout v1.0-entrega` e seguir o README do grupo avaliado sem passos extras, registrando cada comando e sua saída. Os testes T02 a T08 foram executados pelo roteiro reproduzível `validacao/validar.py`. Para cada teste, o roteiro chama a ferramenta avaliada pela linha de comando documentada (`python src/seguranca.py <comando> ...`) e registra o comando, as saídas e o código de saída. Sempre que possível, o resultado também é conferido de forma independente:

- os hashes, com o `hashlib` do Python;
- o formato e o tipo das chaves, com a biblioteca `cryptography`;
- a validade das assinaturas, verificando o Ed25519 diretamente sobre os bytes originais.

Todos os testes usam um documento fictício. As chaves de teste são descartadas ao final. Para reproduzir:

```
python validacao/validar.py --repo-avaliado <clone> --avaliada "python <clone>/src/seguranca.py"
python validacao/observacoes.py --avaliada "python <clone>/src/seguranca.py"
```

## 6.3 Resultados dos testes

| Teste | Estado | Resultado observado | Evidência |
|---|---|---|---|
| T01 | AP | Instalação e execução conforme o README. A criação do ambiente virtual, marcada como opcional, exigiu instalar o `python3.14-venv` no Ubuntu (ver OBS-03). Instalação, exemplos, `demo.sh` e `pytest` (10 passed) funcionaram | [`T01_instalacao.txt`](evidencias_etapa2/T01_instalacao.txt), [`T01_complemento.txt`](evidencias_etapa2/T01_complemento.txt), [`T01_notas.md`](evidencias_etapa2/T01_notas.md) |
| T02 | AP | Hash idêntico ao calculado de forma independente com `hashlib`, em 64 hexadecimais minúsculos | [`T02.txt`](evidencias_etapa2/T02.txt) |
| T03 | AP | `check` do original retornou `HASH CONFERE` (0); depois de alterar 1 byte, retornou `HASH DIVERGENTE` (1) | [`T03.txt`](evidencias_etapa2/T03.txt) |
| T04 | AP | Privada em PEM PKCS#8 e pública em PEM SubjectPublicKeyInfo, ambas Ed25519; a pública corresponde à privada | [`T04.txt`](evidencias_etapa2/T04.txt) |
| T05 | AP | Assinatura de 64 bytes aceita (`ASSINATURA VALIDA`, código 0) e confirmada independentemente como Ed25519 puro | [`T05.txt`](evidencias_etapa2/T05.txt) |
| T06 | AP | Com 1 byte alterado e a assinatura original mantida: `ASSINATURA INVALIDA` (código 1) | [`T06.txt`](evidencias_etapa2/T06.txt) |
| T07 | AP | Verificação com a chave pública de outro par: `ASSINATURA INVALIDA` (código 1) | [`T07.txt`](evidencias_etapa2/T07.txt) |
| T08 | AP | Assinatura e chave pública geradas pela nossa ferramenta foram aceitas pela ferramenta avaliada (código 0) | [`T08.txt`](evidencias_etapa2/T08.txt) |

O ambiente completo está registrado em [`ambiente.txt`](evidencias_etapa2/ambiente.txt).

**Interoperabilidade (T08).** Os artefatos foram produzidos pela ferramenta do Grupo 10 (repositório `Biancaprs/ferramenta_criptografia`, tag `v1.0-entrega`, commit `ce5c2ad`): o mesmo documento original, a assinatura binária de 64 bytes e a chave pública em PEM SubjectPublicKeyInfo. A ferramenta avaliada verificou a assinatura com sucesso. Como contraprova informativa, que não altera o estado do T08, a ferramenta do Grupo 10 também aceitou uma assinatura gerada pela ferramenta avaliada. As duas implementações são, portanto, compatíveis nos dois sentidos segundo o contrato da Etapa 1.

## 6.4 Não conformidades

Não foram observadas não conformidades nos testes obrigatórios executados (T01 a T08).

**Observações adicionais (fora da matriz obrigatória).** Os testes complementares estão registrados em [`observacoes_adicionais.txt`](evidencias_etapa2/observacoes_adicionais.txt). Eles não alteram os estados acima, mas apontam pontos de melhoria:

- **OBS-01 (gravidade média):** o `sign` aceita como arquivo de saída o próprio documento a ser assinado. Nesse caso, sobrescreve o documento com os 64 bytes da assinatura, sem aviso, e o conteúdo original se perde. Sugestão: recusar quando o caminho de saída for igual ao do documento.
- **OBS-02 (gravidade baixa):** o `keygen` substitui arquivos de chave existentes sem pedir confirmação, o que pode descartar uma chave privada em uso. Sugestão: recusar a sobrescrita sem uma opção explícita, como `--force`.
- **OBS-03 (T01, gravidade baixa):** no Ubuntu 26.04 LTS (WSL2), o comando `python3 -m venv .venv` do README falhou com "ensurepip is not available". Foi preciso instalar o pacote do sistema `python3.14-venv` (`sudo apt install python3.14-venv`), que o README não menciona. O T01 foi considerado aprovado porque o README marca o ambiente virtual como **opcional**, e a falha decorre de um pré-requisito comum do sistema, não da ferramenta. Depois do ajuste, todos os passos documentados funcionaram. Sugestão: incluir o `python3-venv` (Debian/Ubuntu) nos requisitos e os comandos equivalentes para Windows. Evidências: [`T01_instalacao.txt`](evidencias_etapa2/T01_instalacao.txt), [`T01_complemento.txt`](evidencias_etapa2/T01_complemento.txt), [`T01_notas.md`](evidencias_etapa2/T01_notas.md) e [`prints_T01/`](evidencias_etapa2/prints_T01/).
- **Pontos positivos:** o tratamento de erros está correto e consistente. Arquivo inexistente, hash de referência malformado e chaves trocadas resultam em mensagem `ERRO:` na saída de erro e código 2, sem traceback.

## 6.5 Conclusão técnica

A ferramenta avaliada atende integralmente aos requisitos da Etapa 1 verificados pela matriz obrigatória: os oito testes (T01 a T08) foram aprovados.

- **Integridade:** o SHA-256 coincide com a referência independente, e a alteração de um único byte é detectada.
- **Assinatura digital:** as chaves seguem os formatos PEM do contrato, e as assinaturas de 64 bytes são Ed25519 puro sobre os bytes originais. Documento alterado e chave pública não correspondente são rejeitados com código diferente de 0.
- **Interoperabilidade (T08):** foi aprovada. A ferramenta aceitou uma assinatura produzida pela ferramenta do Grupo 10, e a compatibilidade foi confirmada também no sentido inverso.

As limitações encontradas não comprometem a correção criptográfica:

- **OBS-01:** o `sign` pode sobrescrever o documento.
- **OBS-02:** o `keygen` substitui chaves sem confirmação.
- **OBS-03:** o README não lista o pré-requisito `python3-venv` no Ubuntu.

**Classificação final: Conforme.** Todos os testes obrigatórios aplicáveis foram aprovados.
