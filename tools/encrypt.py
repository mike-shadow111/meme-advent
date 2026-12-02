"""Локально: plain.json [папка_с_медиа] -> content/days.enc.json и content/media/NN.bin (всё зашифровано AES-256-GCM).
Файлы в папке медиа называются по номеру дня: 05.jpg, 12.png, 31.mp4 ... (jpg/png/webp/gif/mp4/webm, до 4 МБ).
Запуск: ADVENT_KEY=<hex> python tools/encrypt.py plain.json [media_dir]"""
import base64, hashlib, hmac, json, os, sys, glob
from urllib.parse import urlparse
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "content")
EMBED = {"www.youtube-nocookie.com", "www.youtube.com", "rutube.ru"}
MIME = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "webp": "image/webp", "gif": "image/gif", "mp4": "video/mp4", "webm": "video/webm"}
def key(master, label): return hmac.new(master, label.encode(), hashlib.sha256).digest()
def main():
    master = bytes.fromhex(os.environ["ADVENT_KEY"].strip()); assert len(master) == 32
    days = json.load(open(sys.argv[1], encoding="utf-8")); assert [d["day"] for d in days] == list(range(1, 32))
    mdir = sys.argv[2] if len(sys.argv) > 2 else None
    for f in glob.glob(os.path.join(OUT, "media", "*.bin")): os.remove(f)
    out = []; have = []
    for d in days:
        n = d["day"]
        for k in ("emoji", "title", "when", "text", "wish", "source", "art"): assert d.get(k), (n, k)
        assert d["source"].startswith("https://")
        files = glob.glob(os.path.join(mdir, f"{n:02d}.*")) if mdir else []
        if files:
            ext = files[0].rsplit(".", 1)[1].lower(); assert ext in MIME, files[0]
            raw = open(files[0], "rb").read(); assert len(raw) <= 4_000_000, f"{files[0]} больше 4 МБ"
            nonce = os.urandom(12)
            open(os.path.join(OUT, "media", f"{n:02d}.bin"), "wb").write(nonce + AESGCM(key(master, f"advent-2026-media-{n:02d}")).encrypt(nonce, raw, f"m{n}".encode()))
            d["media"] = {"kind": "file", "mime": MIME[ext]}; have.append(n)
        elif d.get("media"):
            m = d["media"]; assert m["kind"] == "embed" and urlparse(m["url"]).hostname in EMBED, n
        nonce = os.urandom(12)
        ct = AESGCM(key(master, f"advent-2026-day-{n:02d}")).encrypt(nonce, json.dumps(d, ensure_ascii=False).encode(), str(n).encode())
        out.append({"day": n, "nonce": base64.b64encode(nonce).decode(), "ct": base64.b64encode(ct).decode()})
    json.dump(out, open(os.path.join(OUT, "days.enc.json"), "w"), indent=1)
    print("ok. дней: 31, с файлами медиа:", have or "нет")
main()
