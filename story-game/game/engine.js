// 물결섬 engine. Story data is base64 JSON in assets/story.js so that nobody
// reads spoilers by accident; edit it through tools/build_story.py.
{
const $ = i => document.getElementById(i), stage = $('stage'), cv = $('cv'), g = cv.getContext('2d');
const D = JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(window.STORY), c => c.charCodeAt(0))));
const KEY = 'mulgyeol-save-1', calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const fresh = () => ({ scene: D.start.scene, x: D.start.x, y: D.start.y, dir: 0, flip: 0, f: {}, v: {}, clues: [], obj: '', puzzle: '', pet: null, log: [] });
let s = fresh(), saved = null, mode = 'title', near = null, tm = 0, cam = null;
let vx = 0, vy = 0, walk = 0, hist = [], turned = false, Z = 1, saveAt = 0;
let pet = { x: 0, y: 0, dir: 0, flip: 0, walk: 0 }, shy = {};
try { const o = JSON.parse(localStorage.getItem(KEY)); if (o && D.scenes[o.scene]) saved = { ...fresh(), ...o } } catch {}
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(s)) } catch {} };

// ---- conditions: "flag & !flag & var>=2"
const test = c => !c || c.split('&').every(p => {
  p = p.trim(); const m = p.match(/^(\w+)\s*(>=|<)\s*(-?\d+)$/);
  if (m) { const v = s.v[m[1]] || 0; return m[2] === '<' ? v < +m[3] : v >= +m[3] }
  return p[0] === '!' ? !s.f[p.slice(1)] : !!s.f[p] });

// ---- geometry
const inside = (p, x, y) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) { const [a, b] = p[i], [d, e] = p[j]; if (b > y !== e > y && x < (d - a) * (y - b) / (e - b) + a) c = !c } return c };
const S = () => D.scenes[s.scene];
const free = (x, y) => S().walk.some(p => inside(p, x, y)) && !(S().block || []).some(b => x > b[0] && y > b[1] && x < b[2] && y < b[3]);

// ---- images
const IM = {};
const load = n => new Promise((ok, no) => { const i = new Image; i.onload = () => { IM[n] = i; ok() }; i.onerror = () => no(n); i.src = 'assets/' + n + '.png' });

function size() {
  const w = innerWidth, h = innerHeight; turned = h > w; const VW = turned ? h : w, VH = turned ? w : h;
  stage.style.width = VW + 'px'; stage.style.height = VH + 'px'; stage.className = turned ? 'turn' : '';
  stage.style.transform = turned ? `translateX(${w}px) rotate(90deg)` : '';
  const d = Math.min(3, devicePixelRatio || 1); cv.width = Math.round(VW * d); cv.height = Math.round(VH * d);
  Z = Math.max(cv.width / 1846, cv.height / 852) * 1.3; cam = null }
addEventListener('resize', size);
const pt = e => turned ? [e.clientY, innerWidth - e.clientX] : [e.clientX, e.clientY];

// ---- sound (all synthesised)
let ac = null, muted = false, master = null, music = null;
try { muted = localStorage.getItem(KEY + '-mute') === '1' } catch {}
// iPhone: Web Audio obeys the silent switch and may start suspended. A looping silent <audio>
// element moves the page to media playback, and every touch retries until sound is running.
let hush = null;
function unlock() {
  if (!hush) { const n = 8000, b = new DataView(new ArrayBuffer(44 + n * 2)), w = (o, t) => [...t].forEach((c, i) => b.setUint8(o + i, c.charCodeAt(0)));
    w(0, 'RIFF'); b.setUint32(4, 36 + n * 2, true); w(8, 'WAVEfmt '); b.setUint32(16, 16, true); b.setUint16(20, 1, true); b.setUint16(22, 1, true); b.setUint32(24, n, true); b.setUint32(28, n * 2, true); b.setUint16(32, 2, true); b.setUint16(34, 16, true); w(36, 'data'); b.setUint32(40, n * 2, true);
    hush = new Audio(URL.createObjectURL(new Blob([b.buffer], { type: 'audio/wav' }))); hush.loop = true; hush.setAttribute('playsinline', '') }
  if (hush.paused) hush.play().catch(() => {});
  if (ac && ac.state !== 'running') ac.resume().catch(() => {}) }
