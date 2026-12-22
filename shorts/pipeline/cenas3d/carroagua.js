// O que fazer se o carro cair na água: lago com píer de madeira (a ponta do píer em x = 0, tampo em y = 1,5), água em
// y = 0 (translúcida, dá para ver o que está embaixo), fundo de lama em y = -6. Carro ao longo de x (frente em +x),
// lado de boreste do carro (+z) voltado para a câmera e para o sol.
// Estado: cam, alvo, fov, t, carro {p:[x,y,z], pitch (nariz para baixo > 0), roll}, rodas (rad), aguaDentro 0..1,
// vidro 0..1 (janela traseira +z aberta), porta (tremor da maçaneta 0..1), setas 0..1 (pressão na porta),
// pessoa {modo: 'carro' | 'mundo' | 'off', p:[x,y,z], nado 0..1}, bolhas 0..1, respingo 0..1 (tempo do impacto).
import * as A from 'http://cena.local/ambiente.js';

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.05; camera.far = 2500; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.05;
  A.reiniciar(9);
  const S = {T, cena};
  S.ceu = A.ceu(T, cena, {sol: [0.35, 0.5, 0.8]});
  S.fogCeu = cena.fog;
  S.fogAgua = new T.Fog(0x0f5a6e, 2, 38);
  A.nuvens(T, cena, {n: 18, z: [-600, -200]});
  A.morros(T, cena, {n: 14, dist: 500, cor: 0x6f9a5c});
  // água e fundo
  const mg = new T.PlaneGeometry(1600, 1600, 120, 120); mg.rotateX(-Math.PI / 2); S.marG = mg;
  S.agua = new T.Mesh(mg, new T.MeshStandardMaterial({color: 0x2e8fa8, roughness: 0.15, metalness: 0.1, transparent: true, opacity: 0.8, side: T.DoubleSide, depthWrite: false}));
  cena.add(S.agua);
  const fundo = new T.Mesh(new T.PlaneGeometry(1600, 1600), new T.MeshStandardMaterial({color: 0x5a5238, roughness: 1}));
  fundo.rotation.x = -Math.PI / 2; fundo.position.y = -6; cena.add(fundo);
  for (let i = 0; i < 40; i++) {   // pedras e algas no fundo
    const p = new T.Mesh(new T.IcosahedronGeometry(0.3 + A.aleat() * 0.5, 0), new T.MeshStandardMaterial({color: 0x6a6450, roughness: 1, flatShading: true}));
    p.position.set(-10 + A.aleat() * 40, -6, -14 + A.aleat() * 28); cena.add(p);
    const a = new T.Mesh(new T.ConeGeometry(0.12, 1.2 + A.aleat() * 1.5, 6), new T.MeshStandardMaterial({color: 0x3f7a3a, roughness: 1}));
    a.position.set(-10 + A.aleat() * 40, -5.4, -14 + A.aleat() * 28); cena.add(a);
  }
  // margem com grama (x < -40) e talude até o fundo
  const margem = new T.Mesh(new T.BoxGeometry(400, 8, 400), new T.MeshStandardMaterial({color: 0x6b5a3c, roughness: 1}));
  margem.position.set(-240, -3.6, 0); cena.add(margem);
  const g = A.grama(T, cena, {tam: 400, y: 0.41}); g.position.x = -240;
  for (let i = 0; i < 26; i++) A.arvore(T, cena, -48 - A.aleat() * 60, -60 + A.aleat() * 120, {altura: 7 + A.aleat() * 5});
  // píer
  const madeira = new T.MeshStandardMaterial({color: 0x8a6a48, roughness: 0.9});
  const deck = new T.Mesh(new T.BoxGeometry(40, 0.3, 4.4), madeira); deck.position.set(-20, 1.35, 0); cena.add(deck);
  for (let x = -38; x <= 0; x += 4) for (const z of [-2, 2]) {
    const pil = new T.Mesh(new T.CylinderGeometry(0.18, 0.18, 7.6, 10), new T.MeshStandardMaterial({color: 0x6a4e34, roughness: 1}));
    pil.position.set(x, -2.3, z); cena.add(pil);
  }
  // carro
  S.carro = new T.Group(); cena.add(S.carro);
  const tinta = new T.MeshStandardMaterial({color: 0x2f6fd8, metalness: 0.4, roughness: 0.35});
  const esc = new T.MeshStandardMaterial({color: 0x1b1d22, roughness: 0.8});
  S.vidroMat = new T.MeshStandardMaterial({color: 0x9fd0ff, roughness: 0.1, metalness: 0.3, transparent: true, opacity: 0.45, depthWrite: false});
  const caixa = (w, h, d, x, y, z, m, pai = S.carro) => { const b = new T.Mesh(new T.BoxGeometry(w, h, d), m); b.position.set(x, y, z); pai.add(b); return b; };
  caixa(4.4, 0.75, 1.8, 0, 0.7, 0, tinta);                       // corpo (centro do carro = origem, rodas embaixo)
  caixa(0.9, 0.12, 1.7, -1.95, 1.12, 0, tinta);                  // tampa do porta-malas
  caixa(1.2, 0.1, 1.7, 1.6, 1.12, 0, tinta);                     // capô
  caixa(2.2, 0.08, 1.62, -0.25, 1.72, 0, tinta);                 // teto
  caixa(0.08, 0.6, 1.6, 0.85, 1.42, 0, S.vidroMat);              // para-brisa
  caixa(0.08, 0.6, 1.6, -1.35, 1.42, 0, S.vidroMat);             // vigia traseira
  caixa(1.1, 0.6, 0.04, 0.3, 1.42, -0.8, S.vidroMat);            // janelas do lado -z
  caixa(1.0, 0.6, 0.04, -0.8, 1.42, -0.8, S.vidroMat);
  caixa(1.1, 0.6, 0.04, 0.3, 1.42, 0.8, S.vidroMat);             // janela dianteira +z
  for (const x of [-1.38, 0.86]) for (const z of [-0.78, 0.78]) caixa(0.08, 0.62, 0.06, x, 1.42, z, tinta);  // colunas
  S.janela = caixa(1.0, 0.6, 0.04, -0.8, 1.42, 0.82, new T.MeshStandardMaterial({color: 0xcfeaff, roughness: 0.05, metalness: 0.2, transparent: true, opacity: 0.8, emissive: 0x6fb8ff, emissiveIntensity: 0.35})); // janela traseira +z (desce)
  S.porta = new T.Group(); S.porta.position.set(-0.8, 0.7, 0.92); S.carro.add(S.porta);
  caixa(1.05, 0.72, 0.05, 0, 0, 0, new T.MeshStandardMaterial({color: 0x2a62c4, metalness: 0.4, roughness: 0.35}), S.porta);
  caixa(0.22, 0.06, 0.06, -0.3, 0.12, 0.05, new T.MeshStandardMaterial({color: 0xd8dde4, metalness: 0.8, roughness: 0.3}), S.porta);
  for (const x of [2.21]) for (const z of [-0.6, 0.6]) caixa(0.04, 0.16, 0.36, x, 0.85, z, new T.MeshStandardMaterial({color: 0xfff6d8, emissive: 0xfff2c0, emissiveIntensity: 0.8}));
  S.rodas = [];
  for (const x of [-1.4, 1.4]) for (const z of [-0.85, 0.85]) {
    const w = new T.Mesh(new T.CylinderGeometry(0.36, 0.36, 0.26, 20), esc); w.rotation.x = Math.PI / 2; w.position.set(x, 0.36, z); S.carro.add(w); S.rodas.push(w);
  }
  // água dentro da cabine (sobe)
  S.dentro = caixa(2.1, 1, 1.5, -0.25, 0.5, 0, new T.MeshStandardMaterial({color: 0x2a8fb0, transparent: true, opacity: 0.6, depthWrite: false}));
  // pessoa (cartum simples): corpo cápsula, cabeça clara
  S.pessoa = new T.Group(); cena.add(S.pessoa);
  const pele = new T.MeshStandardMaterial({color: 0xf4dcc8, roughness: 0.7});
  const camisa = new T.MeshStandardMaterial({color: 0xe8501c, roughness: 0.7});
  const tronco = new T.Mesh(new T.CapsuleGeometry(0.22, 0.45, 6, 12), camisa); S.pessoa.add(tronco);
  const cab = new T.Mesh(new T.SphereGeometry(0.2, 20, 14), pele); cab.position.y = 0.5; S.pessoa.add(cab);
  const cabelo = new T.Mesh(new T.SphereGeometry(0.21, 20, 14, 0, Math.PI * 2, 0, Math.PI / 2), new T.MeshStandardMaterial({color: 0x3a2a20})); cabelo.position.y = 0.53; S.pessoa.add(cabelo);
  S.bracos = [];
  for (const s of [-1, 1]) {
    const b = new T.Mesh(new T.CapsuleGeometry(0.07, 0.4, 4, 8), pele); b.position.set(0, 0.15, s * 0.26); S.pessoa.add(b); S.bracos.push(b);
  }
  // setas de pressão (de fora para dentro, na porta)
  S.setas = new T.Group(); S.carro.add(S.setas);
  const sm = new T.MeshStandardMaterial({color: 0x8fe0ff, emissive: 0x4ac0ff, emissiveIntensity: 0.9});
  for (let i = 0; i < 9; i++) {
    const s = new T.Group();
    const h = new T.Mesh(new T.CylinderGeometry(0.035, 0.035, 0.5, 8), sm); h.rotation.x = Math.PI / 2; h.position.z = 0.35; s.add(h);
    const pn = new T.Mesh(new T.ConeGeometry(0.1, 0.2, 10), sm); pn.rotation.x = -Math.PI / 2; pn.position.z = 0.05; s.add(pn);
    s.position.set(-0.8 + ((i % 3) - 1) * 0.33, 0.7 + (Math.floor(i / 3) - 1) * 0.22, 0.95); S.setas.add(s);
  }
  // bolhas e respingo
  const mk = (n, cor, tam, op) => {
    const pos = new Float32Array(n * 3), g2 = new T.BufferGeometry(); g2.setAttribute('position', new T.BufferAttribute(pos, 3));
    const pts = new T.Points(g2, new T.PointsMaterial({color: cor, size: tam, transparent: true, opacity: op, depthWrite: false}));
    pts.frustumCulled = false; cena.add(pts); return {n, pos, pts};
  };
  S.bolhas = mk(120, 0xd8f4ff, 0.14, 0.85);
  S.resp = mk(160, 0xe8f8ff, 0.22, 0.9);
  window._S = S; window._cam = camera;
};

