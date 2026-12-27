"""Opens the Jepopot package with a buyer's code:  python3 unlock.py JEPO-XXXX-XXXX

It only reads codes.json and jepopot.pack from this folder and writes the folder "jepopot".
Nothing is sent anywhere. It needs nothing but Python itself.
"""
import hashlib, hmac, io, json, re, sys, zipfile

def stream(key, data):
    """The same step locks and unlocks: every 32 bytes are mixed with a key made from their place in the file."""
    out = bytearray()
    for i in range(0, len(data), 32):
        k = hmac.new(key, i.to_bytes(8, "big"), hashlib.sha256).digest()
        out += bytes(a ^ b for a, b in zip(data[i:i + 32], k))
    return bytes(out)

def clean(code):
    c = re.sub(r"[^A-Z0-9]", "", code.upper())
    return c[4:] if c.startswith("JEPO") and len(c) == 12 else c

def main():
    if len(sys.argv) != 2: sys.exit("Use it like this: python3 unlock.py JEPO-XXXX-XXXX")
    book = json.load(open("codes.json"))
    d = hashlib.pbkdf2_hmac("sha256", clean(sys.argv[1]).encode(), bytes.fromhex(book["salt"]), book["rounds"], 48)
    lock = book["locks"].get(d[:16].hex())
    if not lock: sys.exit("This code isn't valid. Check it letter by letter, or ask the seller.")
    key = bytes(a ^ b for a, b in zip(bytes.fromhex(lock), d[16:48]))
    blob = open("jepopot.pack", "rb").read()
    if not hmac.compare_digest(blob[:32], hmac.new(key, blob[32:], hashlib.sha256).digest()): sys.exit("The package is damaged or not complete. Download it again.")
    z = zipfile.ZipFile(io.BytesIO(stream(key, blob[32:])))
    if any(n.startswith("/") or ".." in n for n in z.namelist()): sys.exit("The package has a wrong file name in it.")
    z.extractall("jepopot")
    print("Unlocked. Next: read jepopot/app/guide/setup.md and follow it, starting with step 1.")
    for n in sorted(z.namelist()): print("  jepopot/" + n)

if __name__ == "__main__": main()
