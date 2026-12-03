# Notas sobre as evidências do T01

Execução feita em 03/12/2026, em Ubuntu 26.04 LTS no WSL2, sobre a tag `v1.0-entrega` do repositório avaliado.

## Arquivos

- `T01_instalacao.txt`: gravação (comando `script`) da primeira execução, das 15:20 às 15:58. Mostra a falha do `python3 -m venv` por falta do pacote `python3.14-venv`, a tentativa de `apt install` sem permissão, a instalação com `sudo`, a execução do `demo.sh`, o `pytest` (10 passed) e o `git status` (`HEAD detached at v1.0-entrega`, sem alteração no código avaliado). Por erro de digitação ao colar comandos, alguns trechos (git clone, git checkout, keygen/sign/verify) não foram gravados.
- `T01_complemento.txt`: segunda gravação, às 16:14, na mesma pasta e na mesma tag. Registra o ambiente (Ubuntu 26.04, Python 3.14.4) e os comandos `hash`, `check`, `keygen`, `sign` e `verify`, todos com o resultado esperado. Foi executada fora do ambiente virtual (o prompt não mostra `(.venv)`).
- `prints_T01/`: capturas de tela do terminal que complementam os arquivos acima.

## Versão avaliada

O commit avaliado (`42c5e43daa0f48bf56ffb61b1b5d521793cc93ea`, tag `v1.0-entrega`) está registrado no `ambiente.txt` do grupo. Na gravação do T01, o `git status` mostra `HEAD detached at v1.0-entrega`, a mesma tag. O hash do commit e a versão da biblioteca `cryptography` no WSL não foram gravados no T01.

## Observações

- Os erros de digitação nos comandos (por exemplo, `pub.pem]`) foram nossos, não da ferramenta avaliada. O arquivo gerado por engano foi removido e não faz parte do código avaliado.
- O `keygen` sobrescreveu `priv.pem` e `pub.pem` já existentes sem avisar. Isso entra nas observações adicionais do relatório e não reprova o T01.
- O T01 foi classificado inicialmente como RE, de gravidade baixa (NC-01), e depois reclassificado como AP com observação (OBS-03 no relatório), após reavaliação da dupla. A criação do venv, marcada como opcional no README, falhou por falta do `python3.14-venv`, pacote que não consta nos requisitos. Depois do ajuste, a instalação, o exemplo, o `demo.sh` e o `pytest` (10 passed) funcionaram.
