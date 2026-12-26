#!/usr/bin/env python3
"""Seal / open spoiler envelopes: UTF-8 text -> zlib -> base64, with a SHA-256 check.

This hides spoilers from a casual reader. It is not encryption.
  seal.py seal OUT < text      seal.py open FILE
"""
import base64, hashlib, re, sys, textwrap, zlib

BEGIN, END = "-----BEGIN SEALED-----", "-----END SEALED-----"

def seal(text):
    raw = text.encode("utf-8")
    body = "\n".join(textwrap.wrap(base64.b64encode(zlib.compress(raw, 9)).decode(), 76))
    return f"{BEGIN}\nsha256:{hashlib.sha256(raw).hexdigest()}\n{body}\n{END}\n"

def unseal(blob):
    m = re.search(re.escape(BEGIN) + r"\s*sha256:([0-9a-fA-F]{64})\s+(.*?)" + re.escape(END), blob, re.S)
    if not m:
        raise SystemExit("no sealed block found")
    raw = zlib.decompress(base64.b64decode("".join(m[2].split())))
    if hashlib.sha256(raw).hexdigest() != m[1].lower():
        raise SystemExit("checksum mismatch: the envelope was altered")
    return raw.decode("utf-8")

if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("seal", "open"):
        raise SystemExit(__doc__)
    if sys.argv[1] == "seal":
        open(sys.argv[2], "w", encoding="utf-8").write(seal(sys.stdin.read()))
    else:
        print(unseal(open(sys.argv[2], encoding="utf-8").read()))
