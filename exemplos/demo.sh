#!/usr/bin/env bash
cd "$(dirname "$0")/.."
PY=${PYTHON:-python3}
CLI="$PY src/seguranca.py"
OUT=exemplos/saida
DOC=exemplos/certificado_ficticio.txt

rm -rf "$OUT" && mkdir -p "$OUT"
cp "$DOC" "$OUT/certificado.txt"

echo "== TI01: hash"
HASH=$($CLI hash "$OUT/certificado.txt")
echo "$HASH"
$CLI check "$OUT/certificado.txt" "$HASH"; echo "exit=$?"

echo "== TI02: arquivo modificado"
echo "alteracao" >> "$OUT/certificado.txt"
$CLI check "$OUT/certificado.txt" "$HASH"; echo "exit=$?"
cp "$DOC" "$OUT/certificado.txt"

echo "== TI03: keygen"
$CLI keygen "$OUT/chave_privada.pem" "$OUT/chave_publica.pem"
$CLI keygen "$OUT/outra_privada.pem" "$OUT/outra_publica.pem" > /dev/null

echo "== TI04: assinar e verificar"
$CLI sign "$OUT/certificado.txt" "$OUT/chave_privada.pem" "$OUT/assinatura.sig"
$CLI verify "$OUT/certificado.txt" "$OUT/chave_publica.pem" "$OUT/assinatura.sig"; echo "exit=$?"

echo "== TI06: outra chave publica"
$CLI verify "$OUT/certificado.txt" "$OUT/outra_publica.pem" "$OUT/assinatura.sig"; echo "exit=$?"

echo "== TI05: arquivo alterado apos assinatura"
echo "alteracao" >> "$OUT/certificado.txt"
$CLI verify "$OUT/certificado.txt" "$OUT/chave_publica.pem" "$OUT/assinatura.sig"; echo "exit=$?"
