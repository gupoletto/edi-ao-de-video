// Aparelho de mudança de via (AMV): via reta ao longo de x e um ramal que sai para +z com raio R. Duas agulhas (lâminas
// afiladas, amarelas) giram alguns centímetros; o friso da roda segue a lâmina fechada. Onde o trilho do ramal cruza o da
// reta fica o jacaré ("frog", laranja), com uma falha no trilho; contratrilhos azuis seguram a roda do outro lado.
// 1 unidade = 1 m. Estado: cam, alvo, fov, t, chave 0..1 (0 = reta, 1 = ramal), rod [s, opacidade] (rodeiro solto),
// pulo 0..1 (tranco no jacaré), trem {s, op}, brL / brF / brC 0..1 (destaque das lâminas, jacaré e contratrilho), ramal
// 0..1 (o caminho escolhido pintado no chão), faisca 0..1.
import * as A from 'http://cena.local/ambiente.js';

const G = 0.7525, R = 95, HEEL = 7.2, ABRE = 0.15, XJ = Math.sqrt(2 * R * 2 * G), R0 = 0.46, XR = 46;   // XJ = jacaré; XR = fim da curva
const zb = (x) => x <= 0 ? 0 : x < XR ? x * x / (2 * R) : XR * XR / (2 * R) + (x - XR) * XR / R;
const db = (x) => x <= 0 ? 0 : Math.min(x, XR) / R;
const ramal = (s, x, y, z) => { const p = Math.atan(db(s)); return [s + x * Math.cos(p) - z * Math.sin(p), y, zb(s) + x * Math.sin(p) + z * Math.cos(p)]; };
const reta = (s, x, y, z) => [s + x, y, z];
const HW = 0.036;

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.03; camera.far = 1600; camera.updateProjectionMatrix();
  r.toneMappingExposure = 0.85;
  A.reiniciar(29);
  A.ceu(T, cena, {sol: [-0.45, 0.45, 0.55], topo: [0.16, 0.27, 0.55], meio: [0.62, 0.66, 0.80], baixo: [0.98, 0.84, 0.70], neblina: 0xe6d3c4, perto: 170, longe: 760});
  A.reflexos(T, r, cena, {forca: 0.5});
  const S = {T}; window._S = S; window._cam = camera;
  A.nuvens(T, cena, {n: 24, y: [90, 150], x: [-600, 700], z: [-700, -200]}); A.grama(T, cena, {tam: 1800, cor: 0x7f9a4c, y: -0.62}); A.morros(T, cena, {n: 26, dist: 520, cor: 0x8f9f74});
  for (let i = 0; i < 170; i++) { const x = -200 + A.aleat() * 420, z = (A.aleat() < 0.5 ? -1 : 1) * (14 + A.aleat() * 70); if (x > -5 && z > 0 && Math.abs(z - zb(x)) < 13) continue; const a = A.arvore(T, cena, x, z, {altura: 6 + A.aleat() * 6, copa: 2.4 + A.aleat() * 1.8}); a.grupo.position.y = -0.62; }
  const std = (cor, o = {}) => new T.MeshStandardMaterial({color: cor, roughness: 0.5, metalness: 0.3, ...o});
  const brita = std(0x6f6a62, {roughness: 1, metalness: 0}), tr = std(0x86776c, {metalness: 0.75, roughness: 0.4}), topo = std(0xe6ebf0, {metalness: 0.95, roughness: 0.14});
  const lei = [[-3.0, -0.62], [-1.75, -0.23], [1.75, -0.23], [3.0, -0.62]];
  cena.add(A.varrer(T, reta, lei, -200, 260, 4, brita)); cena.add(A.varrer(T, ramal, lei.map(([z, y]) => [z, y - 0.004]), 0, 240, 1.5, brita));
  const o = new T.Object3D(), np = 15000, ped = new T.InstancedMesh(new T.DodecahedronGeometry(0.05, 0), std(0xffffff, {roughness: 1, metalness: 0, flatShading: true}), np), cr = [0x9a948a, 0x7d7870, 0xaaa49a, 0x6c6862].map(c => new T.Color(c));
  for (let i = 0; i < np; i++) { const s = -14 + A.aleat() * 52, z = -2.0 + A.aleat() * 4.0, f = i % 2 && s > 0 ? ramal : reta; o.position.set(...f(s, 0, -0.23 - Math.max(0, Math.abs(z) - 1.75) * 0.31, z)); o.rotation.set(A.aleat() * 6, A.aleat() * 6, 0); o.scale.setScalar(0.6 + A.aleat() * 0.9); o.updateMatrix(); ped.setMatrixAt(i, o.matrix); ped.setColorAt(i, cr[i % 4]); } cena.add(ped);
  // dormentes: compridos na zona do desvio, depois separados
  const dl = []; for (let s = -200; s < 260; s += 0.62) { const l = zb(s); if (s > 0 && l < 2.9) dl.push([s, l / 2, 2.5 + l, 0]); else { dl.push([s, 0, 2.5, 0]); } } for (let s = Math.sqrt(2 * R * 2.9); s < 240; s += 0.62) { const [x, , z] = ramal(s, 0, 0, 0); dl.push([x, z, 2.5, -Math.atan(db(s))]); }
  const dor = new T.InstancedMesh(new T.BoxGeometry(0.25, 0.16, 1), std(0x8a6a4c, {roughness: 0.95, metalness: 0}), dl.length); dl.forEach(([x, z, w, a], i) => { o.position.set(x, -0.2, z); o.rotation.set(0, a, 0); o.scale.set(1, 1, w); o.updateMatrix(); dor.setMatrixAt(i, o.matrix); }); cena.add(dor);
  // trilhos fixos: perfil completo; quebra no jacaré
  const perfil = (c) => [[c - 0.075, -0.12], [c - 0.07, -0.1], [c - 0.012, -0.085], [c - 0.012, -0.035], [c - HW, -0.026], [c - HW, -0.004], [c + HW, -0.004], [c + HW, -0.026], [c + 0.012, -0.035], [c + 0.012, -0.085], [c + 0.07, -0.1], [c + 0.075, -0.12]], pista = (c) => [[c - 0.034, -0.006], [c - 0.03, 0], [c + 0.03, 0], [c + 0.034, -0.006]];
  const trilho = (f, c, a, b, m1 = tr, m2 = topo) => { cena.add(A.varrer(T, f, perfil(c), a, b, 0.75, m1)); cena.add(A.varrer(T, f, pista(c), a, b, 0.75, m2)); };
  trilho(reta, -G, -200, 260); trilho(reta, G, -200, 0); trilho(ramal, G, 0, 240);                     // trilhos de encosto
  const LJ = 0.42; trilho(reta, G, HEEL, XJ - LJ); trilho(ramal, -G, HEEL, XJ - LJ); trilho(reta, G, XJ + 0.12, 260); trilho(ramal, -G, XJ + 0.12, 240);
  // jacaré: pontas das asas abrindo e o coração em V
  S.jac = std(0xff8a2a, {metalness: 0.7, roughness: 0.3, emissive: 0xff5a00, emissiveIntensity: 0});
  const asa = (f, c, l) => { const g = (s, x, y, z) => f(s, x, y, z + l * 0.055 * Math.min(1, Math.max(0, (s - XJ + LJ) / 0.5)) + l * 0.16 * Math.max(0, s - XJ - 0.35)); cena.add(A.varrer(T, g, [[c - HW, -0.12], [c - HW, 0.002], [c + HW, 0.002], [c + HW, -0.12]], XJ - LJ - 0.5, XJ + 0.75, 0.08, S.jac)); };
  asa(reta, G, 1); asa(ramal, -G, -1);
  for (const [f, c] of [[reta, G], [ramal, -G]]) cena.add(A.varrer(T, f, [[c - HW, -0.12], [c - HW, 0.001], [c + HW, 0.001], [c + HW, -0.12]], XJ + 0.12, XJ + 1.7, 0.2, S.jac));
  S.hj = A.brilho(T, 0xff8a2a, 1.6); S.hj.position.set(XJ, 0.1, G); cena.add(S.hj);
  // contratrilhos
  S.con = std(0x3f8cff, {metalness: 0.6, roughness: 0.3, emissive: 0x1a60ff, emissiveIntensity: 0});
  const contra = (f, c, l) => { const g = (s, x, y, z) => { const u = Math.abs(s - XJ - 0.2) - 1.3; return f(s, x, y, z + l * Math.max(0, u) * 0.12); }; const m = c + l * 0.115; cena.add(A.varrer(T, g, [[m - 0.028, -0.1], [m - 0.028, 0.03], [m + 0.028, 0.03], [m + 0.028, -0.1]], XJ - 1.7, XJ + 2.1, 0.12, S.con)); };
  contra(reta, -G, 1); contra(ramal, G, -1);
  // lâminas móveis (malha refeita a cada quadro) + barra e motor
  S.lam = std(0xffcf3a, {metalness: 0.75, roughness: 0.22, emissive: 0xffa000, emissiveIntensity: 0, side: T.DoubleSide}); S.lams = [0, 1].map(() => { const m = new T.Mesh(new T.BufferGeometry(), S.lam); m.frustumCulled = false; cena.add(m); return m; });
  S.bar = new T.Group(); cena.add(S.bar); for (const x of [0.45, 2.1]) { const b = new T.Mesh(new T.BoxGeometry(0.07, 0.035, x < 1 ? 3.3 : 1.6), std(0xd6dce3, {metalness: 0.8, roughness: 0.25})); b.position.set(x, -0.09, x < 1 ? -0.75 : 0); S.bar.add(b); }
  const cx = new T.Mesh(new T.BoxGeometry(0.75, 0.42, 1.0), std(0xe8b11f, {roughness: 0.4})); cx.position.set(0.45, 0.02, -2.75); cena.add(cx); const tp = new T.Mesh(new T.BoxGeometry(0.8, 0.06, 1.05), std(0x3a3f47)); tp.position.set(0.45, 0.25, -2.75); cena.add(tp);
  S.luz = A.brilho(T, 0x54ff7a, 0.9); S.luz.position.set(0.45, 0.42, -2.3); cena.add(S.luz);
  // caminho escolhido
  S.cam = [reta, ramal].map(f => { const m = A.varrer(T, f, [[-0.32, -0.11], [0.32, -0.11], [0.32, -0.1], [-0.32, -0.1]], -30, 200, 1.0, new T.MeshBasicMaterial({color: 0x46e07a, transparent: true, opacity: 0.55, depthWrite: false})); cena.add(m); return m; });
  // rodeiro
  S.rod = new T.Group(); cena.add(S.rod); S.gir = new T.Group(); S.gir.position.y = R0; S.rod.add(S.gir); const ac = std(0xb4bcc6, {metalness: 0.9, roughness: 0.25, transparent: true}), pi = std(0xf1f4f7, {metalness: 0.95, roughness: 0.1, transparent: true}), al = std(0x5f6975, {metalness: 0.7, roughness: 0.45, transparent: true}); S.rm = [ac, pi, al]; S.rm.forEach(m => { m.side = T.DoubleSide; });
  const ex = new T.Mesh(new T.CylinderGeometry(0.085, 0.085, 1.75, 32), ac); ex.rotation.x = Math.PI / 2; S.gir.add(ex);
  for (const l of [-1, 1]) { const lat = (p, m) => { const x = new T.Mesh(new T.LatheGeometry(p.map(a => new T.Vector2(...a)), 72), m); x.rotation.x = Math.PI / 2 * l; const q = new T.Group(); q.position.z = l * G; q.add(x); S.gir.add(q); };
    lat([[0.1, -0.08], [R0 - 0.08, -0.09], [R0 + 0.028, -0.088], [R0 + 0.036, -0.07], [R0 + 0.03, -0.052], [R0 + 0.004, -0.045]], ac); lat([[R0 + 0.004, -0.045], [R0 - 0.003, 0.08]], pi); lat([[R0 - 0.003, 0.08], [R0 - 0.09, 0.08], [R0 - 0.11, 0.03], [0.17, 0.02], [0.15, 0.09], [0.1, 0.09]], al);
    for (let k = 0; k < 6; k++) { const m = std(k ? 0x30363f : 0xffc83a, {transparent: true}); S.rm.push(m); const f = new T.Mesh(new T.CylinderGeometry(0.045, 0.045, 0.02, 18), m); f.rotation.x = Math.PI / 2; f.position.set(Math.cos(k * 1.047) * 0.26, Math.sin(k * 1.047) * 0.26, l * (G + 0.028)); S.gir.add(f); } }
  S.fr = [-1, 1].map(l => { const m = new T.Mesh(new T.TorusGeometry(R0 + 0.036, 0.013, 10, 80), new T.MeshBasicMaterial({color: 0xff4a6a, transparent: true})); m.position.z = l * (G - 0.07); S.gir.add(m); return m; });
  S.fb = A.brilho(T, 0xffc070, 0.7); cena.add(S.fb);
  // trem
  S.mt = []; const mm = (cor, o2 = {}) => { const m = std(cor, {transparent: true, ...o2}); S.mt.push(m); return m; }; const pecas = A.vagoes(T, mm); S.vag = []; for (let c = 0; c < 10; c++) { const g = pecas(c === 0); cena.add(g); S.vag.push({g, off: -6.6 - 13.8 * c}); }
};

