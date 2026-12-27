// Direção do carro: piso de estúdio com grade, carro com carroceria que fica transparente, volante, coluna, pinhão
// (amarelo) sobre a cremalheira (azul), barras de direção (laranja), braços de direção e rodas da frente com os
// ângulos de Ackermann (a de dentro vira mais). Linhas no chão: o prolongamento dos eixos das 3 rodas até o centro
// da curva (todas se encontram num ponto). Trilhas das rodas da frente (vermelha = esquerda, azul = direita).
// Carro local: frente em +x, direita em +z. Estado: cam, alvo, fov, t, pos [x, z], rumo, volante (rad), cremalheira (m),
// rodaE / rodaD (rad de esterço de cada roda da frente, + = para a esquerda), giro (rad das rodas), vidro 0..1,
// trilhaE / trilhaD ([x, z]), linhas 0..1, centro (z local do centro da curva, < 0), brilho 0..1 (pinhão/cremalheira).
const RW = 0.33, TW = 1.6, XT = -1.35, XF = 1.35, NT = 160, KP = 0.68, BR = 0.2;
const ALFA = Math.atan2(KP, XF - XT);   // braços apontam para o centro do eixo traseiro (Ackermann)
const XR = XF - 0.19;                     // x da cremalheira

function fita(T, cor) {
  const pos = new Float32Array(NT * 2 * 3), idx = [];
  for (let i = 0; i < NT - 1; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setIndex(idx);
  const m = new T.Mesh(g, new T.MeshBasicMaterial({color: cor, side: T.DoubleSide, transparent: true, opacity: 0.85}));
  m.frustumCulled = false; return m;
}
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
function entre(T, m, a, b) {
  const d = b.clone().sub(a), l = d.length();
  m.position.copy(a.clone().add(b).multiplyScalar(0.5)); m.scale.set(1, Math.max(0.001, l), 1);
  m.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), d.normalize());
}

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.01; camera.far = 400; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.1;
  cena.background = new T.Color(0x111a2e);
  cena.fog = new T.Fog(0x111a2e, 30, 110);
  cena.add(new T.HemisphereLight(0xcfe0ff, 0x2a3048, 1.4));
  const key = new T.DirectionalLight(0xffffff, 2.3); key.position.set(6, 12, 8); cena.add(key);
  const S = {T}; window._S = S;
  const piso = new T.Mesh(new T.PlaneGeometry(600, 600), new T.MeshStandardMaterial({color: 0x2a3142, roughness: 0.95}));
  piso.rotation.x = -Math.PI / 2; cena.add(piso);
  const grade = new T.GridHelper(600, 300, 0x4a5670, 0x3a4458); grade.position.y = 0.005; cena.add(grade);
  S.fE = fita(T, 0xff5a4a); S.fD = fita(T, 0x4ab4ff); cena.add(S.fE); cena.add(S.fD);
  S.carro = new T.Group(); cena.add(S.carro);
  S.tinta = new T.MeshStandardMaterial({color: 0xf2f2f4, metalness: 0.3, roughness: 0.35, transparent: true, opacity: 1});
  S.vidroM = new T.MeshStandardMaterial({color: 0x7fb6e6, roughness: 0.1, transparent: true, opacity: 0.5});
  const baixo = new T.Mesh(new T.BoxGeometry(4.3, 0.55, 1.78), S.tinta); baixo.position.y = 0.62; S.carro.add(baixo);
  const cab = new T.Mesh(new T.BoxGeometry(2.1, 0.5, 1.6), S.vidroM); cab.position.set(-0.3, 1.14, 0); S.carro.add(cab);
  const teto = new T.Mesh(new T.BoxGeometry(2.1, 0.06, 1.62), S.tinta); teto.position.set(-0.3, 1.42, 0); S.carro.add(teto);
  const esc = new T.MeshStandardMaterial({color: 0x1b1d22, roughness: 0.7});
  const aco = new T.MeshStandardMaterial({color: 0xd0d5dc, metalness: 0.5, roughness: 0.3});
  const roda = (x, z, cor, esterca) => {
    const g = new T.Group(); g.position.set(x, RW, z); S.carro.add(g);
    const giro = new T.Group(); giro.position.z = Math.sign(z) * 0.12; g.add(giro);
    giro.add(new T.Mesh(new T.TorusGeometry(RW * 0.76, RW * 0.26, 14, 32), esc));
    const aro = new T.Mesh(new T.CylinderGeometry(RW * 0.52, RW * 0.52, 0.2, 24), aco); aro.rotation.x = Math.PI / 2; giro.add(aro);
    const marca = new T.Mesh(new T.BoxGeometry(0.1, RW * 0.95, 0.24), new T.MeshStandardMaterial({color: cor, emissive: cor, emissiveIntensity: 0.4}));
    marca.position.y = RW * 0.45; giro.add(marca);
    if (esterca) {   // manga de eixo + braço de direção apontando para trás e para dentro
      const manga = new T.Mesh(new T.CylinderGeometry(0.05, 0.05, 0.3, 10), aco); g.add(manga);
      const lado = Math.sign(z), dir = new T.Vector3(-Math.cos(ALFA), 0, -lado * Math.sin(ALFA));
      const braco = new T.Mesh(new T.BoxGeometry(BR, 0.04, 0.05), new T.MeshStandardMaterial({color: 0x9aa3ae, metalness: 0.6}));
      braco.position.copy(dir.clone().multiplyScalar(BR / 2)); braco.rotation.y = Math.atan2(-dir.z, dir.x); g.add(braco);
    }
    return {g, giro};
  };
  S.rFE = roda(XF, -KP, 0xff5a4a, true); S.rFD = roda(XF, KP, 0x4ab4ff, true);
  S.rTE = roda(XT, -KP - 0.12, 0xdddddd, false); S.rTD = roda(XT, KP + 0.12, 0xdddddd, false);
  S.rTE.giro.position.z = 0; S.rTD.giro.position.z = 0;
  // cremalheira (barra azul com dentes) dentro da caixa translúcida
  S.brilhoMat = [];
  const azul = new T.MeshStandardMaterial({color: 0x3f8cff, metalness: 0.5, roughness: 0.3, emissive: 0x3f8cff, emissiveIntensity: 0});
  const amar = new T.MeshStandardMaterial({color: 0xffd23c, metalness: 0.5, roughness: 0.3, emissive: 0xffb000, emissiveIntensity: 0});
  S.brilhoMat.push(azul, amar);
  const caixa = new T.Mesh(new T.CylinderGeometry(0.055, 0.055, 0.7, 16), new T.MeshStandardMaterial({color: 0x9aa3ae, transparent: true, opacity: 0.3, depthWrite: false}));
  caixa.rotation.x = Math.PI / 2; caixa.position.set(XR, RW + 0.05, 0); S.carro.add(caixa);
  S.crem = new T.Group(); S.crem.position.set(XR, RW + 0.05, 0); S.carro.add(S.crem);
  const barra = new T.Mesh(new T.BoxGeometry(0.05, 0.05, 0.9), azul); S.crem.add(barra);
  for (let i = 0; i < 16; i++) { const d = new T.Mesh(new T.BoxGeometry(0.03, 0.025, 0.018), azul); d.position.set(0, 0.035, -0.2 + i * 0.026); S.crem.add(d); }
  // pinhão + coluna + volante
  S.pinhao = new T.Group(); S.pinhao.position.set(XR, RW + 0.12, 0.0); S.carro.add(S.pinhao);
  const pg = new T.Mesh(new T.CylinderGeometry(0.045, 0.045, 0.06, 14), amar); S.pinhao.add(pg);
  for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2; const d = new T.Mesh(new T.BoxGeometry(0.02, 0.06, 0.02), amar); d.position.set(Math.cos(a) * 0.05, 0, Math.sin(a) * 0.05); S.pinhao.add(d); }
  const topoCol = new T.Vector3(0.35, 0.92, -0.38), baseCol = new T.Vector3(XR, RW + 0.15, 0);
  S.coluna = new T.Mesh(new T.CylinderGeometry(0.022, 0.022, 1, 10), aco); S.carro.add(S.coluna); entre(T, S.coluna, baseCol, topoCol);
  S.volante = new T.Group(); S.volante.position.copy(topoCol); S.volante.quaternion.copy(S.coluna.quaternion); S.carro.add(S.volante);
  S.volGiro = new T.Group(); S.volante.add(S.volGiro);
  const aroV = new T.Mesh(new T.TorusGeometry(0.19, 0.022, 10, 40), esc); aroV.rotation.x = Math.PI / 2; S.volGiro.add(aroV);
  for (let i = 0; i < 3; i++) { const raio = new T.Mesh(new T.BoxGeometry(0.19, 0.02, 0.03), esc); raio.rotation.y = i * Math.PI * 2 / 3; raio.position.set(Math.cos(i * 2.094) * 0.095, 0, -Math.sin(i * 2.094) * 0.095); S.volGiro.add(raio); }
  const marcaV = new T.Mesh(new T.BoxGeometry(0.06, 0.03, 0.04), new T.MeshStandardMaterial({color: 0xffd23c, emissive: 0xffb000, emissiveIntensity: 0.6})); marcaV.position.set(0, 0.01, -0.19); S.volGiro.add(marcaV);
  // barras de direção
  const lar = new T.MeshStandardMaterial({color: 0xff8a2a, metalness: 0.4, roughness: 0.35});
  S.barras = [0, 1].map(() => { const b = new T.Mesh(new T.CylinderGeometry(0.018, 0.018, 1, 10), lar); S.carro.add(b); return b; });
  // linhas de Ackermann (no referencial do carro)
  S.linMat = new T.MeshBasicMaterial({color: 0xffe066, transparent: true, opacity: 0});
  S.lin = [0, 1, 2].map(() => { const l = new T.Mesh(new T.BoxGeometry(1, 0.01, 0.06), S.linMat); l.position.y = 0.03; S.carro.add(l); return l; });
  S.ponto = new T.Mesh(new T.CircleGeometry(0.22, 24), new T.MeshBasicMaterial({color: 0xffe066, transparent: true, opacity: 0})); S.ponto.rotation.x = -Math.PI / 2; S.ponto.position.y = 0.035; S.carro.add(S.ponto);
  window._cam = camera;
};

