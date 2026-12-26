// Diferencial: carro (tração traseira) andando num piso de estúdio com grade; trilhas das rodas traseiras (vermelha =
// esquerda, azul = direita). A carroceria fica transparente e a câmera mergulha no eixo traseiro: coroa (laranja),
// caixa de satélites com o pino, 2 satélites (amarelos), 2 planetárias (vermelha à esquerda, azul à direita),
// semieixos até as rodas e o pinhão do cardã.
// Carro no referencial local: frente em +x, direita em +z, eixo traseiro em x = -1.35.
// Estado: cam, alvo, fov, t, pos [x, z], rumo (rad, em torno de y), esterco (rad, rodas da frente), rodaF (rad),
// rodaE / rodaD (rad das rodas traseiras), caixa (rad da coroa/caixa), sat (rad dos satélites no pino), pinhao (rad),
// vidro 0..1 (opacidade da carroceria), trilhaE / trilhaD (listas [x, z]), fumaca 0..1 (roda esquerda arrastando),
// brilhoSat 0..1.
const RW = 0.33, TW = 1.6, XT = -1.35, XF = 1.35, NT = 160;

function bevel(T, r, h, n, mat) {   // engrenagem cônica: eixo em +y, base larga em y = 0, ponta em y = h
  const g = new T.Group();
  const c = new T.Mesh(new T.CylinderGeometry(r * 0.55, r, h, 32), mat); c.position.y = h / 2; g.add(c);
  for (let i = 0; i < n; i++) {
    const ga = new T.Group(); ga.rotation.y = -i / n * Math.PI * 2; g.add(ga);
    const d = new T.Mesh(new T.BoxGeometry(r * 0.18, h * 0.95, r * 0.16), mat);
    d.position.set(r * 0.8, h * 0.5, 0); d.rotation.z = Math.atan2(r * 0.45, h); ga.add(d);
  }
  return g;
}

