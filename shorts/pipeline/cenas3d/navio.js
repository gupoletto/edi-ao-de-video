// Por que navios boiam: tanque de vidro em estúdio escuro (1 unidade ~ 1 m de maquete). Cubo de aço maciço afunda;
// o mesmo aço em forma de casco oco boia. Volume de água deslocada em azul brilhante, setas de empuxo/peso, contêineres
// e a linha de carga (vermelha) pintada no casco.
// Estado: cam, alvo, fov, t, agua (y da superfície), cubo {x, y, rot}, casco {y (fundo), rot}, desloc 0..1 (mostra
// volumes deslocados), setas 0..1, setaK (razão peso/empuxo), conts (lista de [x, y, z] por contêiner visível),
// respingo {x, y, k 0..1}.
const TL = 12, TW = 5, TH = 4.6;          // tanque
const HL = 6, HW = 2.4, HH = 1.4, HT = 0.04;   // casco
const C = 1.15;                            // cubo
window.NAVIO = {HL, HW, HH, C};

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.05; camera.far = 300; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.15;
  cena.background = new T.Color(0x0d1424);
  cena.fog = new T.Fog(0x0d1424, 40, 120);
  cena.add(new T.HemisphereLight(0xbfd6ff, 0x2a2030, 1.4));
  const key = new T.DirectionalLight(0xfff1dc, 2.6); key.position.set(6, 12, 10); cena.add(key);
  const rim = new T.DirectionalLight(0x6fa8ff, 1.2); rim.position.set(-8, 5, -8); cena.add(rim);
  const S = {T};
  const chao = new T.Mesh(new T.CircleGeometry(60, 48), new T.MeshStandardMaterial({color: 0x1a2236, roughness: 0.9}));
  chao.rotation.x = -Math.PI / 2; chao.position.y = -0.3; cena.add(chao);
  // tanque: base, arestas metálicas, vidro
  const base = new T.Mesh(new T.BoxGeometry(TL + 0.6, 0.3, TW + 0.6), new T.MeshStandardMaterial({color: 0x2a2e36, roughness: 0.6}));
  base.position.y = -0.15; cena.add(base);
  const vidro = new T.Mesh(new T.BoxGeometry(TL, TH, TW), new T.MeshStandardMaterial({color: 0xdfefff, roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.05, depthWrite: false, side: T.DoubleSide}));
  vidro.position.y = TH / 2; cena.add(vidro);
  const aresta = new T.LineSegments(new T.EdgesGeometry(new T.BoxGeometry(TL, TH, TW)), new T.LineBasicMaterial({color: 0xaecbe8}));
  aresta.position.y = TH / 2; cena.add(aresta);
  // água (caixa com altura variável) + régua do nível
  S.aguaMat = new T.MeshStandardMaterial({color: 0x3fa8e8, roughness: 0.15, metalness: 0.0, transparent: true, opacity: 0.28, depthWrite: false});
  S.agua = new T.Mesh(new T.BoxGeometry(TL - 0.04, 1, TW - 0.04), S.aguaMat); cena.add(S.agua);
  S.sup = new T.Mesh(new T.PlaneGeometry(TL - 0.04, TW - 0.04, 60, 24), new T.MeshStandardMaterial({color: 0x6fc3ff, roughness: 0.1, transparent: true, opacity: 0.35, depthWrite: false, side: T.DoubleSide}));
  S.sup.rotation.x = -Math.PI / 2; cena.add(S.sup);
  // cubo de aço maciço
  const aco = new T.MeshStandardMaterial({color: 0x9aa2ad, metalness: 0.85, roughness: 0.32});
  S.cubo = new T.Mesh(new T.BoxGeometry(C, C, C), aco); cena.add(S.cubo);
  // casco oco (caixa aberta em cima com proa afilada simples) + linha de carga
  S.casco = new T.Group(); cena.add(S.casco);
  const cascoMat = new T.MeshStandardMaterial({color: 0xe9ecef, metalness: 0.2, roughness: 0.45});
  const fundoMat = new T.MeshStandardMaterial({color: 0xb0322a, metalness: 0.3, roughness: 0.5});
  const peca = (w, h, d, x, y, z, m) => { const p = new T.Mesh(new T.BoxGeometry(w, h, d), m); p.position.set(x, y, z); S.casco.add(p); return p; };
  peca(HL, HT, HW, 0, HT / 2, 0, fundoMat);
  peca(HL, HH, HT, 0, HH / 2, -HW / 2 + HT / 2, cascoMat);
  peca(HL, HH, HT, 0, HH / 2, HW / 2 - HT / 2, cascoMat);
  peca(HT, HH, HW, -HL / 2 + HT / 2, HH / 2, 0, cascoMat);
  peca(HT, HH, HW, HL / 2 - HT / 2, HH / 2, 0, cascoMat);
  for (const z of [-1, 1]) {   // faixa vermelha (obras vivas) até ~0,5 e linha de carga
    const f = new T.Mesh(new T.BoxGeometry(HL + 0.01, 0.5, 0.01), fundoMat); f.position.set(0, 0.25, z * (HW / 2 + 0.002)); S.casco.add(f);
  }
  S.linhaCarga = [];
  for (const z of [-1, 1]) {
    const l = new T.Mesh(new T.BoxGeometry(HL * 0.9, 0.06, 0.02), new T.MeshStandardMaterial({color: 0x1a1d22, roughness: 0.6}));
    l.position.set(0, 1.18, z * (HW / 2 + 0.01)); S.casco.add(l); S.linhaCarga.push(l);
  }
  // volumes deslocados (azul brilhante): o do cubo e o do casco (do fundo até a linha d'água)
  const volMat = new T.MeshStandardMaterial({color: 0x30d8ff, emissive: 0x20b8ff, emissiveIntensity: 1.6, transparent: true, opacity: 0.8, depthWrite: false});
  S.volCubo = new T.Mesh(new T.BoxGeometry(C * 1.02, C * 1.02, C * 1.02), volMat); cena.add(S.volCubo);
  S.volCasco = new T.Mesh(new T.BoxGeometry(HL * 1.01, 1, HW * 1.01), volMat); cena.add(S.volCasco);
  // setas: empuxo (amarela, para cima, sob o casco) e peso (vermelha, para baixo, acima)
  const seta = (cor) => {
    const g = new T.Group(); const m = new T.MeshStandardMaterial({color: cor, emissive: cor, emissiveIntensity: 0.6});
    const haste = new T.Mesh(new T.CylinderGeometry(0.09, 0.09, 1, 12), m); haste.position.y = 0.5; g.add(haste);
    const ponta = new T.Mesh(new T.ConeGeometry(0.26, 0.5, 16), m); ponta.position.y = 1.2; g.add(ponta);
    g.userData.haste = haste; g.userData.ponta = ponta; cena.add(g); return g;
  };
  S.setaUp = seta(0xf2c230); S.setaDn = seta(0xff4a3a);
  // contêineres
  const cores = [0xe8501c, 0x2a8cff, 0x3fbf5f, 0xf2c230, 0xd23a8a, 0x7a5cff];
  S.conts = cores.map(c => { const m = new T.Mesh(new T.BoxGeometry(1.8, 0.55, 1.0), new T.MeshStandardMaterial({color: c, roughness: 0.6, metalness: 0.2})); m.visible = false; cena.add(m); return m; });
  // respingo
  const nR = 80; S.nR = nR; S.rPos = new Float32Array(nR * 3);
  const rg = new T.BufferGeometry(); rg.setAttribute('position', new T.BufferAttribute(S.rPos, 3));
  S.resp = new T.Points(rg, new T.PointsMaterial({color: 0xbfe6ff, size: 0.12, transparent: true, opacity: 0.9, depthWrite: false}));
  S.resp.frustumCulled = false; cena.add(S.resp);
  window._S = S; window._cam = camera;
};

