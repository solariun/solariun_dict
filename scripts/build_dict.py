import collections
import gzip
import html
import json
import math
import os
import re
import sqlite3
import sys
import unicodedata
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ptbr_pron  # noqa: E402

import cmudict  # noqa: E402
import wordfreq  # noqa: E402
from lemminflect import getAllInflections, getAllInflectionsOOV  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("SOLARIUN_DATA", os.path.join(ROOT, "data"))
WORK = os.environ.get("SOLARIUN_WORK", os.path.join(ROOT, "work"))
BUILD = os.environ.get("SOLARIUN_BUILD", os.path.join(ROOT, "build"))


OEWN_XML = f"{DATA}/oewn/oewn.xml"
OWN_PT_XML = f"{DATA}/ownpt/own-pt/own-pt-lmf.xml"
OMW_PT_XML = f"{DATA}/ownpt/omw-pt/omw-pt.xml"
WIKDICT_DB = f"{DATA}/wikdict/en-pt.sqlite3"
PTWIKT = f"{DATA}/ptwikt/pt.jsonl.gz"
KAIKKI = f"{WORK}/kaikki_en.jsonl.gz"
MT_CACHE = f"{WORK}/mt_cache.jsonl"
HAND_ENTRIES = os.path.join(ROOT, "entries", "hand_entries.jsonl")
SAMPLE_WORDS = ["water", "run", "the", "thou", "set", "may", "polish", "don't", "saw", "colour", "computer", "go"]

ENTRIES_PER_FILE = 2500
MAX_PT_PER_SENSE = 8
MAX_QUICK_PT = 7
MAX_SYNONYMS = 5
MAX_OTHER_TR_GROUPS = 12
MAX_KAIKKI_SENSES_PER_POS = 14
MAX_PTWIKT_GLOSSES = 5
MAX_INFLECTIONS = 80
MATCH_MIN_SCORE = 0.34
MAX_TR_WORDS = 4
MINOR_WN_SENSES = 2
DEMOTE_TAGS = {"obsoleto", "arcaico", "raro", "antiquado", "dialetal"}
MAX_PT_DEF_CHARS = 220

CLOSED_POS = {"pron", "prep", "conj", "det", "article", "particle", "intj",
              "num", "contraction", "postp"}
SKIP_POS = {"character", "symbol"}
GEN_SCORE_PENALTY = 20.0
MWE_SCORE_PENALTY = 30.0
ARCHAIC_CONTRACTIONS = [
    ("'tis", "/tɪz/", "it is", "é, está"),
    ("'twas", "/twʌz/", "it was", "era, foi, estava"),
    ("'twere", "/twɝ/", "it were (subjuntivo)", "fosse, seria"),
    ("'twould", "/twʊd/", "it would", "seria, iria"),
    ("'twill", "/twɪl/", "it will", "será, vai"),
    ("'tisn't", "/ˈtɪzənt/", "it is not", "não é"),
    ("ne'er", "/nɛɚ/", "never", "nunca, jamais"),
    ("e'er", "/ɛɚ/", "ever", "sempre, jamais, alguma vez"),
    ("o'er", "/ɔɚ/", "over", "sobre, por cima de, acabado"),
    ("e'en", "/in/", "even; also evening", "até, mesmo; noite"),
    ("ta'en", "/teɪn/", "taken", "tomado, levado"),
    ("on't", "/ɑnt/", "of it; on it", "disso, nisso"),
    ("upon't", "/əˈpɑnt/", "upon it", "sobre isso"),
    ("in't", "/ɪnt/", "in it", "nisso"),
    ("do't", "/duːt/", "do it", "fazê-lo"),
    ("i'", "/ɪ/", "in", "em"),
    ("o'", "/ə/", "of; on", "de; em"),
    ("th'", "/ð/", "the", "o, a, os, as"),
    ("'gainst", "/ɡɛnst/", "against", "contra"),
    ("'mongst", "/mʌŋst/", "amongst, among", "entre, no meio de"),
    ("'midst", "/mɪdst/", "amidst, amid", "no meio de"),
    ("'tween", "/twin/", "between", "entre"),
    ("'twixt", "/twɪkst/", "betwixt, between", "entre"),
    ("'neath", "/niθ/", "beneath", "debaixo de, sob"),
    ("'em", "/əm/", "them", "eles, elas, os, as"),
    ("'til", "/tɪl/", "until", "até"),
    ("'cause", "/kɔz/", "because", "porque"),
    ("'fore", "/fɔɹ/", "before", "antes"),
    ("'scuse", "/skjuz/", "excuse", "desculpe, com licença"),
    ("an't", "/ænt/", "am not; is not; are not (dialetal)", "não sou, não é, não são"),
    ("ha'", "/hæ/", "have", "ter"),
    ("wi'", "/wɪ/", "with (dialetal)", "com"),
    ("gi'", "/ɡɪ/", "give (dialetal)", "dar"),
    ("'ere", "/ɪɚ/", "here (dialeto cockney)", "aqui"),
    ("'ow", "/aʊ/", "how (dialeto cockney)", "como"),
]
KAIKKI_TO_WN = {"noun": "n", "verb": "v", "adj": "a", "adv": "r"}
WN_POS_ORDER = ["n", "v", "a", "r"]
POS_PT = {
    "n": "substantivo", "v": "verbo", "a": "adjetivo", "r": "advérbio",
    "noun": "substantivo", "verb": "verbo", "adj": "adjetivo", "adv": "advérbio",
    "pron": "pronome", "prep": "preposição", "conj": "conjunção",
    "det": "determinante", "article": "artigo", "particle": "partícula",
    "intj": "interjeição", "num": "numeral", "contraction": "contração",
    "postp": "posposição", "name": "nome próprio",
    "phrase": "expressão", "prep_phrase": "expressão", "adv_phrase": "expressão",
    "proverb": "provérbio", "prefix": "prefixo", "suffix": "sufixo", "infix": "infixo",
    "interfix": "interfixo", "circumfix": "circunfixo", "abbr": "abreviação",
}
POS_ABBR = {
    "substantivo": "s.", "verbo": "v.", "adjetivo": "adj.", "advérbio": "adv.",
    "pronome": "pron.", "preposição": "prep.", "conjunção": "conj.",
    "determinante": "det.", "artigo": "art.", "partícula": "part.",
    "interjeição": "interj.", "numeral": "num.", "contração": "contr.",
    "posposição": "posp.", "nome próprio": "n.próp.", "expressão": "expr.",
    "provérbio": "prov.", "prefixo": "pref.", "sufixo": "suf.", "infixo": "inf.",
    "interfixo": "interf.", "circunfixo": "circunf.", "abreviação": "abrev.",
}
TAG_PT = {
    "archaic": "arcaico", "obsolete": "obsoleto", "slang": "gíria",
    "informal": "informal", "formal": "formal", "vulgar": "vulgar",
    "dated": "antiquado", "rare": "raro", "figuratively": "figurado",
    "literary": "literário", "poetic": "poético", "US": "EUA", "UK": "RU",
    "British": "RU", "colloquial": "coloquial", "humorous": "humorístico",
    "derogatory": "pejorativo", "offensive": "ofensivo",
    "transitive": "transitivo", "intransitive": "intransitivo",
    "countable": "contável", "uncountable": "incontável",
    "dialectal": "dialetal", "Scotland": "Escócia", "Ireland": "Irlanda",
    "Canada": "Canadá", "Australia": "Austrália", "nautical": "náutico",
    "law": "jurídico", "military": "militar",
    "India": "Índia", "South Africa": "África do Sul", "New Zealand": "Nova Zelândia",
    "Philippines": "Filipinas", "Caribbean": "Caribe", "technical": "técnico",
    "trademark": "marca registrada",
}
UPOS = {"n": "NOUN", "v": "VERB", "a": "ADJ", "r": "ADV",
        "noun": "NOUN", "verb": "VERB", "adj": "ADJ", "adv": "ADV"}