function lamina(S, m, f, c, dir, abre) {   // f = via da lâmina, c = trilho; encosta no trilho de encosto e abre para dentro
  const T = S.T, n = 48, pos = [], idx = [], bit = [];
  for (let i = 0; i <= n; i++) {
    const s = i / n * HEEL, d = abre * ABRE * (1 - s / HEEL), [x, , zc] = f(s, 0, 0, c), enc = c < 0 ? -G + HW : ramal(s, 0, 0, G)[2] - HW;   // borda interna do trilho de encosto
    let a = zc - HW, b = zc + HW; if (c < 0) a = Math.max(a, enc); else b = Math.min(b, enc); if (b - a < 0.008) { if (c < 0) b = a + 0.008; else a = b - 0.008; }
    const y = 0.004 - 0.02 * Math.max(0, 1 - s / 0.9); pos.push(x, -0.11, a + dir * d, x, y, a + dir * d, x, y, b + dir * d, x, -0.11, b + dir * d);
  }
  for (let i = 0; i < n; i++) for (let j = 0; j < 4; j++) { const p = i * 4 + j, q = i * 4 + (j + 1) % 4; idx.push(p, q, p + 4, q, q + 4, p + 4); } idx.push(0, 1, 2, 0, 2, 3);
  let g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g = g.toNonIndexed(); g.computeVertexNormals(); m.geometry.dispose(); m.geometry = g;
}

