"""Opens the Jepopot package with the message that a buyer got from the seller.

  python3 unlock.py message.txt           to install: message.txt is that whole message, exactly as it was sent
  python3 unlock.py owner.json            to update: owner.json is the document app/owner of the installed app
  python3 unlock.py --check owner.json    only says whether an installed copy is active

It checks the license and writes the folder "jepopot". It reads only files in this folder and sends nothing anywhere.
It needs nothing but Python itself (3.8 or newer).
"""
import base64, datetime, hashlib, hmac, io, json, os, re, sys, unicodedata, zipfile

# ---- Is it really from the seller? Every license is signed (ECDSA, P-256). This is the public half of the seller's key:
# with it anybody can check a license, and nobody can make or change one.
PUB = (0x3d756179418400ff94a813c0066c00c21b65002414697dbe011dc85c5b047f0d,
       0x88a0f5dc28e25acc92fea2bdb992acb001df1788d77c0eeb0504a6f591a757eb)
P = 2**256 - 2**224 + 2**192 + 2**96 - 1
N = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551
G = (0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296,
     0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5)

def plus(a, b):
    if a is None or b is None: return a or b
    if a[0] == b[0]:
        if (a[1] + b[1]) % P == 0: return None
        m = (3 * a[0] * a[0] - 3) * pow(2 * a[1], -1, P) % P
    else: m = (b[1] - a[1]) * pow(b[0] - a[0], -1, P) % P
    x = (m * m - a[0] - b[0]) % P
    return x, (m * (a[0] - x) - a[1]) % P

def times(k, a):
    r = None
    while k:
        if k & 1: r = plus(r, a)
        a = plus(a, a); k >>= 1
    return r

def genuine(text, sig, pub=PUB):
    r, s = int.from_bytes(sig[:32], "big"), int.from_bytes(sig[32:], "big")
    if len(sig) != 64 or not (0 < r < N and 0 < s < N): return False
    w, e = pow(s, -1, N), int.from_bytes(hashlib.sha256(text.encode()).digest(), "big")
    p = plus(times(e * w % N, G), times(r * w % N, pub))
    return p is not None and p[0] % N == r

# ---- What a license says
def plain(name):
    """Capitals, spaces and accents don't count, so that a name survives being copied."""
    return "".join(c for c in unicodedata.normalize("NFKD", name) if unicodedata.category(c)[0] in "LN").upper()

def signed_text(o): return "|".join(["JEPOPOT", o["code"], o["until"], plain(o["name"]), o.get("email", "").strip().lower()])

def b32(text):
    t = re.sub(r"[^A-Z2-7]", "", text.upper())
    return base64.b32decode(t + "=" * (-len(t) % 8))

def read_message(text):
    """Finds the lines of the license in the message."""
    def line(*names):
        m = re.search(r"^[^\w\n]*(?:%s)[ *]*:[ *]*(\S.*?)[ *]*$" % "|".join(names), text, re.M | re.I)
        return m[1].strip() if m else ""
    code = re.search(r"JEPO(?:-[A-Z0-9]{4}){3}(?![A-Z0-9-])", line("Code").upper())
    day = re.search(r"([A-Za-z]{3})[a-z]* (\d{1,2}),? (\d{4})", line("Gumagana hanggang", "Valid until"))
    mail = re.search(r"[^\s<>()\[\],;:]+@[^\s<>()\[\],;:]+", line("Claude account"))
    key = re.search(r"^[^\w\n]*(?:Susi|Key)[ *]*:[\s*]*((?:[A-Za-z2-7]{5}[-\s]*){20}[A-Za-z2-7]{3})\b", text, re.M)
    if not (code and day and key and line("Pangalan", "Name")): sys.exit("The message isn't complete. Copy the whole message again, from the first line to the last.")
    months = "jan feb mar apr may jun jul aug sep oct nov dec".split()
    until = "%s-%02d-%02d" % (day[3], months.index(day[1].lower()) + 1 if day[1].lower() in months else 0, int(day[2]))
    return dict(name=line("Pangalan", "Name"), email=(mail[0].rstrip(".").lower() if mail else ""), code=code[0], until=until, sig=re.sub(r"[^A-Z2-7]", "", key[1].upper()))