STOP = set("""a an the of to in on for with by from at as or and but is are be
been being that this which who whom whose what when where why how it its into
out up down over under than then so such not no nor any some all each other
one ones someone something used use using especially usually often very more
most less least can may might will would shall should must do does did done
having have has had something somebody etc""".split())


def esc(s):
    return html.escape(s, quote=True)


def stem_tokens(text):
    toks = re.findall(r"[a-z]+", text.lower())
    return {t[:6] for t in toks if len(t) > 2 and t not in STOP}


def match_score(a, b):
    if not a or not b:
        return 0.0
    inter = len(a & b)
    return inter / min(len(a), len(b))


# ---------------------------------------------------------------- loaders

def load_oewn():
    synsets = {}
    entries = []
    sense_key_to_entry = {}
    for _, el in ET.iterparse(OEWN_XML, events=("end",)):
        tag = el.tag
        if tag == "LexicalEntry":
            lemma_el = el.find("Lemma")
            prons = [(p.get("variety"), p.text) for p in lemma_el.findall("Pronunciation") if p.text]
            forms = [f.get("writtenForm") for f in el.findall("Form")]
            senses = [s.get("synset") for s in el.findall("Sense")]
            entries.append({
                "id": el.get("id"),
                "lemma": lemma_el.get("writtenForm"),
                "pos": lemma_el.get("partOfSpeech"),
                "prons": prons,
                "forms": forms,
                "senses": senses,
            })
            el.clear()
        elif tag == "Synset":
            synsets[el.get("id")] = {
                "ili": el.get("ili"),
                "pos": el.get("partOfSpeech"),
                "members": (el.get("members") or "").split(),
                "defs": [d.text for d in el.findall("Definition") if d.text],
                "examples": [e.text for e in el.findall("Example") if e.text],
            }
            el.clear()
    entry_lemma = {e["id"]: e["lemma"] for e in entries}
    for s in synsets.values():
        s["member_lemmas"] = [entry_lemma.get(m, "") for m in s["members"]]
    return synsets, entries


def load_pt_wordnet(path):
    ili_lemmas = collections.defaultdict(list)
    ili_defs = {}
    synset_ili = {}
    sense_pending = []
    for _, el in ET.iterparse(path, events=("end",)):
        tag = el.tag
        if tag == "LexicalEntry":
            lemma_el = el.find("Lemma")
            lemma = lemma_el.get("writtenForm") if lemma_el is not None else None
            if lemma:
                for s in el.findall("Sense"):
                    sense_pending.append((s.get("synset"), lemma.replace("_", " ")))
            el.clear()
        elif tag == "Synset":
            sid = el.get("id")
            ili = el.get("ili")
            synset_ili[sid] = ili
            d = el.find("Definition")
            if d is not None and d.text and ili:
                ili_defs[ili] = d.text.strip()
            el.clear()
    for sid, lemma in sense_pending:
        ili = synset_ili.get(sid)
        if ili and lemma not in ili_lemmas[ili]:
            ili_lemmas[ili].append(lemma)
    return ili_lemmas, ili_defs