for (const t of ['touchend', 'pointerup', 'click', 'keydown']) addEventListener(t, e => { if (e.target.id !== 'mute' && mode !== 'title' && !muted) { audio(); unlock() } }, true);
function audio() {
  if (ac) { if (ac.state !== 'running') ac.resume().catch(() => {}); return }
  try {
    try { if (navigator.audioSession) navigator.audioSession.type = 'playback' } catch {} // iPhone: play even with the silent switch on
    ac = new (window.AudioContext || window.webkitAudioContext)(); master = ac.createGain(); master.gain.value = muted ? 0 : 1; const lim = ac.createDynamicsCompressor(); master.connect(lim).connect(ac.destination); music = ac.createGain(); music.gain.value = .85; music.connect(master);
    const n = ac.createBuffer(1, ac.sampleRate * 4, ac.sampleRate), a = n.getChannelData(0); let l = 0; for (let i = 0; i < a.length; i++) { l = l * .97 + (Math.random() * 2 - 1) * .03; a[i] = l * 6 }
    const src = ac.createBufferSource(); src.buffer = n; src.loop = true; const f = ac.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 500;
    const w = ac.createGain(); w.gain.value = .05; const lfo = ac.createOscillator(), lg = ac.createGain(); lfo.frequency.value = .11; lg.gain.value = .035; lfo.connect(lg).connect(w.gain); lfo.start(); src.connect(f).connect(w).connect(master); src.start(); ac.resume().catch(() => {}); ac.onstatechange = label } catch { ac = null } }
function note(fr, t = 0, len = .25, vol = .05, type = 'triangle') { if (!ac) return; const o = ac.createOscillator(), a = ac.createGain(), T = ac.currentTime + t; o.type = type; o.frequency.value = fr; a.gain.setValueAtTime(0, T); a.gain.linearRampToValueAtTime(vol, T + .01); a.gain.exponentialRampToValueAtTime(.0001, T + len); o.connect(a).connect(master); o.start(T); o.stop(T + len + .05) }
const SFX = { blip: () => note(520, 0, .05, .018), clue: () => [659, 784, 988].forEach((f, i) => note(f, i * .09, .5)), echo: () => [440, 554, 659, 880].forEach((f, i) => note(f, i * .16, 1.4, .045, 'sine')),
  knock: () => [0, .18, .36].forEach(t => note(110, t, .1, .16, 'sine')), low: () => [98, 92].forEach((f, i) => note(f, i * .5, 1.8, .1, 'sine')), crack: () => [2100, 2900, 1700].forEach((f, i) => note(f, i * .04, .16, .04, 'square')), no: () => note(180, 0, .3, .06) };
// Background music follows the scene; an open question in the notebook gets its own track.
const track = () => mode === 'title' && !s.f.began ? 'warm' : s.puzzle ? 'think' : S().mood || 'warm';
setInterval(() => { if (ac && ac.state === 'running' && !document.hidden) Score.tick(ac, music, track()) }, 150);
const label = () => $('mute').textContent = muted ? '소리 꺼짐' : ac && ac.state !== 'running' ? '소리 켜기' : '소리 켜짐';
$('mute').onclick = () => { if (!muted && (!ac || ac.state !== 'running')) { audio(); unlock(); setTimeout(() => { label(); if (ac?.state === 'running') SFX.clue(); else toast('소리를 켜지 못했어요 (' + (ac ? ac.state : '지원 안 됨') + ')') }, 400); return }
  muted = !muted; if (!muted) { audio(); unlock(); setTimeout(SFX.clue, 150) } if (master) master.gain.value = muted ? 0 : 1; label(); try { localStorage.setItem(KEY + '-mute', muted ? '1' : '0') } catch {} }; label();