def is_genuine(o):
    try: return genuine(signed_text(o), b32(o["sig"]))
    except Exception: return False

# ---- Opening the package
def stream(key, data):
    """The same step locks and unlocks: every 32 bytes are mixed with a key made from their place in the file."""
    out = bytearray()
    for i in range(0, len(data), 32):
        k = hmac.new(key, i.to_bytes(8, "big"), hashlib.sha256).digest()
        out += bytes(a ^ b for a, b in zip(data[i:i + 32], k))
    return bytes(out)

def mac(key, *parts): return hmac.new(key, b"|".join(parts), hashlib.sha256).digest()
def xor(a, b): return bytes(x ^ y for x, y in zip(a, b))
def slow(code, book): return hashlib.pbkdf2_hmac("sha256", re.sub(r"[^A-Z0-9]", "", code.upper()).encode(), bytes.fromhex(book["salt"]), book["rounds"])
def app_place(key): return mac(key, b"place")[:12].hex()

def opened(blob, key):
    if not hmac.compare_digest(blob[:32], mac(key, b"seal", blob[32:])): sys.exit("The package is damaged or not complete. Download all files again; right after a new version it can take 5 minutes.")
    return stream(key, blob[32:])

def main():
    check = sys.argv[1:2] == ["--check"]; names = sys.argv[2 if check else 1:]
    if len(names) != 1: sys.exit(__doc__)
    text = open(names[0], encoding="utf-8").read(); book = json.load(open("codes.json")); nonce = bytes.fromhex(book["nonce"])
    if text.lstrip().startswith("{"):   # an installed app: it has its own key
        o = json.loads(text); o = o.get("data", o)
        if not o.get("key") or not is_genuine(o): sys.exit("not registered" if check else "This copy isn't registered. It needs a message with a code from the seller.")
        own = bytes.fromhex(o["key"]); lock = book["apps"].get(app_place(own))
        if check: return print("active" if lock else "stopped")
        if not lock: sys.exit("This copy was stopped by the seller.")
        key = xor(bytes.fromhex(lock), mac(own, b"lock", nonce))
    else:                               # a new install: the message from the seller
        o = read_message(text)
        if not is_genuine(o): sys.exit("This message was changed, or it wasn't copied completely. Copy the whole message again. If it still doesn't work, ask the seller for a new one.")
        today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=8)).strftime("%Y-%m-%d")   # Manila
        if today > o["until"]: sys.exit("This message worked until %s. Ask the seller for a new one." % o["until"])
        d = slow(o["code"], book); lock = book["open"].get(app_place(d))
        if not lock: sys.exit("This code can't install the app any more. Ask the seller for a new message.")
        both = xor(bytes.fromhex(lock), mac(d, b"lock", nonce) + mac(d, b"own", nonce)[:16]); key, o["key"] = both[:32], both[32:].hex()
    z = zipfile.ZipFile(io.BytesIO(opened(open("jepopot.pack", "rb").read(), key)))
    if any(n.startswith("/") or ".." in n for n in z.namelist()): sys.exit("The package has a wrong file name in it.")
    z.extractall("jepopot"); extra = "jepopot/sample.key"
    if os.path.exists(extra):
        if os.path.exists("sample.pack"):
            os.makedirs("jepopot/sample", exist_ok=True)
            open("jepopot/sample/color.mp4", "wb").write(opened(open("sample.pack", "rb").read(), bytes.fromhex(open(extra).read().strip())))
        os.remove(extra)
    json.dump(o, open("jepopot/owner.json", "w", encoding="utf-8"), ensure_ascii=False)
    print("Unlocked for %s%s. Next: read jepopot/app/guide/setup.md and follow it." % (o["name"], ", Claude account " + o["email"] if o.get("email") else ""))
    for r, _, fs in sorted(os.walk("jepopot")):
        for f in sorted(fs): print("  " + os.path.join(r, f))

if __name__ == "__main__": main()
