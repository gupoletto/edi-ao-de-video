// Motor de 4 cilindros em linha, em corte (estúdio escuro). Virabrequim ao longo de x; cilindros em x = -3, -1, 1, 3;
// moentes 1 e 4 em 0, 2 e 3 em PI; ordem de ignição 1-3-4-2. Cada cilindro: camisa de vidro, pistão, biela, válvula de
// admissão (azul) e escape (vermelha), vela, gás colorido pela fase (ar azul, mistura comprimida, fogo, fumaça).
// Estado: cam, alvo, fov, t, theta (rad do virabrequim), real (0..1: destaca só o cilindro 1 quando 0), rot (0..1:
// rótulos de cor no cilindro 1), injecao 0..1.
const R = 0.55, L = 1.8, XS = [-3, -1, 1, 3], THROW = [0, Math.PI, Math.PI, 0], CIC = [0, -3 * Math.PI, -Math.PI, -2 * Math.PI];
const TOP = 3.4;   // y do cabeçote (fundo do cabeçote)

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.05; camera.far = 200; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.1;
  cena.background = new T.Color(0x0d1424);
  cena.fog = new T.Fog(0x0d1424, 20, 70);
  cena.add(new T.HemisphereLight(0xbfd6ff, 0x2a2030, 1.3));
  const key = new T.DirectionalLight(0xfff1dc, 2.6); key.position.set(5, 8, 9); cena.add(key);
  const rim = new T.DirectionalLight(0x6fa8ff, 1.3); rim.position.set(-6, 3, -6); cena.add(rim);
  const S = {T, cil: []};
  const chao = new T.Mesh(new T.CircleGeometry(40, 48), new T.MeshStandardMaterial({color: 0x1a2236, roughness: 0.9}));
  chao.rotation.x = -Math.PI / 2; chao.position.y = -2.2; cena.add(chao);
  const aco = new T.MeshStandardMaterial({color: 0xb8bec8, metalness: 0.85, roughness: 0.3});
  const escuro = new T.MeshStandardMaterial({color: 0x3a3f48, metalness: 0.5, roughness: 0.5});
  // bloco (metade de trás) + cabeçote
  const bloco = new T.Mesh(new T.BoxGeometry(8.6, 3.4, 0.6), escuro); bloco.position.set(0, 1.6, -1.0); cena.add(bloco);
  const cab = new T.Mesh(new T.BoxGeometry(8.6, 0.8, 2.0), new T.MeshStandardMaterial({color: 0x8a2a20, metalness: 0.4, roughness: 0.45}));
  cab.position.set(0, TOP + 0.75, -0.2); cena.add(cab);
  const carter = new T.Mesh(new T.BoxGeometry(8.6, 1.2, 2.0), escuro); carter.position.set(0, -1.4, -0.2); cena.add(carter);
  // virabrequim: eixo + moentes
  S.vira = new T.Group(); cena.add(S.vira);
  const eixo = new T.Mesh(new T.CylinderGeometry(0.16, 0.16, 9.4, 16), aco); eixo.rotation.z = Math.PI / 2; S.vira.add(eixo);
  XS.forEach((x, i) => {
    for (const dx of [-0.32, 0.32]) {
      const braco = new T.Mesh(new T.BoxGeometry(0.14, R + 0.4, 0.5), aco);
      braco.position.set(x + dx, Math.cos(THROW[i]) * R / 2, Math.sin(THROW[i]) * R / 2); braco.rotation.x = -THROW[i];
      S.vira.add(braco);
    }
    const pino = new T.Mesh(new T.CylinderGeometry(0.14, 0.14, 0.7, 14), aco); pino.rotation.z = Math.PI / 2;
    pino.position.set(x, Math.cos(THROW[i]) * R, Math.sin(THROW[i]) * R); S.vira.add(pino);
  });
  const volante = new T.Mesh(new T.CylinderGeometry(1.25, 1.25, 0.3, 40), aco); volante.rotation.z = Math.PI / 2; volante.position.x = 4.75; S.vira.add(volante);
  const marca = new T.Mesh(new T.BoxGeometry(0.32, 0.4, 0.2), new T.MeshStandardMaterial({color: 0xf2c230, emissive: 0xf2c230, emissiveIntensity: 0.5}));
  marca.position.set(4.75, 1.0, 0); S.vira.add(marca);
  XS.forEach((x, i) => {
    const c = {};
    const camisa = new T.Mesh(new T.CylinderGeometry(0.62, 0.62, 2.9, 32, 1, true), new T.MeshStandardMaterial({color: 0xbfe0ff, transparent: true, opacity: 0.16, side: T.DoubleSide, depthWrite: false}));
    camisa.position.set(x, TOP - 1.45, 0); cena.add(camisa);
    c.pistao = new T.Mesh(new T.CylinderGeometry(0.58, 0.58, 0.55, 32), aco); cena.add(c.pistao);
    for (let k = 0; k < 3; k++) { const an = new T.Mesh(new T.TorusGeometry(0.585, 0.02, 6, 32), escuro); an.rotation.x = Math.PI / 2; an.position.y = 0.18 - k * 0.1; c.pistao.add(an); }
    c.biela = new T.Mesh(new T.BoxGeometry(0.16, 1, 0.24), new T.MeshStandardMaterial({color: 0x9aa0a8, metalness: 0.7, roughness: 0.35})); cena.add(c.biela);
    c.gasMat = new T.MeshStandardMaterial({color: 0x5fa8ff, emissive: 0x000000, transparent: true, opacity: 0.45, depthWrite: false});
    c.gas = new T.Mesh(new T.CylinderGeometry(0.57, 0.57, 1, 32), c.gasMat); cena.add(c.gas);
    c.adm = new T.Group(); c.adm.position.set(x - 0.25, TOP, 0); cena.add(c.adm);
    c.esc = new T.Group(); c.esc.position.set(x + 0.25, TOP, 0); cena.add(c.esc);
    for (const [g, cor] of [[c.adm, 0x3f8fff], [c.esc, 0xff5a3a]]) {
      const cab2 = new T.Mesh(new T.CylinderGeometry(0.2, 0.2, 0.06, 20), new T.MeshStandardMaterial({color: cor, emissive: cor, emissiveIntensity: 0.25})); g.add(cab2);
      const has = new T.Mesh(new T.CylinderGeometry(0.035, 0.035, 0.8, 8), aco); has.position.y = 0.42; g.add(has);
    }
    const vela = new T.Mesh(new T.CylinderGeometry(0.06, 0.06, 0.6, 10), new T.MeshStandardMaterial({color: 0xe8e2d0})); vela.position.set(x, TOP + 0.25, 0.22); cena.add(vela);
    c.faisca = new T.Mesh(new T.SphereGeometry(0.12, 16, 12), new T.MeshBasicMaterial({color: 0xfff2a0, transparent: true, opacity: 0}));
    c.faisca.position.set(x, TOP - 0.08, 0.2); cena.add(c.faisca);
    c.luz = new T.PointLight(0xff8a30, 0, 6); c.luz.position.set(x, TOP - 0.4, 0.8); cena.add(c.luz);
    c.x = x; c.i = i;
    S.cil.push(c);
  });
  // névoa de combustível (injeção) no cilindro 1
  const nI = 60; S.nI = nI; S.iPos = new Float32Array(nI * 3);
  const ig = new T.BufferGeometry(); ig.setAttribute('position', new T.BufferAttribute(S.iPos, 3));
  S.inj = new T.Points(ig, new T.PointsMaterial({color: 0xffe08a, size: 0.07, transparent: true, opacity: 0.9, depthWrite: false}));
  S.inj.frustumCulled = false; cena.add(S.inj);
  window._S = S; window._cam = camera;
};

