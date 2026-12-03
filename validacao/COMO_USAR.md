# Como rodar a validação cruzada (Etapa 2)

1. Clone o repositório do grupo avaliado **fora** do nosso repositório e entre na versão oficial:
   ```powershell
   cd $HOME
   git clone URL_DO_GRUPO_AVALIADO grupo_avaliado
   cd grupo_avaliado
   git checkout v1.0-entrega
   ```
2. **T01**: siga o README deles ao pé da letra, sem improvisar, e anote tudo em
   `docs/evidencias_etapa2/T01_instalacao.txt`: comandos, saídas, erros e qualquer passo que precisou fazer e que o README não mencionava.
3. Na raiz do **nosso** repositório, rode o script, passando o comando que o README deles manda usar:
   ```powershell
   cd $HOME\ferramenta_criptografia
   python validacao\validar.py --repo-avaliado $HOME\grupo_avaliado --avaliada "python $HOME\grupo_avaliado\CAMINHO\DO\SCRIPT.py"
   ```
   Se a ferramenta deles usar outra linguagem, troque o comando (por exemplo, `"java -jar $HOME\grupo_avaliado\seguranca.jar"`).
4. O resultado fica em `docs/evidencias_etapa2/`: um arquivo por teste (T02 a T08), mais `ambiente.txt` e `resumo.md`.
