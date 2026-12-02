const L = require('./_lib');
module.exports = (req, res) => {
  const t = L.now(), n = L.openCount(t);
  res.setHeader('Cache-Control', 'no-store');
  res.status(200).json({ open: n, next: L.next(n), now: t, ready: !!process.env.ADVENT_KEY });
};
