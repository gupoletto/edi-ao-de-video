// Embreagem em estúdio escuro (eixo ao longo de x): motor -> volante (gira sempre) | disco de fricção (ligado ao eixo
// do câmbio e à roda) | platô + mola diafragma | rolamento de embreagem empurrado pelo garfo. Pedal acima, à esquerda.
// Estado: cam, alvo, fov, t, angV (rad do volante), angD (rad do disco/eixo/roda), sep 0..1 (pedal: 0 = solto, discos
// apertados; 1 = pisado, discos separados), calor 0..1 (atrito), tremor (deslocamento do motor no estol), motor 0..1.
window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.05; camera.far = 200; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.1;
  cena.background = new T.Color(0x0d1424);
  cena.fog = new T.Fog(0x0d1424, 20, 60);
  cena.add(new T.HemisphereLight(0xbfd6ff, 0x2a2030, 1.3));
  const key = new T.DirectionalLight(0xfff1dc, 2.6); key.position.set(5, 7, 9); cena.add(key);
  const rim = new T.DirectionalLight(0x6fa8ff, 1.4); rim.position.set(-6, 3, -6); cena.add(rim);
  const S = {T};
  const chao = new T.Mesh(new T.CircleGeometry(40, 48), new T.MeshStandardMaterial({color: 0x1a2236, roughness: 0.9}));
  chao.rotation.x = -Math.PI / 2; chao.position.y = -3.2; cena.add(chao);
  const aco = new T.MeshStandardMaterial({color: 0xb8bec8, metalness: 0.85, roughness: 0.3});
  const escuro = new T.MeshStandardMaterial({color: 0x2a2e36, metalness: 0.5, roughness: 0.6});
  const cil = (rad, esp, mat, seg = 64) => { const m = new T.Mesh(new T.CylinderGeometry(rad, rad, esp, seg), mat); m.rotation.z = Math.PI / 2; return m; };

  // motor + virabrequim
  S.motor = new T.Group(); cena.add(S.motor);
  S.motorMat = new T.MeshStandardMaterial({color: 0x3a3f48, metalness: 0.5, roughness: 0.5, emissive: 0xff4a10, emissiveIntensity: 0});
  const bloco = new T.Mesh(new T.BoxGeometry(2.6, 3.0, 2.4), S.motorMat); bloco.position.set(-5.6, 0.2, 0); S.motor.add(bloco);
  for (let i = 0; i < 3; i++) {
    const c = new T.Mesh(new T.CylinderGeometry(0.42, 0.42, 0.5, 20), new T.MeshStandardMaterial({color: 0xd23a2a, roughness: 0.5}));
    c.position.set(-6.4 + i * 0.8, 1.9, 0); S.motor.add(c);
  }
  S.pistoes = S.motor.children.slice(1);
  // volante: disco pesado com cremalheira e marcas (gira com o motor)
  S.volante = new T.Group(); S.volante.position.x = -3.0; cena.add(S.volante);
  S.volante.add(cil(2.0, 0.45, aco));
  for (let i = 0; i < 64; i++) {
    const a = i / 64 * Math.PI * 2;
    const d = new T.Mesh(new T.BoxGeometry(0.3, 0.14, 0.1), aco); d.position.set(0, Math.cos(a) * 2.04, Math.sin(a) * 2.04); d.rotation.x = a; S.volante.add(d);
  }
  for (let i = 0; i < 6; i++) {
    const a = i / 6 * Math.PI * 2;
    const f = cil(0.16, 0.5, escuro, 12); f.position.set(0, Math.cos(a) * 1.3, Math.sin(a) * 1.3); S.volante.add(f);
  }
  const marca = new T.Mesh(new T.BoxGeometry(0.47, 0.9, 0.22), new T.MeshStandardMaterial({color: 0xff5a3a, emissive: 0xff3a1a, emissiveIntensity: 0.5}));
  marca.position.set(0, 1.45, 0); S.volante.add(marca);
  const virab = cil(0.22, 2.2, aco, 16); virab.position.x = -1.4; S.volante.add(virab);
  // disco de fricção (ligado ao eixo do câmbio)
  S.disco = new T.Group(); cena.add(S.disco);
  S.discoMat = new T.MeshStandardMaterial({color: 0xb5793a, roughness: 0.85, emissive: 0xff4a10, emissiveIntensity: 0});
  S.disco.add(cil(1.65, 0.16, S.discoMat));
  S.disco.add(cil(0.95, 0.2, escuro, 32));
  for (let i = 0; i < 6; i++) {   // molas do cubo
    const a = i / 6 * Math.PI * 2;
    const m = new T.Mesh(new T.CylinderGeometry(0.1, 0.1, 0.42, 10), new T.MeshStandardMaterial({color: 0x5fb0ff, metalness: 0.4, roughness: 0.4}));
    m.position.set(0.05, Math.cos(a) * 0.6, Math.sin(a) * 0.6); m.rotation.x = a + Math.PI / 2; S.disco.add(m);
  }
  const marcaD = new T.Mesh(new T.BoxGeometry(0.2, 0.55, 0.2), new T.MeshStandardMaterial({color: 0xf2c230, emissive: 0xf2c230, emissiveIntensity: 0.6}));
  marcaD.position.set(0, 1.3, 0); S.disco.add(marcaD);
  // eixo do câmbio -> caixa -> roda
  S.eixo = new T.Group(); cena.add(S.eixo);
  const eixo = cil(0.18, 9.0, aco, 16); eixo.position.x = 2.0; S.eixo.add(eixo);
  const caixa = new T.Mesh(new T.BoxGeometry(2.0, 2.2, 2.0), new T.MeshStandardMaterial({color: 0x4a5260, metalness: 0.5, roughness: 0.5, transparent: true, opacity: 0.55}));
  caixa.position.set(3.6, 0, 0); cena.add(caixa);
  S.roda = new T.Group(); S.roda.position.x = 6.6; cena.add(S.roda);
  const pneu = new T.Mesh(new T.TorusGeometry(1.5, 0.5, 18, 48), new T.MeshStandardMaterial({color: 0x15171a, roughness: 0.9}));
  pneu.rotation.y = Math.PI / 2; S.roda.add(pneu);
  S.roda.add(cil(1.05, 0.45, aco, 32));
  for (let i = 0; i < 5; i++) {
    const a = i / 5 * Math.PI * 2;
    const raio = new T.Mesh(new T.BoxGeometry(0.5, 0.9, 0.16), escuro);
    raio.position.set(0, Math.cos(a) * 0.5, Math.sin(a) * 0.5); raio.rotation.x = -a; S.roda.add(raio);
  }
  // platô (prato de pressão) + mola diafragma (dedos) + tampa vazada
  S.plato = new T.Group(); cena.add(S.plato);
  S.plato.add(cil(1.75, 0.3, aco));
  S.dedos = [];
  for (let i = 0; i < 14; i++) {
    const a = i / 14 * Math.PI * 2;
    const piv = new T.Group(); piv.rotation.x = a; S.plato.add(piv);
    const d = new T.Mesh(new T.BoxGeometry(0.08, 0.95, 0.24), new T.MeshStandardMaterial({color: 0x5fb0ff, metalness: 0.6, roughness: 0.35}));
    d.position.set(0.45, 0.85, 0); piv.add(d); S.dedos.push(d);
  }
  // rolamento de embreagem (amarelo) + garfo + haste até o pedal
  S.rol = new T.Mesh(new T.TorusGeometry(0.42, 0.13, 12, 32), new T.MeshStandardMaterial({color: 0xf2c230, roughness: 0.5, emissive: 0xf2c230, emissiveIntensity: 0}));
  S.rol.rotation.y = Math.PI / 2; cena.add(S.rol);
  S.garfo = new T.Mesh(new T.BoxGeometry(0.14, 2.6, 0.14), escuro); cena.add(S.garfo);
  S.pedalPiv = new T.Group(); S.pedalPiv.position.set(0.4, 3.2, -0.6); cena.add(S.pedalPiv);
  const braco = new T.Mesh(new T.BoxGeometry(0.16, 1.3, 0.16), escuro); braco.position.y = -0.65; S.pedalPiv.add(braco);
  const sapata = new T.Mesh(new T.BoxGeometry(0.8, 0.22, 0.7), new T.MeshStandardMaterial({color: 0xf2c230, roughness: 0.6})); sapata.position.set(-0.25, -1.35, 0); sapata.rotation.z = 0.35; S.pedalPiv.add(sapata);
  // faíscas/poeira de atrito saindo da borda do disco
  const nF = 70; S.nF = nF; S.fPos = new Float32Array(nF * 3);
  const fg = new T.BufferGeometry(); fg.setAttribute('position', new T.BufferAttribute(S.fPos, 3));
  S.faisca = new T.Points(fg, new T.PointsMaterial({color: 0xffa040, size: 0.12, transparent: true, opacity: 0.9, depthWrite: false}));
  S.faisca.frustumCulled = false; cena.add(S.faisca);
  window._S = S; window._cam = camera;
};

