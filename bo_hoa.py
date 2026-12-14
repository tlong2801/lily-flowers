# -*- coding: utf-8 -*-
"""
Bó hoa ly tặng Ngọc Thảo — chạy:  python bo_hoa.py
Script mở một máy chủ nhỏ trên máy bạn rồi tự bật trình duyệt để xem.
Nhấn Ctrl+C trong cửa sổ dòng lệnh để tắt.
"""
import http.server, socketserver, threading, webbrowser, sys

HTML = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lily Point-Lines</title>
<meta name="claude:search" content="An animated WebGL point-cloud bouquet of pink Stargazer lilies, garden roses, cream stock and buds wrapped in kraft paper with a satin bow, drawn from hundreds of thousands of glowing dots and fine hair lines on black. The flowers gently breathe and shimmer; moving the pointer tilts the view and the space bar pauses it. Titled with a gently bobbing pink script dedication whose letters have glowing white hair-like fringes, like the lily petals. A generative 3D botanical particle art piece and digital gift card.">
<style>
  html,body{margin:0;height:100%;background:#000;overflow:hidden}
  canvas{position:fixed;inset:0;width:100%;height:100%;display:block}
  /* Dedication: drawn on its own canvas — petal-coloured letters with a white rim and fine white hairs that sway and glow */
  #ded{position:fixed;left:0;right:0;top:0;z-index:2;pointer-events:none;padding-top:calc(env(safe-area-inset-top,0px) + clamp(8px,3vh,36px))}
  #ded #txt{position:static;display:block;width:100%;height:0}
</style>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Dancing+Script:wght@500;700&display=swap&subset=vietnamese" rel="stylesheet">
</head>
<body>
<div id="ded" role="img" aria-label="dành tặng Ngọc Thảo"><canvas id="txt"></canvas></div>
<canvas id="gl"></canvas>
<script>

const TAU = Math.PI * 2;
const cv = document.getElementById('gl');
const gl = cv.getContext('webgl', { antialias: true, alpha: false, preserveDrawingBuffer: true });

let _s = 20261110;
function rand() { _s = (_s * 1664525 + 1013904223) >>> 0; return _s / 4294967296; }
const rnd = (a, b) => a + rand() * (b - a);
const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
const smooth = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const mix3 = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const norm = v => { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; };
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const LIGHT = norm([-0.35, 0.55, 0.78]);

const PTS = [], HAIR = [], CONN = [];
const surfSamples = [];               
function put(arr, p, c, v, seed, flag) { arr.push(p[0], p[1], p[2], c[0], c[1], c[2], v[0], v[1], v[2], seed, flag); }

function frame(center, axis) {
  const Z = norm(axis);
  let X = cross([0, 1, 0], Z); if (Math.hypot(...X) < 1e-3) X = [1, 0, 0]; X = norm(X);
  const Y = cross(Z, X);
  return {
    pt: p => [center[0] + X[0] * p[0] + Y[0] * p[1] + Z[0] * p[2], center[1] + X[1] * p[0] + Y[1] * p[1] + Z[1] * p[2], center[2] + X[2] * p[0] + Y[2] * p[1] + Z[2] * p[2]],
    dir: p => [X[0] * p[0] + Y[0] * p[1] + Z[0] * p[2], X[1] * p[0] + Y[1] * p[1] + Z[1] * p[2], X[2] * p[0] + Y[2] * p[1] + Z[2] * p[2]],
  };
}

function petalSurface(o) {
  const N = 140, R = new Float32Array(N + 1), Zt = new Float32Array(N + 1), PH = new Float32Array(N + 1);
  let r = 0.03 * o.L, z = 0;
  for (let i = 0; i <= N; i++) {
    const u = i / N, ph = o.phi0 + o.a1 * u + o.a2 * u * u * u;
    R[i] = r; Zt[i] = z; PH[i] = ph;
    r += Math.sin(ph) * o.L / N; z += Math.cos(ph) * o.L / N;
  }
  const ca = Math.cos(o.az), sa = Math.sin(o.az);
  const width = u => o.W * Math.pow(Math.sin(Math.PI * Math.pow(clamp(u, 0, 1), 0.78)), 0.72);
  function pos(u, v) {
    const uc = clamp(u, 0, 1), f = uc * N, i = Math.min(N - 1, f | 0), t = f - i;
    const rr = R[i] + (R[i + 1] - R[i]) * t, zz = Zt[i] + (Zt[i + 1] - Zt[i]) * t, ph = PH[i] + (PH[i + 1] - PH[i]) * t;
    const w = width(uc);
    const nr = -Math.cos(ph), nz = Math.sin(ph);
    const tw = o.tw * uc, ct = Math.cos(tw), st = Math.sin(tw);
    const off = w * (-o.k * v * v
      + o.ruf * Math.sin(uc * o.fr + o.ph + v * 1.3) * v * v * smooth(0.15, 0.6, uc)
      + o.ruf * 0.5 * Math.sin(uc * o.fr * 2.3 + o.ph * 2 - v * 2.0) * Math.abs(v) * v * v * uc
      - 0.10 * Math.exp(-(v * v) / 0.02));
    const sv = v * w;                      // across
    const sideAmt = sv * ct - off * st, nAmt = sv * st + off * ct;
    const rad = rr + nr * nAmt, zloc = zz + nz * nAmt, tang = sideAmt + o.bend * uc * uc * o.L;
    return [ca * rad - sa * tang, sa * rad + ca * tang, zloc];
  }
  function inner(u) { const i = Math.round(clamp(u, 0, 1) * N), ph = PH[i]; return [-Math.cos(ph) * ca, -Math.cos(ph) * sa, Math.sin(ph)]; }
  return { pos, width, inner };
}

const C = {
  crimson: [0.82, 0.07, 0.27], pink: [0.95, 0.33, 0.52], pale: [1.0, 0.86, 0.91], deep: [0.46, 0.01, 0.14],
  core: [0.80, 0.05, 0.30], mid: [0.95, 0.34, 0.56], blush: [0.99, 0.70, 0.80], white: [1.0, 0.97, 0.97],
  spot: [0.58, 0.02, 0.20], throat: [0.88, 0.90, 0.42],
  kraft: [0.86, 0.64, 0.50], kraftD: [0.60, 0.40, 0.29], kraftL: [0.96, 0.82, 0.70],
  nectar: [0.90, 0.82, 0.22], backPink: [0.94, 0.66, 0.75], backGreen: [0.72, 0.78, 0.48],
  wiltY: [0.88, 0.76, 0.26], wiltP: [0.74, 0.40, 0.50], leafD: [0.10, 0.26, 0.08], leafL: [0.32, 0.52, 0.18],
};

function addPetal(fr, o, mode, nPts, nHair) {
  const S = petalSurface(o);
  const spots = [];
  if (mode === 'lily') for (let i = 0; i < 120; i++)        // spots sit in the pink centre, not on the white rim
    spots.push([0.10 + 0.55 * Math.pow(rand(), 1.3), rnd(-0.55, 0.55), rnd(0.004, 0.010) * o.L]);
  else if (mode === 'wilt') for (let i = 0; i < 40; i++)
    spots.push([0.07 + 0.62 * Math.pow(rand(), 1.25), rnd(-0.8, 0.8), rnd(0.004, 0.011) * o.L]);
  for (let i = 0; i < nPts; i++) {
    const u = Math.pow(rand(), 0.85), v = rnd(-1, 1), av = Math.abs(v);
    const P = S.pos(u, v), e = 0.004;
    const Pu = S.pos(u + e, v), Pv = S.pos(u, v + e);
    let nl = norm(cross([Pu[0] - P[0], Pu[1] - P[1], Pu[2] - P[2]], [Pv[0] - P[0], Pv[1] - P[1], Pv[2] - P[2]]));
    const ni = S.inner(u); if (nl[0] * ni[0] + nl[1] * ni[1] + nl[2] * ni[2] < 0) nl = [-nl[0], -nl[1], -nl[2]];
    let n = fr.dir(nl);
    const W = fr.pt(P);
    let front = n[2] > 0; if (!front) n = [-n[0], -n[1], -n[2]];
    let c;
    if (mode === 'paper') {                      // kraft wrapping paper with a centre fold
      c = mix3(C.kraftD, C.kraft, v > 0 ? 0.95 : 0.5 + 0.3 * av);
      c = mix3(c, C.kraftL, smooth(0.86, 1, av) * 0.5 + smooth(0.9, 1, u) * 0.3);
      c = mix3(c, C.kraftD, 0.12 * (0.5 + 0.5 * Math.sin(u * 37 + v * 5 + o.ph)));
    } else if (mode === 'leaf') {
      c = mix3(C.leafD, C.leafL, 0.25 + 0.5 * rand() * u); if (av < 0.06) c = mix3(c, C.leafL, 0.6);
    } else if (mode === 'wilt') {
      c = mix3(C.wiltY, C.wiltP, smooth(0.25, 0.9, av) * 0.8 + 0.15 * Math.sin(u * 9 + v * 3));
      c = mix3(c, C.pale, smooth(0.86, 1, av) * 0.8);
    } else if (front) {
      // Stargazer-style: deep magenta midrib → pink → blush → soft white rim, with a feathered edge
      const e = av + 0.045 * Math.sin(u * 23 + v * 7 + o.ph) + 0.025 * Math.sin(u * 61 - v * 11) + 0.10 * smooth(0.7, 1, u);
      c = mix3(C.core, C.mid, smooth(0.02, 0.42, e));
      c = mix3(c, C.blush, smooth(0.38, 0.74, e));
      c = mix3(c, C.white, smooth(0.70, 0.93, e));
      c = mix3(c, C.white, smooth(0.9, 1, u) * 0.45);                       // tip fades out too
      if (av < 0.06 && u > 0.3 && u < 0.85) c = mix3(c, C.deep, 0.25 * (1 - av / 0.06));   // darker vein
      const nect = (1 - smooth(0.10, 0.42, u)) * (1 - smooth(0.05, 0.18 + 0.18 * (1 - u), av));
      c = mix3(c, C.throat, nect * 0.9);                                    // yellow-green throat
    } else {
      c = mix3(C.backPink, C.backGreen, (1 - smooth(0.0, 0.3, av)) * 0.6);
      c = mix3(c, C.white, smooth(0.6, 0.95, av) * 0.85);
    }
    if (mode !== 'leaf' && (front || mode === 'wilt')) {
      const w = S.width(u);
      for (let s = 0; s < spots.length; s++) {
        const sp = spots[s], du = (u - sp[0]) * o.L, dv = (v - sp[1]) * w;
        if (du * du * 0.5 + dv * dv < sp[2] * sp[2]) { c = mode === 'lily' ? mix3(c, C.spot, 0.85) : mix3(c, C.deep, 0.5); break; }
      }
    }
    const diff = Math.max(0, n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2]);
    let sh = mode === 'paper' ? (0.6 + 0.5 * diff) * (0.72 + 0.28 * smooth(0, 0.3, u)) * (0.9 + 0.2 * rand())
      : mode === 'lily'                 // softer shading so the white rim stays white, not grey
      ? (0.5 + 0.62 * diff) * (0.62 + 0.38 * smooth(0, 0.3, u)) * (0.9 + 0.2 * rand())
      : (0.36 + 0.8 * diff) * (0.55 + 0.45 * smooth(0, 0.3, u)) * (0.84 + 0.3 * rand());
    if (rand() < 0.04) sh *= 1.5;                     // sparkle grains
    c = [Math.min(1, c[0] * sh), Math.min(1, c[1] * sh), Math.min(1, c[2] * sh)];
    put(PTS, W, c, [0, 0, 0], rand(), 0);
    if (i % 14 === 0) surfSamples.push(W);
  }
  for (let i = 0; i < nHair; i++) {
    const u = 0.06 + 0.94 * Math.pow(rand(), 0.8), v = rand() < 0.5 ? -1 : 1;
    const P = S.pos(u, v), Q = S.pos(Math.min(1.02, u + 0.03 * rnd(-1, 2)), v * 1.3);
    let d = norm([Q[0] - P[0], Q[1] - P[1], Q[2] - P[2]]);
    d = norm([d[0] + rnd(-.45, .45), d[1] + rnd(-.45, .45), d[2] + rnd(-.45, .45)]);
    const len = o.L * rnd(0.025, 0.075) * (rand() < 0.08 ? 2.2 : 1) * (mode === 'leaf' ? 0.6 : 1);
    const W = fr.pt(P), V = fr.dir(d).map(x => x * len);
    const base = mode === 'leaf' ? [0.45, 0.6, 0.3] : mode === 'wilt' ? [0.95, 0.88, 0.6] : [0.97, 0.8, 0.86];
    const tip = mode === 'leaf' ? [0.7, 0.8, 0.55] : [1, 0.95, 0.96];
    const seed = rand();
    put(HAIR, W, base, V, seed, 0); put(HAIR, W, tip, V, seed, 1);
  }
}

