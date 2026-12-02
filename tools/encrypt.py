"""Локальный инструмент: plain.json -> content/days.enc.json (шифртекст, его можно хранить в публичном репо).
Запуск: ADVENT_KEY=<hex> python tools/encrypt.py /путь/к/plain.json"""
import base64, hashlib, hmac, json, os, sys
from urllib.parse import urlparse
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
ALLOWED = {"vk.com", "vkvideo.ru", "www.youtube.com", "rutube.ru"}
def day_key(master, n): return hmac.new(master, f"advent-2026-day-{n:02d}".encode(), hashlib.sha256).digest()
def main():
    master = bytes.fromhex(os.environ["ADVENT_KEY"].strip()); assert len(master) == 32
    days = json.load(open(sys.argv[1], encoding="utf-8")); assert [d["day"] for d in days] == list(range(1, 32))
    out = []
    for d in days:
        for k in ("emoji", "title", "when", "text", "wish", "source"): assert d.get(k), (d["day"], k)
        assert d["source"].startswith("https://")
        m = d.get("media")
        if m: assert urlparse(m["url"]).hostname in ALLOWED and m["ratio"] in ("v", "h"), d["day"]
        nonce = os.urandom(12)
        ct = AESGCM(day_key(master, d["day"])).encrypt(nonce, json.dumps(d, ensure_ascii=False).encode(), str(d["day"]).encode())
        out.append({"day": d["day"], "nonce": base64.b64encode(nonce).decode(), "ct": base64.b64encode(ct).decode()})
    json.dump(out, open(os.path.join(os.path.dirname(__file__), "..", "content", "days.enc.json"), "w"), indent=1)
    print("ok", len(out))
main()