window.posar = (e) => {
  const S = window._S, cam = window._cam, T = S.T;
  const p = S.marG.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i);
    p.setY(i, 0.06 * Math.sin(x * 0.5 + e.t * 1.6) + 0.05 * Math.cos(z * 0.6 - e.t * 1.2));
  }
  p.needsUpdate = true; S.marG.computeVertexNormals();
  const c = e.carro;
  S.carro.position.set(...c.p); S.carro.rotation.set(c.roll, 0, -c.pitch, 'XYZ');
  S.rodas.forEach(w => { w.rotation.y = e.rodas; });
  S.dentro.visible = e.aguaDentro > 0.01;
  S.dentro.scale.y = 1.1 * e.aguaDentro; S.dentro.position.y = 0.35 + 0.55 * e.aguaDentro;
  S.janela.position.y = 1.42 - 0.58 * e.vidro;
  S.porta.position.z = 0.92 + 0.012 * Math.sin(e.t * 40) * e.porta;
  S.porta.rotation.y = 0.02 * Math.sin(e.t * 23) * e.porta;
  S.setas.visible = e.setas > 0.02;
  S.setas.children.forEach((s, i) => { s.position.z = 0.95 + 0.25 * (1 - e.setas) + 0.06 * Math.sin(e.t * 6 + i); });
  // pessoa
  const pe = e.pessoa;
  S.pessoa.visible = pe.modo !== 'off';
  if (pe.modo === 'carro') {
    S.carro.updateMatrixWorld(true);
    const v = new T.Vector3(...pe.p); S.carro.localToWorld(v); S.pessoa.position.copy(v);
    S.pessoa.rotation.set(0, 0, -c.pitch * 0.5);
  } else if (pe.modo === 'mundo') {
    S.pessoa.position.set(...pe.p); S.pessoa.rotation.set(0, 0.3, 0);
  }
  S.bracos.forEach((b, i) => {
    const a = pe.nado ? Math.sin(e.t * 7 + i * Math.PI) : 0;
    b.rotation.set(0, 0, 0.4 + 1.2 * a * pe.nado + (i ? 0 : 0));
    b.position.y = 0.15 + 0.2 * pe.nado;
  });
  // bolhas saindo do carro
  const B = S.bolhas;
  for (let i = 0; i < B.n; i++) {
    if (e.bolhas < 0.02) { B.pos[i * 3 + 1] = -999; continue; }
    const u = ((i * 0.618) + e.t * 0.45) % 1;
    const y = c.p[1] + 1.2 + u * (0 - c.p[1] - 1.2);
    B.pos[i * 3] = c.p[0] - 0.6 + Math.sin(i * 3.1 + e.t * 2) * 0.6 + ((i * 0.37) % 1 - 0.5) * 2.4;
    B.pos[i * 3 + 1] = Math.min(-0.05, y);
    B.pos[i * 3 + 2] = Math.cos(i * 1.7) * 0.6;
  }
  B.pts.geometry.attributes.position.needsUpdate = true; B.pts.material.opacity = 0.85 * e.bolhas;
  const R = S.resp;
  for (let i = 0; i < R.n; i++) {
    const k = e.respingo;
    if (k <= 0 || k >= 1) { R.pos[i * 3 + 1] = -999; continue; }
    const a = i * 2.399, v = 2 + (i % 9) * 0.7;
    R.pos[i * 3] = 2.5 + Math.cos(a) * v * k * 1.2;
    R.pos[i * 3 + 1] = v * 2.4 * k - 9.8 * k * k * 1.4;
    R.pos[i * 3 + 2] = Math.sin(a) * v * k * 1.2;
  }
  R.pts.geometry.attributes.position.needsUpdate = true;
  // debaixo d'água?
  const sub = e.cam[1] < 0;
  S.cena.fog = sub ? S.fogAgua : S.fogCeu;
  S.cena.background = sub ? new T.Color(0x0f5a6e) : null;
  S.ceu.ceu.visible = !sub;
  cam.fov = e.fov; cam.updateProjectionMatrix();
  cam.position.set(...e.cam); cam.lookAt(...e.alvo);
  S.ceu.ceu.position.set(...e.cam);
};
