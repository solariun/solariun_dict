#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA="${SOLARIUN_DATA:-$ROOT/data}"
OEWN_URL="https://github.com/globalwordnet/english-wordnet/releases/download/2026-edition/english-wordnet-2026.xml.gz"
KAIKKI_EN_URL="https://kaikki.org/dictionary/English/kaikki.org-dictionary-English.jsonl.gz"
KAIKKI_PT_URL="https://kaikki.org/dictionary/downloads/pt/pt-extract.jsonl.gz"
WIKDICT_URL="https://download.wikdict.com/dictionaries/sqlite/2/en-pt.sqlite3"
OWN_PT_URL="https://github.com/own-pt/openWordnet-PT/releases/download/v1.0.0/own-pt.tar.gz"
OMW_PT_URL="https://github.com/omwn/omw-data/releases/download/v2.0/omw-pt-2.0.tar.xz"
MT_MODEL="Helsinki-NLP/opus-mt-tc-big-en-pt"
BOOK_IDS="11 16 55 74 1342 2701 1400 100 1661 84 4300 345 2600 1228 98 5200 64317 145"

mkdir -p "$DATA"/{oewn,kaikki,ptwikt,wikdict,ownpt,books,mt} "$ROOT"/{work,build,out}

curl -fL -o "$DATA/oewn/oewn.xml.gz" "$OEWN_URL" && gunzip -f "$DATA/oewn/oewn.xml.gz"
curl -fL -o "$DATA/kaikki/en.jsonl.gz" "$KAIKKI_EN_URL"
curl -fL -o "$DATA/ptwikt/pt.jsonl.gz" "$KAIKKI_PT_URL"
curl -fL -o "$DATA/wikdict/en-pt.sqlite3" "$WIKDICT_URL"
curl -fL -o "$DATA/ownpt/own-pt.tar.gz" "$OWN_PT_URL" && tar -xzf "$DATA/ownpt/own-pt.tar.gz" -C "$DATA/ownpt"
curl -fL -o "$DATA/ownpt/omw-pt.tar.xz" "$OMW_PT_URL" && tar -xJf "$DATA/ownpt/omw-pt.tar.xz" -C "$DATA/ownpt"
for id in $BOOK_IDS; do
    curl -fsL -o "$DATA/books/$id.txt" "https://www.gutenberg.org/cache/epub/$id/pg$id.txt"
done
ct2-transformers-converter --model "$MT_MODEL" --output_dir "$DATA/mt/ct2-en-pt" \
    --quantization int8 --copy_files source.spm target.spm