window.posar = (e) => {
  const S = window._S, cam = window._cam, k = e.chave;
  lamina(S, S.lams[0], ramal, -G, 1, 1 - k); lamina(S, S.lams[1], reta, G, -1, k); S.bar.position.z = ABRE * 0.93 * (0.5 - k);
  S.lam.emissiveIntensity = 0.55 * e.brL; S.jac.emissiveIntensity = 0.8 * e.brF; S.con.emissiveIntensity = 0.9 * e.brC; S.hj.material.opacity = 0.7 * e.brF; S.luz.material.color.set(k > 0.98 || k < 0.02 ? 0x54ff7a : 0xff5040);
  S.cam[0].visible = e.ramal > 0.02 && k < 0.5; S.cam[1].visible = e.ramal > 0.02 && k >= 0.5; S.cam.forEach(m => { m.material.opacity = 0.5 * e.ramal * (0.75 + 0.25 * Math.sin(e.t * 5)); });
  const via = k >= 0.5 ? ramal : reta, [s, op] = e.rod, p = via(s, 0, 0, 0); S.rod.visible = op > 0.02; S.rod.position.set(p[0], -0.012 * e.pulo, p[2]); S.rod.rotation.y = k >= 0.5 ? -Math.atan(db(s)) : 0; S.rod.rotation.x = 0.012 * e.pulo; S.gir.rotation.z = -s / R0; S.rm.forEach(m => { m.opacity = op; m.depthWrite = op > 0.6; }); S.fr.forEach(m => { m.material.opacity = 0.9 * op * e.brL; m.visible = e.brL > 0.02; });
  S.fb.position.set(XJ, 0.03, G); S.fb.material.opacity = e.faisca;
  S.mt.forEach(m => { m.opacity = e.trem.op; m.depthWrite = e.trem.op > 0.6; }); S.vag.forEach(({g, off}) => { const q = e.trem.s + off, a = via(q - 4.3, 0, 0, 0), b = via(q + 4.3, 0, 0, 0); g.visible = e.trem.op > 0.01; g.position.set((a[0] + b[0]) / 2, 0, (a[2] + b[2]) / 2); g.rotation.y = Math.atan2(-(b[2] - a[2]), b[0] - a[0]); });
  cam.fov = e.fov; cam.updateProjectionMatrix(); cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
