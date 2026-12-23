// Airbag em teste de colisão (laboratório escuro, 1 unidade = 1 m). Carro em corte (sem portas) andando em +x
// contra uma barreira de concreto em x = 6; boneco de teste amarelo no banco; o airbag sai do volante.
// Estado: cam, alvo, fov, t, carro {x}, amassa 0..1 (capô encolhe), corpo (rad: tronco inclina para frente),
// bolsa 0..1 (tamanho do airbag), murcha 0..1, flash 0..1 (disparo do sensor), gas 0..1 (nuvem de gás).
window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.05; camera.far = 300; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.1;
  cena.background = new T.Color(0x0d1424);
  cena.fog = new T.Fog(0x0d1424, 30, 90);
  cena.add(new T.HemisphereLight(0xbfd6ff, 0x2a2030, 1.4));
  const key = new T.DirectionalLight(0xfff1dc, 2.6); key.position.set(4, 8, 9); cena.add(key);
  const rim = new T.DirectionalLight(0x6fa8ff, 1.3); rim.position.set(-6, 4, -6); cena.add(rim);
  const S = {T};
  // piso do laboratório com faixas e a barreira
  const piso = new T.Mesh(new T.PlaneGeometry(120, 40), new T.MeshStandardMaterial({color: 0x2a3142, roughness: 0.9}));
  piso.rotation.x = -Math.PI / 2; cena.add(piso);
  for (let x = -40; x < 6; x += 4) {
    const f = new T.Mesh(new T.PlaneGeometry(2, 0.12), new T.MeshStandardMaterial({color: 0xf2f2ea}));
    f.rotation.x = -Math.PI / 2; f.position.set(x, 0.01, 0); cena.add(f);
  }
  const conc = new T.MeshStandardMaterial({color: 0x9a9a96, roughness: 0.95});
  const bar = new T.Mesh(new T.BoxGeometry(2, 2.2, 6), conc); bar.position.set(7, 1.1, 0); cena.add(bar);
  for (let i = 0; i < 6; i++) {
    const s = new T.Mesh(new T.BoxGeometry(0.02, 0.5, 1), new T.MeshStandardMaterial({color: i % 2 ? 0x1b1d22 : 0xf2c230}));
    s.position.set(5.99, 1.75, -2.5 + i * 1); cena.add(s);
  }
  // carro em corte
  S.carro = new T.Group(); cena.add(S.carro);
  const tinta = new T.MeshStandardMaterial({color: 0xd8dde4, metalness: 0.4, roughness: 0.35});
  const esc = new T.MeshStandardMaterial({color: 0x24262b, roughness: 0.7});
  const vidro = new T.MeshStandardMaterial({color: 0x9fd0ff, roughness: 0.1, transparent: true, opacity: 0.25, depthWrite: false});
  const cx = (w, h, d, x, y, z, m, pai = S.carro) => { const b = new T.Mesh(new T.BoxGeometry(w, h, d), m); b.position.set(x, y, z); pai.add(b); return b; };
  cx(4.2, 0.18, 1.8, 0, 0.42, 0, tinta);                       // assoalho
  S.capo = new T.Group(); S.capo.position.set(1.0, 0, 0); S.carro.add(S.capo);
  cx(1.3, 0.55, 1.8, 0.65, 0.75, 0, tinta, S.capo);            // frente (amassa: escala x)
  cx(0.9, 0.5, 1.8, -1.7, 0.75, 0, tinta);                      // traseira
  cx(0.25, 0.5, 1.7, 0.85, 1.05, 0, esc);                       // painel
  cx(0.06, 0.7, 1.6, 1.05, 1.55, 0, vidro).rotation.z = 0.5;    // para-brisa
  cx(2.2, 0.06, 1.7, -0.3, 1.95, 0, tinta);                      // teto
  cx(0.08, 0.9, 0.08, 1.15, 1.5, 0.85, tinta).rotation.z = 0.5;  // coluna A
  cx(0.08, 0.9, 0.08, -1.35, 1.5, 0.85, tinta);                  // coluna C
  for (const x of [-1.4, 1.4]) for (const z of [-0.85, 0.85]) {
    const w = new T.Mesh(new T.CylinderGeometry(0.36, 0.36, 0.26, 20), esc); w.rotation.x = Math.PI / 2; w.position.set(x, 0.36, z); S.carro.add(w);
  }
  // banco
  cx(0.6, 0.15, 0.6, -0.45, 0.62, 0.35, new T.MeshStandardMaterial({color: 0x3a3f52, roughness: 0.8}));
  cx(0.15, 0.85, 0.6, -0.78, 1.05, 0.35, new T.MeshStandardMaterial({color: 0x3a3f52, roughness: 0.8})).rotation.z = 0.12;
  // volante (anel inclinado) com cubo
  S.volante = new T.Group(); S.volante.position.set(0.45, 1.12, 0.35); S.volante.rotation.z = 0.45; S.carro.add(S.volante);
  const anel = new T.Mesh(new T.TorusGeometry(0.19, 0.03, 10, 28), esc); anel.rotation.y = Math.PI / 2; S.volante.add(anel);
  const cubo = new T.Mesh(new T.CylinderGeometry(0.07, 0.07, 0.08, 16), esc); cubo.rotation.z = Math.PI / 2; S.volante.add(cubo);
  const coluna = new T.Mesh(new T.CylinderGeometry(0.03, 0.03, 0.4, 8), esc); coluna.rotation.z = Math.PI / 2; coluna.position.x = 0.2; S.volante.add(coluna);
  // boneco de teste (amarelo, marcadores pretos)
  const amar = new T.MeshStandardMaterial({color: 0xf2c230, roughness: 0.5}), preto = new T.MeshStandardMaterial({color: 0x1b1d22});
  S.quadril = new T.Group(); S.quadril.position.set(-0.5, 0.78, 0.35); S.carro.add(S.quadril);
  const coxa = new T.Mesh(new T.CapsuleGeometry(0.09, 0.42, 6, 10), amar); coxa.rotation.z = Math.PI / 2; coxa.position.set(0.25, 0, 0); S.quadril.add(coxa);
  const canela = new T.Mesh(new T.CapsuleGeometry(0.08, 0.38, 6, 10), amar); canela.position.set(0.5, -0.22, 0); S.quadril.add(canela);
  S.tronco = new T.Group(); S.quadril.add(S.tronco);
  const peito = new T.Mesh(new T.CapsuleGeometry(0.17, 0.42, 6, 12), amar); peito.position.y = 0.33; S.tronco.add(peito);
  const cab = new T.Mesh(new T.SphereGeometry(0.13, 20, 14), amar); cab.position.y = 0.82; S.tronco.add(cab);
  for (const s of [-1, 1]) {
    const m = new T.Mesh(new T.CircleGeometry(0.05, 16), preto); m.position.set(0, 0.84, s * 0.131); m.rotation.y = s > 0 ? 0 : Math.PI; S.tronco.add(m);
  }
  const braco = new T.Mesh(new T.CapsuleGeometry(0.06, 0.45, 6, 10), amar); braco.position.set(0.22, 0.42, 0.18); braco.rotation.z = 1.1; S.tronco.add(braco);
  // airbag
  S.bolsaMat = new T.MeshStandardMaterial({color: 0xf4f4f0, roughness: 0.75});
  S.bolsa = new T.Mesh(new T.SphereGeometry(0.33, 28, 20), S.bolsaMat); S.volante.add(S.bolsa);
  for (let i = 0; i < 8; i++) {   // costuras
    const c = new T.Mesh(new T.TorusGeometry(0.331, 0.004, 4, 40), new T.MeshStandardMaterial({color: 0xc8c8c4})); c.rotation.y = i * Math.PI / 8; S.bolsa.add(c);
  }
  // flash do sensor + gás
  S.flash = new T.Mesh(new T.SphereGeometry(0.09, 16, 12), new T.MeshBasicMaterial({color: 0xffd060, transparent: true, opacity: 0})); S.volante.add(S.flash);
  const nG = 120; S.nG = nG; S.gPos = new Float32Array(nG * 3);
  const gg = new T.BufferGeometry(); gg.setAttribute('position', new T.BufferAttribute(S.gPos, 3));
  S.gas = new T.Points(gg, new T.PointsMaterial({color: 0xe8f4ff, size: 0.05, transparent: true, opacity: 0.8, depthWrite: false}));
  S.gas.frustumCulled = false; cena.add(S.gas);
  // destroços da frente amassando
  const nD = 60; S.nD = nD; S.dPos = new Float32Array(nD * 3);
  const dg = new T.BufferGeometry(); dg.setAttribute('position', new T.BufferAttribute(S.dPos, 3));
  S.cacos = new T.Points(dg, new T.PointsMaterial({color: 0xcfd6de, size: 0.07, transparent: true, opacity: 0.9, depthWrite: false}));
  S.cacos.frustumCulled = false; cena.add(S.cacos);
  window._S = S; window._cam = camera;
};

