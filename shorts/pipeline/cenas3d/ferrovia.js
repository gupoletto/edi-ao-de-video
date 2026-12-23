// Por que os trilhos ficam sobre pedras (1 unidade = 1 m). A via corre ao longo de x e termina num corte em x = 20
// (obra), onde se vê o perfil: solo, lastro de brita (trapézio), dormentes de concreto, trilhos. Máquina socadora
// amarela, trem, setas de carga se espalhando no solo e chuva drenando pela brita.
// Estado: cam, alvo, fov, t, lastro 0..1 (altura), dorm 0..1 (frente dos dormentes), trilho 0..1 (frente dos
// trilhos), solda 0..1 (faíscas), soc {x, on, vib}, trem {x, on}, setas 0..1, chuva 0..1.
import * as A from 'http://cena.local/ambiente.js';

const XF = 20, X0 = -260, H = 0.45, BB = 2.6, BT = 1.7;   // corte, início, altura e meias-larguras do lastro
const ESP = 0.6, GAUGE = 0.7175;

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.05; camera.far = 2500; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.05;
  A.reiniciar(3);
  A.ceu(T, cena, {sol: [0.5, 0.5, 0.7]});
  A.nuvens(T, cena, {n: 16, z: [-500, 500], x: [-500, -100]});
  A.morros(T, cena, {n: 12, dist: 420});
  const S = {T};
  const g1 = A.grama(T, cena, {tam: 1200, y: 0}); g1.position.z = -604;
  const g2 = A.grama(T, cena, {tam: 1200, y: 0}); g2.position.z = 604;
  const g3 = A.grama(T, cena, {tam: 1200, y: 0}); g3.position.x = XF + 14 + 600;
  const terra = new T.MeshStandardMaterial({color: 0x7a5a3c, roughness: 1});
  const caixa = (x0, x1, y0, y1, z0, z1, mat) => { const m = new T.Mesh(new T.BoxGeometry(x1 - x0, y1 - y0, z1 - z0), mat); m.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); cena.add(m); return m; };
  caixa(-300, XF + 14, -3, -0.01, -30, -4, terra); caixa(-300, XF + 14, -3, -0.01, 4, 30, terra);
  caixa(XF, XF + 14, -3, -1.2, -4, 4, new T.MeshStandardMaterial({color: 0x5e4430, roughness: 1}));
  caixa(-300, XF, -3, 0, -4, 4, new T.MeshStandardMaterial({color: 0x8a6a48, roughness: 1}));   // plataforma compactada
  // lastro: prisma trapezoidal (cresce em altura) + pedras soltas na superfície perto da câmera e na face do corte
  const perfil = new T.Shape();
  perfil.moveTo(-BB, 0); perfil.lineTo(BB, 0); perfil.lineTo(BT, 1); perfil.lineTo(-BT, 1); perfil.closePath();
  const lg = new T.ExtrudeGeometry(perfil, {depth: XF - X0, bevelEnabled: false}); lg.rotateY(Math.PI / 2); lg.translate(X0, 0, 0);
  S.lastro = new T.Mesh(lg, new T.MeshStandardMaterial({color: 0x8d8a86, roughness: 1})); cena.add(S.lastro);
  const pg = new T.IcosahedronGeometry(1, 0);
  const n = 5200;
  S.pedras = new T.InstancedMesh(pg, new T.MeshStandardMaterial({color: 0xa29e98, roughness: 0.95, flatShading: true}), n);
  S.pedraBase = [];
  const m4 = new T.Matrix4(), q = new T.Quaternion(), e = new T.Euler();
  for (let i = 0; i < n; i++) {
    let x, y, z;
    const s = 0.05 + A.aleat() * 0.05;
    if (i < 1400) {           // face do corte
      const v = A.aleat(); y = v * 0.96; const w = BB + (BT - BB) * v; z = (A.aleat() * 2 - 1) * w; x = XF - A.aleat() * 0.06;
    } else {                  // superfície (topo e taludes) nos últimos 40 m
      x = XF - A.aleat() * 40; const side = A.aleat();
      if (side < 0.55) { y = 1; z = (A.aleat() * 2 - 1) * BT; } else { const v = A.aleat(); y = v; z = (side < 0.78 ? -1 : 1) * (BB + (BT - BB) * v); }
    }
    S.pedraBase.push([x, y, z, s]);
    e.set(A.aleat() * 3, A.aleat() * 3, A.aleat() * 3); q.setFromEuler(e);
    S.pedras.setMatrixAt(i, m4.compose(new T.Vector3(x, y * H, z), q, new T.Vector3(s, s * 0.8, s)));
    const c = 0.82 + A.aleat() * 0.3; S.pedras.setColorAt(i, new T.Color(c * 0.66, c * 0.64, c * 0.62));
  }
  cena.add(S.pedras);
  S.m4 = m4; S.q = q; S.e = e;
  // dormentes de concreto (instanciados)
  const nd = Math.floor((XF - X0) / ESP);
  S.nd = nd;
  S.dorm = new T.InstancedMesh(new T.BoxGeometry(0.26, 0.2, 2.6), new T.MeshStandardMaterial({color: 0xc9c6bf, roughness: 0.8}), nd);
  cena.add(S.dorm);
  // trilhos + grampos
  const aco = new T.MeshStandardMaterial({color: 0x8d8f94, metalness: 0.8, roughness: 0.35});
  S.trilhos = [-1, 1].map(s => {
    const g = new T.Group();
    const pe = new T.Mesh(new T.BoxGeometry(1, 0.03, 0.15), aco); pe.position.y = 0.015; g.add(pe);
    const alma = new T.Mesh(new T.BoxGeometry(1, 0.11, 0.03), aco); alma.position.y = 0.085; g.add(alma);
    const bol = new T.Mesh(new T.BoxGeometry(1, 0.045, 0.075), new T.MeshStandardMaterial({color: 0xc7cbd1, metalness: 0.9, roughness: 0.2})); bol.position.y = 0.16; g.add(bol);
    g.position.set(0, H + 0.2, s * GAUGE); cena.add(g); return g;
  });
  // faíscas de solda
  const nF = 90; S.nF = nF; S.fPos = new Float32Array(nF * 3);
  const fgeo = new T.BufferGeometry(); fgeo.setAttribute('position', new T.BufferAttribute(S.fPos, 3));
  S.fais = new T.Points(fgeo, new T.PointsMaterial({color: 0xffb040, size: 0.06, transparent: true, opacity: 0.95, depthWrite: false}));
  S.fais.frustumCulled = false; cena.add(S.fais);
  // socadora (amarela) sobre os trilhos
  const amar = new T.MeshStandardMaterial({color: 0xf2b21c, roughness: 0.5}), esc = new T.MeshStandardMaterial({color: 0x24262b, roughness: 0.7});
  S.soc = new T.Group(); cena.add(S.soc);
  const corpo = new T.Mesh(new T.BoxGeometry(9, 2.2, 2.8), amar); corpo.position.y = 2.1; S.soc.add(corpo);
  const cab = new T.Mesh(new T.BoxGeometry(2.2, 1.2, 2.8), new T.MeshStandardMaterial({color: 0x9fd0ff, roughness: 0.2, transparent: true, opacity: 0.7})); cab.position.set(3.4, 3.8, 0); S.soc.add(cab);
  const faixa = new T.Mesh(new T.BoxGeometry(9.02, 0.25, 2.82), new T.MeshStandardMaterial({color: 0xd23a2a})); faixa.position.y = 1.4; S.soc.add(faixa);
  for (const x of [-3.5, -2.5, 2.5, 3.5]) for (const z of [-GAUGE, GAUGE]) {
    const w = new T.Mesh(new T.CylinderGeometry(0.42, 0.42, 0.14, 18), esc); w.rotation.x = Math.PI / 2; w.position.set(x, 0.62, z); S.soc.add(w);
  }
  S.dentes = [];
  for (const x of [-0.3, 0.3]) for (const z of [-1.1, -0.35, 0.35, 1.1]) {
    const d = new T.Mesh(new T.BoxGeometry(0.08, 1.0, 0.08), new T.MeshStandardMaterial({color: 0x5e646c, metalness: 0.6, roughness: 0.4})); d.position.set(x, 0.6, z); S.soc.add(d); S.dentes.push(d);
  }
  // trem: locomotiva + 3 vagões
  S.trem = new T.Group(); cena.add(S.trem);
  const cores = [0x1f5fa8, 0xb8bcc4, 0xb8bcc4, 0xb8bcc4];
  for (let i = 0; i < 4; i++) {
    const v = new T.Group(); v.position.x = -i * 19;
    const c = new T.Mesh(new T.BoxGeometry(18, 3.2, 3.0), new T.MeshStandardMaterial({color: cores[i], roughness: 0.5, metalness: 0.2})); c.position.y = 2.6; v.add(c);
    const jan = new T.Mesh(new T.BoxGeometry(16, 0.7, 3.02), new T.MeshStandardMaterial({color: 0x1b2a3a, roughness: 0.2})); jan.position.y = 3.1; v.add(jan);
    if (i === 0) { const nariz = new T.Mesh(new T.BoxGeometry(2.4, 2.6, 2.96), new T.MeshStandardMaterial({color: 0xf2c230, roughness: 0.5})); nariz.position.set(9.6, 2.3, 0); v.add(nariz); }
    for (const x of [-6.5, 6.5]) for (const z of [-GAUGE, GAUGE]) {
      const w = new T.Mesh(new T.CylinderGeometry(0.46, 0.46, 0.12, 18), esc); w.rotation.x = Math.PI / 2; w.position.set(x, 0.62, z); v.add(w);
    }
    S.trem.add(v);
  }
  // setas de carga: das rodas para baixo, abrindo em leque no solo
  S.setas = new T.Group(); cena.add(S.setas);
  const sm = new T.MeshStandardMaterial({color: 0xff6a3a, emissive: 0xff4a1a, emissiveIntensity: 0.7});
  for (let i = 0; i < 7; i++) {
    const a = (i - 3) * 0.3, L = 3.0;
    const g = new T.Group();
    const h = new T.Mesh(new T.CylinderGeometry(0.09, 0.09, L, 8), sm); h.position.y = -L / 2; g.add(h);
    const p = new T.Mesh(new T.ConeGeometry(0.26, 0.5, 10), sm); p.rotation.x = Math.PI; p.position.y = -L - 0.1; g.add(p);
    g.rotation.x = a; g.position.set(XF + 0.15, 0.75, 0); S.setas.add(g);
  }
  // chuva + água drenando pela brita
  const mk = (nn, cor, tam) => { const pos = new Float32Array(nn * 3), gg = new T.BufferGeometry(); gg.setAttribute('position', new T.BufferAttribute(pos, 3)); const pts = new T.Points(gg, new T.PointsMaterial({color: cor, size: tam, transparent: true, opacity: 0.85, depthWrite: false})); pts.frustumCulled = false; cena.add(pts); return {n: nn, pos, pts}; };
  S.chuva = mk(500, 0xcfe6ff, 0.05); S.dren = mk(220, 0x3aa0ff, 0.09);
  for (let x = -250; x < 80; x += 15) for (const s of [-1, 1]) A.arvore(T, cena, x + A.aleat() * 6, s * (16 + A.aleat() * 12), {altura: 7 + A.aleat() * 4});
  window._S = S; window._cam = camera;
};

