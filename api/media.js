const fs = require('fs'), path = require('path'), crypto = require('crypto');
const L = require('./_lib');
// Расшифровывает картинку или видео дня, только когда этот день уже открыт (как и /api/day).
module.exports = (req, res) => {
  const d = Number(req.query.d);
  res.setHeader('Cache-Control', 'no-store');
  if (!Number.isInteger(d) || d < 1 || d > 31 || d > L.openCount()) return res.status(404).end();
  try {
    const mime = JSON.parse(L.decrypt(d)).media?.mime;
    const file = path.join(__dirname, '..', 'content', 'media', String(d).padStart(2, '0') + '.bin');
    if (!mime || !fs.existsSync(file)) return res.status(404).end();
    const blob = fs.readFileSync(file), master = Buffer.from(process.env.ADVENT_KEY.trim(), 'hex');
    const key = crypto.createHmac('sha256', master).update(`advent-2026-media-${String(d).padStart(2, '0')}`).digest();
    const c = crypto.createDecipheriv('aes-256-gcm', key, blob.subarray(0, 12));
    c.setAAD(Buffer.from('m' + d)); c.setAuthTag(blob.subarray(blob.length - 16));
    const raw = Buffer.concat([c.update(blob.subarray(12, blob.length - 16)), c.final()]);
    res.setHeader('Content-Type', mime); res.setHeader('Accept-Ranges', 'bytes');
    const m = /^bytes=(\d*)-(\d*)$/.exec(req.headers.range || '');
    if (m) { // Safari требует Range для видео
      const a = m[1] ? +m[1] : 0, b = m[2] ? Math.min(+m[2], raw.length - 1) : raw.length - 1;
      res.setHeader('Content-Range', `bytes ${a}-${b}/${raw.length}`); res.status(206).send(raw.subarray(a, b + 1));
    } else res.status(200).send(raw);
  } catch (e) { res.status(500).end(); }
};
