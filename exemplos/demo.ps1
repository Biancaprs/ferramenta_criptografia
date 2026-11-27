Set-Location (Join-Path $PSScriptRoot "..")
$OUT = "exemplos/saida"
$DOC = "exemplos/certificado_ficticio.txt"

if (Test-Path $OUT) { Remove-Item -Recurse -Force $OUT }
New-Item -ItemType Directory $OUT | Out-Null
Copy-Item $DOC "$OUT/certificado.txt"

function Invoke-Seg { python src/seguranca.py @args }

"== TI01: hash"
$HASH = Invoke-Seg hash "$OUT/certificado.txt"
$HASH
Invoke-Seg check "$OUT/certificado.txt" $HASH; "exit=$LASTEXITCODE"

"== TI02: arquivo modificado"
Add-Content "$OUT/certificado.txt" "alteracao"
Invoke-Seg check "$OUT/certificado.txt" $HASH; "exit=$LASTEXITCODE"
Copy-Item $DOC "$OUT/certificado.txt" -Force

"== TI03: keygen"
Invoke-Seg keygen "$OUT/chave_privada.pem" "$OUT/chave_publica.pem"
Invoke-Seg keygen "$OUT/outra_privada.pem" "$OUT/outra_publica.pem" | Out-Null

"== TI04: assinar e verificar"
Invoke-Seg sign "$OUT/certificado.txt" "$OUT/chave_privada.pem" "$OUT/assinatura.sig"
Invoke-Seg verify "$OUT/certificado.txt" "$OUT/chave_publica.pem" "$OUT/assinatura.sig"; "exit=$LASTEXITCODE"

"== TI06: outra chave publica"
Invoke-Seg verify "$OUT/certificado.txt" "$OUT/outra_publica.pem" "$OUT/assinatura.sig"; "exit=$LASTEXITCODE"

"== TI05: arquivo alterado apos assinatura"
Add-Content "$OUT/certificado.txt" "alteracao"
Invoke-Seg verify "$OUT/certificado.txt" "$OUT/chave_publica.pem" "$OUT/assinatura.sig"; "exit=$LASTEXITCODE"
