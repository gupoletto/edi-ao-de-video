// Guindaste de torre que cresce sozinho: torre de seções treliçadas (H m cada), gaiola de escalada amarela com macaco
// hidráulico, topo (giro, cabine, torre-cabeça, lança para -x, contra-lança com contrapesos para +x), carrinho com
// cabo e gancho. Prédio de concreto subindo ao lado (x < -6). A seção nova sobe pendurada, estaciona no trilho da
// gaiola, a gaiola sobe uma seção (abre o vão), a seção desliza para o vão e é parafusada.
// Estado: cam, alvo, fov, t, n (seções instaladas), vao (0..H), giro (rad do topo), carrinho (x local na lança, < 0),
// secao {v, x, y, z} (seção nova; v = visível), gancho (y do gancho; null = sobre a seção), parafusos 0..1,
// andares (lajes do prédio, fracionário: a última vai subindo).
import * as A from 'http://cena.local/ambiente.js';

const H = 3.0, L = 1.6, NMAX = 30, NAND = 40, HA = 3.2;

function trelica(T, mat, larg, alt) {   // seção quadrada: 4 montantes, diagonais em X em cada face, anéis
  const g = new T.Group(), m = 0.11, d = 0.06;
  for (const [x, z] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
    const p = new T.Mesh(new T.BoxGeometry(m, alt, m), mat); p.position.set(x * larg / 2, alt / 2, z * larg / 2); g.add(p);
  }
  const diag = Math.hypot(larg, alt), ang = Math.atan2(larg, alt);
  for (let f = 0; f < 4; f++) {
    const face = new T.Group(); face.rotation.y = f * Math.PI / 2; g.add(face);
    for (const s of [1, -1]) {
      const b = new T.Mesh(new T.BoxGeometry(d, diag, d), mat); b.position.set(0, alt / 2, larg / 2); b.rotation.z = s * ang; face.add(b);
    }
    const h = new T.Mesh(new T.BoxGeometry(larg, d, d), mat); h.position.set(0, 0.03, larg / 2); face.add(h);
  }
  return g;
}

function viga(T, mat, comp, larg, alt, nPaineis) {   // lança treliçada triangular ao longo de +x
  const g = new T.Group(), d = 0.06;
  for (const [y, z] of [[0, -larg / 2], [0, larg / 2], [alt, 0]]) {
    const c = new T.Mesh(new T.BoxGeometry(comp, 0.1, 0.1), mat); c.position.set(comp / 2, y, z); g.add(c);
  }
  const p = comp / nPaineis;
  for (let i = 0; i < nPaineis; i++) {
    for (const z of [-larg / 2, larg / 2]) {
      const x0 = i * p, l = 1;
      const b = new T.Mesh(new T.BoxGeometry(d, l, d), mat);
      const a = new T.Vector3(x0 + (i % 2 ? p : 0), 0, z), bb = new T.Vector3(x0 + (i % 2 ? 0 : p), alt, 0);
      const mid = a.clone().add(bb).multiplyScalar(0.5); b.position.copy(mid);
      b.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), bb.clone().sub(a).normalize()); b.scale.y = a.distanceTo(bb) / l;
      g.add(b);
    }
    const base = new T.Mesh(new T.BoxGeometry(d, d, larg), mat); base.position.set(i * p, 0, 0); g.add(base);
  }
  return g;
}