// ---- input
let sid = null, sx = 0, sy = 0; const stick = $('stick'), knob = stick.firstElementChild;
cv.addEventListener('pointerdown', e => { const [x, y] = pt(e); if (mode !== 'walk' || sid !== null || x > cv.clientWidth * .62) return; sid = e.pointerId; sx = x; sy = y; cv.setPointerCapture(sid); stick.hidden = false; stick.style.left = x + 'px'; stick.style.top = y + 'px'; knob.style.transform = '' });
cv.addEventListener('pointermove', e => { if (e.pointerId !== sid) return; const [x, y] = pt(e); let a = x - sx, b = y - sy; const l = Math.hypot(a, b), m = Math.min(l, 46); if (l) { a *= m / l; b *= m / l } knob.style.transform = `translate(${a}px,${b}px)`; vx = m < 8 ? 0 : a / 46; vy = m < 8 ? 0 : b / 46 });
const drop = () => { sid = null; vx = vy = 0; stick.hidden = true };
for (const t of ['pointerup', 'pointercancel', 'lostpointercapture']) cv.addEventListener(t, e => e.pointerId === sid && drop());
const keys = new Set;
addEventListener('keydown', e => { const k = e.key.length === 1 ? e.key.toLowerCase() : e.key; keys.add(k); if (k.startsWith('Arrow')) e.preventDefault(); if (k === 'Escape' && mode === 'book') shut(); if ((k === ' ' || k === 'Enter') && !e.repeat && e.target.tagName !== 'BUTTON') { e.preventDefault(); if (!$('card').hidden) $('card').click(); else if (mode === 'talk') tap(); else if (mode === 'walk') act() } });
addEventListener('keyup', e => keys.delete(e.key.length === 1 ? e.key.toLowerCase() : e.key)); addEventListener('blur', () => { keys.clear(); drop() });
document.addEventListener('visibilitychange', () => { if (document.hidden) { if (mode === 'walk') save(); hush?.pause(); ac?.suspend?.().catch(() => {}) } else if (!muted) { ac?.resume?.().catch(() => {}); hush?.play().catch(() => {}) } });

let toastT = 0;
function toast(t) { const e = $('toast'); e.textContent = t; e.hidden = false; clearTimeout(toastT); toastT = setTimeout(() => e.hidden = true, 2600) }
function hud() { const on = mode === 'walk'; $('act').hidden = !on; $('bar').hidden = !on; $('obj').hidden = !on || !s.obj; $('obj').textContent = s.obj; $('note').className = s.puzzle ? 'new' : ''; $('note').textContent = s.puzzle ? '수첩 !' : '수첩' }

// ---- script runner
let list = null, at = 0, typing = null, full = '';
function run(node) { if (!D.nodes[node]) throw Error('node ' + node); list = D.nodes[node]; at = 0; mode = 'talk'; drop(); hud(); advance() }
function finish() { list = null; $('talk').hidden = true; mode = 'walk'; hud(); save(); auto() }
function auto() { if (mode !== 'walk') return; const a = (S().auto || []).find(a => test(a.if)); if (a) run(a.node) }
function advance() {
  while (list) {
    const c = list[at++]; if (!c) return finish();
    switch (c[0]) {
      case 'say': return speak(c[1], c[2], c[3]);
      case 'set': s.f[c[1]] = 1; break;
      case 'unset': delete s.f[c[1]]; break;
      case 'add': s.v[c[1]] = (s.v[c[1]] || 0) + c[2]; break;
      case 'if': if (test(c[1])) { list = D.nodes[c[2]]; at = 0 } break;
      case 'jump': list = D.nodes[c[1]]; at = 0; break;
      case 'obj': s.obj = c[1]; break;
      case 'sfx': SFX[c[1]]?.(); break;
      case 'puzzle': s.puzzle = c[1]; SFX.low(); toast('수첩을 열어 단서 두 개를 맞대어 보세요'); break;
      case 'solved': s.puzzle = ''; break;
      case 'clue': if (!s.clues.includes(c[1])) { s.clues.push(c[1]); SFX.clue(); toast('단서: ' + D.clues[c[1]][0]) } break;
      case 'pet': s.pet = c[1] || null; pet.x = s.x - 60; pet.y = s.y; if (!free(pet.x, pet.y)) pet.x = s.x; hist = []; break;
      case 'choice': return choose(c[1].filter(o => test(o[2])));
      case 'card': return card(c[1], c[2]);
      case 'go': return go(c);
      case 'end': save(); return card('이어서 계속', D.end, () => { list = null; $('talk').hidden = true; mode = 'title'; saved = structuredClone(s); titleUI(); hud() });
    } } }
