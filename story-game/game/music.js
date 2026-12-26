// Original score for 물결섬, played live with Web Audio. One waltz theme in four moods.
// Melody: [midi, beats] pairs (0 = rest). Chords: one per 3/4 bar, [bass, ...tones].
window.Score = (() => {
  const C = { G: [43, 59, 62, 67], Em: [40, 59, 64, 67], C: [48, 60, 64, 67], D: [50, 57, 62, 66], Bm: [47, 59, 62, 66], Am: [45, 60, 64, 69], B: [47, 59, 63, 66], F: [41, 60, 65, 69] };
  const theme = [74,2,71,1, 69,1,71,1,67,1, 64,2,67,1, 69,3, 74,2,76,1, 74,1,71,1,69,1, 67,2,64,1, 67,3,
    76,2,79,1, 78,1,76,1,74,1, 71,2,74,1, 76,3, 74,2,71,1, 69,1,71,1,64,1, 67,2,69,1, 67,3];
  const T = {
    warm: { bpm: 104, chords: 'G Em C D G D C G C D Bm Em G Am D G'.split(' '), mel: [...theme, 0,24, 79,3, 78,2,74,1, 76,2,72,1, 74,3, 71,2,67,1, 69,3, 67,3, 0,3], extra: 'G D C G Em D G G C D C G G D G D'.split(' '), lead: 'pluck', arp: 1, pad: .5 },
    cold: { bpm: 72, chords: 'Em C Am B Em C Am Em Em D C B Am Em B Em'.split(' '), mel: [71,2,67,1, 64,3, 69,2,72,1, 71,3, 0,12, 76,2,71,1, 69,1,66,1,69,1, 67,2,64,1, 63,3, 0,3, 64,2,67,1, 66,3, 64,3], extra: [], lead: 'soft', arp: .55, pad: 1 },
    mem: { bpm: 80, chords: 'C D Bm Em C D G G'.split(' '), mel: [76,2,79,1, 78,1,76,1,74,1, 71,2,74,1, 76,3, 74,2,71,1, 69,1,71,1,64,1, 67,2,69,1, 67,3], extra: [], lead: 'box', arp: .35, pad: .8 },
    think: { bpm: 96, chords: 'Em Em C B Em Em F B'.split(' '), mel: [0,6, 71,1,72,1,71,1, 66,3, 0,6, 72,1,71,1,69,1, 71,3], extra: [], lead: 'pluck', arp: .8, pad: .6, pulse: 1 } };
  const hz = m => 440 * 2 ** ((m - 69) / 12);
  for (const k in T) { const t = T[k]; t.bars = [...t.chords, ...t.extra]; t.notes = []; let b = 0; for (let i = 0; i < t.mel.length; i += 2) { if (t.mel[i]) t.notes.push([b, t.mel[i], t.mel[i + 1]]); b += t.mel[i + 1] } }
  function tone(ac, out, type, f, t, len, vol, atk = .01, cut) {
    const o = ac.createOscillator(), a = ac.createGain(); o.type = type; o.frequency.value = f; a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(vol, t + atk); a.gain.setTargetAtTime(0, t + Math.max(atk, len * .35), len * .3);
    if (cut) { const q = ac.createBiquadFilter(); q.type = 'lowpass'; q.frequency.value = cut; o.connect(q).connect(a) } else o.connect(a); a.connect(out); o.start(t); o.stop(t + len * 2 + .1) }
  const LEAD = {
    pluck: (ac, o, f, t, l) => { tone(ac, o, 'triangle', f, t, l * 1.1 + .3, .17); tone(ac, o, 'sine', f * 2, t, .35, .05) },
    soft: (ac, o, f, t, l) => { tone(ac, o, 'sine', f, t, l * 1.2, .17, .08); tone(ac, o, 'triangle', f, t, l, .04, .1) },
    box: (ac, o, f, t) => { tone(ac, o, 'sine', f * 2, t, 1.8, .13, .004); tone(ac, o, 'sine', f * 6, t, .4, .025, .003) } };
  // Schedule bar n (looping) of a track at time t; returns the bar's length in seconds.
  function bar(ac, out, name, n, t) {
    const k = T[name], beat = 60 / k.bpm, i = n % k.bars.length, c = C[k.bars[i]];
    tone(ac, out, 'sine', hz(c[0]), t, beat * 2.6, .17, .02); tone(ac, out, 'triangle', hz(c[0]), t, beat, .05);
    for (const m of c.slice(1)) tone(ac, out, 'sawtooth', hz(m) * (1 + (m % 3 - 1) * .002), t, beat * 3.2, .022 * k.pad, beat * .7, 900);
    [1, 2, 3, 2, 3, 2].forEach((x, j) => { if (j) tone(ac, out, 'triangle', hz(c[x] + (name === 'mem' ? 12 : 0)), t + j * beat / 2, .5, .06 * k.arp) });
    if (k.pulse) for (let j = 0; j < 3; j++) tone(ac, out, 'sine', 62, t + j * beat, .12, j ? .08 : .15, .004);
    for (const [b, m, l] of k.notes) if (b >= i * 3 && b < i * 3 + 3) LEAD[k.lead](ac, out, hz(m), t + (b - i * 3) * beat, l * beat);
    return beat * 3 }
  function room(ac, dest) { const inp = ac.createGain(), d = ac.createDelay(1), fb = ac.createGain(), w = ac.createGain(), lp = ac.createBiquadFilter(); d.delayTime.value = .29; fb.gain.value = .34; w.gain.value = .3; lp.type = 'lowpass'; lp.frequency.value = 2200; inp.connect(dest); inp.connect(d); d.connect(lp).connect(fb).connect(d); lp.connect(w).connect(dest); return inp }
  let cur = null, bus = null, n = 0, next = 0, hall = null;
  // Call often: keeps about half a second of music scheduled and cross-fades on a change of track.
  function tick(ac, dest, name) {
    hall ??= room(ac, dest); const now = ac.currentTime;
    if (name !== cur) { if (bus) { const old = bus; old.gain.setTargetAtTime(0, now, .35); setTimeout(() => old.disconnect(), 2500) } cur = name; bus = ac.createGain(); bus.gain.setValueAtTime(0, now); bus.gain.linearRampToValueAtTime(1, now + 1.2); bus.connect(hall); n = 0; next = now + .35 }
    if (next < now) next = now + .05;
    while (next < now + .6) next += bar(ac, bus, name, n++, next) }
  return { tick, bar, room, T };
})();
