# Solariun Dictionary — spec (v2.0)

English → Brazilian Portuguese Kindle dictionary for a Portuguese speaker reading
English books.

## Goals

| # | Requirement | How |
|---|---|---|
| G1 | Latest WordNet | Open English WordNet **2026 edition** (WN-LMF XML) as sense backbone |
| G2 | Correct English pronunciation | IPA, US and UK, from Wiktionary (kaikki, Oct 2026) → OEWN → CMUdict fallback |
| G3 | How a Portuguese speaker should say it | Rule-based IPA → PT-BR respelling (`ptbr_pron.py`), stressed syllable in CAPS |
| G4 | Real meaning | WordNet glosses + examples; Wiktionary glosses for non-WordNet words/POS |
| G5 | All Portuguese meanings | Per sense: OpenWordnet-PT + OMW-PT lemmas (joined by ILI) + PT glosses; per word: Wiktionary EN→PT translations, PT-Wiktionary, WikDict |
| G6 | Cover every word found in English books | WordNet lemmas ∪ Wiktionary English words present in `wordfreq` (function words, contractions, archaic forms, frequent names) ∪ inflected forms via `idx:infl` |
| G7 | Works on Kindle | Kindle-dictionary OPF/XHTML (`idx:entry`/`idx:orth`/`idx:infl`), built to MOBI with `kindling` (open-source kindlegen replacement) |

## Sources

| Source | Version | Use |
|---|---|---|
| OEWN | 2026-edition | senses, synonyms, examples, some IPA, irregular forms |
| kaikki.org English Wiktionary | 2026-10-30 dump | IPA, PT translations, extra words/POS, inflections, form-of |
| kaikki.org PT Wiktionary | 2026 | English words glossed in Portuguese |
| OpenWordnet-PT (own-pt 1.0) | 2021 | PT lemmas + PT definitions per synset (via ILI) |
| OMW-PT | 2.0 | PT lemmas per synset (via ILI) |
| WikDict en-pt | v2 | ranked PT translations (summary line fallback) |
| CMUdict (pip `cmudict`) | latest | IPA fallback |
| wordfreq | 3.x | which non-WordNet words are actually used in text |
| lemminflect | latest | regular inflections fallback |
| Hand-written entries | `entries/hand_entries.jsonl` | NOAD words absent from every open source |
| NOAD + OAWT headword lists (macOS) | local | word lists for coverage only, never shipped |

## Entry layout

```
<headword>   <pos list>
US /ipa/ · UK /ipa/
PT-BR ▸ RESPELLING
PT: quick translations (max 8)
── noun ──
1. EN gloss  [tags]
   ⇒ pt lemmas — pt gloss
   "example"   ≈ synonyms
...
Formas: inflections
```

First 4 lines are what the Kindle popup shows: pronunciation + quick PT answer.

## PT-BR respelling rules (`ptbr_pron.py`)

Input: IPA (US preferred). Tokenize → syllabify (IPA stress/dot marks as hard
boundaries, else maximal legal English onset) → map each phoneme → join syllables
with `-`, primary-stress syllable upper-case (monosyllables stay lower-case).

| IPA | PT-BR | IPA | PT-BR |
|---|---|---|---|
| iː / i | ii (final unstressed i → i) | ɪ | i |
| ɛ | é | æ | æ (between é and á) |
| ʌ, ə | â | ɑ | á |
| ɒ, ɔ | ó | ʊ | u |
| uː | uu | ɝ, ɚ | âr |
| eɪ | êi | aɪ | ai |
| ɔɪ | ói | aʊ | au |
| oʊ, əʊ | ôu | ɪə / ɛə / ʊə | iâ / é / uâ |
| θ | th | ð | dh |
| ʃ | ch | ʒ | j |
| tʃ | tch | dʒ | dj |
| h | rr (as in "rato") | ɹ | r (retroflex, never "rato") |
| ɾ | r (tap, as in "caro") | j | y |
| w | w | ŋ | ng (n before k/g) |
| s between vowels | ss | g before e/i | gu |
| n̩ l̩ m̩ | ân âl âm | ʔ | dropped |

A legend page in the dictionary explains the symbols and the classic traps (no
final "i", no initial "i" before s, t/d never "tchi/dji", final l never "u").

## Lookup correctness rules (Kindle picks ONE label)

- Case groups: all spellings with the same lowercase key become one entry; the
  lowercase spelling is primary, capitalized variants (proper nouns, `Polish`) are
  sub-sections with their own pronunciation. Prevents sentence-initial `Running`/`May`
  from opening a surname/month instead of the common word.
- Each inflected form is indexed to exactly one entry: score = 10 if the form's own
  Wiktionary form-of points at that lemma + zipf(lemma) + 1 if OEWN lemma.
  (`went` → go, never gan/wend).
- A form whose lowercase equals a headword with a lowercase spelling is not indexed
  as inflection (`saw` opens `saw`, which shows "também é forma de: see").
- Wiktionary words that are only inflections/alt spellings (all other senses
  obsolete/archaic/rare) are not headwords; they become inflections (`went`, `hath`).
