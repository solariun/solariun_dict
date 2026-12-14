import collections
import glob
import json
import os
import re
import sys
import unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("SOLARIUN_DATA", os.path.join(ROOT, "data"))
WORK = os.environ.get("SOLARIUN_WORK", os.path.join(ROOT, "work"))
BUILD = os.environ.get("SOLARIUN_BUILD", os.path.join(ROOT, "build"))

import wordfreq

BOOKS = os.path.join(DATA, "books")
TOP_N = [10000, 30000, 50000, 100000]

labels = json.load(open(f"{WORK}/labels.json"))
def fold(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))


keys = {fold(re.sub(r"['’]", "", k.lower())) for k in labels}

TOKEN_RE = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)*(?:-[A-Za-z]+)*")
NAMES = BOOKS


def covered(tok):
    t = tok.lower().replace("’", "'")
    if t.endswith("'s"):
        t = t[:-2]
    t2 = fold(t.replace("'", ""))
    if t2 in keys:
        return True
    if "-" in t2 and all(p in keys for p in t2.split("-") if p):
        return True
    return False


def strip_gutenberg(txt):
    a = txt.find("*** START OF")
    b = txt.find("*** END OF")
    if a >= 0:
        txt = txt[txt.find("\n", a):]
    if b >= 0:
        txt = txt[:b]
    return txt


report = {"books": {}, "freq": {}}
all_missing = collections.Counter()
for path in sorted(glob.glob(f"{BOOKS}/*.txt")):
    txt = strip_gutenberg(open(path, encoding="utf-8", errors="replace").read())
    title = txt.strip().split("\n")[0][:50]
    toks = TOKEN_RE.findall(txt)
    lower_start = collections.Counter(t for t in toks if t[0].islower())
    total = 0
    hit = 0
    uniq = set()
    uniq_hit = set()
    for t in toks:
        is_name = t[0].isupper() and t.lower() not in lower_start and t.lower() not in keys
        if is_name:
            continue
        total += 1
        uniq.add(t.lower())
        if covered(t):
            hit += 1
            uniq_hit.add(t.lower())
        else:
            all_missing[t.lower()] += 1
    report["books"][os.path.basename(path)] = {
        "tokens": total, "token_cov": round(100 * hit / max(total, 1), 3),
        "types": len(uniq), "type_cov": round(100 * len(uniq_hit) / max(len(uniq), 1), 2),
    }

top = wordfreq.top_n_list("en", max(TOP_N), wordlist="large")
for n in TOP_N:
    words = [w for w in top[:n] if re.fullmatch(r"[a-z]+(?:'[a-z]+)*", w)]
    miss = [w for w in words if not covered(w)]
    report["freq"][f"top{n}"] = {"words": len(words), "coverage": round(100 * (1 - len(miss) / len(words)), 2),
                                 "missing_sample": miss[:60]}
CHECKLIST_WORD_RE = re.compile(r"[A-Za-z][A-Za-z'’.\-]*(?: [A-Za-z][A-Za-z'’.\-]*)*")
report["checklists"] = {}
for path in sorted(glob.glob(f"{WORK}/checklists/*.txt")):
    name = os.path.basename(path)[:-4]
    if name.startswith("missing_"):
        continue
    words = [w for w in open(path, encoding="utf-8").read().split("\n") if CHECKLIST_WORD_RE.fullmatch(w)]
    miss = sorted(w for w in words if fold(re.sub(r"['’]", "", w.lower())) not in keys)
    report["checklists"][name] = {"headwords": len(words), "coverage": round(100 * (1 - len(miss) / max(len(words), 1)), 2),
                                  "missing": len(miss), "missing_sample": miss[:60]}
    with open(f"{WORK}/checklists/missing_{name}.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(miss) + "\n")
    print(name, len(words), report["checklists"][name]["coverage"], miss[:30])
report["book_missing_top"] = all_missing.most_common(150)
json.dump(report, open(f"{WORK}/coverage.json", "w"), indent=1)
for k, v in report["books"].items():
    print(k, v)
for k, v in report["freq"].items():
    print(k, v["words"], v["coverage"], v["missing_sample"][:30])
print(all_missing.most_common(80))
