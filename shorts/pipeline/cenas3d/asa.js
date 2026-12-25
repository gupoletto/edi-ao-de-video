// Túnel de vento: perfil de asa (Joukowski, mesmo do Python) extrudado, com o fluxo de ar como partículas calculadas
// no Python (escoamento potencial com condição de Kutta). Cor das partículas pela velocidade: azul = rápido (pressão
// baixa), vermelho = lento (pressão alta). Brilhos de pressão acima/abaixo, seta de sustentação e setas de downwash.
// Estado: cam, alvo, fov, t, alfa (rad, inclinação da asa), pts [[x, y, v], ...] (plano do perfil, já girado),
// fluxo 0..1, pressao 0..1, sust 0..1 (seta), down 0..1 (setas de ar para baixo).
const MU = [-0.09, 0.09], Y0 = 2.0, PROF = 2.6, CAMADAS = [-0.8, 0, 0.8];

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.05; camera.far = 200; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.05;
  cena.background = new T.Color(0x16233d);
  cena.fog = new T.Fog(0x16233d, 25, 70);
  cena.add(new T.HemisphereLight(0xcfe0ff, 0x2a3048, 1.5));
  const key = new T.DirectionalLight(0xffffff, 2.4); key.position.set(4, 8, 9); cena.add(key);
  const S = {T};
  // grade do túnel (piso e fundo) para dar escala
  const grade = new T.GridHelper(40, 40, 0x3a5a8a, 0x26406a); grade.position.y = -0.2; cena.add(grade);
  const fundo = new T.GridHelper(40, 40, 0x3a5a8a, 0x26406a); fundo.rotation.x = Math.PI / 2; fundo.position.set(0, 6, -4); cena.add(fundo);
  // perfil de Joukowski: z = zeta + 1/zeta, zeta no círculo centrado em MU passando por 1
  const a = Math.hypot(1 - MU[0], MU[1]);
  const forma = new T.Shape();
  for (let k = 0; k <= 160; k++) {
    const th = k / 160 * Math.PI * 2;
    const zx = MU[0] + a * Math.cos(th), zy = MU[1] + a * Math.sin(th), m2 = zx * zx + zy * zy;
    const x = zx + zx / m2, y = zy - zy / m2;
    if (k === 0) forma.moveTo(x, y); else forma.lineTo(x, y);
  }
  const g = new T.ExtrudeGeometry(forma, {depth: PROF, bevelEnabled: false, curveSegments: 1});
  g.translate(0, 0, -PROF / 2);
  S.asaG = new T.Group(); S.asaG.position.set(0, Y0, 0); cena.add(S.asaG);
  S.asa = new T.Mesh(g, new T.MeshStandardMaterial({color: 0xe8ecf2, metalness: 0.5, roughness: 0.35})); S.asaG.add(S.asa);
  const borda = new T.LineSegments(new T.EdgesGeometry(g, 30), new T.LineBasicMaterial({color: 0x5a6a80})); S.asaG.add(borda);
  // brilhos de pressão (sprites aditivos)
  const radial = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x2 = c.getContext('2d'); const gr = x2.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x2.fillStyle = gr; x2.fillRect(0, 0, 128, 128); return new T.CanvasTexture(c); })();
  S.pAlta = new T.Sprite(new T.SpriteMaterial({map: radial, color: 0xff4a3a, transparent: true, opacity: 0, depthWrite: false, blending: T.AdditiveBlending}));
  S.pBaixa = new T.Sprite(new T.SpriteMaterial({map: radial, color: 0x3a8cff, transparent: true, opacity: 0, depthWrite: false, blending: T.AdditiveBlending}));
  S.pAlta.scale.set(4.5, 1.6, 1); S.pBaixa.scale.set(4.5, 2.0, 1);
  cena.add(S.pAlta, S.pBaixa);
  // seta de sustentação (amarela) e setas de downwash (brancas)
  const seta = (cor, rad = 0.09) => {
    const gg = new T.Group(); const m = new T.MeshStandardMaterial({color: cor, emissive: cor, emissiveIntensity: 0.7});
    const h = new T.Mesh(new T.CylinderGeometry(rad, rad, 1, 12), m); h.position.y = 0.5; gg.add(h);
    const p = new T.Mesh(new T.ConeGeometry(rad * 2.6, rad * 5, 16), m); p.position.y = 1.0 + rad * 2.5; gg.add(p);
    gg.userData = {h, p, rad}; cena.add(gg); return gg;
  };
  S.sust = seta(0xf2c230, 0.12); S.sust.position.set(-0.3, Y0 + 0.5, 1.5);
  S.downs = [0, 1, 2].map(i => { const s = seta(0xe8f4ff, 0.06); s.position.set(2.6 + i * 0.9, Y0 - 0.2 - i * 0.15, 1.4); s.rotation.z = Math.PI + 0.35; return s; });
  // partículas do fluxo (cores por vértice)
  S.nMax = 2400;
  S.pPos = new Float32Array(S.nMax * 3); S.pCor = new Float32Array(S.nMax * 3);
  const pg = new T.BufferGeometry();
  pg.setAttribute('position', new T.BufferAttribute(S.pPos, 3)); pg.setAttribute('color', new T.BufferAttribute(S.pCor, 3));
  S.part = new T.Points(pg, new T.PointsMaterial({size: 0.12, vertexColors: true, transparent: true, opacity: 0.95, depthWrite: false}));
  S.part.frustumCulled = false; cena.add(S.part);
  window._S = S; window._cam = camera;
};

const corV = (v) => {   // vermelho (lento) -> branco (1) -> azul (rápido)
  if (v < 1) { const k = Math.min(1, Math.max(0, (1 - v) / 0.2)); return [1, 1 - 0.75 * k, 1 - 0.8 * k]; }
  const k = Math.min(1, (v - 1) / 0.3); return [1 - 0.85 * k, 1 - 0.5 * k, 1];
};
const setaLen = (s, L) => { const u = s.userData; u.h.scale.y = Math.max(0.01, L); u.h.position.y = L / 2; u.p.position.y = L + u.rad * 2.5; };

window.posar = (e) => {
  const S = window._S, cam = window._cam;
  S.asaG.rotation.z = -e.alfa;
  const pts = e.pts || [];
  let n = 0;
  if (e.fluxo > 0.02) {
    for (const [x, y, v] of pts) for (const zz of CAMADAS) {
      if (n >= S.nMax) break;
      S.pPos[n * 3] = x; S.pPos[n * 3 + 1] = y + Y0; S.pPos[n * 3 + 2] = zz;
      const c = corV(v); S.pCor[n * 3] = c[0]; S.pCor[n * 3 + 1] = c[1]; S.pCor[n * 3 + 2] = c[2];
      n++;
    }
  }
  for (let i = n; i < S.nMax; i++) S.pPos[i * 3 + 1] = -999;
  S.part.geometry.attributes.position.needsUpdate = true; S.part.geometry.attributes.color.needsUpdate = true;
  S.part.material.opacity = 0.95 * e.fluxo;
  S.pBaixa.material.opacity = 0.55 * e.pressao; S.pAlta.material.opacity = 0.5 * e.pressao;
  S.pBaixa.position.set(-0.4, Y0 + 0.85, 1.35); S.pAlta.position.set(-0.4, Y0 - 0.65, 1.35);
  S.sust.visible = e.sust > 0.02; setaLen(S.sust, 2.4 * e.sust);
  S.downs.forEach((s, i) => { s.visible = e.down > 0.02; setaLen(s, 1.1 * e.down); });
  cam.fov = e.fov; cam.updateProjectionMatrix();
  cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