- Apostrophes weigh nothing in Kindle lookup; uniqueness checks use the
  apostrophe-stripped key.

## Coverage rules

- Headword set: every OEWN lemma, plus **every Wiktionary English entry that has a
  sense of its own**, whatever its frequency, length or POS: single words, multi-word
  expressions, phrases and proverbs, prefixes and suffixes, abbreviations and proper
  names. Only POS `character` and `symbol` are skipped (`SKIP_POS`). Entries that are
  only form-of / alt-of become inflections (see below).
- For an OEWN lemma, Wiktionary sections whose POS OEWN lacks are appended.
- Inflections: Wiktionary forms + Wiktionary form-of/alt-of entries (2-hop chains,
  e.g. protestors → protestor → protester) + OEWN forms + lemminflect.
- Generated literary forms (lowest priority, only if the key is free): archaic
  2nd/3rd person (`-est`, `-eth`, `'st`), elided past (`touch'd`), elided participle
  (`fall'n`), g-dropping (`goin'`, `somethin'`).
- Words that exist only inside a multi-word headword point at it (`versa` → vice versa).
- 35 hand-written archaic contractions (`'twere`, `o'er`, `ta'en`…) added when
  Wiktionary lacks them.
- Hand-written entries for words in a reference word list that no open source has
  (see below).

## Complete coverage (v2.0, 2026-12-14)

### In plain words

v1 kept a Wiktionary word only if `wordfreq` had seen it (zipf > 0), only single
words, and proper names only if frequent. Rare, technical and literary words
(`entoptic`), expressions (`seal the deal`), affixes (`anti-`) and most names were
dropped even though Wiktionary describes them. v2 keeps **everything Wiktionary
defines**. What is left after that is written by hand for this project, in original
words, using two reference dictionaries installed on macOS only as a *list of which
words exist*: the New Oxford American Dictionary (NOAD) and the Oxford American
Writer's Thesaurus (OAWT). Their text is never read into, copied into, committed
with or shipped in this dictionary.

```mermaid
flowchart LR
    O[OEWN lemma] --> H[headword]
    K[Wiktionary entry with a sense] --> F{only form-of /<br>alt-of?}
    F -- yes --> I[inflection of its lemma]
    F -- no --> H
    L[NOAD + OAWT headword lists<br>local, never shipped] --> G{already a key?}
    G -- yes --> C[covered]
    G -- no --> W[hand-written entry<br>entries/hand_entries.jsonl]
    W -- unsure meaning --> S[skipped, stays listed as missing]
    W --> H
    H --> D[(dictionary)]
```

### Rules

- `load_kaikki`: keeps every entry whose POS is not in `SKIP_POS`.
- Form-of / alt-of words with zipf = 0 are indexed as inflections of their lemma, so
  rare plurals and old spellings (`scotomata`) open the lemma. They lose to any
  higher-scored candidate for the same key.
- `scripts/apple_headwords.py` finds each reference dictionary under
  `/System/Library/AssetsV2/com_apple_MobileAsset_DictionaryServices_*`, decodes
  `Body.data` (zlib chunks of XML) and writes the `d:title` of each `d:entry` to
  `$SOLARIUN_WORK/checklists/<name>.txt` (`noad`, `oawt`). Install them in
  Dictionary.app → Settings.
- `coverage.py` reports, per checklist, the share of headwords (single and
  multi-word) that open an entry, folding accents and apostrophes like Kindle, and
  writes the misses to `checklists/missing_<name>.txt`.
- Out of scope, measured but not filled: tokens of `wordfreq`, CMUdict and the test
  books that no source defines (misspellings such as `anwser`, bare surnames,
  brands, Joyce coinages such as `smiledyawnednodded`): there is nothing true to
  write for them.

### Decisions

| Decision | Reason | Rejected |
|---|---|---|
| Keep every Wiktionary entry, names included | Goal: 100% of the words we can reach (Gustavo, 2026-12-14) | zipf gate (drops every zipf-0 word); name floor; single words only |
| NOAD/OAWT as local word lists only | Measure completeness against reference dictionaries | Copying NOAD or Merriam-Webster entries: copyrighted, incompatible with CC BY-SA |
| Fill gaps with original hand-written entries | Keeps the CC BY-SA license valid | Paraphrasing a reference dictionary |
| No Wikipedia / Wikidata names | Tried on 2026-12-14: +284k encyclopedic entries, +53 MB, content off the dictionary's purpose (Gustavo) | Wikidata names ≥ 25 editions; full and lite editions |
| Dutch–English and Apple Dictionary not used as checklists | Dutch headwords would pollute the gap list; Apple Dictionary is a product glossary in another format | — |

## Hand-written entries

### In plain words

Words that are in NOAD or OAWT but in no open source (regional loanwords such as
`drookit`, compounds such as `crowd-surf`, terms such as `food aid`, abbreviations,
names such as `Aconcagua`) get entries written for this project in original words,
with Portuguese equivalents and a Portuguese definition written in (no MT, no †).
The reference dictionary only says *which* words to write. A word whose meaning is
not known with confidence is skipped and stays listed as missing, rather than guessed.

