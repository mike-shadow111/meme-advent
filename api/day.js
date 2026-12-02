const L = require('./_lib');
// Содержимое расшифровывается только если московская полночь этого дня уже наступила.
module.exports = (req, res) => {
  const d = Number(req.query.d);
  res.setHeader('Cache-Control', 'no-store');
  if (!Number.isInteger(d) || d < 1 || d > 31 || d > L.openCount()) return res.status(404).json({ error: 'not yet' });
  if (!process.env.ADVENT_KEY) return res.status(500).json({ error: 'ADVENT_KEY is not set' });
  try { res.setHeader('Content-Type', 'application/json; charset=utf-8'); res.status(200).send(L.decrypt(d)); }
  catch (e) { res.status(500).json({ error: 'decrypt failed: wrong ADVENT_KEY?' }); }
};
