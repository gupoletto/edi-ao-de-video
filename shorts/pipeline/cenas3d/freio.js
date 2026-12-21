// Freio hidráulico em estúdio escuro: pedal -> cilindro mestre -> fluido na mangueira -> pinça aperta as pastilhas
// no disco que gira; o disco esquenta (brilho laranja) e desacelera. Unidades ~ decímetros (disco com raio 1,6).
// Estado: cam, alvo, fov, t, pedal 0..1, fluxo 0..1 (partículas na mangueira), aperto 0..1 (pastilhas), giro (rad do
// disco), calor 0..1, pneu 0..1 (opacidade do pneu fantasma), brilhoLinha 0..1.
window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.05; camera.far = 200; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.1;
  cena.background = new T.Color(0x0d1424);
  cena.fog = new T.Fog(0x0d1424, 18, 60);
  cena.add(new T.HemisphereLight(0xbfd6ff, 0x2a2030, 1.3));
  const key = new T.DirectionalLight(0xfff1dc, 2.6); key.position.set(4, 6, 8); cena.add(key);
  const rim = new T.DirectionalLight(0x6fa8ff, 1.4); rim.position.set(-6, 3, -5); cena.add(rim);
  const S = {T};
  const chao = new T.Mesh(new T.CircleGeometry(30, 48), new T.MeshStandardMaterial({color: 0x1a2236, roughness: 0.9}));
  chao.rotation.x = -Math.PI / 2; chao.position.y = -3.2; cena.add(chao);
  const metal = new T.MeshStandardMaterial({color: 0xb8bec8, metalness: 0.85, roughness: 0.3});
  const escuro = new T.MeshStandardMaterial({color: 0x2a2e36, metalness: 0.5, roughness: 0.6});
  const vermelho = new T.MeshStandardMaterial({color: 0xd23a2a, metalness: 0.4, roughness: 0.4});
  // roda: pneu fantasma, aro, disco (gira em torno de z)
  S.roda = new T.Group(); cena.add(S.roda);
  S.pneuMat = new T.MeshStandardMaterial({color: 0x15171a, roughness: 0.9, transparent: true, opacity: 0.35});
  const pneu = new T.Mesh(new T.TorusGeometry(2.6, 0.75, 20, 60), S.pneuMat); pneu.position.z = -0.9; cena.add(pneu);
  S.pneu = pneu;
  S.discoMat = new T.MeshStandardMaterial({color: 0xaeb4bd, metalness: 0.8, roughness: 0.35, emissive: 0xff4a10, emissiveIntensity: 0});
  const disco = new T.Mesh(new T.CylinderGeometry(1.6, 1.6, 0.22, 64), S.discoMat); disco.rotation.x = Math.PI / 2; S.roda.add(disco);
  const cubo = new T.Mesh(new T.CylinderGeometry(0.7, 0.7, 0.5, 32), escuro); cubo.rotation.x = Math.PI / 2; S.roda.add(cubo);
  for (let i = 0; i < 5; i++) {   // parafusos
    const a = i / 5 * Math.PI * 2;
    const p = new T.Mesh(new T.CylinderGeometry(0.09, 0.09, 0.6, 12), metal); p.rotation.x = Math.PI / 2;
    p.position.set(0.45 * Math.cos(a), 0.45 * Math.sin(a), 0.05); S.roda.add(p);
  }
  for (let i = 0; i < 18; i++) {   // furos de ventilação (marcam o giro)
    const a = i / 18 * Math.PI * 2;
    const f = new T.Mesh(new T.CylinderGeometry(0.06, 0.06, 0.24, 8), escuro); f.rotation.x = Math.PI / 2;
    f.position.set(1.2 * Math.cos(a), 1.2 * Math.sin(a), 0); S.roda.add(f);
  }
  // pinça no topo do disco: corpo vermelho em U, pastilhas que se aproximam do disco
  const pinca = new T.Group(); pinca.position.set(0, 1.35, 0); cena.add(pinca);
  for (const s of [-1, 1]) {
    const c = new T.Mesh(new T.BoxGeometry(1.3, 0.75, 0.32), vermelho); c.position.z = s * 0.42; pinca.add(c);
  }
  const ponte = new T.Mesh(new T.BoxGeometry(1.3, 0.28, 1.16), vermelho); ponte.position.y = 0.38; pinca.add(ponte);
  S.pastilhas = [];
  for (const s of [-1, 1]) {
    const pa = new T.Mesh(new T.BoxGeometry(1.0, 0.5, 0.12), new T.MeshStandardMaterial({color: 0x4a4038, roughness: 0.9}));
    pa.userData.s = s; pinca.add(pa); S.pastilhas.push(pa);
  }
  S.pinca = pinca;
  // cilindro mestre + pedal (atrás, à esquerda, mais alto)
  const MC = new T.Vector3(-5.2, 2.6, -1.4);
  const corpo = new T.Mesh(new T.CylinderGeometry(0.32, 0.32, 1.8, 24), metal); corpo.rotation.z = Math.PI / 2; corpo.position.copy(MC); cena.add(corpo);
  const reserv = new T.Mesh(new T.BoxGeometry(0.7, 0.45, 0.45), new T.MeshStandardMaterial({color: 0xe8e2c8, roughness: 0.5, transparent: true, opacity: 0.85}));
  reserv.position.copy(MC).add(new T.Vector3(0, 0.5, 0)); cena.add(reserv);
  S.haste = new T.Mesh(new T.CylinderGeometry(0.07, 0.07, 1.3, 10), metal); S.haste.rotation.z = Math.PI / 2; cena.add(S.haste);
  S.MC = MC;
  S.pedalPiv = new T.Group(); S.pedalPiv.position.set(-7.2, 3.6, -1.4); cena.add(S.pedalPiv);
  const braco = new T.Mesh(new T.BoxGeometry(0.16, 2.4, 0.16), escuro); braco.position.y = -1.2; S.pedalPiv.add(braco);
  const sapata = new T.Mesh(new T.BoxGeometry(0.75, 0.25, 0.6), new T.MeshStandardMaterial({color: 0x30343c, roughness: 0.8})); sapata.position.set(-0.2, -2.45, 0); sapata.rotation.z = 0.3; S.pedalPiv.add(sapata);
  const pe = new T.Mesh(new T.BoxGeometry(1.1, 0.55, 0.7), new T.MeshStandardMaterial({color: 0xf2c230, roughness: 0.7}));
  pe.position.set(-1.0, -2.55, 0); pe.rotation.z = 0.3; S.pedalPiv.add(pe);
  // mangueira de freio: do cilindro mestre até a pinça
  const pts = [MC.clone().add(new T.Vector3(0.9, 0, 0)), new T.Vector3(-3.2, 2.7, -1.2), new T.Vector3(-1.8, 3.1, -0.6), new T.Vector3(-0.6, 2.6, -0.3), new T.Vector3(0, 1.95, -0.42)];
  S.curva = new T.CatmullRomCurve3(pts);
  S.linhaMat = new T.MeshStandardMaterial({color: 0x3a3f48, metalness: 0.6, roughness: 0.4, emissive: 0x2a8cff, emissiveIntensity: 0});
  cena.add(new T.Mesh(new T.TubeGeometry(S.curva, 80, 0.07, 10, false), S.linhaMat));
  const nP = 90; S.nP = nP; S.pPos = new Float32Array(nP * 3);
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(S.pPos, 3));
  S.part = new T.Points(g, new T.PointsMaterial({color: 0x7fd0ff, size: 0.16, transparent: true, opacity: 0.95, depthWrite: false}));
  S.part.frustumCulled = false; cena.add(S.part);
  // faíscas de calor saindo do disco
  const nF = 60; S.nF = nF; S.fPos = new Float32Array(nF * 3);
  const fg = new T.BufferGeometry(); fg.setAttribute('position', new T.BufferAttribute(S.fPos, 3));
  S.faisca = new T.Points(fg, new T.PointsMaterial({color: 0xffa040, size: 0.1, transparent: true, opacity: 0.9, depthWrite: false}));
  S.faisca.frustumCulled = false; cena.add(S.faisca);
  window._S = S; window._cam = camera;
};

