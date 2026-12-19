// Como se constrói o pilar de uma ponte no meio do rio: estacas-prancha de aço cravadas formam uma caixa
// (ensecadeira), as bombas tiram a água, a fundação é concretada no leito seco, o pilar sobe, as paredes saem, o rio
// volta e o tabuleiro fecha o vão. O rio corre ao longo de x; a ponte atravessa ao longo de z.
// Estado vindo do Python: cam, alvo, fov, t, estacas 0..1 (quantas cravadas), nivel (m, água dentro da caixa: 0 a -6),
// bomba 0..1 (jatos), base 0..1, pilar 0..1, paredes 0..1 (1 = cravadas, 0 = puxadas para fora), deck 0..1,
// gente 0..1 (operários no fundo).
import * as A from 'http://cena.local/ambiente.js';

const BX = 5, BZ = 4, FUNDO = -6, LARG = 50;   // meia-caixa em x e z, leito do rio, meia-largura do rio

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.far = 3000; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.0;
  const S = {T};
  A.reiniciar(31);
  S.ceu = A.ceu(T, cena, {sol: [0.5, 0.55, 0.6], neblina: 0xcfe2f0, perto: 250, longe: 1400});
  A.morros(T, cena, {n: 18, dist: 700});
  const grama = new T.MeshStandardMaterial({color: 0x6a9a48, roughness: 1});
  const terra = new T.MeshStandardMaterial({color: 0x7a5a3a, roughness: 1});
  for (const s of [-1, 1]) {   // margens com barranco
    const m = new T.Mesh(new T.BoxGeometry(1600, 8, 600), grama);
    m.position.set(0, -2.5, s * (LARG + 300)); cena.add(m);
    const b = new T.Mesh(new T.BoxGeometry(1600, 8, 6), terra);
    b.position.set(0, -3.5, s * (LARG + 1)); b.rotation.x = s * 0.5; cena.add(b);
    for (let i = 0; i < 70; i++) {
      const x = -500 + A.aleat() * 1000, z = s * (LARG + 12 + A.aleat() * 200);
      A.arvore(T, cena, x, z, {altura: 6 + A.aleat() * 5, copa: 2.4 + A.aleat() * 1.5});
    }
  }
  const leito = new T.Mesh(new T.PlaneGeometry(1600, LARG * 2 + 4), new T.MeshStandardMaterial({color: 0x5b4632, roughness: 1}));
  leito.rotation.x = -Math.PI / 2; leito.position.y = FUNDO; cena.add(leito);
  // água do rio com um buraco no lugar da caixa
  const aguaMat = new T.MeshStandardMaterial({color: 0x2f6f8f, roughness: 0.12, metalness: 0.15, transparent: true, opacity: 0.93});
  const forma = new T.Shape();
  forma.moveTo(-800, -LARG); forma.lineTo(800, -LARG); forma.lineTo(800, LARG); forma.lineTo(-800, LARG); forma.lineTo(-800, -LARG);
  const furo = new T.Path();
  furo.moveTo(-BX, -BZ); furo.lineTo(-BX, BZ); furo.lineTo(BX, BZ); furo.lineTo(BX, -BZ); furo.lineTo(-BX, -BZ);
  forma.holes.push(furo);
  const agua = new T.Mesh(new T.ShapeGeometry(forma), aguaMat);
  agua.rotation.x = -Math.PI / 2; agua.position.y = 0; cena.add(agua);
  S.dentro = new T.Mesh(new T.PlaneGeometry(BX * 2, BZ * 2), aguaMat);
  S.dentro.rotation.x = -Math.PI / 2; cena.add(S.dentro);
  // espuma correndo rio abaixo
  S.espuma = [];
  const espMat = new T.MeshBasicMaterial({color: 0xe8f4fa, transparent: true, opacity: 0.55});
  for (let i = 0; i < 70; i++) {
    const m = new T.Mesh(new T.PlaneGeometry(2.2 + A.aleat() * 2, 0.18), espMat);
    m.rotation.x = -Math.PI / 2;
    const z = (A.aleat() - 0.5) * LARG * 1.8;
    if (Math.abs(z) < BZ + 1 && A.aleat() < 0.7) continue;
    m.userData = {x0: -200 + A.aleat() * 400, z, v: 2 + A.aleat() * 1.5}; m.position.set(0, 0.03, z);
    cena.add(m); S.espuma.push(m);
  }

  // ponte: pilares já prontos nas laterais e tabuleiro das margens até eles
  const conc = new T.MeshStandardMaterial({color: 0xc9cbcd, roughness: 0.85});
  const asf = new T.MeshStandardMaterial({color: 0x3c3f45, roughness: 0.9});
  const tab = (z0, z1) => {
    const g = new T.Group();
    const d = new T.Mesh(new T.BoxGeometry(10, 1.4, Math.abs(z1 - z0)), conc); g.add(d);
    const p = new T.Mesh(new T.BoxGeometry(9, 0.1, Math.abs(z1 - z0)), asf); p.position.y = 0.75; g.add(p);
    for (const x of [-4.7, 4.7]) {
      const gr = new T.Mesh(new T.BoxGeometry(0.25, 0.9, Math.abs(z1 - z0)), conc); gr.position.set(x, 1.2, 0); g.add(gr);
    }
    g.position.set(0, 11, (z0 + z1) / 2); cena.add(g); return g;
  };
  for (const z of [-24, 24]) {
    const col = new T.Mesh(new T.BoxGeometry(3.2, 17, 2.4), conc); col.position.set(0, FUNDO + 8.5, z); cena.add(col);
    const cap = new T.Mesh(new T.BoxGeometry(9, 1.4, 3), conc); cap.position.set(0, 9.6, z); cena.add(cap);
  }
  tab(-120, -24); tab(24, 120);
  S.deckA = tab(-24, 0); S.deckB = tab(0, 24);

  // ensecadeira: estacas-prancha de aço em volta da caixa
  const aco = new T.MeshStandardMaterial({color: 0x8a5a3c, metalness: 0.6, roughness: 0.5});
  const aco2 = new T.MeshStandardMaterial({color: 0x6e4a33, metalness: 0.6, roughness: 0.55});
  S.estacas = [];
  const L = 0.7, H = 15, TOPO = 1.6;
  const lado = (x0, z0, x1, z1, rot) => {
    const n = Math.round(Math.hypot(x1 - x0, z1 - z0) / L);
    for (let i = 0; i < n; i++) {
      const k = (i + 0.5) / n;
      const m = new T.Mesh(new T.BoxGeometry(L * 0.98, H, 0.22), i % 2 ? aco : aco2);
      m.position.set(x0 + (x1 - x0) * k, TOPO - H / 2, z0 + (z1 - z0) * k); m.rotation.y = rot;
      m.userData.y0 = TOPO - H / 2;
      cena.add(m); S.estacas.push(m);
    }
  };
  lado(-BX, -BZ, BX, -BZ, 0); lado(BX, -BZ, BX, BZ, Math.PI / 2); lado(BX, BZ, -BX, BZ, 0); lado(-BX, BZ, -BX, -BZ, Math.PI / 2);
  // vigas de travamento dentro da caixa (aparecem quando a água baixa)
  S.travas = [];
  for (const y of [-1.5, -4]) {
    for (const z of [-BZ + 0.3, BZ - 0.3]) {
      const v = new T.Mesh(new T.BoxGeometry(BX * 2 - 0.6, 0.4, 0.4), new T.MeshStandardMaterial({color: 0xd9a52b, metalness: 0.4, roughness: 0.5}));
      v.position.set(0, y, z); cena.add(v); S.travas.push(v);
    }
  }
  // bombas: mangueiras por cima da parede e jatos para o rio
  S.mang = [];
  const mangMat = new T.MeshStandardMaterial({color: 0x1d1f24, roughness: 0.8});
  for (const x of [-2.5, 2.5]) {
    const m = new T.Mesh(new T.CylinderGeometry(0.18, 0.18, 9, 10), mangMat);
    m.position.set(x, -2.0, BZ - 1.2); cena.add(m); S.mang.push(m);
    const c = new T.Mesh(new T.CylinderGeometry(0.18, 0.18, 2.4, 10), mangMat);
    c.rotation.x = Math.PI / 2; c.position.set(x, TOPO + 0.6, BZ); cena.add(c); S.mang.push(c);
  }
  const nJ = 400; S.nJ = nJ; S.jPos = new Float32Array(nJ * 3);
  const jg = new T.BufferGeometry(); jg.setAttribute('position', new T.BufferAttribute(S.jPos, 3));
  S.jato = new T.Points(jg, new T.PointsMaterial({color: 0xdff1ff, size: 0.35, transparent: true, opacity: 0.85, depthWrite: false}));
  S.jato.frustumCulled = false; cena.add(S.jato);
  S.jIni = []; for (let i = 0; i < nJ; i++) S.jIni.push([A.aleat(), A.aleat(), A.aleat()]);
  // fundação e pilar novos
  S.base = new T.Mesh(new T.BoxGeometry(BX * 2 - 1.2, 2.4, BZ * 2 - 1.2), conc);
  cena.add(S.base);
  S.pilar = new T.Mesh(new T.BoxGeometry(3.2, 1, 2.4), conc); cena.add(S.pilar);
  S.cap = new T.Mesh(new T.BoxGeometry(9, 1.4, 3), conc); cena.add(S.cap);
  // operários (capacete amarelo) no fundo seco
  S.gente = new T.Group(); cena.add(S.gente);
  const roupa = new T.MeshStandardMaterial({color: 0xff7a1a, roughness: 0.7});
  const cap = new T.MeshStandardMaterial({color: 0xffd21a, roughness: 0.5});
  for (const [x, z] of [[-3, -2], [2.8, -1.8], [-2, 2.2], [3.2, 2.4]]) {
    const g = new T.Group();
    const corpo = new T.Mesh(new T.CapsuleGeometry(0.22, 0.9, 4, 8), roupa); corpo.position.y = 0.7; g.add(corpo);
    const cab = new T.Mesh(new T.SphereGeometry(0.2, 10, 8), cap); cab.position.y = 1.5; g.add(cab);
    g.position.set(x, FUNDO, z); S.gente.add(g);
  }
  window._S = S; window._cam = camera;
};