def load_wikdict():
    out = {}
    con = sqlite3.connect(WIKDICT_DB)
    for word, tl in con.execute("select written_rep, trans_list from simple_translation"):
        items = [t.strip() for t in (tl or "").split("|")]
        out[word] = [t for t in items if t and "+" not in t and len(t) < 40]
    return out


def load_ptwikt():
    out = collections.defaultdict(list)
    with gzip.open(PTWIKT, "rt", encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            if d.get("lang_code") != "en":
                continue
            for s in d.get("senses", []):
                for g in s.get("glosses", [])[-1:]:
                    g = g.strip()
                    g = g.rstrip(":").strip()
                    if g and g not in out[d["word"]]:
                        out[d["word"]].append(g)
    return out


def load_freq():
    fd = wordfreq.get_frequency_dict("en", "large")
    return fd


def zipf(fd, w):
    f = fd.get(w.lower())
    if not f:
        return 0.0
    return math.log10(f * 1e9)


def load_kaikki():
    by_word = collections.defaultdict(list)
    form_targets = collections.defaultdict(set)
    with gzip.open(KAIKKI, "rt", encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            w = d["w"]
            pos = d["pos"]
            single = " " not in w
            if (d.get("of") or d.get("alt")) and single:
                for t in d.get("of", []) + d.get("alt", []):
                    if t != w:
                        form_targets[w].add(t)
            keep = pos not in SKIP_POS
            if keep and (d.get("s") or d.get("tr") or d.get("us") or d.get("uk")):
                by_word[w].append(d)
            elif keep and d.get("f"):
                by_word[w].append(d)
    return by_word, form_targets


# ---------------------------------------------------------------- pronunciation

CMU = None


def cmu_ipa(word):
    global CMU
    if CMU is None:
        CMU = cmudict.dict()
    prons = CMU.get(word.lower())
    if not prons:
        return None
    return ptbr_pron.arpabet_to_ipa(prons[0])


G2P = None


def g2p_ipa(word):
    global G2P
    if not re.fullmatch(r"[A-Za-z]+(['-][A-Za-z]+)*", word):
        return None
    if G2P is None:
        import contextlib
        import io
        import types
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            import g2p_en.g2p as g2pmod
        g2pmod.cmudict = types.SimpleNamespace(dict=lambda: {})
        G2P = g2pmod.G2p()
    parts = []
    for piece in re.split(r"[-]", word.lower().replace("'", "")):
        if piece:
            parts.extend(G2P.predict(piece))
    if not parts:
        return None
    return ptbr_pron.arpabet_to_ipa(parts)


def word_ipa(word, kentries, oewn_prons):
    us = uk = None
    for d in kentries:
        if us is None and d.get("us"):
            us = d["us"]
        if uk is None and d.get("uk"):
            uk = d["uk"]
    for variety, ipa in oewn_prons:
        ipa = "/" + ipa.strip("/") + "/"
        if variety == "US" and us is None:
            us = ipa
        elif variety == "GB" and uk is None:
            uk = ipa
        elif variety is None:
            us = us or ipa
    if us is None:
        us = cmu_ipa(word)
    return us, uk


LETTER_IPA = {
    "A": "eɪ", "B": "bi", "C": "si", "D": "di", "E": "i", "F": "ɛf", "G": "dʒi",
    "H": "eɪtʃ", "I": "aɪ", "J": "dʒeɪ", "K": "keɪ", "L": "ɛl", "M": "ɛm", "N": "ɛn",
    "O": "oʊ", "P": "pi", "Q": "kju", "R": "ɑɹ", "S": "ɛs", "T": "ti", "U": "ju",
    "V": "vi", "W": "dʌbəlju", "X": "ɛks", "Y": "waɪ", "Z": "zi",
}
MAX_ACRONYM_LEN = 6


def acronym_ipa(word):
    letters = [c for c in word if c.isalpha()]
    if not (2 <= len(letters) <= MAX_ACRONYM_LEN) or not all(c in LETTER_IPA for c in letters):
        return None
    parts = [LETTER_IPA[c] for c in letters]
    parts[-1] = "ˈ" + parts[-1]
    return "/" + ".".join(parts) + "/"


def word_ipa_full(word, kentries, oewn_prons, stats):
    us, uk = word_ipa(word, kentries, oewn_prons)
    if us is None and uk is None and word.replace(".", "").isupper():
        us = acronym_ipa(word)
        if us:
            stats["ipa_acronym"] += 1
            return us, uk
    if us is None and uk is None and " " not in word:
        us = g2p_ipa(word)
        if us:
            stats["ipa_g2p"] += 1
    return us, uk


# ---------------------------------------------------------------- entry assembly

def tr_words(group):
    out = []
    for t in group:
        w = t["w"]
        if len(w.split()) > MAX_TR_WORDS or len(w) > 40:
            continue
        if t.get("t"):
            w += " (" + ("BR" if "Brazil" in t["t"] else "PT") + ")"
        if w not in out:
            out.append(w)
    return out


def group_translations(kentries):
    groups = collections.OrderedDict()
    for d in kentries:
        for t in d.get("tr", []):
            key = (d["pos"], t.get("s", ""))
            groups.setdefault(key, []).append(t)
    return groups


MT_MAX_RATIO = 2.5
MT_SLACK_WORDS = 6


def mt_ok(en, pt):
    ew = en.split()
    pw = pt.split()
    if not pw or len(pw) > MT_MAX_RATIO * len(ew) + MT_SLACK_WORDS:
        return False
    tri = [" ".join(pw[i:i + 3]).lower() for i in range(len(pw) - 2)]
    return len(tri) == len(set(tri))


def short_def(d):
    if not d or len(d) <= MAX_PT_DEF_CHARS:
        return d
    cut = d[:MAX_PT_DEF_CHARS]
    dot = cut.rfind(". ")
    if dot > 60:
        return cut[:dot + 1]
    sp = cut.rfind(" ")
    return cut[:sp] + "…"


def norm_key(s):
    return re.sub(r"['’]", "", s.lower())


def strip_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))


