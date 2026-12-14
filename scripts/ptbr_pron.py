import re
import unicodedata

VOWELS = {
    "iː", "i", "ɪ", "e", "ɛ", "æ", "ʌ", "ə", "ɑ", "ɒ", "ɔ", "o", "ʊ", "u", "uː",
    "ɝ", "ɚ", "eɪ", "aɪ", "ɔɪ", "aʊ", "oʊ", "əʊ", "ɪə", "ɛə", "ʊə", "a", "ɜ",
    "n̩", "l̩", "m̩",
}
CONSONANTS = {
    "p", "b", "t", "d", "k", "g", "f", "v", "θ", "ð", "s", "z", "ʃ", "ʒ", "tʃ",
    "dʒ", "h", "m", "n", "ŋ", "l", "ɹ", "ɾ", "j", "w", "x", "ʔ",
}
TOKENS = sorted(VOWELS | CONSONANTS, key=len, reverse=True)

NORMALIZE = [
    ("͡", ""), ("‿", ""), ("ɡ", "g"), ("ɫ", "l"), ("ʍ", "w"), ("ɐ", "ə"),
    ("ɵ", "ə"), ("ɘ", "ə"), ("ᵻ", "ɪ"), ("ᵿ", "ʊ"), ("ɨ", "ɪ"), ("ʉ", "u"),
    ("ä", "a"), ("r", "ɹ"), ("ɻ", "ɹ"), ("ɹ̩", "ɚ"), ("ə˞", "ɚ"), ("ɜ˞", "ɝ"),
    ("ɜːɹ", "ɝ"), ("ɜɹ", "ɝ"), ("ɝː", "ɝ"), ("ɜː", "ɝ"), ("ɑː", "ɑ"),
    ("ɔː", "ɔ"), ("ɒː", "ɒ"), ("ɛː", "ɛə"), ("eː", "ɛə"), ("æː", "æ"),
    ("ɪː", "ɪə"), ("ʊː", "ʊ"), ("əː", "ɝ"), ("ʌː", "ʌ"), ("ɑ̃", "ɑ"), ("ɒ̃", "ɒ"),
    ("æ̃", "æ"), ("ɛ̃", "ɛ"), ("ɔ̃", "ɔ"), ("ĩ", "i"), ("ũ", "u"), ("ə̃", "ə"),
    ("t̬", "ɾ"), ("ɾ̃", "n"), ("ɑ˞", "ɑɹ"), ("ɔ˞", "ɔɹ"), ("ɛ˞", "ɛɹ"),
    ("ɪ˞", "ɪɹ"), ("ʊ˞", "ʊɹ"), ("ɪ̯", ""), ("ʊ̯", ""), ("ɯ", "u"), ("ʏ", "ʊ"),
    ("y", "j"), ("ç", "h"), ("ɬ", "l"), ("ʎ", "lj"), ("ɲ", "nj"), ("β", "v"),
    ("ɣ", "g"), ("ʁ", "h"), ("ʀ", "h"), ("ɕ", "ʃ"), ("ʑ", "ʒ"), ("ɸ", "f"),
    ("ɦ", "h"), ("ɟ", "dj"), ("c", "k"), ("q", "k"), ("ɖ", "d"), ("ʈ", "t"),
    ("ɳ", "n"), ("ʂ", "ʃ"), ("ʐ", "ʒ"), ("ɭ", "l"), ("ɽ", "ɾ"),
]
DROP_CHARS = set("ʰʷʲˠˤ̥̬̪̺̻̹̜̟̠̃̊̈̽̆̍̄̀́̂̌̚ːˑ")

ONSETS = {
    "pl", "pɹ", "pj", "bl", "bɹ", "bj", "tɹ", "tw", "tj", "dɹ", "dw", "dj",
    "kl", "kɹ", "kw", "kj", "gl", "gɹ", "gw", "gj", "fl", "fɹ", "fj", "θɹ",
    "θw", "ʃɹ", "sp", "st", "sk", "sm", "sn", "sl", "sw", "sf", "spl", "spɹ",
    "stɹ", "skɹ", "skw", "skl", "spj", "stj", "skj", "vj", "mj", "nj", "hj",
    "lj", "sj", "zj", "ʃw", "dʒj", "pw", "bw",
}