function petalOpts(L, az, inner, droop) {
  return {
    L: L * rnd(0.9, 1.06), W: L * (inner ? rnd(0.2, 0.235) : rnd(0.15, 0.18)), az,
    phi0: droop ? rnd(0.05, 0.25) : rnd(0.7, 0.9),
    a1: droop ? rnd(0.3, 0.7) : rnd(0.9, 1.25),
    a2: droop ? rnd(0.2, 1.2) : rnd(1.2, 2.3),
    tw: rnd(-1.0, 1.0), bend: rnd(-0.18, 0.18), k: rnd(0.22, 0.4),
    ruf: rnd(0.16, 0.3), fr: rnd(16, 26), ph: rnd(0, TAU),
  };
}

function addStamens(fr, L) {
  const base = rnd(0, TAU);
  for (let i = 0; i < 7; i++) {
    const pist = i === 6, a = pist ? rnd(0, TAU) : base + i * TAU / 6 + rnd(-.25, .25);
    const len = L * (pist ? 0.78 : rnd(0.55, 0.68)), spread = pist ? 0.12 : rnd(0.28, 0.42);
    const ca = Math.cos(a), sa = Math.sin(a);
    const at = t => { const r = spread * len * t * t, z = len * t * (1 - 0.15 * t); return [ca * r, sa * r, z]; };
    for (let k = 0; k < 520; k++) {
      const t = rand(), p = at(t), j = 0.007 * L;
      const c = pist ? [0.72, 0.8, 0.42] : mix3([0.80, 0.86, 0.36], [0.97, 0.80, 0.2], t);
      const sh = rnd(0.7, 1.15);
      put(PTS, fr.pt([p[0] + rnd(-j, j), p[1] + rnd(-j, j), p[2] + rnd(-j, j)]), c.map(x => Math.min(1, x * sh)), [0, 0, 0], rand(), 0);
    }
    const tip = at(1), t0 = at(0.96), ax = norm([tip[0] - t0[0], tip[1] - t0[1], tip[2] - t0[2]]);
    const side = norm(cross(ax, [ca, sa, 0.3]));
    for (let k = 0; k < (pist ? 160 : 420); k++) {     // anther / stigma
      const s = rnd(-1, 1), th = rnd(0, TAU), rr = (pist ? 0.022 : 0.02) * L * Math.sqrt(1 - s * s);
      const along = pist ? ax : side, o2 = cross(along, pist ? side : ax), hl = (pist ? 0.02 : 0.075) * L;
      const p = [0, 1, 2].map(q => tip[q] + along[q] * s * hl + (o2[q] * Math.cos(th) + (pist ? side[q] : ax[q]) * Math.sin(th)) * rr);
      const c = pist ? [0.45, 0.5, 0.22] : mix3([0.55, 0.2, 0.05], [0.9, 0.5, 0.15], rand());
      put(PTS, fr.pt(p), c, [0, 0, 0], rand(), 0);
    }
  }
}