def dedupe(seq, limit=None):
    index = {}
    out = []
    for x in seq:
        if not x:
            continue
        x = x.strip().rstrip(":").strip()
        k = strip_accents(x.lower())
        if k in index:
            i = index[k]
            if sum(ord(c) > 127 for c in x) > sum(ord(c) > 127 for c in out[i]):
                out[i] = x
            continue
        if limit and len(out) >= limit:
            continue
        index[k] = len(out)
        out.append(x)
    return out


def clean_pt_lemma(lemma, headword):
    if headword[:1].islower() and lemma[:1].isupper() and not lemma.isupper():
        return lemma[0].lower() + lemma[1:]
    return lemma


class Builder:
    def __init__(self):
        print("loading OEWN", flush=True)
        self.synsets, self.oewn_entries = load_oewn()
        self.lemma_entries = collections.defaultdict(list)
        for e in self.oewn_entries:
            self.lemma_entries[e["lemma"]].append(e)
        print("OEWN lemmas", len(self.lemma_entries), "synsets", len(self.synsets), flush=True)
        print("loading PT wordnets", flush=True)
        own_l, own_d = load_pt_wordnet(OWN_PT_XML)
        omw_l, _ = load_pt_wordnet(OMW_PT_XML)
        self.pt_lemmas = collections.defaultdict(list)
        for src in (own_l, omw_l):
            for ili, ls in src.items():
                for l in ls:
                    if l not in self.pt_lemmas[ili]:
                        self.pt_lemmas[ili].append(l)
        self.pt_defs = own_d
        print("PT ILIs", len(self.pt_lemmas), "PT defs", len(self.pt_defs), flush=True)
        self.wikdict = load_wikdict()
        self.ptwikt = load_ptwikt()
        print("wikdict", len(self.wikdict), "ptwikt", len(self.ptwikt), flush=True)
        self.fd = load_freq()
        print("loading kaikki", flush=True)
        self.kaikki, self.form_targets = load_kaikki()
        print("kaikki words kept", len(self.kaikki), flush=True)
        self.stats = collections.Counter()

    def headwords(self):
        hw = set(self.lemma_entries)
        cand = set(self.kaikki)
        pool = cand | hw
        for w in cand:
            if w in hw:
                continue
            if self.formish(w, pool):
                self.stats["formish_dropped"] += 1
                continue
            hw.add(w)
        return sorted(hw, key=lambda w: (w.lower(), w))

    def formish(self, w, pool):
        targets = [t for t in self.form_targets.get(w, ()) if t in pool and t != w]
        if not targets:
            return False
        for d in self.kaikki[w]:
            if d["pos"] in CLOSED_POS and any("fo" not in s for s in d.get("s", [])):
                return False
            for s in d.get("s", []):
                if "fo" in s:
                    continue
                if not set(s.get("t", [])) & {"obsolete", "archaic", "rare", "dated", "dialectal"}:
                    return False
        return True

    # ------------------------------------------------------------ inflections
    def inflections(self, word, wn_entries, kentries, sections_pos, all_headwords_lower):
        infl = []
        for d in kentries:
            infl.extend(d.get("f", []))
        for e in wn_entries:
            infl.extend(e["forms"])
        if " " not in word:
            for p in sections_pos:
                up = UPOS.get(p)
                if not up:
                    continue
                forms = getAllInflections(word, upos=up)
                if not forms and word.islower() and up in ("NOUN", "VERB", "ADJ"):
                    forms = getAllInflectionsOOV(word, upos=up)
                for fs in forms.values():
                    infl.extend(fs)
        infl.extend(self.reverse_forms.get(word, ()))
        out = []
        seen = {word}
        for f in infl:
            if f and f not in seen and len(f) < 60:
                seen.add(f)
                out.append(f)
        return out[:MAX_INFLECTIONS]

    # ------------------------------------------------------------ build one
    def build_entry(self, word):
        wn_entries = self.lemma_entries.get(word, [])
        kentries = self.kaikki.get(word, [])
        oewn_prons = [p for e in wn_entries for p in e["prons"]]
        us, uk = word_ipa_full(word, kentries, oewn_prons, self.stats)
        if us is None and uk is None and " " in word:
            parts = []
            for tok in word.split():
                tok = tok.strip(",.()")
                t_prons = [p for te in self.lemma_entries.get(tok, []) for p in te["prons"]]
                t_us, t_uk = word_ipa_full(tok, self.kaikki.get(tok, []) or self.kaikki.get(tok.lower(), []), t_prons, self.stats)
                t_us = t_us or t_uk
                if not t_us:
                    parts = None
                    break
                parts.append(t_us.strip("/").split(",")[0].strip().strip("/"))
            if parts:
                us = "/" + " ".join(parts) + "/"
                self.stats["ipa_composed"] += 1
        respell = ptbr_pron.respell_ipa(us or uk) if (us or uk) else ""
        if not (us or uk):
            self.stats["no_ipa"] += 1

        tr_groups = group_translations(kentries)
        used_groups = set()

        sections = []
        wn_by_pos = collections.OrderedDict()
        for e in wn_entries:
            p = "a" if e["pos"] == "s" else e["pos"]
            wn_by_pos.setdefault(p, []).extend(e["senses"])
        for p in WN_POS_ORDER:
            if p not in wn_by_pos:
                continue
            seen_ss = []
            for sid in wn_by_pos[p]:
                if sid not in seen_ss:
                    seen_ss.append(sid)
            senses = []
            for sid in seen_ss:
                ss = self.synsets[sid]
                gloss = "; ".join(ss["defs"])
                pt = [clean_pt_lemma(x, word) for x in self.pt_lemmas.get(ss["ili"], [])]
                senses.append({
                    "gloss": gloss,
                    "tokens": stem_tokens(gloss + " " + " ".join(ss["member_lemmas"])),
                    "pt": pt,
                    "pt_def": short_def(self.pt_defs.get(ss["ili"])),
                    "ex": ss["examples"][0] if ss["examples"] else None,
                    "syn": [m.replace("_", " ") for m in ss["member_lemmas"] if m and m != word][:MAX_SYNONYMS],
                    "tags": [],
                })
            kpos = {v: k for k, v in KAIKKI_TO_WN.items()}[p]
            self.attach_groups(senses, tr_groups, used_groups, kpos)
            sections.append((POS_PT[p], p, senses))

        wn_pos = set(wn_by_pos)
        kaikki_by_pos = collections.OrderedDict()
        for d in kentries:
            kp = d["pos"]
            if kp in SKIP_POS:
                continue
            if KAIKKI_TO_WN.get(kp) in wn_pos:
                continue
            if not d.get("s"):
                continue
            kaikki_by_pos.setdefault(kp, []).extend(d["s"])
        for kp, ks in kaikki_by_pos.items():
            senses = []
            for s in ks[:MAX_KAIKKI_SENSES_PER_POS]:
                gloss = s["g"]
                senses.append({
                    "gloss": gloss,
                    "tokens": stem_tokens(gloss + " " + s.get("p", "")),
                    "pt": [],
                    "pt_def": None,
                    "ex": s.get("e"),
                    "syn": [],
                    "tags": [TAG_PT.get(t, t) for t in s.get("t", [])],
                    "alt": s.get("fo"),
                })
            self.attach_groups(senses, tr_groups, used_groups, kp)
            for sense in senses:
                if not sense["pt"] and sense.get("alt"):
                    for target in sense["alt"]:
                        for g in group_translations(self.kaikki.get(target, [])).values():
                            sense["pt"].extend(tr_words(g)[:2])
                        sense["pt"].extend(self.wikdict.get(target, [])[:3])
                        sense["pt"] = dedupe(sense["pt"], MAX_PT_PER_SENSE)
            sections.append((POS_PT.get(kp, kp), kp, senses))

        if not sections:
            return None
        wn_secs = [sec for sec in sections if sec[1] in WN_POS_ORDER]
        wn_secs.sort(key=lambda sec: -len(sec[2]))
        sections = wn_secs + [sec for sec in sections if sec[1] not in WN_POS_ORDER]
        for sec in sections:
            if sec[1] not in WN_POS_ORDER:
                sec[2].sort(key=lambda x: 1 if set(x["tags"]) & DEMOTE_TAGS else 0)
        wn_count = sum(len(sec[2]) for sec in wn_secs)
        if 0 < wn_count <= MINOR_WN_SENSES:
            major = [sec for sec in sections if sec[1] in CLOSED_POS or sec[1] in ("verb", "noun", "adj", "adv")]
            if major:
                sections = major + [sec for sec in sections if sec not in major]
                self.stats["sections_reordered"] += 1

        other_tr = []
        for key, g in tr_groups.items():
            if key in used_groups:
                continue
            other_tr.append((key[1], tr_words(g)))

        quick = []
        quick.extend(self.wikdict.get(word, [])[:4])
        for _, _, senses in sections[:3]:
            for s in senses[:2]:
                quick.extend(s["pt"][:1])
        for g in tr_groups.values():
            quick.extend(tr_words(g)[:1])
        for _, _, senses in sections[:2]:
            for s in senses[:3]:
                quick.extend(s["pt"][:2])
        for g in tr_groups.values():
            quick.extend(tr_words(g)[1:])
        for g in self.ptwikt.get(word, []):
            if len(g.split()) <= 3:
                quick.append(g)
        quick = dedupe([q for q in quick if q.lower() != word.lower() or len(quick) == 1], MAX_QUICK_PT)
        if quick:
            self.stats["has_quick_pt"] += 1

        ptw = [g for g in self.ptwikt.get(word, []) if len(g.split()) > 3][:MAX_PTWIKT_GLOSSES]

        also_of = sorted(t for t in self.form_targets.get(word, ()) if t != word and t in self.headword_set)

        return {
            "word": word, "us": us, "uk": uk, "respell": respell,
            "quick": quick, "sections": sections, "other_tr": other_tr[:MAX_OTHER_TR_GROUPS],
            "ptw": ptw, "also_of": also_of[:4],
            "kentries": kentries, "wn_entries": wn_entries,
        }

    def attach_groups(self, senses, tr_groups, used_groups, kpos):
        for key, g in tr_groups.items():
            if key in used_groups or key[0] != kpos:
                continue
            gt = stem_tokens(key[1])
            best, best_score = None, 0.0
            for s in senses:
                sc = match_score(gt, s["tokens"])
                if sc > best_score:
                    best, best_score = s, sc
            if best is not None and best_score >= MATCH_MIN_SCORE:
                best["pt"] = dedupe(best["pt"] + tr_words(g), MAX_PT_PER_SENSE + 4)
                used_groups.add(key)
                self.stats["groups_matched"] += 1
        for s in senses:
            s["pt"] = dedupe(s["pt"], MAX_PT_PER_SENSE)
            if s["pt"]:
                self.stats["senses_with_pt"] += 1
            self.stats["senses"] += 1

    # ------------------------------------------------------------ html
    def render_sections(self, e, out):
        for label, _, senses in e["sections"]:
            out.append(f"<b><i>{esc(label)}</i></b><br/>")
            for i, s in enumerate(senses, 1):
                line = f"<b>{i}.</b> "
                if s["tags"]:
                    line += f"<i>({esc(', '.join(s['tags']))})</i> "
                line += esc(s["gloss"])
                out.append(line + "<br/>")
                pt_def = s["pt_def"]
                mt = False
                if not pt_def:
                    pt_def = self.mt.get(s["gloss"])
                    mt = bool(pt_def)
                    if mt:
                        self.stats["mt_defs_used"] += 1
                if s["pt"] or pt_def:
                    pl = "&#160;&#160;→ "
                    if s["pt"]:
                        pl += f"<b>{esc(', '.join(s['pt']))}</b>"
                    if pt_def:
                        pl += (" — " if s["pt"] else "") + f"<i>{esc(pt_def)}</i>" + ("†" if mt else "")
                    out.append(pl + "<br/>")
                if s["ex"]:
                    out.append(f"&#160;&#160;<i>“{esc(s['ex'].strip(chr(34)))}”</i><br/>")
                if s["syn"]:
                    out.append(f"&#160;&#160;≈ {esc(', '.join(s['syn']))}<br/>")

    def pron_lines(self, e, out):
        pron = []
        if e["us"]:
            pron.append(f"US {esc(e['us'])}")
        if e["uk"] and e["uk"] != e["us"]:
            pron.append(f"UK {esc(e['uk'])}")
        if pron:
            out.append(" · ".join(pron) + "<br/>")
        if e["respell"]:
            out.append(f"Fale: <b>{esc(e['respell'])}</b><br/>")

    def render(self, group, infl):
        e = group[0]
        w = e["word"]
        out = []
        out.append('<idx:entry name="default" scriptable="yes" spell="yes">')
        out.append(f'<idx:orth value="{esc(w)}"><b>{esc(w)}</b>')
        if infl:
            out.append("<idx:infl>")
            for f in infl:
                out.append(f'<idx:iform value="{esc(f)}"/>')
            out.append("</idx:infl>")
        out.append("</idx:orth>")
        pos_labels = dedupe([POS_ABBR.get(s[0], s[0]) for g in group for s in g["sections"]])
        out.append(f' <i>{esc(", ".join(pos_labels))}</i><br/>')
        self.pron_lines(e, out)
        quick = dedupe([q for g in group for q in g["quick"]], MAX_QUICK_PT)
        if quick:
            out.append(f"<b>PT:</b> {esc(', '.join(quick))}<br/>")
        if e["also_of"]:
            links = ", ".join(f"<b>{esc(t)}</b>" for t in e["also_of"])
            out.append(f"<i>também é forma de:</i> {links}<br/>")
        self.render_sections(e, out)
        for v in group[1:]:
            out.append(f"<br/><b>{esc(v['word'])}</b><br/>")
            if v["us"] != e["us"] or v["respell"] != e["respell"]:
                self.pron_lines(v, out)
            self.render_sections(v, out)
        ptw = dedupe([p for g in group for p in g["ptw"]], MAX_PTWIKT_GLOSSES)
        if ptw:
            out.append("<b><i>no Wikcionário PT</i></b><br/>")
            for g in ptw:
                out.append(f"• {esc(g)}<br/>")
        other = [o for g in group for o in g["other_tr"]][:MAX_OTHER_TR_GROUPS]
        if other:
            out.append("<b><i>outras traduções</i></b><br/>")
            for sense, words in other:
                if not words:
                    continue
                lbl = f"<i>({esc(sense)})</i> " if sense else ""
                out.append(f"• {lbl}{esc(', '.join(words))}<br/>")
        shown = [f for f in infl if " " not in f][:12]
        if shown:
            out.append(f"<small>Formas: {esc(', '.join(shown))}</small>")
        out.append("</idx:entry>")
        out.append("<hr/>")
        return "\n".join(out)

    def primary_of(self, spellings):
        for s in spellings:
            if s == s.lower():
                return s
        for s in spellings:
            if s in self.lemma_entries:
                return s
        return spellings[0]

    def run(self):
        hws = self.headwords()
        self.headword_set = set(hws)
        self.mt = {}
        if os.path.exists(MT_CACHE):
            with open(MT_CACHE) as f:
                for line in f:
                    d = json.loads(line)
                    if mt_ok(d["en"], d["pt"]):
                        self.mt[d["en"]] = d["pt"]
                    else:
                        self.stats["mt_rejected"] += 1
        print("mt cache", len(self.mt), flush=True)
        self.reverse_forms = collections.defaultdict(set)
        for form, targets in self.form_targets.items():
            if form in self.headword_set:
                continue
            for t in targets:
                if t in self.headword_set:
                    self.reverse_forms[t].add(form)
                else:
                    for t2 in self.form_targets.get(t, ()):
                        if t2 in self.headword_set:
                            self.reverse_forms[t2].add(form)
                            self.stats["chained_forms"] += 1
        groups = collections.OrderedDict()
        for w in hws:
            groups.setdefault(w.lower(), []).append(w)
        print("headwords", len(hws), "groups", len(groups), flush=True)

        built = {}
        entry_infl = {}
        cand = collections.defaultdict(dict)
        mt_needed = {}
        for i, (key, spellings) in enumerate(groups.items()):
            prim = self.primary_of(spellings)
            ordered = [prim] + [s for s in spellings if s != prim]
            entries = []
            for w in ordered:
                e = self.build_entry(w)
                if e is None:
                    self.stats["skipped_empty"] += 1
                    continue
                entries.append(e)
                sec_pos = [s[1] for s in e["sections"]]
                lem_z = zipf(self.fd, w) + (1.0 if w in self.lemma_entries else 0.0)
                infl_w = self.inflections(w, e["wn_entries"], e["kentries"], sec_pos, None)
                if w == prim:
                    entry_infl[key] = infl_w
                for f in infl_w:
                    own = 10.0 if w in self.form_targets.get(f, ()) else 0.0
                    score = own + lem_z
                    if score > cand[f].get(key, -1.0):
                        cand[f][key] = score
                wz = zipf(self.fd, w)
                for _, _, senses in e["sections"]:
                    for s in senses:
                        if not s["pt_def"] and not s.get("alt") and s["gloss"] not in self.mt:
                            mt_needed[s["gloss"]] = max(mt_needed.get(s["gloss"], -1.0), wz)
                e.pop("kentries")
                e.pop("wn_entries")
            if entries:
                built[key] = entries
            if i % 20000 == 0:
                print(i, key, dict(self.stats), flush=True)

        self.add_synthetic(built)
        self.add_hand_entries(built, cand)
        self.generate_forms(built, entry_infl, cand)
        built = dict(sorted(built.items()))

        assigned = collections.defaultdict(list)
        for f, opts in cand.items():
            hit = built.get(f.lower())
            if hit and any(x["word"] == x["word"].lower() or x["word"] == f for x in hit):
                self.stats["iform_dropped_is_headword"] += 1
                continue
            best = max(opts.items(), key=lambda kv: kv[1])[0]
            assigned[best].append(f)
            if len(opts) > 1:
                self.stats["iform_conflicts_resolved"] += 1

        os.makedirs(BUILD, exist_ok=True)
        files = []
        buf = []
        n_infl = 0
        samples = {}
        for key, group in built.items():
            infl = assigned.get(key, [])[:MAX_INFLECTIONS]
            n_infl += len(infl)
            html_entry = self.render(group, infl)
            buf.append(html_entry)
            if key in SAMPLE_WORDS:
                samples[key] = html_entry
            if len(buf) >= ENTRIES_PER_FILE:
                files.append(self.flush(buf, len(files)))
                buf = []
        if buf:
            files.append(self.flush(buf, len(files)))
        self.stats["entries"] = len(built)
        self.stats["inflections"] = n_infl
        with open(f"{WORK}/samples.html", "w") as f:
            f.write("\n\n".join(samples[k] for k in SAMPLE_WORDS if k in samples))
        with open(f"{WORK}/build_stats.json", "w") as f:
            json.dump(dict(self.stats), f, indent=1)
        with open(f"{WORK}/content_files.json", "w") as f:
            json.dump(files, f)
        with open(f"{WORK}/mt_needed.json", "w") as f:
            json.dump(sorted(mt_needed.items(), key=lambda kv: -kv[1]), f, ensure_ascii=False)
        labels = {}
        for key, group in built.items():
            labels[group[0]["word"]] = group[0]["word"]
            for f in assigned.get(key, []):
                labels[f] = group[0]["word"]
        with open(f"{WORK}/labels.json", "w") as f:
            json.dump(labels, f, ensure_ascii=False)
        print("done", dict(self.stats), flush=True)

    def add_synthetic(self, built):
        keys = {norm_key(k) for k in built}
        for w, ipa, meaning, pt in ARCHAIC_CONTRACTIONS:
            if norm_key(w) in keys:
                self.stats["synthetic_skipped_exists"] += 1
                continue
            sense = {"gloss": f"forma contraída de “{meaning}”", "tokens": set(), "pt": pt.split(", "),
                     "pt_def": None, "ex": None, "syn": [], "tags": ["arcaico", "poético/dialetal"]}
            built[w.lower()] = [{
                "word": w, "us": ipa, "uk": None, "respell": ptbr_pron.respell_ipa(ipa),
                "quick": pt.split(", "), "sections": [("contração", "contraction", [sense])],
                "other_tr": [], "ptw": [], "also_of": [],
            }]
            self.stats["synthetic_added"] += 1

    def add_hand_entries(self, built, cand):
        if not os.path.exists(HAND_ENTRIES):
            return
        keys = {norm_key(k) for k in built}
        with open(HAND_ENTRIES, encoding="utf-8") as f:
            for line in f:
                d = json.loads(line)
                w = d["w"]
                key = w.lower()
                if norm_key(w) in keys:
                    self.stats["hand_skipped_exists"] += 1
                    continue
                keys.add(norm_key(w))
                tags = [TAG_PT.get(t, t) for t in d.get("tags", [])]
                senses = [{"gloss": s["g"], "tokens": set(), "pt": s.get("pt", [])[:MAX_PT_PER_SENSE],
                           "pt_def": s.get("pt_def"), "ex": s.get("e"), "syn": [], "tags": tags}
                          for s in d["senses"]]
                us, uk = d.get("us"), d.get("uk")
                if not (us or uk):
                    us = g2p_ipa(w)
                built[key] = [{
                    "word": w, "us": us, "uk": uk,
                    "respell": ptbr_pron.respell_ipa(us or uk) if (us or uk) else "",
                    "quick": dedupe([p for s in senses for p in s["pt"]], MAX_QUICK_PT),
                    "sections": [(POS_PT.get(d["pos"], d["pos"]), d["pos"], senses)],
                    "other_tr": [], "ptw": [], "also_of": [],
                }]
                up = UPOS.get(d["pos"])
                if up and re.fullmatch(r"[a-z]+(?:-[a-z]+)*", w):
                    for fs in (getAllInflections(w, upos=up) or getAllInflectionsOOV(w, upos=up)).values():
                        for form in fs:
                            if form != w and key not in cand[form]:
                                cand[form][key] = 0.0
                self.stats["hand_added"] += 1

    def generate_forms(self, built, entry_infl, cand):
        taken = {norm_key(k) for k in built} | {norm_key(f) for f in cand}
        mwe_z = {}

        def add(form, key, score, stat):
            n = norm_key(form)
            if n in taken or len(n) < 3:
                return
            taken.add(n)
            cand[form] = {key: score}
            self.stats[stat] += 1

        for key, entries in built.items():
            w = entries[0]["word"]
            if " " in w or not w.isalpha() or not w.islower():
                continue
            lz = zipf(self.fd, w) - GEN_SCORE_PENALTY
            is_verb = any(sec[1] in ("v", "verb") for sec in entries[0]["sections"])
            if is_verb and len(w) > 2:
                base = w[:-1] if w.endswith("e") else w
                for g in (base + "est", base + "eth", base + "'st"):
                    add(g, key, lz, "gen_archaic_2p3p")
                for f in entry_infl.get(key, []):
                    if not f.isalpha():
                        continue
                    if f.endswith("ed") and len(f) > 4:
                        add(f[:-2] + "'d", key, lz, "gen_elided_d")
                    elif f.endswith("en") and len(f) > 4:
                        add(f[:-2] + "'n", key, lz, "gen_elided_n")
                    elif f.endswith("ing") and len(f) > 4:
                        add(f[:-1] + "'", key, lz, "gen_g_dropping")
            if w.endswith("thing") and len(w) > 5:
                add(w[:-1] + "'", key, lz, "gen_g_dropping")
        real = set(taken)
        for key, entries in built.items():
            w = entries[0]["word"]
            if " " not in w:
                continue
            for t in re.findall(r"[A-Za-z]+", w):
                tl = t.lower()
                if len(tl) < 3 or norm_key(tl) in real or zipf(self.fd, tl) <= 0:
                    continue
                if w not in mwe_z:
                    mwe_z[w] = wordfreq.zipf_frequency(w, "en")
                score = mwe_z[w] - MWE_SCORE_PENALTY
                if score > cand[tl].get(key, -99.0):
                    if not cand[tl]:
                        self.stats["gen_mwe_component"] += 1
                    cand[tl][key] = score

    def flush(self, buf, idx):
        name = f"content_{idx:03d}.html"
        with open(f"{BUILD}/{name}", "w", encoding="utf-8") as f:
            f.write(HTML_HEAD)
            f.write("\n".join(buf))
            f.write(HTML_TAIL)
        return name