const COR = {ar: [0.37, 0.66, 1.0], mix: [0.55, 0.75, 1.0], fogo: [1.0, 0.45, 0.08], fumaca: [0.55, 0.56, 0.62]};
const lerp = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);

window.posar = (e) => {
  const S = window._S, cam = window._cam;
  S.vira.rotation.x = e.theta;
  S.cil.forEach((c, i) => {
    const phi = e.theta + THROW[i];
    const yc = R * Math.cos(phi), zc = R * Math.sin(phi);       // moente (rotação em torno de x)
    const yp = yc + Math.sqrt(L * L - zc * zc);                   // pino do pistão (z = 0)
    c.pistao.position.set(c.x, yp + 0.25, 0);
    const len = Math.hypot(yp - yc, zc);
    c.biela.scale.y = len; c.biela.position.set(c.x, (yp + yc) / 2, zc / 2);
    c.biela.rotation.x = Math.atan2(-zc, yp - yc);
    // fase do ciclo de 4 tempos deste cilindro (0 = início da admissão, PMS)
    const ps = (((e.theta + CIC[i]) % (4 * Math.PI)) + 4 * Math.PI) % (4 * Math.PI);
    const adm = ps < Math.PI ? Math.sin(ps) : 0, esc = ps >= 3 * Math.PI ? Math.sin(ps - 3 * Math.PI) : 0;
    c.adm.position.y = TOP - 0.3 * adm; c.esc.position.y = TOP - 0.3 * esc;
    let cor, op, fa = 0;
    if (ps < Math.PI) { cor = COR.ar; op = 0.35; }
    else if (ps < 2 * Math.PI) { cor = lerp(COR.ar, COR.mix, (ps - Math.PI) / Math.PI); op = 0.4 + 0.25 * (ps - Math.PI) / Math.PI; }
    else if (ps < 3 * Math.PI) { const q = (ps - 2 * Math.PI) / Math.PI; cor = lerp(COR.fogo, COR.fumaca, Math.min(1, q * 1.3)); op = 0.85 - 0.3 * q; fa = Math.max(0, 1 - q * 4); }
    else { cor = COR.fumaca; op = 0.45 - 0.3 * (ps - 3 * Math.PI) / Math.PI; }
    const real = i === 0 ? 1 : e.real;
    const top = TOP - 0.03, h = Math.max(0.02, top - (yp + 0.53));
    c.gas.scale.y = h; c.gas.position.set(c.x, yp + 0.53 + h / 2, 0);
    c.gasMat.color.setRGB(...cor); c.gasMat.opacity = op * (0.25 + 0.75 * real);
    c.gasMat.emissive.setRGB(...cor.map(v => v * 1.2 * fa));
    c.faisca.material.opacity = fa * real; c.faisca.scale.setScalar(0.4 + 2.6 * fa);
    c.luz.intensity = 14 * fa * real;
  });
  // injeção no cilindro 1 durante a admissão
  const ps1 = (((e.theta + CIC[0]) % (4 * Math.PI)) + 4 * Math.PI) % (4 * Math.PI);
  const injOn = e.injecao * (ps1 < Math.PI ? Math.sin(ps1) : 0);
  for (let k = 0; k < S.nI; k++) {
    if (injOn < 0.05) { S.iPos[k * 3 + 1] = -999; continue; }
    const u = ((k * 0.618) + e.t * 2.2) % 1, a = k * 2.399;
    S.iPos[k * 3] = XS[0] - 0.25 + Math.cos(a) * u * 0.4; S.iPos[k * 3 + 1] = TOP - 0.1 - u * 0.9; S.iPos[k * 3 + 2] = Math.sin(a) * u * 0.4;
  }
  S.inj.geometry.attributes.position.needsUpdate = true;
  cam.fov = e.fov; cam.updateProjectionMatrix();
  cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
