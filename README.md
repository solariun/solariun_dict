# Solariun Dictionary

English → Brazilian Portuguese dictionary for Kindle, built for a Portuguese speaker
reading English books. Long-press any word in an English book and the popup shows the
correct English pronunciation, how a Portuguese speaker should say it, a quick
Portuguese translation, and every WordNet sense with its Portuguese meaning.

**Download:** [`dist/Solariun_Dictionary.mobi`](dist/Solariun_Dictionary.mobi) (74 MB)

## What each entry contains

| Field | Source |
|---|---|
| US and UK IPA | Wiktionary (kaikki.org, Oct 2026), Open English WordNet, CMUdict, neural G2P for rare words |
| `Fale: WÓ-târ`: how a Portuguese speaker should pronounce it, stressed syllable in CAPS | Rule-based IPA → PT-BR respelling (`scripts/ptbr_pron.py`) |
| `PT:` quick translations | WikDict (ranked), Wiktionary translation tables |
| Every WordNet sense, each with its Portuguese translation | **Open English WordNet 2026**, OpenWordnet-PT, OMW-PT (joined by ILI) |
| Portuguese definition per sense | OpenWordnet-PT; otherwise local machine translation, marked with † |
| Examples, synonyms, Portuguese Wiktionary glosses, other translations | Wiktionary EN and PT |

The dictionary also has a cover and a pronunciation guide page.

Sample popup:

```
go  v., s., adj.
US /ɡoʊ/ · UK /ɡəʊ/
Fale: gôu
PT: ir, fazer, tentativa, andar, proceder, turno
verbo
1. change location; move, travel, or proceed …
   → ir, andar, mover-se
```

## Install on Kindle

1. Connect the Kindle over USB and copy the `.mobi` into `documents/dictionaries`.
   Send to Kindle does **not** accept `.mobi`, and its conversion would drop the lookup index.
2. On the Kindle: **Settings → Language & Dictionaries → Dictionaries → English** →
   choose **Solariun Dictionary**.
3. Long-press any word in an English book.

Kindle Fire and the Android Kindle app do not support inflection lookup, so on those
`went` will not reach `go`.

## Reading the `Fale:` respelling

| Spelling | Sound | Example |
|---|---|---|
| **ii** | long "i", tense smile | sheep = chiip |
| **i** | short relaxed "i", close to "ê" | ship = chip |
| **é** | "é" as in "pé" | bed = béd |
| **æ** | between "é" and "á", mouth wide open | bad = bæd |
| **â** | short closed "a", as in "cama" | cup = kâp, about = â-BAUT |
| **á** | open "a" from the back of the mouth | father = FÁ-dhâr |
| **ó** | "ó" as in "avó" | saw = só |
| **u** / **uu** | short "u" / long "u" | book = buk, food = fuud |
| **âr** | neutral vowel + retroflex r | bird = bârd, water = WÓ-târ |
| **êi, ai, ói, au, ôu** | diphthongs, always both sounds | day = dêi, go = gôu |
| **th** | tongue between the teeth, voiceless | think = think |
| **dh** | tongue between the teeth, voiced | the = dhâ |
| **r** | "caipira" r (porta, carta), never the "rato" r | red = réd |
| **rr** | the "rato" r (an aspirated h) | house = rraus |
| **ch / j** | "ch" in "chá" / "j" in "já" | she = chii, measure = MÉ-jâr |
| **tch / dj** | "tch" in "tchau" / "dj" in "Djavan" | church = tchârtch, judge = djâdj |
| **w / y** | quick "u" and "i" glides | water = WÓ-târ, yes = yés |
| **ng** | nasal at the back, don't release the "g" | sing = sing |
| **ss** | always voiceless "s", never "z" | basic = BÊI-ssik |

Classic traps the guide page in the dictionary also covers:

- No final "i": *book* is "buk", not "búqui".
- No "i" before an initial s: *school* is "skuul".
- t and d never become "tchi/dji": *tea* is "tii".
- Final l stays "l", never "u": *feel* is "fiil".
- Unstressed vowels reduce to a short "â": *banana* = bâ-NÆ-nâ.

## Numbers

| Metric | Value |
|---|---|
| Entries | 196,137 |
| Indexed inflected and variant forms | 366,045 |
| Entries without IPA | 1,159 (0.6%) |
| Senses with Portuguese (very common → rare words, by zipf ≥4 / 3–4 / 2–3 / <2) | 96.0% / 93.4% / 89.4% / 93.8% |
| Running-word coverage on 18 Project Gutenberg books (Alice, Pride and Prejudice, Moby Dick, Dracula, War and Peace…) | 99.2–99.99% |
| Shakespeare complete works / Ulysses | 99.6% / 98.2% |
| wordfreq top 10k / 30k / 50k English words | 99.99% / 99.5% / 98.1% |
| kindling MOBI checks | 18/18 P0 passed |

Hard lookups checked with the Kindle lookup simulator, each opening the right entry:

- Irregular forms: `went` → go, `children` → child, `geese` → goose.
- Archaic forms: `hath` → have, `wouldst` → will, `touch'd` → touch, `know'st` → know, `'Twas` → 'twas.
- Dialect: `goin'` → going.
- Words found only inside expressions: `versa` → vice versa.
- Capitalized at sentence start: `Running` → running, not the surname.

