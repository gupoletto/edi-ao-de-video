// Como o trem faz a curva: via de verdade (brita, dormentes, trilhos) ao longo de um caminho com curvas; o trem passa,
// fica transparente e sobra o rodeiro (duas rodas CÔNICAS presas no mesmo eixo). Os anéis coloridos mostram onde cada
// roda encosta no trilho: na curva o eixo escorrega para fora e a roda de fora rola no lado gordo do cone.
// O referencial da câmera anda com o rodeiro: x = para a frente, y = para cima, z = para a direita (fora da curva).
// 1 unidade = 1 m; cone e deslocamento exagerados (~10x). Estado: cam, alvo (nesse referencial), fov, t, s (m andados),
// desl (m, + = para fora), giro (rad), trem 0..1 (opacidade), aneis 0..1, cone 0..1 (linhas do cone), rastro [s0, s1]
// (trecho pintado nos trilhos), faisca 0..1 (friso raspando).
import * as A from 'http://cena.local/ambiente.js';

const R0 = 0.46, LAM = 0.55, ZT = 0.7525, DS = 0.5, S0 = -160, S1 = 420;   // raio médio, conicidade, trilho, malha do caminho
const curv = (s) => { const r = (a, b) => { const x = Math.min(1, Math.max(0, (s - a) / (b - a))); return x * x * (3 - 2 * x); }; return (1 - r(96, 112)) / 210 + r(128, 146) / 62 - r(215, 240) / 62; };
const TAB = [];
{ let x = 0, z = 0, p = 0; const n = Math.round((S1 - S0) / DS); for (let i = 0; i <= n; i++) { TAB.push([x, z, p]); const s = S0 + i * DS, pm = p + curv(s + DS / 2) * DS / 2; x += Math.cos(pm) * DS; z -= Math.sin(pm) * DS; p += curv(s + DS / 2) * DS; } }
function pose(s) { const u = Math.min(TAB.length - 1.001, Math.max(0, (s - S0) / DS)), i = Math.floor(u), f = u - i, a = TAB[i], b = TAB[i + 1]; return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f]; }
const mundo = (s, x, y, z) => { const [px, pz, p] = pose(s); return [px + x * Math.cos(p) + z * Math.sin(p), y, pz - x * Math.sin(p) + z * Math.cos(p)]; };