window.posar = (e) => {
  const S = window._S, cam = window._cam;
  const n = S.estacas.length;
  S.estacas.forEach((m, i) => {
    const k = Math.min(1, Math.max(0, e.estacas * n - i));          // cravando uma a uma
    const sobe = (1 - k) * 16 + (1 - e.paredes) * 22;                  // cai de cima / é puxada para fora
    m.position.y = m.userData.y0 + sobe;
    m.visible = k > 0 && e.paredes > 0.02;
  });
  const nivel = e.nivel;
  S.dentro.position.y = nivel; S.dentro.visible = nivel > -5.95;
  S.travas.forEach(v => { v.visible = e.estacas > 0.99 && e.paredes > 0.5; });
  S.mang.forEach(m => { m.visible = e.bomba > 0.01 || (e.nivel < -0.1 && e.paredes > 0.9 && e.base < 0.01); });
  const F = S.jPos;
  for (let i = 0; i < S.nJ; i++) {
    const [a, b, c] = S.jIni[i];
    const ts = (e.t * 0.9 + a) % 1;
    if (e.bomba < 0.05) { F[i * 3 + 1] = -999; continue; }
    const x = (i % 2 ? 2.5 : -2.5);
    F[i * 3] = x + (b - 0.5) * 0.6;
    F[i * 3 + 1] = 2.2 + 3.5 * ts - 9 * ts * ts;
    F[i * 3 + 2] = BZ + 1.2 + ts * 9 + (c - 0.5) * 0.8;
  }
  S.jato.geometry.attributes.position.needsUpdate = true;
  const bh = 2.4 * e.base;
  S.base.visible = e.base > 0.01;
  S.base.scale.y = Math.max(0.01, e.base); S.base.position.set(0, FUNDO + bh / 2, 0);
  const ph = 15.4 * e.pilar;
  S.pilar.visible = e.pilar > 0.01;
  S.pilar.scale.y = Math.max(0.01, ph); S.pilar.position.set(0, FUNDO + 2.4 + ph / 2, 0);
  S.cap.visible = e.pilar > 0.98; S.cap.position.set(0, 9.6, 0);
  S.gente.visible = e.gente > 0.5 && e.nivel < -5.5;
  S.gente.position.y = 2.4 * e.base;   // em pé no leito e depois em cima da fundação
  S.gente.children.forEach((g, i) => { g.position.x += Math.sin(e.t * 2 + i) * 0.004; });
  const d = 1 - e.deck;
  S.deckA.position.y = 11 + d * 26; S.deckA.visible = e.deck > 0.01;
  S.deckB.position.y = 11 + Math.max(0, d - 0.15) * 30; S.deckB.visible = e.deck > 0.15;
  S.espuma.forEach(m => {
    const u = m.userData;
    let x = ((u.x0 + e.t * u.v * 3 + 200) % 400) - 200;
    m.position.x = x;
    m.visible = !(Math.abs(m.position.z) < 4.5 && Math.abs(x) < 5.5);
  });
  cam.fov = e.fov; cam.updateProjectionMatrix();
  cam.position.set(...e.cam); cam.lookAt(...e.alvo);
  S.ceu.ceu.position.set(...e.cam);
};
