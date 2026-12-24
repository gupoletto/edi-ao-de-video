// Pisca-pisca de Natal: um fio em catenária com 11 lâmpadas penduradas, numa sala escura com árvore e presentes. A
// corrente aparece como partículas douradas correndo pelo fio e por dentro de cada lâmpada (circuito em série). A
// lâmpada 5 tem corte: filamento (que pode romper) e o shunt (bobina) embaixo, que assume quando o filamento queima.
// Estado: cam, alvo, fov, t, luz (lista 0..1 por lâmpada), fluxo 0..1 (partículas), queimada (-1 ou índice),
// shunt 0..1 (shunt conduzindo), corte 0..1 (vidro da lâmpada 5 transparente), led 0..1 (cor fria de LED).
const N = 11, X0 = -6, X1 = 6;
const fioY = (x) => 2.0 + 0.06 * x * x;
const CORES = [0xff3b3b, 0x3bd16f, 0xffc93b, 0x3b8bff, 0xff6ad5, 0xff3b3b, 0x3bd16f, 0xffc93b, 0x3b8bff, 0xff6ad5, 0xff3b3b];

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.02; camera.far = 200; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.15;
  cena.background = new T.Color(0x0b1020);
  cena.fog = new T.Fog(0x0b1020, 14, 50);
  cena.add(new T.HemisphereLight(0x9fb6ff, 0x2a2030, 0.55));
  const key = new T.DirectionalLight(0xfff1dc, 0.9); key.position.set(4, 8, 9); cena.add(key);
  const S = {T};
  // sala: parede, piso de madeira, árvore e presentes ao fundo
  const parede = new T.Mesh(new T.PlaneGeometry(60, 30), new T.MeshStandardMaterial({color: 0x2a2440, roughness: 0.95}));
  parede.position.set(0, 6, -6); cena.add(parede);
  const piso = new T.Mesh(new T.PlaneGeometry(60, 30), new T.MeshStandardMaterial({color: 0x4a3326, roughness: 0.8}));
  piso.rotation.x = -Math.PI / 2; piso.position.y = -3.5; cena.add(piso);
  const verde = new T.MeshStandardMaterial({color: 0x1f6b3a, roughness: 0.9, flatShading: true});
  for (let k = 0; k < 4; k++) { const c = new T.Mesh(new T.ConeGeometry(2.6 - k * 0.55, 2.2, 10), verde); c.position.set(-7.5, -2.0 + k * 1.35, -4); cena.add(c); }
  const estrela = new T.Mesh(new T.OctahedronGeometry(0.35), new T.MeshStandardMaterial({color: 0xffd34a, emissive: 0xffc020, emissiveIntensity: 1.2})); estrela.position.set(-7.5, 3.6, -4); cena.add(estrela);
  [[6.5, -3.0, -3.2, 0xd23a3a], [7.6, -3.1, -2.6, 0x3a7ad2], [5.8, -3.15, -2.2, 0xe8c040]].forEach(([x, y, z, c]) => {
    const p = new T.Mesh(new T.BoxGeometry(1.1, 1.0, 1.0), new T.MeshStandardMaterial({color: c, roughness: 0.6})); p.position.set(x, y, z); cena.add(p);
    const f = new T.Mesh(new T.BoxGeometry(1.12, 1.02, 0.15), new T.MeshStandardMaterial({color: 0xf6f1e3})); f.position.copy(p.position); cena.add(f);
  });
  // fio
  const pts = []; for (let i = 0; i <= 60; i++) { const x = X0 - 1 + (X1 - X0 + 2) * i / 60; pts.push(new T.Vector3(x, fioY(x), 0)); }
  S.curva = new T.CatmullRomCurve3(pts);
  cena.add(new T.Mesh(new T.TubeGeometry(S.curva, 200, 0.035, 8, false), new T.MeshStandardMaterial({color: 0x1d5a2c, roughness: 0.6})));
  // lâmpadas
  S.lamp = [];
  for (let i = 0; i < N; i++) {
    const x = X0 + (X1 - X0) * i / (N - 1), y = fioY(x);
    const g = new T.Group(); g.position.set(x, y, 0); g.rotation.z = Math.atan(0.12 * x) * 0.6; cena.add(g);
    const soquete = new T.Mesh(new T.CylinderGeometry(0.12, 0.14, 0.32, 16), new T.MeshStandardMaterial({color: 0x1d5a2c, roughness: 0.6})); soquete.position.y = -0.2; g.add(soquete);
    const cor = new T.Color(CORES[i]);
    const vidro = new T.MeshStandardMaterial({color: cor, emissive: cor, emissiveIntensity: 1.0, roughness: 0.15, transparent: true, opacity: 0.92});
    const bulbo = new T.Mesh(new T.SphereGeometry(0.2, 24, 16), vidro); bulbo.scale.set(1, 1.7, 1); bulbo.position.y = -0.62; g.add(bulbo);
    const halo = new T.Sprite(new T.SpriteMaterial({color: cor, transparent: true, opacity: 0.6, blending: T.AdditiveBlending, depthWrite: false,
      map: (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x2 = c.getContext('2d'); const gr = x2.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x2.fillStyle = gr; x2.fillRect(0, 0, 64, 64); return new T.CanvasTexture(c); })()}));
    halo.scale.set(1.4, 1.8, 1); halo.position.y = -0.62; g.add(halo);
    S.lamp.push({g, vidro, halo, cor, x, y});
  }
  // lâmpada 5 em corte: filamento (2 metades) + postes + shunt
  const L5 = S.lamp[5];
  const met = new T.MeshStandardMaterial({color: 0xc8ccd2, metalness: 0.8, roughness: 0.3});
  for (const s of [-1, 1]) { const p = new T.Mesh(new T.CylinderGeometry(0.008, 0.008, 0.36, 6), met); p.position.set(s * 0.06, -0.55, 0); L5.g.add(p); }
  S.filMat = new T.MeshStandardMaterial({color: 0xffd080, emissive: 0xffa030, emissiveIntensity: 2});
  const zig = (a, b) => { const v = []; for (let k = 0; k <= 8; k++) { const u = a + (b - a) * k / 8; v.push(new T.Vector3(-0.06 + 0.12 * u, -0.73 + (k % 2 ? 0.03 : -0.03), 0)); } return new T.CatmullRomCurve3(v); };
  S.filA = new T.Mesh(new T.TubeGeometry(zig(0, 0.45), 24, 0.006, 6, false), S.filMat); L5.g.add(S.filA);
  S.filB = new T.Mesh(new T.TubeGeometry(zig(0.55, 1), 24, 0.006, 6, false), S.filMat); L5.g.add(S.filB);
  S.filM = new T.Mesh(new T.TubeGeometry(zig(0.43, 0.57), 6, 0.006, 6, false), S.filMat); L5.g.add(S.filM);
  S.shuntMat = new T.MeshStandardMaterial({color: 0x6a6f78, metalness: 0.7, roughness: 0.4, emissive: 0xff8a30, emissiveIntensity: 0});
  const hel = []; for (let k = 0; k <= 60; k++) { const a = k / 60 * Math.PI * 8; hel.push(new T.Vector3(-0.05 + 0.1 * k / 60, -0.48 + 0.012 * Math.sin(a), 0.012 * Math.cos(a))); }
  S.shunt = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(hel), 120, 0.004, 5, false), S.shuntMat); L5.g.add(S.shunt);
  // partículas da corrente
  const nP = 260; S.nP = nP; S.pPos = new Float32Array(nP * 3);
  const pg = new T.BufferGeometry(); pg.setAttribute('position', new T.BufferAttribute(S.pPos, 3));
  S.part = new T.Points(pg, new T.PointsMaterial({color: 0xffe08a, size: 0.06, transparent: true, opacity: 0.95, depthWrite: false}));
  S.part.frustumCulled = false; cena.add(S.part);
  window._S = S; window._cam = camera;
};