window.posar = (e) => {
  const S = window._S, cam = window._cam, T = S.T;
  const h = Math.max(0.001, e.lastro);
  S.lastro.scale.y = H * h; S.lastro.visible = e.lastro > 0.002;
  S.pedras.visible = e.lastro > 0.002;
  if (S._h !== h) {
    S.pedraBase.forEach(([x, y, z, s], i) => {
      S.e.set(i * 1.3, i * 0.7, i * 2.1); S.q.setFromEuler(S.e);
      S.pedras.setMatrixAt(i, S.m4.compose(new T.Vector3(x, y * H * h, z), S.q, new T.Vector3(s, s * 0.8, s)));
    });
    S.pedras.instanceMatrix.needsUpdate = true; S._h = h;
  }
  // dormentes: frente vem do fundo (x = X0 + ...) até o corte; os 30 m finais caem de cima
  const xd = X0 + (XF - X0) * e.dorm;
  const m4 = S.m4, q0 = new T.Quaternion(), one = new T.Vector3(1, 1, 1);
  for (let i = 0; i < S.nd; i++) {
    const x = XF - 0.3 - i * ESP;
    let y = H + 0.1, s = 1;
    if (x > xd) { if (x - xd < 4) y = H + 0.1 + (x - xd) * 0.3; else s = 0.0001; }
    m4.compose(new T.Vector3(x, y, 0), q0, new T.Vector3(s, s, s)); S.dorm.setMatrixAt(i, m4);
  }
  S.dorm.instanceMatrix.needsUpdate = true;
  const xt = X0 + (XF - X0) * e.trilho;
  S.trilhos.forEach(g => { g.visible = e.trilho > 0.001; g.scale.x = Math.max(0.01, xt - X0); g.position.x = (X0 + xt) / 2; });
  for (let i = 0; i < S.nF; i++) {
    if (e.solda < 0.02) { S.fPos[i * 3 + 1] = -999; continue; }
    const u = ((i * 0.618) + e.t * 2.4) % 1, a = i * 2.399, v = 0.6 + (i % 5) * 0.3;
    S.fPos[i * 3] = XF - 6 + Math.cos(a) * v * u; S.fPos[i * 3 + 1] = H + 0.4 + v * 1.4 * u - 3 * u * u; S.fPos[i * 3 + 2] = GAUGE + Math.sin(a) * v * u;
  }
  S.fais.geometry.attributes.position.needsUpdate = true;
  S.soc.visible = e.soc.on; S.soc.position.set(e.soc.x, H + 0.2 + 0.02 * Math.sin(e.t * 70) * e.soc.vib, 0);
  S.dentes.forEach((d, i) => { d.position.y = 0.6 - 0.25 * e.soc.vib * (0.5 + 0.5 * Math.sin(e.t * 50 + i)); });
  S.trem.visible = e.trem.on; S.trem.position.set(e.trem.x, H + 0.2, 0);
  S.setas.visible = e.setas > 0.02; S.setas.scale.setScalar(Math.max(0.01, e.setas));
  const C = S.chuva, D = S.dren;
  for (let i = 0; i < C.n; i++) {
    if (e.chuva < 0.02) { C.pos[i * 3 + 1] = -999; continue; }
    const u = ((i * 0.618) + e.t * 1.6) % 1;
    C.pos[i * 3] = XF - 10 + ((i * 0.377) % 1) * 12; C.pos[i * 3 + 1] = H + 0.3 + (1 - u) * 7; C.pos[i * 3 + 2] = ((i * 0.731) % 1 - 0.5) * 6;
  }
  C.pts.geometry.attributes.position.needsUpdate = true; C.pts.material.opacity = 0.8 * e.chuva;
  for (let i = 0; i < D.n; i++) {
    if (e.chuva < 0.02) { D.pos[i * 3 + 1] = -999; continue; }
    const u = ((i * 0.618) + e.t * 0.6) % 1, s = i % 2 ? 1 : -1, z0 = ((i * 0.37) % 1) * BT;
    D.pos[i * 3] = XF + 0.05; D.pos[i * 3 + 1] = H * (1 - u) - (u > 0.9 ? (u - 0.9) * 3 : 0); D.pos[i * 3 + 2] = s * (z0 + u * (BB - z0 + 0.6));
  }
  D.pts.geometry.attributes.position.needsUpdate = true; D.pts.material.opacity = 0.95 * e.chuva;
  cam.fov = e.fov; cam.updateProjectionMatrix();
  cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