## Lookup design (the Kindle opens only ONE entry)

- **Case groups:** all spellings with the same lowercase key are one entry. The lowercase
  spelling is primary; capitalized variants (proper nouns, `Polish` vs `polish`) become
  sub-sections with their own pronunciation. This stops sentence-initial `May` or `Running`
  from opening a month or a surname.
- **One lemma per inflection:** each form is indexed to exactly one entry, scored by the
  form's own Wiktionary form-of link plus word frequency (`went` → go, never gan or wend).
- **Forms that are headwords** keep their own entry, which shows "também é forma de: see"
  (`saw`).
- **Pure inflections and alternative spellings** from Wiktionary are not headwords
  (`went`, `hath`).
- **Generated literary forms** get the lowest priority and are added only where free:
  `-est`, `-eth`, `'st`, `'d`, `'n`, g-dropping (`somethin'`), plus 35 hand-written archaic
  contractions (`'twere`, `o'er`, `ta'en`…).
- **Apostrophes weigh nothing** in Kindle lookup, so uniqueness checks use the
  apostrophe-stripped key.

## Limitations

- **Machine translation:** about 320k Portuguese definitions are machine-translated
  (OPUS-MT tc-big en→pt-BR) and marked †. They read well for ordinary sentences but can
  be odd on technical glosses. Translating isolated headwords was tried and rejected
  (garbage output), so the `PT:` line only shows human-sourced translations.
- **Model-predicted IPA:** about 77k rare words get their IPA from a neural G2P model.
  Acronyms without a dictionary IPA are spelled letter by letter.
- **What is still missing:** mostly foreign proper names and brands (`mourinho`, `spotify`).
- **Device testing:** the dictionary was checked with the kindling lookup simulator and a
  PalmDOC decoder, not yet on a physical Kindle.

## Build from source

Requirements: Python 3.10+, Rust (for kindling), ~15 GB disk, 8 GB RAM.

```sh
pip install wn wordfreq lemminflect cmudict g2p_en cairocffi pillow \
            ctranslate2 sentencepiece transformers torch
cargo install kindling-mobi             # open-source kindlegen replacement

scripts/fetch_sources.sh                # downloads everything into data/

python3 -I scripts/extract_kaikki.py data/kaikki/en.jsonl.gz work/kaikki_en.jsonl.gz
python3 -I scripts/build_dict.py        # first pass, writes work/mt_needed.json
python3 scripts/mt_glosses.py work/mt_needed.json work/mt_cache.jsonl -1   # ~90 min on 2 cores
python3 -I scripts/build_dict.py        # final pass with translations
python3 scripts/make_cover.py work/cover.png   # then convert to build/cover.jpg
python3 scripts/make_opf.py
kindling-cli build build/solariun.opf -o out/Solariun_Dictionary.mobi

python3 -I scripts/coverage.py                              # book + frequency coverage
python3 -I scripts/lookup_check.py out/Solariun_Dictionary.mobi 400   # Kindle lookup simulation
```

Paths default to `data/`, `work/` and `build/` inside the repo. Override them with
`SOLARIUN_DATA`, `SOLARIUN_WORK`, `SOLARIUN_BUILD` and `SOLARIUN_MT_MODEL`. Design
decisions are kept in [`spec.md`](spec.md).

| Script | Role |
|---|---|
| `extract_kaikki.py` | Streams the 3.4 GB Wiktionary dump, keeps IPA, forms, senses and PT translations |
| `build_dict.py` | Merges every source, resolves lookups, writes the Kindle XHTML |
| `ptbr_pron.py` | IPA tokenizer, syllabifier and PT-BR respelling; ARPAbet → IPA |
| `mt_glosses.py` | Batched OPUS-MT translation (CTranslate2 int8) with an incremental cache |
| `make_opf.py` | Front matter, legend and Kindle dictionary OPF |
| `make_cover.py` | Cover art (cairo) |
| `coverage.py` | Coverage on Gutenberg books and wordfreq top-N |
| `lookup_check.py`, `mobi_text.py` | Kindle lookup simulation and MOBI text decoder |

## Sources and licenses

| Source | License |
|---|---|
| Open English WordNet 2026 (en-word.net) | CC BY 4.0 |
| Wiktionary EN and PT, via kaikki.org/wiktextract | CC BY-SA 4.0 |
| OpenWordnet-PT | CC BY-SA 4.0 |
| Open Multilingual Wordnet (OMW-PT 2.0) | per-wordnet license (CC BY) |
| WikDict en-pt | CC BY-SA |
| CMU Pronouncing Dictionary | BSD |
| wordfreq (Robyn Speer) | frequency data (Apache 2.0 / CC BY-SA) |
| OPUS-MT `opus-mt-tc-big-en-pt` (Helsinki-NLP) | CC BY 4.0 |

**License:** the code in `scripts/` is [MIT](LICENSE). The dictionary file
(`dist/Solariun_Dictionary.mobi`) is a derivative of the share-alike sources above and is
distributed under **CC BY-SA 4.0**.