function go(c) {
  $('talk').hidden = true; const F = $('fade'); F.style.opacity = 1; mode = 'busy';
  setTimeout(() => { s.scene = c[1]; s.x = c[2]; s.y = c[3]; s.dir = c[4] ?? 0; s.flip = c[5] ?? 0; cam = null; hist = []; shy = {}; pet.x = s.x - 55; pet.y = s.y; if (!free(pet.x, pet.y)) { pet.x = s.x + 55; if (!free(pet.x, pet.y)) pet.x = s.x } F.style.opacity = 0; mode = 'talk'; advance() }, 380) }
function card(a, b, done) { $('talk').hidden = true; const e = $('card'); e.firstElementChild.textContent = a; e.lastElementChild.textContent = b || ''; e.hidden = false; mode = 'busy'; SFX.low(); const t0 = performance.now(); e.onclick = () => { if (performance.now() - t0 < 500) return; e.hidden = true; e.onclick = null; mode = 'talk'; done ? done() : advance() } }
function speak(who, text, ex) {
  $('talk').hidden = false; $('name').textContent = who; const box = $('box'), has = portrait(who, ex); box.className = has ? 'busy' : 'wide busy';
  full = text; let n = 0; clearInterval(typing); s.log.push([who, text]); if (s.log.length > 80) s.log.shift();
  const show = () => { clearInterval(typing); typing = null; $('line').textContent = full; box.classList.remove('busy') };
  if (calm) return show(); $('line').textContent = '';
  typing = setInterval(() => { n += 1; $('line').textContent = full.slice(0, n); if (n % 3 === 1) SFX.blip(); if (n >= full.length) show() }, 26) }
function tap() { if ($('picks').childElementCount) return; if (typing) { clearInterval(typing); typing = null; $('line').textContent = full; $('box').classList.remove('busy'); return } if (mode === 'talk' && list) advance() }
$('talk').addEventListener('click', tap);
function choose(o) { $('talk').hidden = false; $('picks').replaceChildren(...o.map(([t, n]) => { const b = document.createElement('button'); b.textContent = t; b.onclick = e => { e.stopPropagation(); if (typing) tap0(); $('picks').replaceChildren(); s.log.push(['선택', t]); list = D.nodes[n]; at = 0; advance() }; return b })) }
const tap0 = () => { clearInterval(typing); typing = null };
function portrait(who, ex) {
  const p = D.cast[who], c = $('face'), k = c.getContext('2d'); c.hidden = !p; if (!p) return false; k.clearRect(0, 0, 110, 110); k.imageSmoothingEnabled = false;
  const n = p.face && ((ex && p.face[ex]) || p.face._); if (n && IM[n]) k.drawImage(IM[n], 0, 0, 110, 110);
  else if (p.pet) k.drawImage(IM[p.sprite], 0, 0, 44, 38, 0, 15, 110, 95); else k.drawImage(IM[p.sprite], 1, 0, 54, 54, 0, 2, 108, 108); return true }

// ---- notebook
let sel = [];
function book() { if (mode !== 'walk') return; mode = 'book'; drop(); sel = []; $('book').hidden = false; $('bt').textContent = '수첩'; $('log').hidden = false; hud(); cards() }
function cards() {
  const P = s.puzzle && D.puzzles[s.puzzle]; $('q').textContent = P ? P.q : '지금은 맞대어 볼 의문이 없다.'; $('link').hidden = !P; $('link').disabled = sel.length !== 2;
  const top = $('list').scrollTop;
  $('list').replaceChildren(...(s.clues.length ? s.clues.slice().reverse().map(id => { const b = document.createElement('button'), h = document.createElement('b'); h.textContent = D.clues[id][0]; b.append(h, D.clues[id][1]); if (sel.includes(id)) b.className = 'sel'; b.setAttribute('aria-pressed', sel.includes(id)); b.onclick = () => { if (!P) return; sel = sel.includes(id) ? sel.filter(i => i !== id) : [...sel, id].slice(-2); cards() }; return b }) : [Object.assign(document.createElement('p'), { textContent: '아직 적은 것이 없다.' })])); $('list').scrollTop = top }
function shut() { $('book').hidden = true; mode = 'walk'; hud() }
$('note').onclick = book; $('close').onclick = shut;
$('log').onclick = () => { $('bt').textContent = '지난 대화'; $('log').hidden = true; $('link').hidden = true; $('q').textContent = ''; $('list').replaceChildren(...s.log.map(([w, t]) => Object.assign(document.createElement('p'), { textContent: (w ? w + ': ' : '') + t }))); $('list').scrollTop = 1e6 };
$('link').onclick = () => { if (sel.length === 2) link(...sel) };
function link(a, b) { const P = D.puzzles[s.puzzle], n = P.pairs[[a, b].sort().join('+')] || P.wrong; $('book').hidden = true; if (n === P.wrong) SFX.no(); run(n) }