function addLily(center, axis, L, opts = {}) {
  const fr = frame(center, axis), base = rnd(0, TAU), droop = !!opts.wilt;
  const n = opts.n || 15000;
  for (let k = 0; k < 2; k++) for (let i = 0; i < 3; i++) {
    const az = base + i * TAU / 3 + (k ? TAU / 6 : 0) + rnd(-.12, .12);
    addPetal(fr, petalOpts(L, az, k === 1, droop), droop ? 'wilt' : 'lily', k ? n : n * 0.8 | 0, opts.hair || (droop ? 400 : 700));
  }
  if (!droop) addStamens(fr, L);
}

function addLeaf(origin, axis, az, L) {
  const fr = frame(origin, axis);
  addPetal(fr, { L, W: L * 0.13, az, phi0: rnd(0.9, 1.3), a1: rnd(0.2, 0.6), a2: rnd(0, 0.5), tw: rnd(-.5, .5), bend: rnd(-.1, .1), k: 0.5, ruf: 0.05, fr: 9, ph: rnd(0, TAU) }, 'leaf', 6500, 160);
}

function addBud(center, axis, L) {
  const fr = frame(center, axis);
  for (let i = 0; i < 9000; i++) {
    const s = rand(), th = rnd(0, TAU), rib = Math.cos(3 * th);
    const rad = 0.17 * L * Math.pow(Math.sin(Math.PI * Math.pow(s, 0.72)), 0.8) * (1 + 0.1 * rib);
    const p = fr.pt([rad * Math.cos(th), rad * Math.sin(th), s * L]);
    let n = fr.dir(norm([Math.cos(th), Math.sin(th), 0.25 - s * 0.5])); if (n[2] < 0) n = n.map(x => -x);
    let c = mix3([0.28, 0.46, 0.14], [0.80, 0.80, 0.40], smooth(0.05, 0.55, s));
    c = mix3(c, [0.95, 0.52, 0.68], smooth(0.55, 1, s) * 0.7);   // pink-flushed tip, like a Stargazer bud
    if (rib < -0.75) c = mix3(c, [0.3, 0.4, 0.1], 0.5);
    const sh = (0.3 + 0.8 * Math.max(0, n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2])) * rnd(0.85, 1.15);
    put(PTS, p, c.map(x => Math.min(1, x * sh)), [0, 0, 0], rand(), 0);
    if (i % 14 === 0) surfSamples.push(p);
    if (i % 22 === 0) {
      const d = fr.dir(norm([Math.cos(th) + rnd(-.4, .4), Math.sin(th) + rnd(-.4, .4), rnd(-.3, .5)])).map(x => x * L * rnd(0.02, 0.05));
      const seed = rand(); put(HAIR, p, [0.9, 0.88, 0.5], d, seed, 0); put(HAIR, p, [1, 1, 0.85], d, seed, 1);
    }
  }
}

