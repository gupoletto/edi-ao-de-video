// Escada rolante em corte (1 unidade = 1 m; inclinação 30°, sobe +x). Cada degrau tem 4 rodinhas: 2 na corrente (azuis,
// trilho azul) e 2 atrás (vermelhas, trilho vermelho). O caminho fechado da corrente é C(s); no trecho de cima o degrau
// fica nivelado, e é a distância entre os dois trilhos que o segura; nas pontas ele dá a volta e desce de cabeça para baixo.
// Estado: cam, alvo, fov, t, s (m andados pela corrente), pe (degrau do tênis), segue 0..1 (câmera relativa ao tênis), corte 0..1 (rodapé, vidro e escova da frente somem), brT 0..1
// (trilhos acesos), brE 0..1 (escova), brG 0..1 (vão entre degrau e rodapé), marca 0..1 (um degrau fica verde para ser seguido), tenis 0..1.
import * as A from 'http://cena.local/ambiente.js';

const INC = Math.PI / 6, HE = 3.4, LF = 1.75, LARG = 1.0, PASSO = 0.405, RV = 0.36, DX = HE / Math.tan(INC);
const NS = [];   // caminho fechado amostrado: [x, y, ângulo do degrau, ângulo do caminho]
let COMP = 0; const CS = [];
{ // topo: patamar de baixo -> rampa -> patamar de cima (curvas suaves); volta: meia-volta em cima, retorno por baixo, meia-volta embaixo
  const p = []; const suave = (x) => { const r = 1.05, f = (u) => u <= -r ? 0 : u >= r ? u : (u + r) * (u + r) / (4 * r); return Math.tan(INC) * (f(x - LF) - f(x - LF - DX)); };
  const xt = 2 * LF + DX, n1 = 420; for (let i = 0; i <= n1; i++) { const x = xt * i / n1; p.push([x, suave(x), 0]); }
  const cy = HE - RV; for (let i = 1; i <= 60; i++) { const a = Math.PI / 2 - Math.PI * i / 60; p.push([xt + RV * Math.cos(a), cy + RV * Math.sin(a), -(i / 60) * Math.PI]); }
  for (let i = 1; i <= n1; i++) { const x = xt - xt * i / n1, y = suave(x) - 2 * RV - 0.28 * Math.sin(Math.PI * Math.min(1, Math.max(0, (x - 0.6) / (xt - 1.2)))), inc = Math.atan((suave(x + 0.01) - suave(x - 0.01)) / 0.02); p.push([x, y, -Math.PI + inc]); }
  for (let i = 1; i < 60; i++) { const a = -Math.PI / 2 - Math.PI * i / 60; p.push([RV * Math.cos(a), -RV + RV * Math.sin(a), -Math.PI - (i / 60) * Math.PI]); }
  p.push([0, 0, -2 * Math.PI]); let s = 0; p.forEach((q, i) => { if (i) s += Math.hypot(q[0] - p[i - 1][0], q[1] - p[i - 1][1]); NS.push(q); CS.push(s); }); COMP = s; }
