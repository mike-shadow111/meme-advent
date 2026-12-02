const crypto = require('crypto');
const enc = require('../content/days.enc.json');
const MSK = 3 * 3600 * 1000; // в России нет перехода на летнее время
const ms = d => Date.UTC(2026, 11, d) - MSK; // N декабря 00:00 по Москве
function now() { return process.env.ADVENT_NOW ? Date.parse(process.env.ADVENT_NOW) : Date.now(); }
function openCount(t = now()) {
  let n = 0; for (let d = 1; d <= 31; d++) if (t >= ms(d)) n = d; return n;
}
function decrypt(d) {
  const master = Buffer.from(process.env.ADVENT_KEY.trim(), 'hex');
  const key = crypto.createHmac('sha256', master).update(`advent-2026-day-${String(d).padStart(2, '0')}`).digest();
  const e = enc.find(x => x.day === d), ct = Buffer.from(e.ct, 'base64');
  const c = crypto.createDecipheriv('aes-256-gcm', key, Buffer.from(e.nonce, 'base64'));
  c.setAAD(Buffer.from(String(d))); c.setAuthTag(ct.subarray(ct.length - 16));
  return Buffer.concat([c.update(ct.subarray(0, ct.length - 16)), c.final()]).toString('utf8');
}
module.exports = { now, openCount, decrypt, next: n => (n >= 31 ? null : ms(n + 1)) };