V_MAP = {
    "iː": "ii", "i": "ii", "ɪ": "i", "e": "ê", "ɛ": "é", "æ": "æ", "ʌ": "â",
    "ə": "â", "ɑ": "á", "a": "á", "ɒ": "ó", "ɔ": "ó", "o": "ô", "ʊ": "u",
    "u": "uu", "uː": "uu", "ɝ": "âr", "ɚ": "âr", "ɜ": "â", "eɪ": "êi",
    "aɪ": "ai", "ɔɪ": "ói", "aʊ": "au", "oʊ": "ôu", "əʊ": "ôu", "ɪə": "iâ",
    "ɛə": "é", "ʊə": "uâ", "n̩": "ân", "l̩": "âl", "m̩": "âm",
}
C_MAP = {
    "p": "p", "b": "b", "t": "t", "d": "d", "k": "k", "g": "g", "f": "f",
    "v": "v", "θ": "th", "ð": "dh", "s": "s", "z": "z", "ʃ": "ch", "ʒ": "j",
    "tʃ": "tch", "dʒ": "dj", "h": "rr", "m": "m", "n": "n", "ŋ": "ng",
    "l": "l", "ɹ": "r", "ɾ": "r", "j": "y", "w": "w", "x": "rr", "ʔ": "",
}
FRONT_SPELL = ("e", "i", "é", "ê", "æ")
VOWEL_SPELL = set("aeiouáéíóúâêôæ")

PRIMARY = "ˈ"
SECONDARY = "ˌ"
BOUNDARY = "."


def clean_ipa(ipa):
    s = ipa.strip()
    s = s.split(",")[0].split(";")[0].split("~")[0]
    s = s.strip().strip("/[]").strip()
    s = s.replace("'", PRIMARY).replace("ˈˈ", PRIMARY)
    s = re.sub(r"\(([ɹr])\)", "", s)
    s = s.replace("(", "").replace(")", "")
    s = unicodedata.normalize("NFC", s)
    for a, b in NORMALIZE:
        s = s.replace(a, b)
    return s


def tokenize(word_ipa):
    out = []
    i = 0
    n = len(word_ipa)
    while i < n:
        ch = word_ipa[i]
        if ch in (PRIMARY, SECONDARY, BOUNDARY, "-"):
            out.append(ch if ch != "-" else BOUNDARY)
            i += 1
            continue
        matched = None
        for tok in TOKENS:
            if word_ipa.startswith(tok, i):
                matched = tok
                break
        if matched:
            out.append(matched)
            i += len(matched)
            continue
        if ch in DROP_CHARS or unicodedata.category(ch).startswith("M"):
            i += 1
            continue
        i += 1
    return out


def is_vowel(tok):
    return tok in VOWELS


def syllabify(tokens):
    phones = []
    marks = {}
    for t in tokens:
        if t in (PRIMARY, SECONDARY, BOUNDARY):
            marks[len(phones)] = t
        else:
            phones.append(t)
    nuclei = [i for i, p in enumerate(phones) if is_vowel(p)]
    if not nuclei:
        return [(phones, False)] if phones else []
    starts = [0]
    for a, b in zip(nuclei, nuclei[1:]):
        forced = [k for k in range(a + 1, b + 1) if k in marks]
        if forced:
            starts.append(forced[-1])
            continue
        cluster = phones[a + 1:b]
        split = b
        for k in range(len(cluster) + 1):
            onset = cluster[k:]
            if len(onset) <= 1 or "".join(onset) in ONSETS:
                if len(onset) == 1 and onset[0] == "ŋ":
                    continue
                split = a + 1 + k
                break
        starts.append(split)
    sylls = []
    for idx, st in enumerate(starts):
        en = starts[idx + 1] if idx + 1 < len(starts) else len(phones)
        stressed = marks.get(st) == PRIMARY
        sylls.append((phones[st:en], stressed))
    if len(sylls) > 1 and not any(s for _, s in sylls):
        pass
    return sylls


def render_syllable(phones, prev_ends_vowel, is_last, stressed=False):
    out = []
    for i, p in enumerate(phones):
        nxt = phones[i + 1] if i + 1 < len(phones) else None
        if is_vowel(p):
            v = V_MAP.get(p, p)
            if p == "i" and is_last and nxt is None and not stressed:
                v = "i"
            out.append(v)
            continue
        c = C_MAP.get(p, p)
        if p == "ŋ" and nxt in ("k", "g"):
            c = "n"
        if p == "s" and i == 0 and prev_ends_vowel and nxt is not None and is_vowel(nxt):
            c = "ss"
        if p == "g" and nxt is not None and is_vowel(nxt) and V_MAP.get(nxt, "").startswith(FRONT_SPELL):
            c = "gu"
        out.append(c)
    return "".join(out)


