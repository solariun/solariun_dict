import gzip
import json
import sys

SRC = sys.argv[1]
DST = sys.argv[2]

MAX_SENSES = 14
MAX_EXAMPLE_LEN = 160
INFL_TAGS = {
    "plural", "past", "participle", "present", "third-person", "singular",
    "comparative", "superlative", "gerund",
}
BAD_FORM_TAGS = {
    "table-tags", "inflection-template", "class", "romanization",
    "alternative", "obsolete", "archaic", "nonstandard", "misspelling",
    "rare", "dialectal", "pronunciation-spelling", "error-unrecognized-form",
}
US_TAGS = {"US", "General-American", "GA"}
UK_TAGS = {"UK", "Received-Pronunciation", "RP", "British"}
KEEP_SENSE_TAGS = {
    "archaic", "obsolete", "slang", "informal", "formal", "vulgar", "dated",
    "rare", "figuratively", "literary", "poetic", "US", "UK", "British",
    "Australia", "colloquial", "humorous", "derogatory", "offensive",
    "transitive", "intransitive", "countable", "uncountable", "dialectal",
    "Scotland", "Ireland", "Canada", "nautical", "law", "military",
}


def pick_ipa(sounds):
    us = uk = plain = None
    for s in sounds or []:
        ipa = s.get("ipa")
        if not ipa or not ipa.startswith("/"):
            continue
        tags = set(s.get("tags", []))
        if tags & US_TAGS and us is None:
            us = ipa
        elif tags & UK_TAGS and uk is None:
            uk = ipa
        elif not tags and plain is None:
            plain = ipa
    return us or plain, uk or plain


def short_example(sense):
    for ex in sense.get("examples", []):
        if ex.get("type", "example") != "example":
            continue
        txt = ex.get("text", "").strip()
        if 0 < len(txt) <= MAX_EXAMPLE_LEN:
            return txt
    return None


def main():
    n_in = n_out = 0
    with gzip.open(SRC, "rt", encoding="utf-8") as fin, \
            gzip.open(DST, "wt", encoding="utf-8") as fout:
        for line in fin:
            n_in += 1
            d = json.loads(line)
            if d.get("lang_code") != "en":
                continue
            word = d.get("word", "")
            pos = d.get("pos", "")
            if not word or pos in ("character", "symbol", "punct", "romanization"):
                continue
            us, uk = pick_ipa(d.get("sounds"))
            forms = []
            for f in d.get("forms", []):
                tags = set(f.get("tags", []))
                form = f.get("form", "")
                if not form or form == word or " " in form and " " not in word:
                    continue
                if tags & BAD_FORM_TAGS or not tags & INFL_TAGS:
                    continue
                forms.append(form)
            senses = []
            form_of = []
            alt_of = []
            for s in d.get("senses", []):
                glosses = s.get("glosses") or []
                stags = s.get("tags", [])
                if "misspelling" in stags or (glosses and glosses[-1].startswith("Misspelling of")):
                    continue
                fo = [t["word"] for t in s.get("form_of", []) if t.get("word")]
                ao = [t["word"] for t in s.get("alt_of", []) if t.get("word")]
                form_of.extend(fo)
                alt_of.extend(ao)
                if not glosses or len(senses) >= MAX_SENSES:
                    continue
                tags = [t for t in stags if t in KEEP_SENSE_TAGS]
                item = {"g": glosses[-1]}
                if len(glosses) > 1:
                    item["p"] = glosses[0]
                if tags:
                    item["t"] = tags
                ex = short_example(s)
                if ex:
                    item["e"] = ex
                if fo or ao:
                    item["fo"] = fo + ao
                senses.append(item)
            trans = []
            pools = list(d.get("translations", []))
            for s in d.get("senses", []):
                pools.extend(s.get("translations", []))
            for t in pools:
                if t.get("lang_code") != "pt" and t.get("code") != "pt":
                    continue
                w = t.get("word")
                if not w or w.startswith("Thesaurus:"):
                    continue
                trans.append({"w": w, "s": t.get("sense", ""),
                              "t": [x for x in t.get("tags", []) if x in ("Brazil", "Portugal")]})
            out = {"w": word, "pos": pos}
            if us:
                out["us"] = us
            if uk:
                out["uk"] = uk
            if forms:
                out["f"] = forms
            if senses:
                out["s"] = senses
            if form_of:
                out["of"] = sorted(set(form_of))
            if alt_of:
                out["alt"] = sorted(set(alt_of))
            if trans:
                out["tr"] = trans
            fout.write(json.dumps(out, ensure_ascii=False) + "\n")
            n_out += 1
            if n_in % 200000 == 0:
                print(n_in, n_out, flush=True)
    print("done", n_in, n_out)


main()