window.posar = (e) => {
  const S = window._S, cam = window._cam, T = S.T;
  const fria = new T.Color(0xdfefff);
  S.lamp.forEach((l, i) => {
    const k = e.luz[i];
    const c = l.cor.clone().lerp(fria, 0.35 * e.led);
    l.vidro.emissive.copy(c); l.vidro.emissiveIntensity = 0.03 + 1.4 * k;
    l.vidro.color.copy(c).multiplyScalar(0.25 + 0.75 * k);
    l.vidro.opacity = i === 5 ? 0.92 - 0.72 * e.corte : 0.92;
    l.halo.material.opacity = 0.65 * k;
  });
  const q = e.queimada === 5;
  S.filM.visible = !q;
  S.filMat.emissiveIntensity = 2.5 * e.luz[5] * (q ? 0.0 : 1);
  S.filMat.color.setHex(q ? 0x5a5048 : 0xffd080);
  S.shuntMat.emissiveIntensity = 1.6 * e.shunt;
  // corrente: partículas correndo pelo fio (param u 0..1); param <= ponto da lâmpada quebrada se não há shunt
  const corte = q && e.shunt < 0.5 ? (S.lamp[5].x - (X0 - 1)) / (X1 - X0 + 2) : 2;
  for (let k = 0; k < S.nP; k++) {
    let u = ((k / S.nP) + e.t * 0.12) % 1;
    if (e.fluxo < 0.02 || u > corte) { S.pPos[k * 3 + 1] = -999; continue; }
    const p = S.curva.getPoint(u);
    S.pPos[k * 3] = p.x; S.pPos[k * 3 + 1] = p.y + 0.01; S.pPos[k * 3 + 2] = 0.04;
  }
  S.part.geometry.attributes.position.needsUpdate = true;
  S.part.material.opacity = 0.95 * e.fluxo;
  cam.fov = e.fov; cam.updateProjectionMatrix();
  cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