function addStem(a, ctrl, b, rad, n = 4200) {
  for (let i = 0; i < n; i++) {
    const t = rand(), m = 1 - t, th = rnd(0, TAU);
    const c = [0, 1, 2].map(q => m * m * a[q] + 2 * m * t * ctrl[q] + t * t * b[q]);
    const nn = [Math.cos(th), 0, Math.sin(th)];
    const p = [c[0] + nn[0] * rad, c[1], c[2] + nn[2] * rad];
    const sh = (0.25 + 0.75 * Math.max(0, nn[0] * LIGHT[0] + Math.abs(nn[2]) * LIGHT[2])) * rnd(0.8, 1.15);
    put(PTS, p, [0.22 * sh, 0.42 * sh, 0.13 * sh], [0, 0, 0], rand(), 0);
    if (i % 40 === 0) surfSamples.push(p);
  }
}

const shade = (n, amb = 0.35, k = 0.75) => amb + k * Math.max(0, n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2]);
const tint = (c, s) => c.map(x => Math.min(1, x * s));

// Garden rose: a golden-angle spiral of cupped petals, tight in the centre, flaring at the rim
function addRose(center, axis, R, white) {
  const fr = frame(center, axis), N = 26, rot = rnd(0, TAU);
  const inner = white ? [0.86, 0.82, 0.70] : [0.80, 0.20, 0.32];
  const body = white ? [0.97, 0.94, 0.90] : [0.97, 0.50, 0.56];
  const edge = white ? [1.0, 0.99, 0.97] : [1.0, 0.80, 0.82];
  for (let k = 0; k < N; k++) {
    const fk = k / (N - 1), rho = R * (0.12 + 0.88 * Math.pow(fk, 0.8)), ht = R * (0.95 - 0.4 * fk);
    const span = 1.1 + 2.0 * fk, phk = rot + k * 2.39996, cnt = 140 + 260 * fk | 0;
    for (let i = 0; i < cnt; i++) {
      const a = rnd(-0.5, 0.5), hmax = 1 - 0.6 * a * a, hh = Math.pow(rand(), 0.75) * hmax;
      const r = rho * (0.55 + 0.45 * hh) + fk * fk * R * 0.35 * hh * hh * hh + fk * R * 0.12 * smooth(0.8, 1, hh / hmax);
      const ang = phk + a * span, ca = Math.cos(ang), sa = Math.sin(ang);
      const p = fr.pt([r * ca, r * sa, ht * hh - fk * R * 0.15]);
      let n = fr.dir(norm([ca, sa, 0.4 + 0.6 * fk])); if (n[2] < 0) n = n.map(x => -x);
      let c = mix3(inner, body, smooth(0, 0.6, fk));
      c = mix3(c, edge, smooth(0.72, 1, hh / hmax) * 0.7);
      const sh = shade(n, 0.48, 0.6) * (0.72 + 0.22 * fk + 0.2 * hh) * rnd(0.9, 1.1);
      put(PTS, p, tint(c, sh), [0, 0, 0], rand(), 0);
      if (i % 14 === 0) surfSamples.push(p);
    }
  }
}

// Cream stock: a short spike of small four-petal florets
function addStock(center, axis, L) {
  const fr = frame(center, axis);
  for (let j = 0; j < 16; j++) {
    const s = j / 16, th = j * 2.4 + rnd(-.3, .3), rad = L * 0.22 * (1 - 0.6 * s) + rnd(0, 0.03);
    const fd = fr.dir(norm([Math.cos(th) * 0.8, Math.sin(th) * 0.8, 0.6]));
    const fF = frame(fr.pt([rad * Math.cos(th), rad * Math.sin(th), L * s * 0.9]), fd);
    const fr2 = L * rnd(0.06, 0.085), sh0 = shade(fd[2] < 0 ? fd.map(x => -x) : fd, 0.45, 0.65);
    for (let i = 0; i < 180; i++) {
      const ang = rnd(0, TAU), rr = fr2 * Math.sqrt(rand()) * (0.75 + 0.25 * Math.abs(Math.cos(2 * ang)));
      const p = fF.pt([rr * Math.cos(ang), rr * Math.sin(ang), 0.25 * rr * rr / fr2]);
      const c = mix3([0.82, 0.84, 0.46], [0.99, 0.97, 0.86], smooth(0, 0.45, rr / fr2));
      put(PTS, p, tint(c, sh0 * rnd(0.85, 1.15)), [0, 0, 0], rand(), 0);
      if (i % 30 === 0) surfSamples.push(p);
    }
  }
}

// A flat panel of paper, reusing the petal surface (pointed tip, centre fold)
function addPaper(fr, az, L, W, phi0, n) {
  addPetal(fr, { L, W, az, phi0, a1: rnd(0.05, 0.25), a2: rnd(0, 0.2), tw: rnd(-.25, .25), bend: rnd(-.06, .06), k: -0.15, ruf: 0.03, fr: 7, ph: rnd(0, TAU) }, 'paper', n, 0);
}