function varrer(T, perfil, s0, s1, passo, mat) {   // perfil fechado [[z, y]...] ao longo do caminho
  const n = Math.ceil((s1 - s0) / passo), m = perfil.length, pos = [], idx = [];
  for (let i = 0; i <= n; i++) for (const [z, y] of perfil) pos.push(...mundo(s0 + (s1 - s0) * i / n, 0, y, z));
  for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const a = i * m + j, b = i * m + (j + 1) % m; idx.push(a, b, a + m, b, b + m, a + m); }
  let g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g = g.toNonIndexed(); g.computeVertexNormals();
  const o = new T.Mesh(g, mat); o.userData = {s0, s1, n, m}; mat.side = T.DoubleSide; return o;
}

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.03; camera.far = 1500; camera.updateProjectionMatrix();
  r.toneMappingExposure = 0.8;
  A.reiniciar(12);
  A.ceu(T, cena, {sol: [0.35, 0.42, 0.6], neblina: 0xd3e2ef, perto: 180, longe: 760});
  A.reflexos(T, r, cena, {forca: 0.5});
  const S = {T}; window._S = S; window._cam = camera;
  A.nuvens(T, cena, {n: 26, y: [90, 150], x: [-600, 700], z: [-700, -200]}); A.nuvens(T, cena, {n: 16, y: [90, 150], x: [-600, 700], z: [200, 600]});
  A.grama(T, cena, {tam: 1800, cor: 0x6f9e48, y: -0.62}); A.morros(T, cena, {n: 26, dist: 520});
  for (let i = 0; i < 190; i++) { const s = S0 + A.aleat() * (S1 - S0), l = A.aleat() < 0.5 ? -1 : 1, d = 14 + A.aleat() * 60, [x, , z] = mundo(s, 0, 0, l * d); let livre = true; for (let q = 0; q < TAB.length; q += 12) if (Math.hypot(TAB[q][0] - x, TAB[q][1] - z) < 11) { livre = false; break; } if (livre) { const a = A.arvore(T, cena, x, z, {altura: 6 + A.aleat() * 6, copa: 2.4 + A.aleat() * 1.8}); a.grupo.position.y = -0.62; } }
  const std = (cor, o = {}) => new T.MeshStandardMaterial({color: cor, roughness: 0.5, metalness: 0.3, ...o});
  // brita + dormentes + trilhos
  cena.add(varrer(T, [[-3.0, -0.62], [-1.75, -0.23], [1.75, -0.23], [3.0, -0.62]], S0, S1, 1.5, std(0x6f6a62, {roughness: 1, metalness: 0})));
  const np = 15000, ped = new T.InstancedMesh(new T.DodecahedronGeometry(0.05, 0), std(0xffffff, {roughness: 1, metalness: 0, flatShading: true}), np), o = new T.Object3D(), cr = [0x9a948a, 0x7d7870, 0xaaa49a, 0x6c6862].map(c => new T.Color(c));
  for (let i = 0; i < np; i++) { const s = 92 + A.aleat() * 95, z = -2.0 + A.aleat() * 4.0; o.position.set(...mundo(s, 0, -0.23 - Math.max(0, Math.abs(z) - 1.75) * 0.31, z)); o.rotation.set(A.aleat() * 6, A.aleat() * 6, 0); o.scale.setScalar(0.6 + A.aleat() * 0.9); o.updateMatrix(); ped.setMatrixAt(i, o.matrix); ped.setColorAt(i, cr[i % 4]); }
  cena.add(ped);
  const nd = Math.floor((S1 - S0) / 0.65), dor = new T.InstancedMesh(new T.BoxGeometry(0.25, 0.16, 2.5), std(0x9c968a, {roughness: 0.95, metalness: 0}), nd);
  for (let i = 0; i < nd; i++) { const s = S0 + i * 0.65; o.position.set(...mundo(s, 0, -0.2, 0)); o.rotation.set(0, pose(s)[2], 0); o.scale.setScalar(1); o.updateMatrix(); dor.setMatrixAt(i, o.matrix); } cena.add(dor);
  const tr = std(0x8f7f74, {metalness: 0.75, roughness: 0.4}), topo = std(0xe6ebf0, {metalness: 0.95, roughness: 0.14});
  for (const l of [-1, 1]) {
    const c = l * ZT; cena.add(varrer(T, [[c - 0.075, -0.12], [c - 0.07, -0.1], [c - 0.012, -0.085], [c - 0.012, -0.035], [c - 0.036, -0.026], [c - 0.036, -0.004], [c + 0.036, -0.004], [c + 0.036, -0.026], [c + 0.012, -0.035], [c + 0.012, -0.085], [c + 0.07, -0.1], [c + 0.075, -0.12]], S0, S1, 0.75, tr));
    cena.add(varrer(T, [[c - 0.034, -0.006], [c - 0.03, 0.0], [c + 0.03, 0.0], [c + 0.034, -0.006]], S0, S1, 0.75, topo));
  }
  // rastros pintados nos trilhos (azul = de fora, vermelho = de dentro)
  S.ras = [[1, 0x2aa0ff], [-1, 0xff4a3a]].map(([l, cor]) => { const m = varrer(T, [[l * ZT - 0.03, 0.002], [l * ZT + 0.03, 0.002], [l * ZT + 0.03, 0.004], [l * ZT - 0.03, 0.004]], 60, 300, 0.25, new T.MeshBasicMaterial({color: cor})); cena.add(m); return m; });
  // ---------- rodeiro ----------
  S.rod = new T.Group(); cena.add(S.rod); S.inc = new T.Group(); S.rod.add(S.inc); S.gir = new T.Group(); S.inc.add(S.gir);
  const roda = std(0xb4bcc6, {metalness: 0.9, roughness: 0.25}), pista = std(0xf1f4f7, {metalness: 0.95, roughness: 0.1}), alma = std(0x5f6975, {metalness: 0.7, roughness: 0.45});
  const eixo = new T.Mesh(new T.CylinderGeometry(0.085, 0.085, 1.75, 32), roda); eixo.rotation.x = Math.PI / 2; S.gir.add(eixo);
  for (const l of [-1, 1]) {
    // perfil (raio, z a partir do centro do trilho; negativo = lado de dentro da via): friso, garganta, pista cônica
    const rr = (u) => R0 - LAM * u, pf = [[0.1, -0.085], [0.12, -0.105], [R0 - 0.1, -0.075], [R0 - 0.08, -0.12], [R0 + 0.05, -0.12], [R0 + 0.075, -0.105], [R0 + 0.068, -0.088], [rr(-0.075) + 0.004, -0.076], [rr(-0.07), -0.07]];
    const pc = [[rr(-0.07), -0.07], [rr(0.1), 0.1]], pe = [[rr(0.1), 0.1], [R0 - 0.1, 0.1], [R0 - 0.12, 0.03], [0.17, 0.02], [0.15, 0.09], [0.1, 0.09]];
    const lat = (p, m) => { const g = new T.LatheGeometry(p.map(([a, b]) => new T.Vector2(a, b)), 72); const x = new T.Mesh(g, m); m.side = T.DoubleSide; x.rotation.x = Math.PI / 2 * l; const q = new T.Group(); q.position.z = l * ZT; q.add(x); S.gir.add(q); return q; };
    lat(pf, roda); lat(pc, pista); lat(pe, alma);
    for (let k = 0; k < 6; k++) { const f = new T.Mesh(new T.CylinderGeometry(0.045, 0.045, 0.02, 18), std(k ? 0x30363f : 0xffc83a, {emissive: k ? 0 : 0xffb000, emissiveIntensity: 0.5})); f.rotation.x = Math.PI / 2; f.position.set(Math.cos(k * 1.047) * 0.26, Math.sin(k * 1.047) * 0.26, l * (ZT + 0.028)); S.gir.add(f); }
  }
  S.aneis = [[1, 0x2aa0ff], [-1, 0xff4a3a]].map(([l, cor]) => { const m = new T.Mesh(new T.TorusGeometry(1, 0.016, 10, 90), new T.MeshBasicMaterial({color: cor, transparent: true})); S.inc.add(m); return {m, l}; });
  // linhas do cone: prolongam a pista até o vértice, dos dois lados
  S.linM = new T.MeshBasicMaterial({color: 0xffd23c, transparent: true, depthTest: false}); S.lin = [];
  for (const l of [-1, 1]) for (const v of [-1, 1]) { const a = new T.Vector3(0, v * (R0 + LAM * 0.1), l * (ZT - 0.1)), b = new T.Vector3(0, v * (R0 - LAM * 0.42), l * (ZT + 0.42)), d = b.clone().sub(a), c = new T.Mesh(new T.CylinderGeometry(0.008, 0.008, d.length(), 8), S.linM); c.position.copy(a).addScaledVector(d, 0.5); c.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), d.normalize()); c.renderOrder = 9; S.inc.add(c); }
  // faíscas do friso
  const nf = 140, fg = new T.BufferGeometry(); S.nf = nf; S.fp = new Float32Array(nf * 3); fg.setAttribute('position', new T.BufferAttribute(S.fp, 3));
  S.fa = new T.Points(fg, new T.PointsMaterial({color: 0xffc860, size: 0.022, transparent: true, depthWrite: false, blending: T.AdditiveBlending})); S.fa.frustumCulled = false; S.rod.add(S.fa); S.fb = A.brilho(T, 0xffa030, 0.45); S.fb.position.set(0, 0.0, ZT - 0.05); S.rod.add(S.fb);
  // ---------- trem ----------
  S.mt = []; const mm = (cor, o2 = {}) => { const m = std(cor, {transparent: true, ...o2}); S.mt.push([m, m.opacity]); return m; };
  const verm = mm(0xd62f2a, {metalness: 0.35, roughness: 0.25}), cinza = mm(0xe9edf1, {metalness: 0.4, roughness: 0.3}), vid = mm(0x16202e, {metalness: 0.7, roughness: 0.08}), preto = mm(0x23272e, {roughness: 0.8}), farol = mm(0xfff4cf, {emissive: 0xfff0b8, emissiveIntensity: 2});
  const secao = (k) => { const s = new T.Shape(), w = 1.42 * k, y0 = 0.75, y1 = 0.75 + 2.75 * k, q = 0.42 * k; s.moveTo(-w, y0); s.lineTo(w, y0); s.lineTo(w, y1 - q); s.quadraticCurveTo(w, y1, w - q, y1); s.lineTo(-w + q, y1); s.quadraticCurveTo(-w, y1, -w, y1 - q); s.closePath(); return s; };
  S.vag = [];
  for (let c = 0; c < 9; c++) {
    const g = new T.Group(); cena.add(g); const L = 13.2, cab = c === 0;
    const corpo = new T.Mesh(new T.ExtrudeGeometry(secao(1), {depth: cab ? L - 3.2 : L, bevelEnabled: false, curveSegments: 10}), cinza); corpo.rotation.y = Math.PI / 2; corpo.position.x = -L / 2; g.add(corpo);
    if (cab) {   // frente aerodinâmica: casca contínua entre seções cada vez menores
      const N = 40, q = secao(1).getSpacedPoints(140), m = q.length, pos = [], idx = [];
      for (let i = 0; i <= N; i++) { const u = i / N, k = Math.max(0.03, Math.pow(1 - Math.pow(u, 2.3), 0.5)), x = L / 2 - 3.2 + 3.4 * u; for (const v of q) pos.push(x, 0.75 + (v.y - 0.75) * (0.42 + 0.58 * k) * (u > 0.999 ? 0.9 : 1) - 0.0 + 0.12 * (1 - k), v.x * (0.25 + 0.75 * k)); }
      for (let i = 0; i < N; i++) for (let j = 0; j < m - 1; j++) { const c0 = i * m + j; idx.push(c0, c0 + m, c0 + 1, c0 + 1, c0 + m, c0 + m + 1); }
      const cor = []; for (let i = 0; i <= N; i++) for (let j = 0; j < m; j++) { const y = pos[(i * m + j) * 3 + 1], z = Math.abs(pos[(i * m + j) * 3 + 2]), u = i / N, vd = u > 0.3 && u < 0.9 && y > 2.25 && z < 1.12; cor.push(...(vd ? [0.012, 0.02, 0.035] : y < 1.05 ? [0.75, 0.78, 0.8] : [0.66, 0.03, 0.025])); }
      const cen = pos.length / 3; pos.push(L / 2 + 0.24, 1.35, 0); for (let j = 0; j < m - 1; j++) idx.push(N * m + j, cen, N * m + j + 1);
      const g3 = new T.BufferGeometry(); g3.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); cor.push(0.66, 0.03, 0.025); g3.setAttribute('color', new T.Float32BufferAttribute(cor, 3)); g3.setIndex(idx); g3.computeVertexNormals(); g.add(new T.Mesh(g3, mm(0xffffff, {vertexColors: true, side: T.DoubleSide, metalness: 0.35, roughness: 0.2})));
      for (const z of [-0.72, 0.72]) { const f = new T.Mesh(new T.SphereGeometry(0.17, 16, 12), farol); f.position.set(L / 2 - 0.42, 1.3, z); g.add(f); } }
    for (const z of [-1.43, 1.43]) { const w = new T.Mesh(new T.BoxGeometry(cab ? L - 4.4 : L - 0.8, 0.85, 0.03), vid); w.position.set(cab ? -1.7 : 0, 2.35, z); g.add(w); const f = new T.Mesh(new T.BoxGeometry(cab ? L - 3.2 : L, 0.42, 0.035), verm); f.position.set(cab ? -1.6 : 0, 1.35, z); g.add(f); }
    if (!cab) { const fo = new T.Mesh(new T.BoxGeometry(0.5, 2.4, 2.5), preto); fo.position.set(L / 2 + 0.2, 2.0, 0); g.add(fo); }
    for (const x of cab ? [-4.3] : [-4.3, 4.3]) { const q = new T.Mesh(new T.BoxGeometry(3.2, 0.45, 2.3), preto); q.position.set(x, 0.62, 0); g.add(q); for (const dx of [-1.1, 1.1]) for (const z of [-0.78, 0.78]) { const rd = new T.Mesh(new T.CylinderGeometry(0.46, 0.46, 0.13, 24), preto); rd.rotation.x = Math.PI / 2; rd.position.set(x + dx, 0.46, z); g.add(rd); } }
    if (cab) { const q = new T.Mesh(new T.BoxGeometry(3.2, 0.4, 2.3), preto); q.position.set(3.2, 0.95, 0); g.add(q); }
    S.vag.push({g, off: 4.2 - 13.8 * c - (c ? 0 : 0) - 6.6 + (cab ? 0 : 0)});
  }
};

