| Teste | Estado | Observação | Evidência |
|---|---|---|---|
| T01 | (preencher) | instalação conforme o README — ver `T01_instalacao.txt` | `T01_instalacao.txt` |
| T02 | AP | hash idêntico à referência independente, 64 hex minúsculos | `T02.txt` |
| T03 | AP | original conferiu (código 0); modificado divergiu (código 1) | `T03.txt` |
| T04 | AP | PKCS#8 e SubjectPublicKeyInfo válidos, Ed25519, par correspondente | `T04.txt` |
| T05 | AP | assinatura de 64 bytes aceita (código 0) e confirmada de forma independente | `T05.txt` |
| T06 | AP | assinatura rejeitada (código 1) | `T06.txt` |
| T07 | AP | assinatura rejeitada (código 1) | `T07.txt` |
| T08 | AP | assinatura da nossa ferramenta aceita pela ferramenta avaliada (código 0) | `T08.txt` |
