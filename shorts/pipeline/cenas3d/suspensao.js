// Suspensão em estúdio claro-escuro: carro de perfil (frente em +x) parado em x, a estrada corre embaixo (lombadas vêm
// de +x). Em cada roda: mola helicoidal (comprime) e amortecedor (cilindro + haste) entre o cubo e a carroceria.
// Close do amortecedor em corte: pistão com furos e o óleo (partículas âmbar) passando de um lado para o outro.
// Estado: cam, alvo, fov, t, corpo (y da carroceria), incl (rad, arfagem), rodas [yD, yT], giro (rad), lomb (lista de
// x das lombadas no referencial do carro), oleo (velocidade relativa da roda dianteira, sinal = sentido),
// corte 0..1 (camisa do amortecedor dianteiro transparente), amort 0..1 (amortecedores visíveis).
const XR = [1.45, -1.45], R = 0.36, HB = 0.75, ZM = 1.34;   // rodas (x), raio, altura da carroceria acima do eixo, plano z do conjunto mola/amortecedor

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.02; camera.far = 300; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.1;
  cena.background = new T.Color(0x16233d);
  cena.fog = new T.Fog(0x16233d, 25, 80);
  cena.add(new T.HemisphereLight(0xcfe0ff, 0x2a3048, 1.4));
  const key = new T.DirectionalLight(0xffffff, 2.4); key.position.set(4, 8, 9); cena.add(key);
  const S = {T};
  // estrada (faixa longa) e as lombadas (meias-cápsulas que andam em x)
  const asf = new T.Mesh(new T.BoxGeometry(200, 0.2, 3.2), new T.MeshStandardMaterial({color: 0x3a3d44, roughness: 0.95})); asf.position.y = -0.1; cena.add(asf);
  S.faixas = [];
  for (let k = 0; k < 40; k++) { const f = new T.Mesh(new T.BoxGeometry(1.2, 0.01, 0.1), new T.MeshStandardMaterial({color: 0xf2f2ea})); f.position.set(-60 + k * 3, 0.005, 1.0); cena.add(f); S.faixas.push(f); }
  S.lombs = [];
  for (let k = 0; k < 6; k++) {
    const l = new T.Mesh(new T.CylinderGeometry(0.5, 0.5, 3.2, 24, 1, false, 0, Math.PI), new T.MeshStandardMaterial({color: 0xf2c230, roughness: 0.7}));
    l.rotation.x = Math.PI / 2; l.rotation.z = Math.PI / 2; l.scale.set(1, 1, 0.22); cena.add(l); S.lombs.push(l);
  }
  // carroceria
  S.corpo = new T.Group(); cena.add(S.corpo);
  const tinta = new T.MeshStandardMaterial({color: 0x2f6fd8, metalness: 0.4, roughness: 0.35, transparent: true, opacity: 0.92});
  const baixo = new T.Mesh(new T.BoxGeometry(4.4, 0.55, 1.8), tinta); baixo.position.y = 0.3; S.corpo.add(baixo);
  const cab = new T.Mesh(new T.BoxGeometry(2.2, 0.55, 1.6), new T.MeshStandardMaterial({color: 0x9fd0ff, roughness: 0.15, transparent: true, opacity: 0.55})); cab.position.set(-0.25, 0.85, 0); S.corpo.add(cab);
  const teto = new T.Mesh(new T.BoxGeometry(2.2, 0.06, 1.62), tinta); teto.position.set(-0.25, 1.14, 0); S.corpo.add(teto);
  // passageiro (cabeça) para mostrar o conforto
  const cabeca = new T.Mesh(new T.SphereGeometry(0.15, 20, 14), new T.MeshStandardMaterial({color: 0xf4dcc8})); cabeca.position.set(0.1, 0.92, 0.35); S.corpo.add(cabeca);
  // rodas, molas e amortecedores (lado +z, para a câmera)
  const esc = new T.MeshStandardMaterial({color: 0x1b1d22, roughness: 0.7}), cromo = new T.MeshStandardMaterial({color: 0xc8ccd2, metalness: 0.9, roughness: 0.25});
  S.rodas = []; S.molas = []; S.amorts = [];
  XR.forEach((x, i) => {
    const g = new T.Group(); g.position.set(x, R, 1.0); cena.add(g);
    const pneu = new T.Mesh(new T.TorusGeometry(R * 0.78, R * 0.24, 14, 32), esc); g.add(pneu);
    const aro = new T.Mesh(new T.CylinderGeometry(R * 0.55, R * 0.55, 0.12, 24), cromo); aro.rotation.x = Math.PI / 2; g.add(aro);
    for (let k = 0; k < 5; k++) { const s = new T.Mesh(new T.BoxGeometry(0.05, R * 1.0, 0.13), esc); s.rotation.z = k / 5 * Math.PI; g.add(s); }
    S.rodas.push(g);
    // mola: hélice unitária (altura 1) escalada em y
    const pts = []; for (let k = 0; k <= 200; k++) { const a = k / 200 * Math.PI * 2 * 7; pts.push(new T.Vector3(0.13 * Math.cos(a), k / 200, 0.13 * Math.sin(a))); }
    const mola = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts), 400, 0.022, 6, false), new T.MeshStandardMaterial({color: 0xe8501c, metalness: 0.4, roughness: 0.4, transparent: true, opacity: 1}));
    cena.add(mola);
    // ponta de eixo até o conjunto mola/amortecedor (por fora da roda) e suporte na carroceria
    const ponta = new T.Mesh(new T.CylinderGeometry(0.05, 0.05, 0.34, 12), cromo); ponta.rotation.x = Math.PI / 2; ponta.position.z = 0.17; g.add(ponta);
    const sup = new T.Mesh(new T.BoxGeometry(0.36, 0.06, 0.5), esc); sup.position.set(x, 0.05, 1.1); S.corpo.add(sup); S.molas.push(mola);
    // amortecedor: camisa (fixa na roda) + haste (fixa na carroceria)
    const am = {};
    am.camMat = new T.MeshStandardMaterial({color: 0x2a2e36, metalness: 0.6, roughness: 0.4, transparent: true, opacity: 1});
    am.camisa = new T.Mesh(new T.CylinderGeometry(0.07, 0.07, 0.42, 20), am.camMat); cena.add(am.camisa);
    am.haste = new T.Mesh(new T.CylinderGeometry(0.025, 0.025, 1, 10), cromo); cena.add(am.haste);
    am.pistao = new T.Mesh(new T.CylinderGeometry(0.066, 0.066, 0.04, 20), new T.MeshStandardMaterial({color: 0x9aa0a8, metalness: 0.7, roughness: 0.3})); cena.add(am.pistao);
    S.amorts.push(am);
  });
  // óleo dentro do amortecedor dianteiro (partículas âmbar)
  const nO = 140; S.nO = nO; S.oPos = new Float32Array(nO * 3);
  const og = new T.BufferGeometry(); og.setAttribute('position', new T.BufferAttribute(S.oPos, 3));
  S.oleo = new T.Points(og, new T.PointsMaterial({color: 0xffb030, size: 0.018, transparent: true, opacity: 0.95, depthWrite: false}));
  S.oleo.frustumCulled = false; cena.add(S.oleo);
  window._S = S; window._cam = camera;
};

