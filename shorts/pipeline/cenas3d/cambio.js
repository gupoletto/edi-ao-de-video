// Câmbio em estúdio escuro: eixo de entrada (motor) com 3 engrenagens fixas, eixo de saída (rodas) com 3 engrenagens
// casadas; a marcha engatada acende (laranja) e as velocidades obedecem à razão dos raios. Pistão do motor à esquerda,
// roda à direita. Eixos ao longo de x.
// Estado: cam, alvo, fov, t, angIn (rad do eixo de entrada), angOut (rad do eixo de saída), marcha (0 = nenhuma,
// 1, 2, 3 = par aceso), carro (0..1 roda visível), motorBrilho 0..1.
const PARES = [[0.55, 1.55, -2.2], [0.85, 1.25, 0], [1.15, 0.95, 2.2]];   // [raio entrada, raio saída, x]

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.05; camera.far = 200; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.1;
  cena.background = new T.Color(0x0d1424);
  cena.fog = new T.Fog(0x0d1424, 20, 70);
  cena.add(new T.HemisphereLight(0xbfd6ff, 0x2a2030, 1.3));
  const key = new T.DirectionalLight(0xfff1dc, 2.6); key.position.set(5, 8, 9); cena.add(key);
  const rim = new T.DirectionalLight(0x6fa8ff, 1.3); rim.position.set(-6, 3, -6); cena.add(rim);
  const S = {T};
  const chao = new T.Mesh(new T.CircleGeometry(40, 48), new T.MeshStandardMaterial({color: 0x1a2236, roughness: 0.9}));
  chao.rotation.x = -Math.PI / 2; chao.position.y = -4.2; cena.add(chao);
  const aco = new T.MeshStandardMaterial({color: 0xb8bec8, metalness: 0.85, roughness: 0.3});
  const D = PARES[0][0] + PARES[0][1];   // distância entre os eixos (igual para todos os pares)
  S.D = D;
  const engrenagem = (raio, mat) => {
    const g = new T.Group();
    const corpo = new T.Mesh(new T.CylinderGeometry(raio * 0.9, raio * 0.9, 0.5, 48), mat); corpo.rotation.z = Math.PI / 2; g.add(corpo);
    const n = Math.max(10, Math.round(raio * 22));
    for (let i = 0; i < n; i++) {
      const a = i / n * Math.PI * 2;
      const d = new T.Mesh(new T.BoxGeometry(0.5, 0.16, 0.13), mat);
      d.position.set(0, Math.cos(a) * raio * 0.95, Math.sin(a) * raio * 0.95); d.rotation.x = a; g.add(d);
    }
    const furo = new T.Mesh(new T.CylinderGeometry(raio * 0.35, raio * 0.35, 0.55, 24), new T.MeshStandardMaterial({color: 0x2a2e36, metalness: 0.5, roughness: 0.6}));
    furo.rotation.z = Math.PI / 2; g.add(furo);
    return g;
  };
  // eixos
  S.eixoIn = new T.Group(); S.eixoIn.position.set(0, D / 2, 0); cena.add(S.eixoIn);
  S.eixoOut = new T.Group(); S.eixoOut.position.set(0, -D / 2, 0); cena.add(S.eixoOut);
  for (const e of [S.eixoIn, S.eixoOut]) {
    const b = new T.Mesh(new T.CylinderGeometry(0.16, 0.16, 9, 16), aco); b.rotation.z = Math.PI / 2; e.add(b);
  }
  S.mats = [];
  PARES.forEach(([ri, ro, x], k) => {
    const mat = new T.MeshStandardMaterial({color: 0xaeb4bd, metalness: 0.8, roughness: 0.35, emissive: 0xff7a1a, emissiveIntensity: 0});
    S.mats.push(mat);
    const gi = engrenagem(ri, mat); gi.position.x = x; S.eixoIn.add(gi);
    const go = engrenagem(ro, mat); go.position.x = x; S.eixoOut.add(go);
    go.userData = {ri, ro, off: Math.PI / Math.max(10, Math.round(ro * 22))};   // meio dente de defasagem
    S.saidas = S.saidas || []; S.saidas.push(go);
  });
  // motor (bloco + pistão) à esquerda do eixo de entrada; roda à direita do eixo de saída
  const bloco = new T.Mesh(new T.BoxGeometry(1.8, 2.4, 1.8), new T.MeshStandardMaterial({color: 0x3a3f48, metalness: 0.5, roughness: 0.5}));
  bloco.position.set(-6.0, D / 2 + 0.6, 0); cena.add(bloco);
  S.motorMat = new T.MeshStandardMaterial({color: 0xd23a2a, emissive: 0xff4a10, emissiveIntensity: 0, roughness: 0.5});
  S.pistao = new T.Mesh(new T.CylinderGeometry(0.55, 0.55, 0.7, 24), S.motorMat); S.pistao.position.set(-6.0, D / 2 + 2.3, 0); cena.add(S.pistao);
  S.roda = new T.Group(); S.roda.position.set(6.0, -D / 2, 0); cena.add(S.roda);
  const pneu = new T.Mesh(new T.TorusGeometry(1.6, 0.55, 18, 48), new T.MeshStandardMaterial({color: 0x15171a, roughness: 0.9}));
  pneu.rotation.y = Math.PI / 2; S.roda.add(pneu);
  const aro = new T.Mesh(new T.CylinderGeometry(1.15, 1.15, 0.5, 32), aco); aro.rotation.z = Math.PI / 2; S.roda.add(aro);
  for (let i = 0; i < 5; i++) {
    const a = i / 5 * Math.PI * 2;
    const raio = new T.Mesh(new T.BoxGeometry(0.55, 1.0, 0.18), new T.MeshStandardMaterial({color: 0x2a2e36}));
    raio.position.set(0, Math.cos(a) * 0.55, Math.sin(a) * 0.55); raio.rotation.x = -a; S.roda.add(raio);
  }
  window._S = S; window._cam = camera;
};

window.posar = (e) => {
  const S = window._S, cam = window._cam;
  S.eixoIn.rotation.x = e.angIn;
  S.eixoOut.rotation.x = -e.angOut;
  S.saidas.forEach(go => { const u = go.userData; go.rotation.x = -e.angIn * u.ri / u.ro + e.angOut + u.off; });   // sempre engrenadas
  S.roda.rotation.x = -e.angOut;
  S.mats.forEach((m, k) => { m.emissiveIntensity = e.marcha === k + 1 ? 0.9 : 0; });
  S.pistao.position.y = S.D / 2 + 2.3 + 0.35 * Math.sin(e.angIn * 2);
  S.motorMat.emissiveIntensity = 0.8 * e.motorBrilho;
  S.roda.visible = e.carro > 0.5;
  cam.fov = e.fov; cam.updateProjectionMatrix();
  cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
