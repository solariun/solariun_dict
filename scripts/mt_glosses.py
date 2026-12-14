import json
import os
import sys
import time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("SOLARIUN_DATA", os.path.join(ROOT, "data"))
WORK = os.environ.get("SOLARIUN_WORK", os.path.join(ROOT, "work"))
BUILD = os.environ.get("SOLARIUN_BUILD", os.path.join(ROOT, "build"))

import ctranslate2
import sentencepiece as spm

MODEL = os.environ.get("SOLARIUN_MT_MODEL", os.path.join(DATA, "mt", "ct2-en-pt"))
NEEDED = sys.argv[1]
CACHE = sys.argv[2]
MIN_ZIPF = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
LIMIT = int(sys.argv[4]) if len(sys.argv) > 4 else 0

TARGET_TOKEN = ">>pob<<"
BATCH = 48
BEAM = 1
MAX_LEN_TOKENS = 160
THREADS = int(os.environ.get("SOLARIUN_MT_THREADS", os.cpu_count()))
DEVICE = os.environ.get("SOLARIUN_MT_DEVICE", "cpu")
COMPUTE_TYPE = os.environ.get("SOLARIUN_MT_COMPUTE", "int8")

done = set()
if os.path.exists(CACHE):
    with open(CACHE) as f:
        for line in f:
            done.add(json.loads(line)["en"])

items = [g for g, z in json.load(open(NEEDED)) if z >= MIN_ZIPF and g not in done]
if LIMIT:
    items = items[:LIMIT]
print("to translate", len(items), "cached", len(done), flush=True)

sp_src = spm.SentencePieceProcessor(model_file=f"{MODEL}/source.spm")
sp_tgt = spm.SentencePieceProcessor(model_file=f"{MODEL}/target.spm")
tr = ctranslate2.Translator(MODEL, device=DEVICE, compute_type=COMPUTE_TYPE, intra_threads=THREADS)

t0 = time.time()
n = 0
with open(CACHE, "a") as out:
    for i in range(0, len(items), BATCH):
        batch = items[i:i + BATCH]
        toks = [[TARGET_TOKEN] + sp_src.encode(g, out_type=str)[:MAX_LEN_TOKENS] for g in batch]
        limit = min(MAX_LEN_TOKENS, 2 * max(len(t) for t in toks) + 8)
        res = tr.translate_batch(toks, beam_size=BEAM, max_decoding_length=limit, repetition_penalty=1.15, no_repeat_ngram_size=3)
        for g, r in zip(batch, res):
            pt = sp_tgt.decode(r.hypotheses[0]).strip()
            out.write(json.dumps({"en": g, "pt": pt}, ensure_ascii=False) + "\n")
        out.flush()
        n += len(batch)
        if (i // BATCH) % 20 == 0:
            el = time.time() - t0
            print(f"{n} done, {n / el:.1f}/s, eta {(len(items) - n) / (n / el) / 60:.0f} min", flush=True)
print("finished", n, time.time() - t0)
