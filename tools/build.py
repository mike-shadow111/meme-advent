"""Запускается в GitHub Actions. Расшифровывает ТОЛЬКО окошки, которые уже открыты по московскому времени,
и собирает dist/. Будущие окошки в dist не попадают вообще: на сайте их просто нет."""
import base64, hashlib, hmac, json, os, shutil, sys, datetime as dt
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
ROOT = Path(__file__).resolve().parent.parent
MSK = dt.timezone(dt.timedelta(hours=3))  # в России нет перехода на летнее время
def day_key(master, n): return hmac.new(master, f"advent-2026-day-{n:02d}".encode(), hashlib.sha256).digest()
def main():
    now = dt.datetime.fromisoformat(os.environ["ADVENT_NOW"]).astimezone(MSK) if os.environ.get("ADVENT_NOW") else dt.datetime.now(MSK)
    master = bytes.fromhex(os.environ["ADVENT_KEY"].strip())
    if now < dt.datetime(2026, 12, 1, tzinfo=MSK): n = 0
    elif now.year == 2026: n = now.day
    else: n = 31
    nxt = None if n >= 31 else int(dt.datetime(2026, 12, n + 1, tzinfo=MSK).timestamp() * 1000)
    dist = ROOT / "dist"; shutil.rmtree(dist, ignore_errors=True); (dist / "days").mkdir(parents=True)
    enc = {e["day"]: e for e in json.load(open(ROOT / "content" / "days.enc.json"))}
    for i in range(1, n + 1):
        e = enc[i]
        plain = AESGCM(day_key(master, i)).decrypt(base64.b64decode(e["nonce"]), base64.b64decode(e["ct"]), str(i).encode())
        (dist / "days" / f"{i:02d}.json").write_bytes(plain)
    json.dump({"open": n, "next": nxt, "now": int(now.timestamp() * 1000)}, open(dist / "state.json", "w"))
    shutil.copy(ROOT / "src" / "index.html", dist / "index.html"); (dist / ".nojekyll").touch()
    print(f"built: {n} windows open at {now.isoformat()}")
main()
