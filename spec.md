# Solariun Dictionary — spec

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

- Headword set: every OEWN lemma; plus every Wiktionary English word with
  `wordfreq` zipf > 0 (proper names only if zipf ≥ 3.0); plus all Wiktionary
  closed-class POS (pron, prep, conj, det, article, particle, intj, num, contraction).
- For an OEWN lemma, Wiktionary sections whose POS OEWN lacks are appended.
- Inflections: Wiktionary forms + Wiktionary form-of/alt-of entries (2-hop chains,
  e.g. protestors → protestor → protester) + OEWN forms + lemminflect.
- Generated literary forms (lowest priority, only if the key is free): archaic
  2nd/3rd person (`-est`, `-eth`, `'st`), elided past (`touch'd`), elided participle
  (`fall'n`), g-dropping (`goin'`, `somethin'`).
- Words that exist only inside a multi-word headword point at it (`versa` → vice versa).
- 35 hand-written archaic contractions (`'twere`, `o'er`, `ta'en`…) added when
  Wiktionary lacks them.
- Single-token Wiktionary phrases kept (`tbh`, `fyi`); proper names with zipf ≥ 2.0.

## Portuguese for every sense

- Order of PT sources per sense: OpenWordnet-PT/OMW lemmas (ILI) → Wiktionary
  translation group matched by gloss overlap → borrowed from form-of target.
- PT definition: OpenWordnet-PT gloss (≤ 220 chars) else machine translation of the
  English gloss (OPUS-MT tc-big en→pt-BR, CTranslate2 int8, greedy,
  no-repeat-3), marked with † in the entry. Form-of glosses are not translated.
- Quick line `PT:` order: WikDict ranked → first PT lemma of top senses → Wiktionary
  groups.

## Verification

- `scripts/coverage.py`: token/type coverage on 18 Project Gutenberg books (children's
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

## Final numbers (2026-12-14)

| Metric | Value |
|---|---|
| Entries | 196,137 |
| Indexed inflected/variant forms | 366,045 |
| Entries without IPA | 1,159 (0.6%) |
| Senses with Portuguese (zipf ≥4 / 3–4 / 2–3 / <2) | 96.0% / 93.4% / 89.4% / 93.8% |
| Book token coverage (18 Gutenberg books) | 98.2% (Ulysses) – 99.99% |
| wordfreq top 10k / 30k / 50k | 99.99% / 99.47% / 98.11% |
| MOBI size | 74 MB, kindling P0 checks 18/18 |

Rejected: machine-translating isolated headwords for the `PT:` line (output was
garbage, e.g. echelon → "echelononon"); `PT:` shows only human-sourced translations.