// Satin ribbon: a bow and two trailing tails
function addRibbon(H) {
  const col = [1.0, 0.84, 0.89];
  const strip = (f, n, wd) => {
    for (let i = 0; i < n; i++) {
      const t = rand(), s = rnd(-1, 1), p = f(t), q = f(Math.min(1, t + 0.01)), r = f(Math.max(0, t - 0.01));
      const tan = norm([q[0] - r[0], q[1] - r[1], q[2] - r[2]]), side = norm(cross(tan, [0, 0, 1]));
      const sh = (0.55 + 0.5 * (0.5 + 0.5 * Math.cos(t * 9 + s * 0.8))) * rnd(0.9, 1.1);
      put(PTS, [p[0] + side[0] * s * wd, p[1] + side[1] * s * wd, p[2] + side[2] * s * wd], tint(col, sh), [0, 0, 0], rand(), 0);
    }
  };
  for (const sd of [-1, 1]) {
    strip(t => [H[0] + sd * (0.1 * t + 0.05 * Math.sin(t * 6)), H[1] - 0.8 * t, H[2] + 0.06 * Math.sin(t * 4 + sd)], 2600, 0.035);
    strip(t => { const a = t * TAU; return [H[0] + sd * (0.17 + 0.16 * Math.cos(a)), H[1] + 0.09 * Math.sin(a) + 0.03, H[2] + 0.05 * Math.sin(a)]; }, 2600, 0.04);
  }
  for (let i = 0; i < 500; i++) {
    const n = norm([rnd(-1, 1), rnd(-1, 1), rnd(0, 1)]);
    put(PTS, [H[0] + n[0] * 0.045, H[1] + n[1] * 0.045, H[2] + n[2] * 0.045], tint(col, shade(n, 0.5, 0.6)), [0, 0, 0], rand(), 0);
  }
}

function buildScene() {
  // Everything sits on a shallow dome facing the viewer, wrapped in kraft paper like a florist's bouquet
  const O = [0, 0.15, -1.6], RD = 1.8;
  const dome = (rho, th) => {
    const h = Math.sqrt(Math.max(0, RD * RD - rho * rho));
    return { p: [rho * Math.cos(th), O[1] + rho * Math.sin(th), O[2] + h], n: norm([rho * Math.cos(th), rho * Math.sin(th), h]) };
  };
  const face = (n, k = 0.35) => norm([n[0] * (1 - k), n[1] * (1 - k) + 0.08 * k, n[2] * (1 - k) + k]);
  const deg = TAU / 360;

  // Paper collar (two layers) and the front sleeve narrowing to the hand-tie
  const back = frame([0, O[1], -1.95], [0, 0, 1]);
  for (let i = 0; i < 9; i++) addPaper(back, (i * 40 + rnd(-6, 6)) * deg, 2.35 * rnd(0.94, 1.04), 0.78, rnd(1.1, 1.2), 5200);
  const back2 = frame([0, O[1], -1.88], [0, 0, 1]);
  for (let i = 0; i < 9; i++) addPaper(back2, (i * 40 + 20 + rnd(-6, 6)) * deg, 2.1 * rnd(0.94, 1.04), 0.7, rnd(1.1, 1.22), 4600);
  const H = [0, -2.75, -1.0];
  const sleeve = frame(H, [0, 1, 0.3]);
  for (let i = 0; i < 6; i++) addPaper(sleeve, (270 + (i - 2.5) * 28 + rnd(-5, 5)) * deg, 1.55 * rnd(0.92, 1.05), 0.5, rnd(0.28, 0.4), 3800);

  // Greenery radiating behind the blooms
  const leafO = [0, O[1], -1.75];
  for (let i = 0; i < 7; i++) addLeaf(leafO, [0, 0, 1], (i * 51 + 10 + rnd(-10, 10)) * deg, rnd(1.8, 2.05));

  // Hand-tie: a few stem ends below the paper, a satin bow over them
  for (let i = 0; i < 6; i++) {
    const e = [rnd(-0.12, 0.12), -3.15 + rnd(-0.05, 0.05), -1.0 + rnd(-0.1, 0.1)];
    addStem(H, [e[0] * 0.5, -2.95, -1.0], e, 0.022, 900);
  }
  addRibbon([0, -2.55, -0.72]);

  // Cream stock around the rim, a few pink-tipped buds near the top
  for (let i = 0; i < 12; i++) {
    const th = (i * 30 + 15 + rnd(-7, 7)) * deg, d = dome(rnd(1.62, 1.74), th);
    addStock(d.p, norm([d.n[0], d.n[1], d.n[2] + 0.5]), rnd(0.45, 0.55));
  }
  for (const a of [62, 118, 20]) {
    const d = dome(rnd(1.5, 1.6), (a + rnd(-6, 6)) * deg);
    addBud(d.p, norm([d.n[0], d.n[1] + 0.3, d.n[2] + 0.4]), rnd(0.5, 0.6));
  }

  // Roses filling the gaps: an inner ring and an outer ring, pink and white
  for (let i = 0; i < 6; i++) {
    const d = dome(rnd(0.55, 0.62), (i * 60 + 50 + rnd(-8, 8)) * deg);
    addRose(d.p, face(d.n), rnd(0.2, 0.25), i % 3 === 1);
  }
  for (let i = 0; i < 9; i++) {
    const d = dome(rnd(1.36, 1.46), (i * 40 + 5 + rnd(-8, 8)) * deg);
    addRose(d.p, face(d.n, 0.25), rnd(0.21, 0.27), i % 3 === 0);
  }

  // Stargazer lilies on top: one in the middle, six around it
  const lil = { n: 7000, hair: 380 };
  { const d = dome(0.14, rnd(0, TAU)); addLily([d.p[0], d.p[1], d.p[2] + 0.12], face(d.n, 0.5), 0.86, lil); }
  for (let i = 0; i < 6; i++) {
    const d = dome(rnd(0.95, 1.1), (i * 60 + 20 + rnd(-12, 12)) * deg);
    addLily([d.p[0], d.p[1], d.p[2] + 0.06], face(d.n, 0.4), rnd(0.74, 0.82), lil);
  }

  const bins = new Map(), bh = 0.022;
  surfSamples.forEach((p, i) => { const k = Math.floor(p[1] / bh); if (!bins.has(k)) bins.set(k, []); bins.get(k).push(i); });
  let made = 0, guard = 0;
  while (made < 3500 && guard++ < 200000) {
    const a = surfSamples[rand() * surfSamples.length | 0];
    const row = bins.get(Math.floor(a[1] / bh) + (rand() * 3 | 0) - 1); if (!row) continue;
    const b = surfSamples[row[rand() * row.length | 0]], dx = Math.abs(a[0] - b[0]);
    if (dx < 0.25 || dx > 1.3) continue;
    const z = Math.min(a[2], b[2]) - rnd(0.2, 0.5), g = rnd(0.35, 0.9);
    const col = [g, g * 0.84, g * 0.88];
    put(CONN, [a[0], a[1], z], col, [0, 0, 0], rand(), 0);
    put(CONN, [b[0], b[1], z], col, [0, 0, 0], rand(), 0);
    made++;
  }
}
buildScene();