const ND = Math.floor(COMP / PASSO), PR = COMP / ND;
function C(s) { let u = ((s % COMP) + COMP) % COMP, a = 0, b = CS.length - 1; while (b - a > 1) { const m = (a + b) >> 1; CS[m] <= u ? a = m : b = m; } const f = (u - CS[a]) / Math.max(1e-6, CS[b] - CS[a]), p = NS[a], q = NS[b]; return [p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, p[2] + (q[2] - p[2]) * f]; }
const RC = [0.16, -0.10], RT = [-0.17, -0.30];   // rodinhas em relação ao degrau (meio da pisada em 0,0)
const pos = (s, r) => { const [x, y, a] = C(s), c = Math.cos(a), k = Math.sin(a); return [x + r[0] * c - r[1] * k, y + r[0] * k + r[1] * c]; };
window.ESC = {COMP, ND, C};

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.03; camera.far = 400; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.0;
  cena.background = new T.Color(0x223250); cena.fog = new T.Fog(0x223250, 18, 48);
  A.reiniciar(3); A.reflexos(T, r, cena, {forca: 0.6});
  cena.add(new T.HemisphereLight(0xeaf2ff, 0x3a3f4c, 1.0)); const key = new T.DirectionalLight(0xfff2e0, 2.2); key.position.set(-4, 12, 9); cena.add(key);
  const S = {T}; window._S = S; window._cam = camera;
  const std = (cor, o = {}) => new T.MeshStandardMaterial({color: cor, roughness: 0.45, metalness: 0.3, ...o});
  const inox = std(0xc9d1da, {metalness: 0.9, roughness: 0.28}), pisoM = std(0xd9d2c5, {roughness: 0.35, metalness: 0.05});
  const xt = 2 * LF + DX, ZF = LARG / 2 + 0.045;
  // shopping: pisos, parede do fundo com vitrines
  const cx = (w, h, d, x, y, z, m) => { const o = new T.Mesh(new T.BoxGeometry(w, h, d), m); o.position.set(x, y, z); cena.add(o); return o; };
  cx(16, 0.25, 9, -8.45, -0.06, -5.15, pisoM); cx(16, 0.25, 9, xt + 8.45, HE - 0.06, -5.15, pisoM); cx(60, 0.3, 14, 5, -2.4, -2, std(0x343c4a, {roughness: 0.9}));
  cx(60, 16, 0.3, 5, 4, -6.2, std(0x3b4a68, {roughness: 0.9})); for (let i = 0; i < 9; i++) { const v = new T.Mesh(new T.PlaneGeometry(2.6, 2.1), new T.MeshBasicMaterial({color: [0xffd9a0, 0xa9dcff, 0xffb3c4, 0xc6f0b8][i % 4]})); v.position.set(-9 + i * 3.6, (i % 2 ? 1.5 : 1.5) + (i > 4 ? HE : 0), -6.0); cena.add(v); }
  // fosso (treliça) em corte
  const tl = std(0x5b6678, {metalness: 0.6}); for (const z of [-0.85]) { for (let i = 0; i < 14; i++) { const x = 0.2 + i * (xt - 0.4) / 13, [, y] = C(x * 1.0); const yy = NS[Math.round(420 * x / xt)][1]; cx(0.07, 1.5, 0.07, x, yy - 0.85, z, tl); } }
  // ---------- trilhos, corrente ----------
  S.tA = std(0x2f8dff, {metalness: 0.7, roughness: 0.25, emissive: 0x1a6cff, emissiveIntensity: 0}); S.tV = std(0xff4a3c, {metalness: 0.7, roughness: 0.25, emissive: 0xff2a10, emissiveIntensity: 0});
  const trilho = (rel, m, z, dy) => { const n = 700, v = []; for (let i = 0; i <= n; i++) { const s = COMP * i / n, [x, y] = pos(s, rel), [, , a] = C(s), nx = -Math.sin(a), ny = Math.cos(a); v.push(new T.Vector3(x - nx * dy, y - ny * dy, z)); } const g = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(v, true, 'catmullrom', 0.2), 1100, 0.022, 8, true), m); cena.add(g); };
  for (const z of [-0.60, 0.60]) trilho(RC, S.tA, z, 0.072); for (const z of [-0.50, 0.50]) trilho(RT, S.tV, z, 0.072);
  // ---------- degraus ----------
  S.deg = []; const alu = std(0xaab3bd, {metalness: 0.85, roughness: 0.32}), alu2 = std(0x7b8592, {metalness: 0.8, roughness: 0.4}), am = std(0xffd21f, {roughness: 0.5}), azul = std(0x3a97ff, {roughness: 0.35}), verm = std(0xff5546, {roughness: 0.35}), verde = std(0x37d67a, {metalness: 0.5, roughness: 0.3, emissive: 0x18a850, emissiveIntensity: 0.4}), pre = std(0x20242b);
  S.verde = verde; S.cA = new T.Color(0xaab3bd); S.cV = new T.Color(0x37d67a);
  const tri = new T.Shape(); tri.moveTo(-0.2, -0.02); tri.lineTo(0.2, -0.02); tri.lineTo(0.2, -0.13); tri.lineTo(-0.12, -0.33); tri.lineTo(-0.2, -0.33); tri.closePath(); const fu = new T.Path(); fu.moveTo(-0.14, -0.07); fu.lineTo(0.12, -0.07); fu.lineTo(-0.14, -0.25); fu.closePath(); tri.holes.push(fu); const tg = new T.ExtrudeGeometry(tri, {depth: 0.03, bevelEnabled: false}); tg.translate(0, 0, -0.015);
  const pis = new T.BoxGeometry(0.4, 0.035, LARG), dente = new T.BoxGeometry(0.4, 0.014, 0.008), esp = new T.BoxGeometry(0.02, 0.27, LARG), dv = new T.BoxGeometry(0.012, 0.26, 0.008), rg = new T.CylinderGeometry(0.05, 0.05, 0.045, 22), eg = new T.CylinderGeometry(0.014, 0.014, 1.24, 10);
  for (let i = 0; i < ND; i++) { const g = new T.Group(); cena.add(g); const cor = i === 6 ? verde : alu; const p = new T.Mesh(pis, cor); p.position.y = -0.018; g.add(p); const dn = new T.InstancedMesh(dente, cor, 40), dd = new T.InstancedMesh(dv, i === 6 ? verde : alu2, 40), o = new T.Object3D(); for (let k = 0; k < 40; k++) { o.position.set(0, 0.006, -LARG / 2 + 0.0125 + k * 0.025); o.updateMatrix(); dn.setMatrixAt(k, o.matrix); o.position.set(-0.212, -0.16, -LARG / 2 + 0.0125 + k * 0.025); o.updateMatrix(); dd.setMatrixAt(k, o.matrix); } g.add(dn); g.add(dd);
    const e = new T.Mesh(esp, i === 6 ? verde : alu2); e.position.set(-0.2, -0.165, 0); g.add(e); for (const z of [-LARG / 2 + 0.03, LARG / 2 - 0.03]) { const y = new T.Mesh(new T.BoxGeometry(0.4, 0.008, 0.05), am); y.position.set(0, 0.012, z); g.add(y); } const yf = new T.Mesh(new T.BoxGeometry(0.045, 0.008, LARG), am); yf.position.set(-0.178, 0.0125, 0); g.add(yf);
    for (const z of [-0.44, 0.44]) { const t = new T.Mesh(tg, i === 6 ? verde : alu2); t.position.z = z; g.add(t); }
    for (const [rr, m, z] of [[RC, azul, 0.60], [RT, verm, 0.50]]) { const ex = new T.Mesh(eg, inox); ex.rotation.x = Math.PI / 2; ex.position.set(rr[0], rr[1], 0); if (rr === RT) ex.scale.y = 0.82; g.add(ex); for (const l of [-1, 1]) { const w = new T.Mesh(rg, m); w.rotation.x = Math.PI / 2; w.position.set(rr[0], rr[1], l * z); g.add(w); const c = new T.Mesh(new T.CylinderGeometry(0.018, 0.018, 0.05, 12), pre); c.rotation.x = Math.PI / 2; c.position.set(rr[0], rr[1], l * z); g.add(c); } }
    S.deg.push(g); }
  // corrente (elos entre as rodinhas azuis) e rodas dentadas
  S.elos = new T.InstancedMesh(new T.BoxGeometry(PR, 0.03, 0.02), std(0x444c58, {metalness: 0.8}), ND * 2); S.elos.frustumCulled = false; cena.add(S.elos); S.o = new T.Object3D();
  S.eng = [[xt, HE - RV], [0, -RV]].map(([x, y]) => { const g = new T.Group(); g.position.set(x + RC[0] * 0, y - 0.0, 0); cena.add(g); const d = new T.Mesh(new T.CylinderGeometry(0.17, 0.17, 0.05, 36), std(0xe8a43a, {metalness: 0.8, roughness: 0.3})); d.rotation.x = Math.PI / 2; d.position.z = 0.66; g.add(d); for (let k = 0; k < 10; k++) { const t = new T.Mesh(new T.BoxGeometry(0.05, 0.05, 0.05), d.material); t.position.set(Math.cos(k * 0.628) * 0.19, Math.sin(k * 0.628) * 0.19, 0.66); t.rotation.z = k * 0.628; g.add(t); } const e = new T.Mesh(new T.CylinderGeometry(0.04, 0.04, 1.4, 14), inox); e.rotation.x = Math.PI / 2; g.add(e); return g; });
  // ---------- laterais: rodapé, escova, vidro, corrimão (a da frente some no corte) ----------
  const faixa = (y0, y1, z, d, m, x0 = -0.9, x1 = xt + 0.9) => { const sh = new T.Shape(), n = 120, yy = (x) => NS[Math.round(420 * Math.min(1, Math.max(0, x / xt)))][1]; for (let i = 0; i <= n; i++) { const x = x0 + (x1 - x0) * i / n; i ? sh.lineTo(x, yy(x) + y0) : sh.moveTo(x, yy(x) + y0); } for (let i = n; i >= 0; i--) { const x = x0 + (x1 - x0) * i / n; sh.lineTo(x, yy(x) + y1); } const o = new T.Mesh(new T.ExtrudeGeometry(sh, {depth: d, bevelEnabled: false}), m); o.position.z = z; cena.add(o); return o; };
  const caminho = (h) => { const v = [], yy = (x) => NS[Math.round(420 * Math.min(1, Math.max(0, x / xt)))][1]; for (let i = 0; i <= 80; i++) { const x = -0.9 + (xt + 1.8) * i / 80; v.push(new T.Vector3(x, yy(x) + h, 0)); } v.unshift(new T.Vector3(-1.18, h - 0.3, 0)); v.push(new T.Vector3(xt + 1.18, HE + h - 0.3, 0)); return new T.CatmullRomCurve3(v, false, 'catmullrom', 0.3); };
  S.fr = []; const lado = (l) => { const f = l > 0, mk = (cor, o) => { const m = std(cor, {...o, transparent: f || !!(o && o.transparent)}); if (f) S.fr.push([m, m.opacity]); return m; };
    faixa(-0.42, 0.26, f ? ZF : -ZF - 0.03, 0.03, mk(0xb9c3ce, {metalness: 0.85, roughness: 0.22})); faixa(0.26, 0.34, f ? ZF : -ZF - 0.16, 0.16, mk(0x9aa6b4, {metalness: 0.9, roughness: 0.25}));
    const vm = new T.MeshPhysicalMaterial({color: 0xbfe6ff, transparent: true, opacity: 0.2, roughness: 0.05, side: T.DoubleSide, depthWrite: false}); if (f) S.fr.push([vm, 0.2]); faixa(0.34, 0.95, l * (ZF + 0.09), 0.02, vm);
    const c = new T.Mesh(new T.TubeGeometry(caminho(1.0), 220, 0.045, 12, false), mk(0x15181d, {roughness: 0.5, metalness: 0})); c.position.z = l * (ZF + 0.1); cena.add(c); };
  lado(1); lado(-1);
  // escovas: base amarela + cerdas pretas
  S.esc = []; for (const l of [-1, 1]) { const bm = std(0xf4b400, {roughness: 0.5, emissive: 0xffa000, emissiveIntensity: 0, transparent: true}), cm = std(0x14171c, {roughness: 0.9, metalness: 0, transparent: true}); if (l > 0) S.fr.push([bm, 1], [cm, 1]); S.esc.push(bm); faixa(0.095, 0.135, l > 0 ? ZF - 0.025 : -ZF, 0.025, bm);
    const n = 5200, im = new T.InstancedMesh(new T.CylinderGeometry(0.0026, 0.0016, 0.062, 5), cm, n), o = S.o; for (let i = 0; i < n; i++) { const x = -0.8 + (xt + 1.6) * (i + A.aleat()) / n, y = NS[Math.round(420 * Math.min(1, Math.max(0, x / xt)))][1]; o.position.set(x, y + 0.107 + A.aleat() * 0.016, l * (ZF - 0.052)); o.rotation.set(Math.PI / 2 + l * 0.25 + (A.aleat() - 0.5) * 0.25, 0, (A.aleat() - 0.5) * 0.3); o.scale.setScalar(1); o.updateMatrix(); im.setMatrixAt(i, o.matrix); } cena.add(im); }
  // linha do vão perigoso (entre degrau e rodapé)
  S.vM = new T.MeshBasicMaterial({color: 0xff3838, transparent: true, opacity: 0}); S.vao = faixa(-0.03, 0.085, ZF - 0.035, 0.03, S.vM, 0.0, xt);
  // tênis num degrau
  const tn = new T.Group(); cena.add(tn); S.tn = tn; const bra = std(0xffffff, {roughness: 0.55, metalness: 0}), cor2 = std(0xe5484d, {roughness: 0.6, metalness: 0}), jeans = std(0x35507e, {roughness: 0.95, metalness: 0});
  const pe = (z) => { const g = new T.Group(); g.position.z = z; tn.add(g); const sola = new T.Shape(); sola.moveTo(-0.13, -0.045); sola.quadraticCurveTo(-0.15, 0, -0.13, 0.042); sola.quadraticCurveTo(0.02, 0.05, 0.1, 0.056); sola.quadraticCurveTo(0.175, 0.04, 0.17, -0.005); sola.quadraticCurveTo(0.15, -0.052, 0.08, -0.052); sola.quadraticCurveTo(0, -0.04, -0.13, -0.045); const sg = new T.ExtrudeGeometry(sola, {depth: 0.03, bevelEnabled: true, bevelSize: 0.006, bevelThickness: 0.006, bevelSegments: 3, curveSegments: 14}); sg.rotateX(-Math.PI / 2); const s = new T.Mesh(sg, bra); s.position.y = 0.022; g.add(s);
    const cab = new T.Mesh(new T.SphereGeometry(1, 28, 20), cor2); cab.scale.set(0.09, 0.055, 0.05); cab.position.set(0.075, 0.066, 0.0); g.add(cab); const cp = new T.Mesh(new T.SphereGeometry(1, 28, 20), cor2); cp.scale.set(0.105, 0.085, 0.049); cp.position.set(-0.035, 0.08, 0); g.add(cp); for (let k = 0; k < 4; k++) { const c = new T.Mesh(new T.CylinderGeometry(0.0045, 0.0045, 0.055, 8), bra); c.rotation.x = Math.PI / 2; c.position.set(0.02 + k * 0.022, 0.132 - k * 0.012, 0); g.add(c); }
    const pn = new T.Mesh(new T.CylinderGeometry(0.075, 0.07, 0.75, 22), jeans); pn.position.set(-0.055, 0.5, 0); g.add(pn); const br = new T.Mesh(new T.TorusGeometry(0.066, 0.012, 8, 26), std(0x2b4168, {roughness: 0.95, metalness: 0})); br.rotation.x = Math.PI / 2; br.position.set(-0.055, 0.135, 0); g.add(br); };
  pe(0.405); pe(-0.12);
};