window.posar = (e) => {
  const S = window._S, cam = window._cam;
  S.pedalPiv.rotation.z = 0.32 * e.pedal;
  S.haste.position.copy(S.MC).add(new S.T.Vector3(-1.4 + 0.35 * e.pedal, 0, 0));
  S.roda.rotation.z = -e.giro;
  S.pastilhas.forEach(p => { p.position.set(0, -0.1, p.userData.s * (0.32 - 0.12 * e.aperto)); });
  S.discoMat.emissiveIntensity = 1.6 * e.calor;
  S.pneuMat.opacity = 0.35 * e.pneu;
  S.pneu.visible = e.pneu > 0.02;
  S.linhaMat.emissiveIntensity = 0.9 * e.brilhoLinha;
  for (let i = 0; i < S.nP; i++) {
    if (e.fluxo < 0.02) { S.pPos[i * 3 + 1] = -999; continue; }
    const u = ((i / S.nP) + e.t * 0.6) % 1;
    if (u > e.fluxo) { S.pPos[i * 3 + 1] = -999; continue; }
    const p = S.curva.getPoint(u);
    S.pPos[i * 3] = p.x; S.pPos[i * 3 + 1] = p.y; S.pPos[i * 3 + 2] = p.z;
  }
  S.part.geometry.attributes.position.needsUpdate = true;
  for (let i = 0; i < S.nF; i++) {
    if (e.calor < 0.3) { S.fPos[i * 3 + 1] = -999; continue; }
    const u = ((i * 0.618) + e.t * 1.3) % 1, a = Math.PI / 2 + (i % 7 - 3) * 0.08;
    S.fPos[i * 3] = Math.cos(a) * (1.6 + u * 2.2) + (i % 3 - 1) * 0.2;
    S.fPos[i * 3 + 1] = Math.sin(a) * (1.6 + u * 2.2) - u * u * 1.5 + 0.3;
    S.fPos[i * 3 + 2] = (i % 5 - 2) * 0.12;
  }
  S.faisca.geometry.attributes.position.needsUpdate = true;
  S.faisca.material.opacity = 0.9 * Math.min(1, (e.calor - 0.3) * 3);
  cam.fov = e.fov; cam.updateProjectionMatrix();
  cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
