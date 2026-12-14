import html
import json
import random
import re
import subprocess
import sys
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("SOLARIUN_DATA", os.path.join(ROOT, "data"))
WORK = os.environ.get("SOLARIUN_WORK", os.path.join(ROOT, "work"))
BUILD = os.environ.get("SOLARIUN_BUILD", os.path.join(ROOT, "build"))

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mobi_text  # noqa: E402

MOBI = sys.argv[1]
N_RANDOM = int(sys.argv[2]) if len(sys.argv) > 2 else 300
SEED = 7
TRICKY = ["went", "Running", "May", "saw", "ate", "children", "mice", "hath", "thee",
          "'Twas", "o'er", "touch'd", "know'st", "goin'", "somethin'", "versa", "facto",
          "don't", "people's", "Polish", "lying", "better", "best", "worse", "geese",
          "colour", "analyses", "fyi", "wouldst", "whom", "The", "If", "Lead", "tears",
          "entoptic", "scotoma", "scotomata", "phosphene", "drookit", "crowd-surfed",
          "Beyonce", "apple"]

labels = json.load(open(os.path.join(WORK, "labels.json")))
norm = {}
for k, v in labels.items():
    norm.setdefault(re.sub(r"['’]", "", k.lower()), set()).add(v)
txt = mobi_text.read_text(MOBI)
HEAD_RE = re.compile(rb"<b>(.*?)</b>")

random.seed(SEED)
book = open(os.path.join(DATA, "books", "1342.txt"), encoding="utf-8").read() + \
    open(os.path.join(DATA, "books", "2701.txt"), encoding="utf-8").read()
words = sorted(set(re.findall(r"[A-Za-z]+(?:'[a-z]+)?", book)))
sample = TRICKY + random.sample(words, N_RANDOM)

ok = miss = wrong = 0
problems = []
for w in sample:
    r = subprocess.run(["kindling-cli", "lookup", MOBI, w], capture_output=True, text=True)
    m = re.search(r"at text position (\d+)", r.stdout)
    key = re.sub(r"['’]", "", w.lower())
    if key.endswith("s") and w.endswith("'s"):
        key = key[:-1]
    expected = norm.get(key)
    if not m:
        if expected:
            wrong += 1
            problems.append((w, "NO HIT", sorted(expected)[:3]))
        else:
            miss += 1
        continue
    pos = int(m.group(1))
    hm = HEAD_RE.search(txt, pos, pos + 400)
    got = html.unescape(hm.group(1).decode("utf-8", "replace")).strip() if hm else "?"
    if expected and got not in expected and got.lower() not in {e.lower() for e in expected}:
        wrong += 1
        problems.append((w, got, sorted(expected)[:3]))
    else:
        ok += 1
    if w in TRICKY:
        print(f"{w:12} → {got}")
print(f"\nsample={len(sample)} ok={ok} no_entry={miss} mismatches={wrong}")
for p in problems[:40]:
    print("  ", p)