window.posar = (e) => {
  const S = window._S, cam = window._cam, [px, pz, p] = pose(e.s), d = e.desl;
  S.rod.position.set(px, 0, pz); S.rod.rotation.y = p;
  S.inc.position.set(0, R0, d); S.inc.rotation.x = -2 * LAM * d / (2 * ZT); S.gir.rotation.z = -e.giro;
  S.aneis.forEach(({m, l}) => { m.scale.setScalar(R0 + LAM * d * l + 0.004); m.position.z = l * ZT - d; m.material.opacity = e.aneis; m.visible = e.aneis > 0.02; });
  S.linM.opacity = e.cone; S.lin && 0; S.inc.children.forEach(c => { if (c.material === S.linM) c.visible = e.cone > 0.02; });
  S.ras.forEach(m => { const {s0, s1, n, m: k} = m.userData, f = (s) => Math.round(Math.min(1, Math.max(0, (s - s0) / (s1 - s0))) * n) * k * 6, a = f(e.rastro[0]), b = f(e.rastro[1]); m.visible = b > a; m.geometry.setDrawRange(a, Math.max(0, b - a)); });
  for (let i = 0; i < S.nf; i++) { const u = (i * 0.618 + e.t * 2.6) % 1, on = (i % 20) / 20 < e.faisca, a = Math.sin(i * 12.9), b = Math.sin(i * 78.2); S.fp[i * 3] = on ? -u * (0.5 + 0.35 * a) : 0; S.fp[i * 3 + 1] = on ? 0.02 + u * (0.45 + 0.3 * b) - 0.75 * u * u : -99; S.fp[i * 3 + 2] = ZT - 0.05 - u * (0.22 + 0.2 * Math.sin(i * 3.7)); }
  S.fa.geometry.attributes.position.needsUpdate = true; S.fb.material.opacity = e.faisca * (0.6 + 0.4 * Math.sin(e.t * 47) * Math.sin(e.t * 31));
  const tv = e.trem; S.mt.forEach(([m]) => { m.opacity = tv; m.depthWrite = tv > 0.6; });
  S.vag.forEach(({g, off}) => { g.visible = tv > 0.01; const [x, z, q] = pose(e.s + off); g.position.set(x, 0.0, z); g.rotation.y = q; });
  cam.fov = e.fov; cam.updateProjectionMatrix(); cam.position.set(...mundo(e.s, ...e.cam)); const al = mundo(e.s, ...e.alvo); cam.lookAt(...al);
};