window.posar = (e) => {
  const S = window._S, cam = window._cam;
  const yw = e.agua;
  S.agua.scale.y = yw; S.agua.position.y = yw / 2;
  S.sup.position.y = yw;
  const p = S.sup.geometry.attributes.position;
  for (let i = 0; i < p.count; i++) p.setZ(i, 0.03 * Math.sin(p.getX(i) * 1.7 + e.t * 2.2) * Math.cos(p.getY(i) * 2.1 - e.t * 1.6));
  p.needsUpdate = true;
  S.cubo.position.set(e.cubo.x, e.cubo.y + C / 2, 0); S.cubo.rotation.set(e.cubo.rot * 0.5, e.cubo.rot, 0);
  S.casco.position.set(2.4, e.casco.y, 0); S.casco.rotation.set(e.casco.rot, 0, 0);
  // volumes deslocados
  S.volCubo.visible = e.desloc > 0.02; S.volCubo.material.opacity = 0.8 * e.desloc;
  S.volCubo.position.copy(S.cubo.position); S.volCubo.rotation.copy(S.cubo.rotation);
  const dr = Math.max(0.01, Math.min(HH, yw - e.casco.y));
  S.volCasco.visible = e.desloc > 0.02;
  S.volCasco.scale.y = dr; S.volCasco.position.set(2.4, e.casco.y + dr / 2, 0);
  // setas
  const k = e.setaK;
  S.setaUp.visible = S.setaDn.visible = e.setas > 0.02;
  const L = 1.6 * e.setas;
  S.setaUp.position.set(2.4, e.casco.y - 0.2 - L - 0.6, 0);
  S.setaUp.userData.haste.scale.y = L; S.setaUp.userData.haste.position.y = L / 2; S.setaUp.userData.ponta.position.y = L + 0.25;
  const Ld = L * k;
  S.setaDn.position.set(2.4, e.casco.y + HH + 0.4 + Ld + 0.6, 0); S.setaDn.rotation.z = Math.PI;
  S.setaDn.userData.haste.scale.y = Ld; S.setaDn.userData.haste.position.y = Ld / 2; S.setaDn.userData.ponta.position.y = Ld + 0.25;
  S.conts.forEach((c, i) => {
    const q = e.conts[i];
    c.visible = !!q;
    if (q) c.position.set(2.4 + q[0], q[1], q[2]);
  });
  for (let i = 0; i < S.nR; i++) {
    const r = e.respingo;
    if (!r || r.k <= 0 || r.k >= 1) { S.rPos[i * 3 + 1] = -999; continue; }
    const a = i * 2.399, v = 0.8 + (i % 7) * 0.25, u = r.k;
    S.rPos[i * 3] = r.x + Math.cos(a) * v * u * 1.6;
    S.rPos[i * 3 + 1] = yw + v * 2.2 * u - 4.9 * u * u * 0.8;
    S.rPos[i * 3 + 2] = Math.sin(a) * v * u * 1.2;
  }
  S.resp.geometry.attributes.position.needsUpdate = true;
  cam.fov = e.fov; cam.updateProjectionMatrix();
  cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