function fita(T, cor) {
  const pos = new Float32Array(NT * 2 * 3), idx = [];
  for (let i = 0; i < NT - 1; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setIndex(idx);
  const m = new T.Mesh(g, new T.MeshBasicMaterial({color: cor, side: T.DoubleSide, transparent: true, opacity: 0.9}));
  m.frustumCulled = false; return m;
}

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.01; camera.far = 400; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.1;
  cena.background = new T.Color(0x111a2e);
  cena.fog = new T.Fog(0x111a2e, 30, 110);
  cena.add(new T.HemisphereLight(0xcfe0ff, 0x2a3048, 1.4));
  const key = new T.DirectionalLight(0xffffff, 2.3); key.position.set(6, 12, 8); cena.add(key);
  const S = {T};
  const piso = new T.Mesh(new T.PlaneGeometry(600, 600), new T.MeshStandardMaterial({color: 0x2a3142, roughness: 0.95}));
  piso.rotation.x = -Math.PI / 2; cena.add(piso);
  const grade = new T.GridHelper(600, 300, 0x4a5670, 0x3a4458); grade.position.y = 0.005; cena.add(grade);
  S.fE = fita(T, 0xff5a4a); S.fD = fita(T, 0x4ab4ff); cena.add(S.fE); cena.add(S.fD);
  // ---------- carro ----------
  S.carro = new T.Group(); cena.add(S.carro);
  S.tinta = new T.MeshStandardMaterial({color: 0xf2f2f4, metalness: 0.3, roughness: 0.35, transparent: true, opacity: 1});
  S.vidroM = new T.MeshStandardMaterial({color: 0x7fb6e6, roughness: 0.1, transparent: true, opacity: 0.5});
  const baixo = new T.Mesh(new T.BoxGeometry(4.3, 0.55, 1.78), S.tinta); baixo.position.y = 0.62; S.carro.add(baixo);
  const cab = new T.Mesh(new T.BoxGeometry(2.1, 0.5, 1.6), S.vidroM); cab.position.set(-0.3, 1.14, 0); S.carro.add(cab);
  const teto = new T.Mesh(new T.BoxGeometry(2.1, 0.06, 1.62), S.tinta); teto.position.set(-0.3, 1.42, 0); S.carro.add(teto);
  const esc = new T.MeshStandardMaterial({color: 0x1b1d22, roughness: 0.7});
  const aco = new T.MeshStandardMaterial({color: 0xbfc5ce, metalness: 0.85, roughness: 0.3});
  const roda = (x, z, cor) => {
    const g = new T.Group(); g.position.set(x, RW, z); S.carro.add(g);
    const giro = new T.Group(); g.add(giro);
    giro.add(new T.Mesh(new T.TorusGeometry(RW * 0.76, RW * 0.26, 14, 32), esc));
    const aro = new T.Mesh(new T.CylinderGeometry(RW * 0.52, RW * 0.52, 0.2, 24), aco); aro.rotation.x = Math.PI / 2; giro.add(aro);
    const marca = new T.Mesh(new T.BoxGeometry(0.1, RW * 0.95, 0.24), new T.MeshStandardMaterial({color: cor, emissive: cor, emissiveIntensity: 0.4}));
    marca.position.y = RW * 0.45; giro.add(marca);
    return {g, giro};
  };
  S.rFE = roda(XF, -TW / 2, 0xdddddd); S.rFD = roda(XF, TW / 2, 0xdddddd);
  S.rTE = roda(XT, -TW / 2, 0xff5a4a); S.rTD = roda(XT, TW / 2, 0x4ab4ff);
  // ---------- diferencial (centro em XT, RW, 0; eixo em z) ----------
  const D = new T.Group(); D.position.set(XT, RW, 0); S.carro.add(D);
  const laranja = new T.MeshStandardMaterial({color: 0xf08a24, metalness: 0.5, roughness: 0.35});
  const amarelo = new T.MeshStandardMaterial({color: 0xffd23c, metalness: 0.4, roughness: 0.35, emissive: 0xffb000, emissiveIntensity: 0});
  S.amarelo = amarelo;
  const vermelho = new T.MeshStandardMaterial({color: 0xff5a4a, metalness: 0.4, roughness: 0.35});
  const azul = new T.MeshStandardMaterial({color: 0x4ab4ff, metalness: 0.4, roughness: 0.35});
  S.caixa = new T.Group(); D.add(S.caixa);   // gira em z
  const coroa = new T.Group(); coroa.position.z = 0.1; S.caixa.add(coroa);
  const anel = new T.Mesh(new T.TorusGeometry(0.19, 0.035, 12, 60), laranja); coroa.add(anel);
  for (let i = 0; i < 36; i++) { const a = i / 36 * Math.PI * 2; const d = new T.Mesh(new T.BoxGeometry(0.03, 0.02, 0.05), laranja); d.position.set(Math.cos(a) * 0.205, Math.sin(a) * 0.205, 0.02); d.rotation.z = a; coroa.add(d); }
  const disco = new T.Mesh(new T.RingGeometry(0.06, 0.18, 40), new T.MeshStandardMaterial({color: 0xc97020, metalness: 0.5, roughness: 0.4, side: T.DoubleSide})); coroa.add(disco);
  const gaiola = new T.Mesh(new T.TorusGeometry(0.135, 0.012, 8, 40), aco); gaiola.rotation.x = Math.PI / 2; S.caixa.add(gaiola);
  const pino = new T.Mesh(new T.CylinderGeometry(0.012, 0.012, 0.3, 10), aco); S.caixa.add(pino);
  S.sats = [];
  for (const sgn of [1, -1]) {
    const pivo = new T.Group(); S.caixa.add(pivo);
    const b = bevel(T, 0.05, 0.05, 10, amarelo); b.position.y = sgn * 0.12; b.rotation.x = sgn > 0 ? Math.PI : 0; pivo.add(b);
    S.sats.push({pivo, sgn});
  }
  S.plan = [];
  for (const [sgn, mat] of [[-1, vermelho], [1, azul]]) {
    const g = new T.Group(); D.add(g);
    const b = bevel(T, 0.075, 0.055, 14, mat); b.rotation.x = sgn < 0 ? Math.PI / 2 : -Math.PI / 2; b.position.z = sgn * 0.11; g.add(b);
    const semi = new T.Mesh(new T.CylinderGeometry(0.018, 0.018, TW / 2 - 0.12, 10), aco); semi.rotation.x = Math.PI / 2; semi.position.z = sgn * (0.12 + (TW / 2 - 0.12) / 2); g.add(semi);
    const listra = new T.Mesh(new T.BoxGeometry(0.01, 0.04, 0.5), mat); listra.position.set(0, 0.02, sgn * 0.45); g.add(listra);
    S.plan.push(g);
  }
  // pinhão + cardã (ao longo de x, toca a coroa por fora)
  S.pinhao = new T.Group(); S.pinhao.position.set(XT + 0.23, RW, 0.16); S.carro.add(S.pinhao);
  const pb = bevel(T, 0.05, 0.07, 10, aco); pb.rotation.z = Math.PI / 2; S.pinhao.add(pb);
  const carda = new T.Mesh(new T.CylinderGeometry(0.025, 0.025, XF - 0.3 - XT - 0.3, 12), aco); carda.rotation.z = Math.PI / 2;
  carda.position.x = (XF - 0.3 - XT - 0.3) / 2 + 0.07; S.pinhao.add(carda);
  const motor = new T.Mesh(new T.BoxGeometry(0.7, 0.45, 0.6), new T.MeshStandardMaterial({color: 0x59606a, metalness: 0.6, roughness: 0.4})); motor.position.set(XF - 0.05, 0.6, 0.1); S.carro.add(motor);
  // fumaça da roda arrastando
  const nF = 120; S.nF = nF; S.fPos = new Float32Array(nF * 3);
  const fg = new T.BufferGeometry(); fg.setAttribute('position', new T.BufferAttribute(S.fPos, 3));
  S.fum = new T.Points(fg, new T.PointsMaterial({color: 0xe8ecf2, size: 0.55, transparent: true, opacity: 0.7, depthWrite: false})); S.fum.frustumCulled = false; cena.add(S.fum);
  window._S = S; window._cam = camera;
};