def respell_tokens(tokens):
    sylls = syllabify(tokens)
    if not sylls:
        return ""
    parts = []
    prev_vowel_end = False
    for idx, (phones, stressed) in enumerate(sylls):
        txt = render_syllable(phones, prev_vowel_end, idx == len(sylls) - 1, stressed and len(sylls) > 1)
        if stressed and len(sylls) > 1:
            txt = txt.upper()
        parts.append(txt)
        prev_vowel_end = bool(phones) and is_vowel(phones[-1])
    return "-".join(p for p in parts if p)


def respell_ipa(ipa):
    s = clean_ipa(ipa)
    words = [w for w in re.split(r"\s+", s) if w]
    return " ".join(r for r in (respell_tokens(tokenize(w)) for w in words) if r)


ARPA = {
    "AA": "ɑ", "AE": "æ", "AH": "ʌ", "AO": "ɔ", "AW": "aʊ", "AY": "aɪ",
    "EH": "ɛ", "ER": "ɝ", "EY": "eɪ", "IH": "ɪ", "IY": "i", "OW": "oʊ",
    "OY": "ɔɪ", "UH": "ʊ", "UW": "u", "B": "b", "CH": "tʃ", "D": "d",
    "DH": "ð", "F": "f", "G": "g", "HH": "h", "JH": "dʒ", "K": "k", "L": "l",
    "M": "m", "N": "n", "NG": "ŋ", "P": "p", "R": "ɹ", "S": "s", "SH": "ʃ",
    "T": "t", "TH": "θ", "V": "v", "W": "w", "Y": "j", "Z": "z", "ZH": "ʒ",
}


def arpabet_to_ipa(phones):
    toks = []
    stress = []
    for ph in phones:
        base = ph.rstrip("012")
        st = ph[len(base):]
        ipa = ARPA[base]
        if base == "AH" and st == "0":
            ipa = "ə"
        if base == "ER" and st == "0":
            ipa = "ɚ"
        toks.append(ipa)
        stress.append(st)
    sylls = syllabify(toks)
    pos = 0
    out = []
    nsyl = len(sylls)
    for phones_s, _ in sylls:
        st = ""
        for p in phones_s:
            if is_vowel(p):
                st = stress[pos + phones_s.index(p)]
                break
        mark = ""
        if nsyl > 1 and st == "1":
            mark = PRIMARY
        elif nsyl > 1 and st == "2":
            mark = SECONDARY
        out.append(mark + "".join(phones_s))
        pos += len(phones_s)
    return "/" + "".join(out) + "/"


if __name__ == "__main__":
    tests = [
        ("water", "/ˈwɔtɚ/"), ("water", "/ˈwɔːtə/"), ("think", "/θɪŋk/"),
        ("the", "/ðə/"), ("dictionary", "/ˈdɪk.ʃəˌnɛ.ɹi/"), ("house", "/haʊs/"),
        ("computer", "/kəmˈpjuːtɚ/"), ("ship", "/ʃɪp/"), ("sheep", "/ʃiːp/"),
        ("bad", "/bæd/"), ("bed", "/bɛd/"), ("about", "/əˈbaʊt/"),
        ("button", "/ˈbʌtn̩/"), ("little", "/ˈlɪtl̩/"), ("judge", "/dʒʌdʒ/"),
        ("measure", "/ˈmɛʒɚ/"), ("singer", "/ˈsɪŋɚ/"), ("yes", "/jɛs/"),
        ("basic", "/ˈbeɪsɪk/"), ("girl", "/ɡɝl/"), ("get", "/ɡɛt/"),
        ("rhythm", "/ˈɹɪðəm/"), ("thoroughly", "/ˈθʌɹəli/"), ("go", "/ɡoʊ/"),
        ("photography", "/fəˈtɑɡɹəfi/"), ("world", "/wɝld/"), ("church", "/tʃɝtʃ/"),
    ]
    for w, ipa in tests:
        print(f"{w:12} {ipa:22} {respell_ipa(ipa)}")
    import cmudict
    d = cmudict.dict()
    for w in ["water", "computer", "dictionary", "pronunciation", "strengths", "extraordinary"]:
        ipa = arpabet_to_ipa(d[w][0])
        print(f"{w:14} {ipa:24} {respell_ipa(ipa)}")