### Rules

- File: `entries/hand_entries.jsonl`, one JSON object per line, part of the
  CC BY-SA dictionary:
  `{"w", "pos", "us", "uk", "tags": [...], "senses": [{"g", "pt": [...], "pt_def", "e"}]}`;
  `pos` ∈ noun, verb, adj, adv, intj, prep, conj, pron, name, abbr.
- Loaded after the synthetic contractions; an entry is added only if its
  apostrophe-free lowercase key is not already a headword (open sources win).
- No IPA given → neural G2P, as for other rare words.
- Inflections from lemminflect (hyphenated words included), lowest priority
  (score 0): they never take a key from a real lemma.
- Tags are rendered in Portuguese through `TAG_PT` (regions: Índia, África do Sul…).

## Portuguese for every sense

- Order of PT sources per sense: OpenWordnet-PT/OMW lemmas (ILI) → Wiktionary
  translation group matched by gloss overlap → borrowed from form-of target.
- PT definition: OpenWordnet-PT gloss (≤ 220 chars) else machine translation of the
  English gloss (OPUS-MT tc-big en→pt-BR, CTranslate2 int8, greedy,
  no-repeat-3), marked with † in the entry. Form-of glosses are not translated.
- Quick line `PT:` order: WikDict ranked → first PT lemma of top senses → Wiktionary
  groups.

## Verification

- `scripts/coverage.py`: folds accents like Kindle lookup; token/type coverage on 18 Project Gutenberg books (children's
  to Ulysses/Shakespeare) + wordfreq top 10k/30k/50k/100k, simulating Kindle
  normalization (case, apostrophes, possessive `'s`).
- `kindling-cli lookup` + `scripts/mobi_text.py` (PalmDOC decoder) to check which
  entry a tapped word actually opens.

## License

Code (`scripts/`): MIT. Generated dictionary: CC BY-SA 4.0 (required by Wiktionary/OpenWordnet-PT share-alike).

## Build

```
python3 -I scripts/extract_kaikki.py <kaikki.gz> work/kaikki_en.jsonl.gz
python3 -I scripts/build_dict.py            # → build/opf + xhtml
kindling-cli build build/solariun.opf -o out/Solariun_Dictionary.mobi
```

## Status

- [x] sources downloaded
- [x] kindling built (0.46.3)
- [x] respelling engine
- [x] merge + XHTML
- [x] MT of glosses (229k glosses, OPUS-MT, ~88 min CPU; 2.1k degenerate outputs rejected)
- [x] final MOBI + verification
- [x] v2.0: complete Wiktionary, hand-written entries, NOAD/OAWT checklists

## Final numbers (v2.0, 2026-12-14)

| Metric | v1 | v2.0 |
|---|---|---|
| Entries | 196,137 | 947,561 |
| Indexed inflected/variant forms | 366,045 | 1,150,325 |
| Hand-written entries loaded / skipped because an open source now has the word | — | 7,548 / 784 (file: 8,332) |
| NOAD headwords (103,451, multi-word included) covered | 82.55% | 99.79% (216 left: meaning not known with confidence) |
| OAWT headwords (15,590) covered | 99.13% | 100% |
| Book token coverage (18 Gutenberg books) | 98.24–99.99% | 98.82–100% |
| wordfreq top 10k / 30k / 50k / 100k | 99.99 / 99.47 / 98.12 / 91.32% | 99.99 / 99.67 / 98.54 / 93.28% |
| lookup_check (442 words) | 406 ok / 35 none / 1 wrong | 434 ok / 8 none / 0 wrong |
| Entries without IPA | 1,159 | 11,788 |
| MT definitions used / rejected as degenerate | ~320k / 2.1k | 1,015,288 / 11,891 |
| Build pass (M-series, 10 cores) | — | 331 s, 5.4 GB peak RAM |
| MOBI | 74 MB, P0 18/18 | 234 MB, P0 18/18 |

v1 coverage figures are recomputed with the v2 `coverage.py` (accent folding,
multi-word checklists), so both columns use the same metric.

## Changelog

| Date | Change |
|---|---|
| 2026-12-14 | v1: 196,137 entries, OEWN 2026 + Wiktionary (zipf > 0) |
| 2026-12-14 | Full coverage: zipf gate removed for common words, zipf-0 form-of forms indexed, NOAD headword checklist in `coverage.py` |
| 2026-12-14 | Hand-written entries (`entries/hand_entries.jsonl`) for NOAD words absent from every open source; `SOLARIUN_MT_THREADS` |
| 2026-12-14 | **v2.0**: version shown in the Kindle title, front page and cover (`VERSION` in `make_opf.py`); UID and file name unchanged so v2 replaces v1 |
| 2026-12-14 | Wikipedia names (Wikidata) tried and dropped (size, off-purpose); every Wiktionary entry kept (names, multi-word, affixes); OAWT checklist (`apple_headwords.py`); `lookup_check.py` unescapes HTML |