function atualizaFita(m, pts, larg) {
  const p = m.geometry.attributes.position.array, n = Math.min(pts.length, NT);
  for (let i = 0; i < NT; i++) {
    const k = Math.min(i, n - 1), a = pts[Math.max(0, k - 1)], b = pts[Math.min(n - 1, k + 1)];
    let dx = b[0] - a[0], dz = b[1] - a[1]; const l = Math.hypot(dx, dz) || 1; dx /= l; dz /= l;
    const c = pts[k] || [0, 0];
    p[i * 6] = c[0] - dz * larg; p[i * 6 + 1] = 0.02; p[i * 6 + 2] = c[1] + dx * larg;
    p[i * 6 + 3] = c[0] + dz * larg; p[i * 6 + 4] = 0.02; p[i * 6 + 5] = c[1] - dx * larg;
  }
  m.geometry.attributes.position.needsUpdate = true;
}

window.posar = (e) => {
  const S = window._S, cam = window._cam;
  S.carro.position.set(e.pos[0], 0, e.pos[1]); S.carro.rotation.y = e.rumo;
  S.rFE.g.rotation.y = e.esterco; S.rFD.g.rotation.y = e.esterco;
  S.rFE.giro.rotation.z = -e.rodaF; S.rFD.giro.rotation.z = -e.rodaF;
  S.rTE.giro.rotation.z = -e.rodaE; S.rTD.giro.rotation.z = -e.rodaD;
  S.caixa.rotation.z = -e.caixa;
  S.plan[0].rotation.z = -e.rodaE; S.plan[1].rotation.z = -e.rodaD;
  S.sats.forEach(s => { s.pivo.rotation.y = s.sgn * e.sat; });
  S.pinhao.rotation.x = e.pinhao;
  S.tinta.opacity = e.vidro; S.vidroM.opacity = 0.5 * e.vidro;
  S.tinta.depthWrite = e.vidro > 0.9;
  S.amarelo.emissiveIntensity = 0.6 * e.brilhoSat;
  atualizaFita(S.fE, e.trilhaE, 0.07); atualizaFita(S.fD, e.trilhaD, 0.07);
  // fumaça atrás da roda traseira esquerda
  const c = Math.cos(e.rumo), s = Math.sin(e.rumo);
  const wx = e.pos[0] + XT * c + (-TW / 2) * s, wz = e.pos[1] - XT * s + (-TW / 2) * c;
  for (let i = 0; i < S.nF; i++) {
    const f = ((i * 0.618) + e.t * 1.3) % 1, a = i * 2.399;
    const on = e.fumaca > 0.05 && ((i % 10) / 10) < e.fumaca;
    S.fPos[i * 3] = on ? wx - c * f * 2.2 + Math.cos(a) * f * 0.8 : -999;
    S.fPos[i * 3 + 1] = 0.15 + f * 0.9;
    S.fPos[i * 3 + 2] = wz + s * f * 2.2 + Math.sin(a) * f * 0.8 - c * (0.25 + f * 0.9);   // sai para fora (lado esquerdo)
    if (on) S.fPos[i * 3] += -s * (0.25 + f * 0.9);
  }
  S.fum.geometry.attributes.position.needsUpdate = true;
  cam.fov = e.fov; cam.updateProjectionMatrix();
  cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