window.posar = (e) => {
  const S = window._S, cam = window._cam, T = S.T;
  S.carro.position.set(e.carro.x, 0, 0);
  S.capo.scale.x = 1 - 0.55 * e.amassa; S.capo.position.x = 1.0;
  S.tronco.rotation.z = -e.corpo;
  const b = e.bolsa * (1 - 0.35 * e.murcha);
  S.bolsa.visible = e.bolsa > 0.01;
  S.bolsa.scale.set(0.9 * b, b, 1.15 * b);
  S.bolsa.position.set(-0.3 * b, 0, 0);
  S.flash.material.opacity = e.flash; S.flash.scale.setScalar(1 + 3 * e.flash);
  S.volante.updateMatrixWorld(true);
  const hub = new T.Vector3(); S.volante.getWorldPosition(hub);
  for (let i = 0; i < S.nG; i++) {
    if (e.gas < 0.02) { S.gPos[i * 3 + 1] = -999; continue; }
    const a = i * 2.399, u = ((i * 0.618) + e.t * 0.8) % 1, rr = 0.35 + u * 0.6;
    S.gPos[i * 3] = hub.x - 0.25 + Math.cos(a) * rr * 0.6; S.gPos[i * 3 + 1] = hub.y + Math.sin(a) * rr * 0.5; S.gPos[i * 3 + 2] = hub.z + Math.sin(a * 1.7) * rr;
  }
  S.gas.geometry.attributes.position.needsUpdate = true; S.gas.material.opacity = 0.7 * e.gas;
  const fx = S.carro.position.x + 2.3;
  for (let i = 0; i < S.nD; i++) {
    if (e.amassa < 0.05 || e.amassa > 0.99) { S.dPos[i * 3 + 1] = -999; continue; }
    const a = i * 2.399, v = 0.5 + (i % 5) * 0.3, u = e.amassa;
    S.dPos[i * 3] = fx - Math.abs(Math.cos(a)) * v * u * 1.2; S.dPos[i * 3 + 1] = 0.8 + Math.sin(a) * v * u - u * u; S.dPos[i * 3 + 2] = Math.cos(a * 1.3) * v * u * 1.5;
  }
  S.cacos.geometry.attributes.position.needsUpdate = true;
  cam.fov = e.fov; cam.updateProjectionMatrix();
  cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