window.posar = (e) => {
  const S = window._S, cam = window._cam;
  S.corpo.position.set(0, R + HB + e.corpo, 0); S.corpo.rotation.z = e.incl;
  S.faixas.forEach((f, k) => { f.position.x = ((-60 + k * 3 - e.t * 14) % 120 + 180) % 120 - 60; });
  S.lombs.forEach((l, k) => { const x = e.lomb[k]; l.visible = x !== undefined && Math.abs(x) < 60; if (l.visible) l.position.set(x, 0, 0); });
  XR.forEach((x, i) => {
    const yw = R + e.rodas[i];
    S.rodas[i].position.y = yw; S.rodas[i].rotation.z = -e.giro;
    // ponto de fixação na carroceria (acima da roda), considerando a arfagem
    const yb = R + HB + e.corpo + x * Math.sin(e.incl) + 0.05;
    const mola = S.molas[i]; const h = Math.max(0.05, yb - yw);
    mola.scale.set(1, h, 1); mola.position.set(x, yw, ZM);
    const am = S.amorts[i];
    am.camisa.position.set(x, yw + 0.21, ZM);
    const topoCam = yw + 0.42, hh = Math.max(0.05, yb - topoCam + 0.25);
    am.haste.scale.y = hh + 0.1; am.haste.position.set(x, yb - (hh + 0.1) / 2, ZM);
    am.pistao.position.set(x, yb - hh - 0.1 + 0.02, ZM);
    am.camMat.opacity = i === 0 ? 1 - 0.75 * e.corte : 1;
    mola.material.opacity = i === 0 ? 1 - 0.55 * e.corte : 1;
    am.camisa.visible = e.amort > 0.5; am.haste.visible = e.amort > 0.5; am.pistao.visible = e.amort > 0.5 && e.corte > 0.3 && i === 0;
  });
  // óleo: partículas circulam acima/abaixo do pistão; atravessam pelos furos conforme a velocidade
  const am = S.amorts[0], px = XR[0], py = am.pistao.position.y;
  for (let k = 0; k < S.nO; k++) {
    if (e.corte < 0.3 || e.amort < 0.5) { S.oPos[k * 3 + 1] = -999; continue; }
    const a = k * 2.399, rr = 0.012 + (k % 5) * 0.011;
    const base = S.rodas[0].position.y + 0.03, topo = S.rodas[0].position.y + 0.4;
    let y = base + ((k * 0.618) % 1) * (topo - base);
    if (k % 3 === 0) { const u = ((k * 0.37) + e.t * 3 * Math.abs(e.oleo)) % 1; y = py + (e.oleo > 0 ? -1 : 1) * (0.1 - 0.2 * u); }
    S.oPos[k * 3] = px + Math.cos(a) * rr; S.oPos[k * 3 + 1] = y; S.oPos[k * 3 + 2] = ZM + Math.sin(a) * rr;
  }
  S.oleo.geometry.attributes.position.needsUpdate = true;
  cam.fov = e.fov; cam.updateProjectionMatrix();
  cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
