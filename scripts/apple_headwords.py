import glob
import html
import os
import re
import sys
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.environ.get("SOLARIUN_WORK", os.path.join(ROOT, "work"))
ASSET_ROOT = "/System/Library/AssetsV2/com_apple_MobileAsset_DictionaryServices_*/**/"
BODY_CANDIDATES = ("Contents/Resources/Body.data", "Contents/Resources/en.lproj/Body.data",
                   "Contents/Resources/English.lproj/Body.data")
ZLIB_MAGIC = re.compile(rb"\x78[\x01\x5e\x9c\xda]")
ENTRY_TITLE = re.compile(rb'<d:entry\b[^>]*?\bd:title="([^"]*)"')
CHECKLISTS = os.path.join(WORK, "checklists")
USAGE_LABEL_TAIL = re.compile(r"(?: (?:British English|North American English|informal|vulgar|slang|dated|archaic|"
                              r"literary|humorous|formal|derogatory|rare|technical|poetic|offensive|historical|mainly))+$")
DICTIONARIES = {
    "noad": "New Oxford American Dictionary.dictionary",
    "oawt": "Oxford American Writer's Thesaurus.dictionary",
}


def chunks(data):
    pos = 0
    while True:
        m = ZLIB_MAGIC.search(data, pos)
        if not m:
            return
        d = zlib.decompressobj()
        try:
            out = d.decompress(data[m.start():])
        except zlib.error:
            pos = m.start() + 1
            continue
        if not d.eof:
            pos = m.start() + 1
            continue
        yield out
        pos = len(data) - len(d.unused_data)


def titles_of(bundle):
    body = next(os.path.join(bundle, b) for b in BODY_CANDIDATES if os.path.exists(os.path.join(bundle, b)))
    with open(body, "rb") as f:
        data = f.read()
    titles = set()
    for xml in chunks(data):
        for t in ENTRY_TITLE.findall(xml):
            title = html.unescape(t.decode("utf-8", "replace")).strip()
            titles.add(USAGE_LABEL_TAIL.sub("", title))
    titles.discard("")
    return titles


def main():
    os.makedirs(CHECKLISTS, exist_ok=True)
    for name, bundle_name in DICTIONARIES.items():
        hits = sorted(glob.glob(ASSET_ROOT + bundle_name, recursive=True))
        if not hits:
            print(name, "not installed (Dictionary.app -> Settings)")
            continue
        titles = titles_of(hits[-1])
        out = os.path.join(CHECKLISTS, f"{name}.txt")
        with open(out, "w", encoding="utf-8") as f:
            f.write("\n".join(sorted(titles)) + "\n")
        print(name, len(titles), "->", out)


main()