const VS = `
attribute vec3 aPos, aCol, aVec; attribute vec2 aSF;
uniform mat3 uR; uniform float uT, uF, uAsp, uPs, uAlpha, uBias, uHair, uOx, uOy;
varying vec4 vC;
vec3 flow(vec3 p, float t){
  return vec3(
    sin(p.y*1.9 + t*0.55) + 0.6*sin(p.z*3.1 + p.x*1.3 + t*0.37),
    sin(p.x*2.2 + t*0.47 + 1.7) + 0.6*sin(p.z*2.7 - t*0.41 + p.y*0.9),
    sin(p.x*2.9 + p.y*1.1 + t*0.43) + 0.6*sin(p.y*2.5 - t*0.52));
}
void main(){
  float s = aSF.x, tip = aSF.y;
  vec3 p = aPos;
  p += 0.045 * flow(p, uT);                                   // slow breathing wobble
  p += 0.012 * flow(p*3.7 + 4.0, uT*1.9);                     // finer ripple over the surface
  p += 0.0035 * vec3(sin(uT*2.3 + s*90.0), cos(uT*2.9 + s*70.0), sin(uT*1.7 + s*50.0));  // grain shimmer
  vec3 hv = aVec * uHair * (0.7 + 0.5*sin(uT*1.4 + s*40.0));
  hv += length(aVec) * 0.4 * vec3(sin(uT*2.1 + s*61.0), cos(uT*1.7 + s*47.0), sin(uT*1.3 + s*29.0));
  p += tip * hv;
  vec3 q = uR * p;
  float w = 6.0 - q.z;
  gl_Position = vec4(q.x*uF/uAsp + uOx*w, q.y*uF + uOy*w, (-q.z*0.15 - uBias)*w, w);
  gl_PointSize = uPs * 6.0 / w;
  vC = vec4(aCol, uAlpha * (1.0 - 0.45*tip));
}`;
const FS = `precision mediump float; varying vec4 vC; void main(){ gl_FragColor = vC; }`;
function sh(type, src) { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); return s; }
const prog = gl.createProgram();
gl.attachShader(prog, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, FS));
gl.linkProgram(prog); gl.useProgram(prog);
const loc = {}; for (const n of ['aPos', 'aCol', 'aVec', 'aSF']) loc[n] = gl.getAttribLocation(prog, n);
const U = {}; for (const n of ['uR', 'uT', 'uF', 'uAsp', 'uPs', 'uAlpha', 'uBias', 'uHair', 'uOx', 'uOy']) U[n] = gl.getUniformLocation(prog, n);

function buf(arr) { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(arr), gl.STATIC_DRAW); return { b, n: arr.length / 11 }; }
// Bounding box of the bouquet, used to frame it under the dedication at any screen shape
const BB = { x0: 1e9, x1: -1e9, y0: 1e9, y1: -1e9 };
for (let i = 0; i < PTS.length; i += 11) {
  const k = 6 / (6 - PTS[i + 2]), x = PTS[i] * k, y = PTS[i + 1] * k;   // as the camera sees it
  if (x < BB.x0) BB.x0 = x; if (x > BB.x1) BB.x1 = x; if (y < BB.y0) BB.y0 = y; if (y > BB.y1) BB.y1 = y;
}
const B = { pts: buf(PTS), hair: buf(HAIR), conn: buf(CONN) };
PTS.length = HAIR.length = CONN.length = 0;
function bind(o) {
  gl.bindBuffer(gl.ARRAY_BUFFER, o.b); const S = 44;
  gl.enableVertexAttribArray(loc.aPos); gl.vertexAttribPointer(loc.aPos, 3, gl.FLOAT, false, S, 0);
  gl.enableVertexAttribArray(loc.aCol); gl.vertexAttribPointer(loc.aCol, 3, gl.FLOAT, false, S, 12);
  gl.enableVertexAttribArray(loc.aVec); gl.vertexAttribPointer(loc.aVec, 3, gl.FLOAT, false, S, 24);
  gl.enableVertexAttribArray(loc.aSF); gl.vertexAttribPointer(loc.aSF, 2, gl.FLOAT, false, S, 36);
}

// ---- Dedication text: gradient glyphs + white edge hairs, laid out from the font's real outlines ----
const tcv = document.getElementById('txt'), tx = tcv.getContext('2d');
const FONT = "'Dancing Script', 'Segoe Script', 'Brush Script MT', cursive";
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const TXT = { letters: [], dpr: 1, ready: false, t0: 0 };