window.posar = (e) => {
  const S = window._S, cam = window._cam, O = S.o; let n = 0;
  S.deg.forEach((g, i) => { const [x, y, a] = C(e.s + i * PR); g.position.set(x, y, 0); g.rotation.z = a; });
  for (let i = 0; i < ND; i++) { const p = pos(e.s + i * PR, RC), q = pos(e.s + (i + 1) * PR, RC); for (const z of [-0.645, 0.645]) { O.position.set((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, z); O.rotation.set(0, 0, Math.atan2(q[1] - p[1], q[0] - p[0])); O.scale.set(Math.hypot(q[0] - p[0], q[1] - p[1]) / PR, 1, 1); O.updateMatrix(); S.elos.setMatrixAt(n++, O.matrix); } } S.elos.instanceMatrix.needsUpdate = true;
  S.eng.forEach(g => { g.rotation.z = -e.s / RV; });
  S.tA.emissiveIntensity = 1.1 * e.brT; S.tV.emissiveIntensity = 1.1 * e.brT; S.esc.forEach(m => { m.emissiveIntensity = 0.7 * e.brE; });
  S.fr.forEach(([m, op]) => { m.opacity = op * (1 - e.corte); m.visible = e.corte < 0.98; m.depthWrite = op > 0.5 && e.corte < 0.3; });
  S.verde.color.lerpColors(S.cA, S.cV, e.marca); S.verde.emissiveIntensity = 0.45 * e.marca; S.verde.metalness = 0.85 - 0.4 * e.marca;
  S.vM.opacity = e.brG * (0.55 + 0.45 * Math.sin(e.t * 9)); S.vao.visible = e.brG > 0.02;
  const [tx, ty] = C(e.s + e.pe * PR); S.tn.position.set(tx, ty + 0.012, 0); S.tn.visible = e.tenis > 0.5;
  cam.fov = e.fov; cam.updateProjectionMatrix();
  let c = e.cam, a = e.alvo; if (e.segue > 0) { const q = [tx * e.segue, ty * e.segue, 0]; c = c.map((v, i) => v + q[i]); a = a.map((v, i) => v + q[i]); } cam.position.set(...c); cam.lookAt(...a);
};