function linha(T, m, ax, az, bx, bz) {
  const dx = bx - ax, dz = bz - az, l = Math.hypot(dx, dz);
  m.position.set((ax + bx) / 2, 0.03, (az + bz) / 2); m.scale.set(l, 1, 1); m.rotation.y = Math.atan2(-dz, dx);
}

window.posar = (e) => {
  const S = window._S, cam = window._cam, T = S.T;
  S.carro.position.set(e.pos[0], 0, e.pos[1]); S.carro.rotation.y = e.rumo;
  S.rFE.g.rotation.y = e.rodaE; S.rFD.g.rotation.y = e.rodaD;
  [S.rFE, S.rFD, S.rTE, S.rTD].forEach(w => { w.giro.rotation.z = -e.giro; });
  S.crem.position.z = e.cremalheira;
  S.pinhao.rotation.y = -e.volante;
  S.volGiro.rotation.y = -e.volante;
  S.tinta.opacity = e.vidro; S.vidroM.opacity = 0.5 * e.vidro; S.tinta.depthWrite = e.vidro > 0.9;
  S.brilhoMat.forEach(m => { m.emissiveIntensity = 0.7 * e.brilho; });
  // barras: ponta da cremalheira -> ponta do braço (gira com a roda)
  [[S.rFE, -1, e.rodaE], [S.rFD, 1, e.rodaD]].forEach(([w, lado, ang], k) => {
    const d0 = [-Math.cos(ALFA) * BR, -lado * Math.sin(ALFA) * BR], c = Math.cos(ang), s = Math.sin(ang);
    const px = XF + d0[0] * c + d0[1] * s, pz = lado * KP - d0[0] * s + d0[1] * c;
    entre(T, S.barras[k], new T.Vector3(XR, RW + 0.05, lado * 0.45 + e.cremalheira), new T.Vector3(px, RW, pz));
  });
  // linhas de Ackermann até o centro
  const zc = e.centro;
  S.linMat.opacity = 0.9 * e.linhas; S.ponto.material.opacity = 0.95 * e.linhas;
  S.lin.forEach(l => { l.visible = e.linhas > 0.02; }); S.ponto.visible = e.linhas > 0.02;
  if (e.linhas > 0.02) {
    linha(T, S.lin[0], XT, KP + 0.4, XT, zc);
    linha(T, S.lin[1], XF, -KP, XT, zc);
    linha(T, S.lin[2], XF, KP, XT, zc);
    S.ponto.position.set(XT, 0.035, zc);
  }
  atualizaFita(S.fE, e.trilhaE, 0.06); atualizaFita(S.fD, e.trilhaD, 0.06);
  cam.fov = e.fov; cam.updateProjectionMatrix();
  cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