HTML_HEAD = """<?xml version="1.0" encoding="utf-8"?>
<html xmlns:math="http://exslt.org/math" xmlns:svg="http://www.w3.org/2000/svg"
xmlns:tl="https://kindlegen.s3.amazonaws.com/AmazonKindlePublishingGuidelines.pdf"
xmlns:saxon="http://saxon.sf.net/" xmlns:xs="http://www.w3.org/2001/XMLSchema"
xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
xmlns:cx="https://kindlegen.s3.amazonaws.com/AmazonKindlePublishingGuidelines.pdf"
xmlns:dc="http://purl.org/dc/elements/1.1/"
xmlns:mbp="https://kindlegen.s3.amazonaws.com/AmazonKindlePublishingGuidelines.pdf"
xmlns:mmc="https://kindlegen.s3.amazonaws.com/AmazonKindlePublishingGuidelines.pdf"
xmlns:idx="https://kindlegen.s3.amazonaws.com/AmazonKindlePublishingGuidelines.pdf">
<head><meta http-equiv="Content-Type" content="text/html; charset=utf-8"/>
<link rel="stylesheet" type="text/css" href="style.css"/></head>
<body>
<mbp:frameset>
"""
HTML_TAIL = """
</mbp:frameset>
</body>
</html>
"""

if __name__ == "__main__":
    Builder().run()
