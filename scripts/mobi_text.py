import struct
import sys


def palmdoc_decompress(data):
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        c = data[i]
        i += 1
        if c == 0 or 0x09 <= c <= 0x7F:
            out.append(c)
        elif 0x01 <= c <= 0x08:
            out += data[i:i + c]
            i += c
        elif c >= 0xC0:
            out.append(0x20)
            out.append(c ^ 0x80)
        else:
            c2 = data[i]
            i += 1
            pair = (c << 8) | c2
            dist = (pair >> 3) & 0x07FF
            length = (pair & 0x07) + 3
            for _ in range(length):
                out.append(out[-dist])
    return bytes(out)


def trailing_size(rec, flags):
    size = 0
    f = flags >> 1
    while f:
        if f & 1:
            v = 0
            pos = len(rec) - size - 1
            shift = 0
            for k in range(4):
                b = rec[pos - k]
                v |= (b & 0x7F) << shift
                shift += 7
                if b & 0x80:
                    break
            size += v
        f >>= 1
    if flags & 1:
        size += (rec[len(rec) - size - 1] & 0x3) + 1
    return size


def read_text(path):
    data = open(path, "rb").read()
    nrec = struct.unpack(">H", data[76:78])[0]
    offs = [struct.unpack(">I", data[78 + 8 * i:82 + 8 * i])[0] for i in range(nrec)]
    offs.append(len(data))
    rec0 = data[offs[0]:offs[1]]
    comp = struct.unpack(">H", rec0[0:2])[0]
    ntext = struct.unpack(">H", rec0[8:10])[0]
    hlen = struct.unpack(">I", rec0[20:24])[0]
    flags = struct.unpack(">H", rec0[16 + 0xE2:16 + 0xE4])[0] if hlen >= 0xE4 else 0
    out = bytearray()
    for i in range(1, ntext + 1):
        rec = data[offs[i]:offs[i + 1]]
        rec = rec[:len(rec) - trailing_size(rec, flags)]
        out += palmdoc_decompress(rec) if comp == 2 else rec
    return bytes(out)


if __name__ == "__main__":
    txt = read_text(sys.argv[1])
    for p in sys.argv[2:]:
        p = int(p)
        print(p, txt[p:p + 260].decode("utf-8", "replace").replace("\n", " "))
        print("---")