function hairsFor(ch, font, size, big) {
  const oc = document.createElement('canvas'), ox = oc.getContext('2d'), S = 2;
  ox.font = font; const m = ox.measureText(ch), pad = 4;
  const w = Math.ceil(m.actualBoundingBoxLeft + m.actualBoundingBoxRight + pad * 2), h = Math.ceil(m.actualBoundingBoxAscent + m.actualBoundingBoxDescent + pad * 2);
  if (w < 2 || h < 2) return [];
  oc.width = w * S; oc.height = h * S; ox.scale(S, S); ox.font = font; ox.fillStyle = '#fff';
  const ax = pad + m.actualBoundingBoxLeft, ay = pad + m.actualBoundingBoxAscent;
  ox.fillText(ch, ax, ay);
  const d = ox.getImageData(0, 0, oc.width, oc.height).data, Wd = oc.width, Hd = oc.height;
  const A = (x, y) => (x < 0 || y < 0 || x >= Wd || y >= Hd) ? 0 : d[(y * Wd + x) * 4 + 3];
  const out = [], p = big ? 0.16 : 0.12;
  for (let y = 0; y < Hd; y++) for (let x = 0; x < Wd; x++) {
    if (A(x, y) < 128) continue;
    if (A(x - 1, y) >= 128 && A(x + 1, y) >= 128 && A(x, y - 1) >= 128 && A(x, y + 1) >= 128) continue;
    if (Math.random() > p) continue;
    const gx = A(x + 2, y) - A(x - 2, y), gy = A(x, y + 2) - A(x, y - 2), gl2 = Math.hypot(gx, gy);
    if (gl2 < 1) continue;
    const r = Math.random();
    out.push({ x: x / S - ax, y: y / S - ay, nx: -gx / gl2, ny: -gy / gl2, seed: Math.random(), spark: Math.random() < 0.1,
      len: size * (big ? 0.03 + 0.06 * r : 0.04 + 0.06 * r) * (Math.random() < 0.08 ? 1.8 : 1) });
  }
  return out;
}

function layoutText() {
  const vw = innerWidth, vh = innerHeight, dpr = Math.min(devicePixelRatio || 1, 2);
  let s1 = Math.min(clamp(vw * 0.06, 22, 36), Math.max(18, vh * 0.05));
  let s2 = Math.min(clamp(vw * 0.15, 48, 108), Math.max(40, vh * 0.15));
  tx.font = `700 ${s2}px ${FONT}`;
  const w2 = tx.measureText('Ngọc Thảo').width; if (w2 > vw - 48) s2 *= (vw - 48) / w2;
  const m = Math.round(s2 * 0.14) + 6, b1 = m + s1, b2 = b1 + s1 * 0.3 + s2 * 1.02, h = Math.ceil(b2 + s2 * 0.3 + m);
  tcv.style.height = h + 'px'; tcv.width = Math.round(vw * dpr); tcv.height = Math.round(h * dpr);
  const letters = [];
  [['dành tặng', s1, b1, 500, false], ['Ngọc Thảo', s2, b2, 700, true]].forEach(([str, size, base, wt, big]) => {
    const font = `${wt} ${size}px ${FONT}`; tx.font = font;
    const chars = Array.from(str.normalize('NFC')), x0 = (vw - tx.measureText(chars.join('')).width) / 2;
    chars.forEach((ch, i) => {
      if (ch === ' ') return;
      tx.font = font;
      const x = x0 + tx.measureText(chars.slice(0, i).join('')).width, m2 = tx.measureText(ch);
      letters.push({ ch, font, size, big, x, base, asc: m2.actualBoundingBoxAscent, desc: m2.actualBoundingBoxDescent,
        cx: (m2.actualBoundingBoxRight - m2.actualBoundingBoxLeft) / 2, idx: letters.length, hairs: hairsFor(ch, font, size, big) });
    });
  });
  TXT.letters = letters; TXT.dpr = dpr;
}

function drawHairs(L, time, k) {
  const pA = new Path2D(), pB = new Path2D(), dots = [];
  for (const h of L.hairs) {
    const sw = (0.30 * Math.sin(time * 1.7 + h.seed * 40) + 0.12 * Math.sin(time * 3.1 + h.seed * 17)) * k;
    const ln = h.len * (0.85 + 0.25 * Math.sin(time * 1.2 + h.seed * 23) * k);
    let c = Math.cos(sw), s = Math.sin(sw);
    const nx = h.nx * c - h.ny * s, ny = h.nx * s + h.ny * c;
    const mx = h.x + nx * ln * 0.55, my = h.y + ny * ln * 0.55;
    c = Math.cos(sw * 1.8); s = Math.sin(sw * 1.8);
    const ex = mx + (h.nx * c - h.ny * s) * ln * 0.45, ey = my + (h.nx * s + h.ny * c) * ln * 0.45;
    pA.moveTo(h.x, h.y); pA.lineTo(mx, my); pB.moveTo(mx, my); pB.lineTo(ex, ey);
    if (h.spark) dots.push(ex, ey, 0.5 + 0.5 * Math.sin(time * 2.3 + h.seed * 31));
  }
  const lw = Math.max(0.55, L.size * 0.0085);
  tx.lineCap = 'round'; tx.shadowColor = 'rgba(255,255,255,0.9)'; tx.shadowBlur = 3 * TXT.dpr;
  tx.lineWidth = lw; tx.strokeStyle = 'rgba(255,230,238,0.85)'; tx.stroke(pA);
  tx.lineWidth = lw * 0.7; tx.strokeStyle = 'rgba(255,255,255,0.6)'; tx.stroke(pB);
  tx.shadowBlur = 6 * TXT.dpr;
  for (let i = 0; i < dots.length; i += 3) {
    tx.fillStyle = `rgba(255,255,255,${(0.35 + 0.6 * dots[i + 2]).toFixed(2)})`;
    tx.beginPath(); tx.arc(dots[i], dots[i + 1], lw * 1.3, 0, TAU); tx.fill();
  }
  tx.shadowBlur = 0;
}