function cabo(T, mat) { const c = new T.Mesh(new T.CylinderGeometry(0.03, 0.03, 1, 6), mat); return c; }
function ligar(c, a, b) {
  const T = window._S.T, va = new T.Vector3(...a), vb = new T.Vector3(...b);
  c.position.copy(va.clone().add(vb).multiplyScalar(0.5)); c.scale.set(1, va.distanceTo(vb), 1);
  c.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), vb.clone().sub(va).normalize());
}

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.1; camera.far = 2500; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.0;
  const S = {T}; window._S = S;
  A.reiniciar(4);
  A.ceu(T, cena, {sol: [0.5, 0.6, 0.6], neblina: 0xcfe0ee, perto: 250, longe: 1100});
  A.nuvens(T, cena, {n: 24, y: [120, 200], x: [-600, 600], z: [-700, -200]});
  A.grama(T, cena, {tam: 2400, cor: 0x7d8a5e});
  const terra = new T.Mesh(new T.PlaneGeometry(70, 50), new T.MeshStandardMaterial({color: 0x9b8566, roughness: 1}));
  terra.rotation.x = -Math.PI / 2; terra.position.set(-8, 0.02, 0); cena.add(terra);
  // cidade ao fundo
  const cores = [0xc9c2b6, 0xaab6c2, 0xd8d2c6, 0x9aa7b4, 0xb7a58f];
  for (let i = 0; i < 60; i++) {
    const x = -300 + A.aleat() * 600, z = -120 - A.aleat() * 260, w = 12 + A.aleat() * 18, h = 15 + A.aleat() * 70;
    const b = new T.Mesh(new T.BoxGeometry(w, h, w), new T.MeshStandardMaterial({color: cores[i % cores.length], roughness: 0.8}));
    b.position.set(x, h / 2, z); cena.add(b);
  }
  // prédio em construção: lajes empilhadas + pilares
  const conc = new T.MeshStandardMaterial({color: 0xb9b6ae, roughness: 0.9});
  const vid = new T.MeshStandardMaterial({color: 0x5a7a96, roughness: 0.2, metalness: 0.3});
  S.andares = [];
  for (let i = 0; i < NAND; i++) {
    const g = new T.Group(); g.position.set(-15, i * HA, 0); cena.add(g);
    const laje = new T.Mesh(new T.BoxGeometry(16, 0.3, 14), conc); laje.position.y = 0.15; g.add(laje);
    for (const x of [-7.6, -2.5, 2.5, 7.6]) for (const z of [-6.6, 0, 6.6]) {
      const p = new T.Mesh(new T.BoxGeometry(0.4, HA, 0.4), conc); p.position.set(x, HA / 2, z); g.add(p);
    }
    const fach = new T.Mesh(new T.BoxGeometry(15.6, HA * 0.7, 0.1), vid); fach.position.set(0, HA * 0.5, 7.0); g.add(fach);
    S.andares.push(g);
  }
  // torre
  const amar = new T.MeshStandardMaterial({color: 0xf2c12e, metalness: 0.3, roughness: 0.5});
  const verm = new T.MeshStandardMaterial({color: 0xd8432e, metalness: 0.3, roughness: 0.5});
  const sapata = new T.Mesh(new T.BoxGeometry(6, 1.2, 6), conc); sapata.position.y = 0.4; cena.add(sapata);
  const modelo = trelica(T, amar, L, H);
  S.secoes = [];
  for (let i = 0; i < NMAX; i++) { const s = modelo.clone(); s.position.y = 1.0 + i * H; cena.add(s); S.secoes.push(s); }
  S.nova = trelica(T, verm, L, H); cena.add(S.nova);
  // gaiola de escalada (sobe com o topo): 2 seções de altura, por fora da torre, aberta em -x
  S.gaiola = new T.Group(); cena.add(S.gaiola);
  const gm = new T.MeshStandardMaterial({color: 0xffd84a, metalness: 0.3, roughness: 0.45, emissive: 0x332200, emissiveIntensity: 0.2});
  const GL = L + 0.7;
  for (const [x, z] of [[1, -1], [1, 1], [-1, -1], [-1, 1]]) {
    const p = new T.Mesh(new T.BoxGeometry(0.16, 2 * H + 0.4, 0.16), gm); p.position.set(x * GL / 2, -H - 0.2, z * GL / 2); S.gaiola.add(p);
  }
  for (const y of [0, -H, -2 * H]) {
    for (const [w, d, x, z] of [[GL, 0.14, 0, -GL / 2], [GL, 0.14, 0, GL / 2], [0.14, GL, GL / 2, 0]]) {
      const b = new T.Mesh(new T.BoxGeometry(w, 0.14, d), gm); b.position.set(x, y - 0.1, z); S.gaiola.add(b);
    }
  }
  // trilho (monotrilho) e plataforma para a seção nova, do lado -x, uma seção abaixo do vão
  const trilho = new T.Mesh(new T.BoxGeometry(3.2, 0.14, 0.14), gm); trilho.position.set(-GL / 2 - 1.0, -H - 0.05, 0); S.gaiola.add(trilho);
  const plat = new T.Mesh(new T.BoxGeometry(2.0, 0.1, GL), gm); plat.position.set(-GL / 2 - 1.1, -H - 0.12, 0); S.gaiola.add(plat);
  // macaco hidráulico (+x): corpo preso na gaiola, haste desce até a torre
  S.macCorpo = new T.Mesh(new T.CylinderGeometry(0.16, 0.16, H * 0.9, 14), new T.MeshStandardMaterial({color: 0x3a6fb8, metalness: 0.5, roughness: 0.35}));
  S.macCorpo.position.set(GL / 2 + 0.25, -H * 0.55, 0); S.gaiola.add(S.macCorpo);
  S.macHaste = new T.Mesh(new T.CylinderGeometry(0.08, 0.08, 1, 12), new T.MeshStandardMaterial({color: 0xe8ecf0, metalness: 0.9, roughness: 0.15}));
  cena.add(S.macHaste);
  // parafusos (brilham ao fixar)
  S.parMat = new T.MeshStandardMaterial({color: 0x888888, emissive: 0xffe08a, emissiveIntensity: 0});
  S.parafusos = new T.Group(); cena.add(S.parafusos);
  for (const [x, z] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const b = new T.Mesh(new T.SphereGeometry(0.12, 10, 8), S.parMat); b.position.set(x * L / 2, 0, z * L / 2); S.parafusos.add(b); }
  // topo (gira)
  S.topo = new T.Group(); cena.add(S.topo);
  const anel = new T.Mesh(new T.CylinderGeometry(1.3, 1.3, 0.6, 24), new T.MeshStandardMaterial({color: 0x30343b, metalness: 0.6, roughness: 0.4})); anel.position.y = 0.3; S.topo.add(anel);
  const cab = new T.Mesh(new T.BoxGeometry(1.6, 1.6, 1.4), new T.MeshStandardMaterial({color: 0xf6f6f0, roughness: 0.4})); cab.position.set(-0.6, 1.4, -1.4); S.topo.add(cab);
  const jan = new T.Mesh(new T.BoxGeometry(0.1, 1.0, 1.1), new T.MeshStandardMaterial({color: 0x2c4a66, roughness: 0.1, metalness: 0.3})); jan.position.set(-1.42, 1.5, -1.4); S.topo.add(jan);
  const cabeca = trelica(T, amar, 1.2, 7); cabeca.position.y = 0.6; cabeca.scale.set(1, 1, 1); S.topo.add(cabeca);
  const lanca = viga(T, amar, 34, 1.4, 1.5, 22); lanca.rotation.y = Math.PI; lanca.position.set(0, 1.4, 0); S.topo.add(lanca);
  const contra = viga(T, amar, 11, 1.8, 1.0, 7); contra.position.set(0, 1.4, 0); S.topo.add(contra);
  for (let i = 0; i < 4; i++) { const w = new T.Mesh(new T.BoxGeometry(0.7, 1.8, 2.2), conc); w.position.set(8.0 + i * 0.75, 0.6, 0); S.topo.add(w); }
  const ca = new T.MeshStandardMaterial({color: 0x2a2a2a, metalness: 0.6, roughness: 0.4});
  for (const [a, b] of [[[0, 7.6, 0], [-33, 2.9, 0]], [[0, 7.6, 0], [10.5, 2.4, 0]], [[0, 7.6, 0], [-16, 2.9, 0]]]) { const c = cabo(T, ca); S.topo.add(c); ligar(c, a, b); }
  S.carrinho = new T.Mesh(new T.BoxGeometry(1.2, 0.4, 1.0), new T.MeshStandardMaterial({color: 0x30343b, metalness: 0.5, roughness: 0.4})); S.carrinho.position.y = 1.1; S.topo.add(S.carrinho);
  S.cabo = cabo(T, ca); cena.add(S.cabo); S.cabo2 = cabo(T, ca); cena.add(S.cabo2);
  S.gancho = new T.Mesh(new T.BoxGeometry(0.5, 0.6, 0.4), new T.MeshStandardMaterial({color: 0xf2c12e, metalness: 0.4, roughness: 0.4})); cena.add(S.gancho);
  S.lingas = [0, 1, 2, 3].map(() => { const c = cabo(T, ca); cena.add(c); return c; });
  window._cam = camera;
};