window.posar = (e) => {
  const S = window._S, cam = window._cam;
  const sep = e.sep;
  const xP = -2.465 + 0.6 * sep;           // platô recua quando pisa
  const xD = -2.695 + 0.22 * sep;            // disco flutua no estriado
  S.volante.rotation.x = e.angV;
  S.disco.position.x = xD; S.disco.rotation.x = e.angD;
  S.eixo.rotation.x = e.angD;
  S.roda.rotation.x = e.angD;
  S.plato.position.x = xP;   // gira com o volante (tampa presa nele)
  S.plato.rotation.x = e.angV;
  S.dedos.forEach(d => { d.rotation.z = -0.35 + 0.55 * sep; });
  const xR = -1.35 + 0.35 * sep;
  S.rol.position.set(xR, 0, 0);
  S.rol.material.emissiveIntensity = 0.7 * sep;
  S.garfo.position.set(xR + 0.1, 1.4, -0.3); S.garfo.rotation.z = -0.15 + 0.15 * sep;
  S.pedalPiv.rotation.z = 0.4 * sep;
  S.discoMat.emissiveIntensity = 1.5 * e.calor;
  S.motor.position.set(e.tremor * 0.6, e.tremor * 0.3, 0);
  S.motorMat.emissiveIntensity = 0.25 * e.motor;
  S.pistoes.forEach((p, i) => { p.position.y = 1.9 + 0.3 * e.motor * Math.sin(e.angV * 2 + i * 2.1); });
  for (let i = 0; i < S.nF; i++) {
    if (e.calor < 0.25) { S.fPos[i * 3 + 1] = -999; continue; }
    const u = ((i * 0.618) + e.t * 1.6) % 1, a = (i * 2.399) % (Math.PI * 2);
    const rr = 1.7 + u * 1.8;
    S.fPos[i * 3] = xD + 0.2 * (i % 3 - 1);
    S.fPos[i * 3 + 1] = Math.cos(a) * rr - u * u * 0.8;
    S.fPos[i * 3 + 2] = Math.sin(a) * rr;
  }
  S.faisca.geometry.attributes.position.needsUpdate = true;
  S.faisca.material.opacity = 0.9 * Math.min(1, (e.calor - 0.25) * 3);
  cam.fov = e.fov; cam.updateProjectionMatrix();
  cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