function act() { if (mode === 'walk' && near) { const n = near; if (n.npc) { n.face = [s.x > n.x ? 1 : 0] } run(n.node) } }
$('act').onclick = act;

// ---- title
let armed = false;
function titleUI() { $('title').hidden = false; $('go').disabled = false; $('go').textContent = saved ? '이어하기' : '시작하기'; $('fresh').hidden = !saved; $('fresh').textContent = '처음부터'; armed = false }
function begin(o) { audio(); unlock(); s = o; $('title').hidden = true; cam = null; if (!free(s.x, s.y) && S().safe) [s.x, s.y] = S().safe; pet.x = s.x - 55; pet.y = s.y; if (!free(pet.x, pet.y)) pet.x = s.x; hist = []; shy = {}; mode = 'walk'; hud(); auto() }
$('go').onclick = () => begin(saved ? structuredClone(saved) : fresh());
$('fresh').onclick = () => { if (!armed) { armed = true; $('fresh').textContent = '정말 처음부터?'; return } saved = null; begin(fresh()) };

// ---- world step
const actors = () => (S().npcs || []).filter(n => test(n.if));
function step(dt) {
  tm += dt; let x = vx, y = vy; const k = (...a) => a.some(i => keys.has(i)) ? 1 : 0;
  x += k('ArrowRight', 'd') - k('ArrowLeft', 'a'); y += k('ArrowDown', 's') - k('ArrowUp', 'w'); let l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; l = 1 } if (keys.has('Shift')) { x *= .45; y *= .45; l *= .45 }
  if (mode === 'walk' && l > .05) {
    const v = .24 * dt, nx = s.x + x * v, ny = s.y + y * v * .8, ox = s.x, oy = s.y;
    if (free(nx, ny)) { s.x = nx; s.y = ny } else if (Math.abs(x) > .3 && free(nx, s.y)) s.x = nx; else if (Math.abs(y) > .3 && free(s.x, ny)) s.y = ny;
    else for (const a of [.6, -.6, 1.1, -1.1]) { const c = Math.cos(a), n = Math.sin(a), px = s.x + (x * c - y * n) * v * .7, py = s.y + (x * n + y * c) * v * .6; if (free(px, py)) { s.x = px; s.y = py; break } }
    if (Math.abs(x) > Math.abs(y) * .9) { s.dir = 2; s.flip = x > 0 ? 1 : 0 } else s.dir = y > 0 ? 0 : 1;
    if (Math.hypot(s.x - ox, s.y - oy) > .1) { walk += dt * Math.max(.5, l); const h = hist.at(-1); if (!h || Math.hypot(h[0] - s.x, h[1] - s.y) > 4) hist.push([s.x, s.y]); if (hist.length > 400) hist.shift() } else walk = 0
  } else walk = 0;
  let moving = false;
  if (s.pet && hist.length > 18) { const T = hist[0], a = T[0] - pet.x, b = T[1] - pet.y, d = Math.hypot(a, b), v = (hist.length > 36 ? .36 : .25) * dt; if (d <= v + 4) { pet.x = T[0]; pet.y = T[1]; hist.shift() } else { pet.x += a / d * v; pet.y += b / d * v } moving = true; if (Math.abs(a) > Math.abs(b) * .8) { pet.dir = 2; pet.flip = a > 0 ? 1 : 0 } else if (d > 1) pet.dir = b > 0 ? 0 : 1 }
  pet.walk = moving ? pet.walk + dt : 0; if (!moving) pet.dir = 0;
  near = null; let bd = 1e9;
  if (mode === 'walk') {
    for (const n of actors()) { let X = n.x, Y = n.y;
      if (n.shy) { const q = shy[n.id] ??= { i: 0, x: n.shy[0][0], y: n.shy[0][1], fear: 0, ran: 0 }, t = n.shy[q.i]; const a = t[0] - q.x, b = t[1] - q.y, d = Math.hypot(a, b); if (d > 3) { const v = Math.min(d, .5 * dt); q.x += a / d * v; q.y += b / d * v } else if (q.ran < 2 && !test(n.calm)) { // only running towards it, for a moment, scares it; after two escapes it is worn out
          const ex = q.x - s.x, ey = q.y - s.y, away = Math.hypot(ex, ey * 1.2), scare = walk && l > .85 && away >= 120 && away < 250 && ex * x + ey * y > 0;
          q.fear = Math.max(0, Math.min(1, q.fear + (away < 120 ? -1 : scare ? dt / 330 : -dt / 700)));
          if (q.fear >= 1) { q.fear = 0; q.ran++; q.i = (q.i + 1) % n.shy.length; toast(q.ran < 2 ? n.hint : '지쳐서 더는 도망가지 못하는 것 같다. 다가가 보자') } }
        X = q.x; Y = q.y; if (d > 3) continue }
      const d = Math.hypot(X - s.x, (Y - s.y) * 1.2); const pull = n.shy && !test(n.calm) ? 100 : 30; if (n.node && d < 120 && d - pull < bd) { bd = d - pull; near = { x: X, y: Y, n: n.n || n.id, node: n.node, npc: 1, h: n.h || 190, lab: '대화' } } }
    for (const t of S().things || []) { if (!test(t.if)) continue; const d = Math.hypot(t.x - s.x, (t.y - s.y) * 1.2); if (d < (t.r || 85) && d < bd) { bd = d; near = { ...t, h: 105, lab: t.lab || '조사' } } }
    if ((saveAt += dt) > 2500) { saveAt = 0; save() } }
  const b = $('act'), lab = near ? near.lab : '조사'; b.className = near ? 'on' : ''; if (b.textContent !== lab) b.textContent = lab }