window.posar = (e) => {
  const S = window._S, cam = window._cam;
  const yM = 1.0 + e.n * H, yT = yM + e.vao;
  S.secoes.forEach((s, i) => { s.visible = i < e.n; });
  S.gaiola.position.set(0, yT, 0);
  S.topo.position.set(0, yT, 0); S.topo.rotation.y = e.giro;
  S.carrinho.position.x = e.carrinho;
  // macaco: haste da base do corpo até um apoio na torre (2 seções abaixo do topo da torre)
  const base = yT - H * 0.55 - H * 0.45, apoio = yM - 2 * H + 0.4;
  ligar(S.macHaste, [GLX(), base, 0], [GLX(), Math.min(base - 0.05, apoio), 0]);
  // seção nova
  S.nova.visible = e.secao.v; S.nova.position.set(e.secao.x, e.secao.y, e.secao.z);
  S.parafusos.position.set(0, yM, 0); S.parMat.emissiveIntensity = 2.5 * e.parafusos;
  S.parafusos.visible = e.parafusos > 0.01;
  // cabo: do carrinho (mundo) ao gancho
  const c = Math.cos(e.giro), s = Math.sin(e.giro);
  const tx = e.carrinho * c, tz = -e.carrinho * s, ty = yT + 0.9;
  const gy = e.gancho === null || e.gancho === undefined ? e.secao.y + H + 1.6 : e.gancho;
  const gx = e.gancho === null || e.gancho === undefined ? e.secao.x : tx, gz = e.gancho === null || e.gancho === undefined ? e.secao.z : tz;
  ligar(S.cabo, [tx - 0.12, ty, tz], [gx - 0.12, gy + 0.3, gz]); ligar(S.cabo2, [tx + 0.12, ty, tz], [gx + 0.12, gy + 0.3, gz]);
  S.gancho.position.set(gx, gy, gz);
  const preso = (e.gancho === null || e.gancho === undefined) && e.secao.v;
  S.lingas.forEach((l, i) => {
    l.visible = preso;
    if (preso) { const [dx, dz] = [[-1, -1], [1, -1], [1, 1], [-1, 1]][i]; ligar(l, [gx, gy - 0.3, gz], [e.secao.x + dx * L / 2, e.secao.y + H, e.secao.z + dz * L / 2]); }
  });
  S.andares.forEach((a, i) => {
    a.visible = i < Math.ceil(e.andares);
    const frac = e.andares - i;
    a.scale.y = frac >= 1 ? 1 : Math.max(0.01, frac);
  });
  cam.fov = e.fov; cam.updateProjectionMatrix();
  cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};

function GLX() { return (L + 0.7) / 2 + 0.25; }