function drawText(time) {
  const { letters, dpr } = TXT;
  tx.setTransform(1, 0, 0, 1, 0, 0); tx.clearRect(0, 0, tcv.width, tcv.height);
  if (!TXT.ready) return;
  const real = performance.now() / 1000 - TXT.t0, k = RM ? 0 : 1;
  for (const L of letters) {
    const a = RM ? 1 : clamp((real - 0.2 - L.idx * 0.07) / 1.2); if (a <= 0) continue;
    const ph = L.idx * 0.42, bob = Math.sin(time * 1.31 + ph);
    tx.setTransform(dpr, 0, 0, dpr, 0, 0);
    tx.translate(L.x + L.cx, L.base - 0.035 * L.size * (1 + bob) * k); tx.rotate(-0.014 * (1 + bob) * k); tx.translate(-L.cx, 0);
    tx.globalAlpha = a;
    drawHairs(L, time, k);
    const sh = 0.5 + 0.5 * Math.sin(time * 0.45 + ph * 0.3) * k;
    const g = tx.createLinearGradient(0, -L.asc - L.size * 0.12 * sh, 0, L.desc + L.size * 0.12 * (1 - sh));
    const stops = L.big ? [[0, '#fffafc'], [0.16, '#ffe3ec'], [0.36, '#ffa6c3'], [0.56, '#f3588e'], [0.78, '#cc165c'], [1, '#a00b45']]
                        : [[0, '#ffffff'], [0.45, '#ffeef3'], [1, '#ffb6cb']];
    for (const [o, c] of stops) g.addColorStop(o, c);
    tx.font = L.font; tx.fillStyle = g;
    tx.shadowColor = 'rgba(240,80,140,0.55)'; tx.shadowBlur = L.size * 0.16 * dpr; tx.fillText(L.ch, 0, 0);
    tx.shadowColor = 'rgba(255,255,255,0.6)'; tx.shadowBlur = 2 * dpr;
    tx.lineWidth = Math.max(0.6, L.size * 0.011); tx.strokeStyle = L.big ? 'rgba(255,246,250,0.8)' : 'rgba(255,246,250,0.45)';
    tx.strokeText(L.ch, 0, 0);
    tx.shadowBlur = 0;
  }
  tx.globalAlpha = 1;
}

let W, H, DPR;
function resize() {
  DPR = Math.min(window.devicePixelRatio || 1, 2);
  W = innerWidth; H = innerHeight; cv.width = W * DPR; cv.height = H * DPR;
  gl.viewport(0, 0, cv.width, cv.height);
  layoutText(); fit();
}
const ded = document.getElementById('ded');
const VIEW = { f: 1.5, ox: 0, oy: 0 };
function fit() {
  const asp = W / H, d = 6, r = ded.getBoundingClientRect();
  const top = Math.min(0.7, 1 - 2 * (r.bottom - 4) / H), bot = -0.96;
  const halfX = Math.max(BB.x1 - BB.x0, 0.1) / 2, cx = (BB.x0 + BB.x1) / 2, cy = (BB.y0 + BB.y1) / 2;
  const f = Math.min(0.94 * asp * d / halfX, (top - bot) * d / (BB.y1 - BB.y0)) * 0.95;
  const hc = (BB.y1 - BB.y0) * f / d, mid = top - hc / 2 - Math.max(0, top - bot - hc) * 0.3;   // sit a little closer to the title
  VIEW.f = f; VIEW.ox = -cx * f / (d * asp); VIEW.oy = mid - cy * f / d;   // offsets in screen space
}
addEventListener('resize', resize); resize();
const MSG = 'dành tặng Ngọc Thảo';
const fontsIn = document.fonts ? Promise.all([document.fonts.load(`700 64px 'Dancing Script'`, MSG), document.fonts.load(`500 30px 'Dancing Script'`, MSG)]) : Promise.resolve();
Promise.race([fontsIn, new Promise(r => setTimeout(r, 2500))]).catch(() => {}).then(() => { resize(); TXT.ready = true; TXT.t0 = performance.now() / 1000; });
if (document.fonts) document.fonts.addEventListener('loadingdone', () => { if (TXT.ready) resize(); });

const mouse = { x: 0, y: 0, tx: 0, ty: 0 };
addEventListener('pointermove', e => { mouse.tx = e.clientX / W * 2 - 1; mouse.ty = e.clientY / H * 2 - 1; });
let paused = false, t = 0, last = performance.now();
addEventListener('keydown', e => { if (e.key === ' ') { paused = !paused; e.preventDefault(); } });

function frameLoop(now) {
  const dt = Math.min(0.05, (now - last) / 1000); last = now; if (!paused) t += dt;
  mouse.x += (mouse.tx - mouse.x) * 0.05; mouse.y += (mouse.ty - mouse.y) * 0.05;
  const ay = Math.sin(t * 0.23) * 0.10 + mouse.x * 0.28, ax = Math.sin(t * 0.17 + 1) * 0.04 + mouse.y * 0.16;
  const cy = Math.cos(ay), sy = Math.sin(ay), cx = Math.cos(ax), sx = Math.sin(ax);
  // R = Rx * Ry  (column-major)
  const R = [cy, sx * sy, -cx * sy, 0, cx, sx, sy, -sx * cy, cx * cy];
  const asp = cv.width / cv.height;
  gl.depthMask(true);   // must be on, or the depth buffer is never cleared
  gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL);
  gl.uniformMatrix3fv(U.uR, false, R);
  gl.uniform1f(U.uT, t); gl.uniform1f(U.uAsp, asp);
  gl.uniform1f(U.uF, VIEW.f); gl.uniform1f(U.uOx, VIEW.ox); gl.uniform1f(U.uOy, VIEW.oy);
  gl.uniform1f(U.uPs, Math.max(1.4, Math.min(cv.height, cv.width * 1.2) / 900 * 2.2));
  gl.uniform1f(U.uHair, 1.0 + 0.45 * Math.sin(t * 0.55));

  gl.disable(gl.BLEND); gl.depthMask(true);
  gl.uniform1f(U.uAlpha, 1); gl.uniform1f(U.uBias, 0);
  bind(B.pts); gl.drawArrays(gl.POINTS, 0, B.pts.n);

  gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
  gl.uniform1f(U.uAlpha, 0.2);
  bind(B.conn); gl.drawArrays(gl.LINES, 0, B.conn.n);
  gl.uniform1f(U.uAlpha, 0.7); gl.uniform1f(U.uBias, 0.004);
  bind(B.hair); gl.drawArrays(gl.LINES, 0, B.hair.n);
  drawText(t);
  requestAnimationFrame(frameLoop);
}
requestAnimationFrame(frameLoop);
</script>
</body>
</html>'''

class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = HTML.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *args):
        pass

def main():
    with socketserver.TCPServer(("127.0.0.1", 0), Handler) as srv:
        url = "http://127.0.0.1:%d/" % srv.server_address[1]
        print("Dang mo bo hoa tai:", url)
        print("Nhan Ctrl+C de tat.")
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            print("\nDa tat.")
            sys.exit(0)

if __name__ == "__main__":
    main()