// ---- drawing
const shadow = (x, y, r) => { g.fillStyle = '#1d1a3a55'; g.beginPath(); g.ellipse(x, y, r, r * .28, 0, 0, 7); g.fill() };
function sprite(im, fx, fy, w, h, x, y, k, flip) { g.save(); g.translate(Math.round(x), Math.round(y)); if (flip) g.scale(-1, 1); g.drawImage(im, fx, fy, w, h, -w * k / 2, -h * k, w * k, h * k); g.restore() }
const person = (n, x, y, dir, flip, c) => { shadow(x, y - 3, 32); sprite(IM[n], c * 56, dir * 100, 56, 100, x, y, 2, dir === 2 && flip) };
const critter = (n, x, y, dir, flip, hop) => { shadow(x, y - 2, 34); sprite(IM[n], dir * 44, 0, 44, IM[n].height, x, y - hop, 2, dir === 2 && flip) };
function draw(dt) {
  const front = mode === 'title' && !saved, C = front ? { ...D.scenes.harbor_eve, hide: 1, look: [860, 560] } : S(), bg = IM[C.bg], W = bg.width * (C.scale || 1), H = bg.height * (C.scale || 1), vw = cv.width / Z, vh = cv.height / Z, k = C.scale || 1, lift = mode === 'talk' ? 80 : 0;
  const fx = C.hide ? C.look[0] : s.x, fy = C.hide ? C.look[1] : s.y, cx = W < vw ? (W - vw) / 2 : Math.max(0, Math.min(W - vw, fx - vw / 2)), cy = H < vh ? (H - vh) / 2 : Math.max(0, Math.min(H - vh + (lift ? 60 : 0), fy - 90 + lift - vh / 2));
  if (!cam) cam = [cx, cy]; const e = 1 - Math.exp(-dt / 160); cam[0] += (cx - cam[0]) * e; cam[1] += (cy - cam[1]) * e;
  g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = C.void || '#14122b'; g.fillRect(0, 0, cv.width, cv.height);
  g.setTransform(Z, 0, 0, Z, -cam[0] * Z, -cam[1] * Z); g.imageSmoothingEnabled = false; g.drawImage(bg, 0, 0, W, H);
  if (C.sea && !calm) for (let i = 0; i < 46; i++) { const a = Math.sin(tm / 900 + i * 2.4); if (a < .1) continue; const [x0, y0, x1, y1] = C.sea; g.globalAlpha = a * .6; g.fillStyle = i % 3 ? '#3f8f97' : (C.glint || '#ffb469'); g.fillRect(x0 + (i * 367) % (x1 - x0) + Math.sin(tm / 1500 + i) * 8, y0 + (i * 53) % (y1 - y0), 16 + i % 4 * 8, 4) }
  g.globalAlpha = 1;
  const L = (C.front || []).map(f => [f[4], () => g.drawImage(bg, f[0] / k, f[1] / k, f[2] / k, f[3] / k, f[0], f[1], f[2], f[3])]);
  if (!C.hide) L.push([s.y, () => person('haru', s.x, s.y, s.dir, s.flip, walk ? [1, 2, 3, 0][Math.floor(walk / 130) % 4] : 0)]);
  if (s.pet && !C.hide) L.push([pet.y, () => critter(s.pet, pet.x, pet.y, pet.dir, pet.flip, pet.walk ? Math.abs(Math.sin(pet.walk / 110)) * 9 : calm ? 0 : Math.sin(tm / 500) * 1.5 + 1.5)]);
  for (const n of front ? [] : actors()) { const q = n.shy && shy[n.id], X = q ? q.x : n.x, Y = q ? q.y : n.y; L.push([Y, () => n.pet ? critter(n.sprite, X, Y, n.dir || 0, n.flip, calm ? 0 : Math.abs(Math.sin(tm / 420 + X)) * 5) : person(n.sprite, X, Y, n.dir ?? 0, n.flip, 0)]) }
  L.sort((a, b) => a[0] - b[0]).forEach(a => a[1]());
  if (C.tint) { g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'multiply'; g.fillStyle = C.tint; g.fillRect(0, 0, cv.width, cv.height); g.globalCompositeOperation = 'lighter'; g.setTransform(Z, 0, 0, Z, -cam[0] * Z, -cam[1] * Z);
    for (const [x, y, r, col] of C.lights || []) { const R = r * (calm ? 1 : 1 + Math.sin(tm / 700 + x) * .04), q = g.createRadialGradient(x, y, 0, x, y, R); q.addColorStop(0, col || '#ff9a4466'); q.addColorStop(1, '#00000000'); g.fillStyle = q; g.fillRect(x - R, y - R, R * 2, R * 2) } g.globalCompositeOperation = 'source-over' }
  if (C.mem) { g.setTransform(1, 0, 0, 1, 0, 0); const q = g.createRadialGradient(cv.width / 2, cv.height / 2, cv.height * .3, cv.width / 2, cv.height / 2, cv.width * .6); q.addColorStop(0, '#c9e6ff10'); q.addColorStop(1, '#e8f3ffd0'); g.fillStyle = q; g.fillRect(0, 0, cv.width, cv.height); g.setTransform(Z, 0, 0, Z, -cam[0] * Z, -cam[1] * Z) }
  if (mode === 'walk') for (const n of actors()) { const q = n.shy && shy[n.id]; if (!q || !q.fear) continue; // fear gauge
    g.fillStyle = '#1d1a3a'; g.fillRect(q.x - 44, q.y - 150, 88, 16); g.fillStyle = q.fear > .6 ? '#f4754e' : '#ffd070'; g.fillRect(q.x - 40, q.y - 146, 80 * q.fear, 8) }
  if (mode === 'walk' && near) { const y = near.y - near.h - (calm ? 0 : Math.abs(Math.sin(tm / 300)) * 6); g.font = '26px Jua,sans-serif'; const w = g.measureText(near.n).width + 26; g.fillStyle = '#1d1a3a'; g.fillRect(near.x - w / 2, y - 20, w, 40); g.beginPath(); g.moveTo(near.x - 9, y + 19); g.lineTo(near.x + 9, y + 19); g.lineTo(near.x, y + 31); g.fill(); g.fillStyle = '#ffe9c4'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(near.n, near.x, y + 1) } }
let last = 0; const loop = t => { const dt = Math.min(50, t - last || 16); last = t; step(dt); draw(dt); requestAnimationFrame(loop) };
size();
Promise.all(D.images.map(load)).then(() => { titleUI(); requestAnimationFrame(loop) }).catch(n => { $('go').textContent = '그림을 못 불러왔어요. 새로고침해 주세요' });
window.claude?.hot?.snapshot(() => { if (mode === 'walk') save(); return {} });
window.game = { D, shyAt: id => shy[id], get s() { return s }, get mode() { return mode }, get near() { return near }, free, step, test, run, link, actors, tap, S };
}
