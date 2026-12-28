// Por que há uma bola de aço de 700 toneladas no alto do arranha-céu: duas torres iguais numa tempestade, a da esquerda
// sem a bola e a da direita com ela (amortecedor de massa sintonizada). As torres são fatias empilhadas que se deslocam
// pela forma do 1º modo; no alto da torre da direita a fachada fica transparente e mostra 5 andares vazados, a bola
// pendurada por cabos e os pistões hidráulicos. 1 unidade = 4 m (torre de 500 m = 125).
// Estado: cam, alvo, fov, t, dA / dB (deslocamento do topo de cada torre), bola (deslocamento da bola em relação à
// torre B), vidro 0..1 (fachada do topo da torre B; 0 = transparente), calor 0..1 (pistões), vento 0..1, torreA 0..1.
import * as A from 'http://cena.local/ambiente.js';

const H = 125, NF = 50, XA = -26, XB = 0, YB = 96, HC = 9;   // YB = altura da bola, HC = comprimento dos cabos
const forma = (y) => Math.pow(Math.max(0, y) / H, 1.6);

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.2; camera.far = 1600; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.05;
  A.reiniciar(41);
  A.ceu(T, cena, {sol: [0.4, 0.35, 0.7], topo: [0.13, 0.18, 0.30], meio: [0.36, 0.44, 0.56], baixo: [0.66, 0.70, 0.74], neblina: 0x8d98a8, perto: 120, longe: 620});
  A.reflexos(T, r, cena, {forca: 0.6, ceuC: 0x9fb2ca});
  const S = {T}; window._S = S; window._cam = camera;
  const std = (cor, o = {}) => new T.MeshStandardMaterial({color: cor, roughness: 0.5, metalness: 0.2, ...o});
  // nuvens de tempestade
  const nm = new T.MeshStandardMaterial({color: 0x6e7a8c, roughness: 1, emissive: 0x2a3240, emissiveIntensity: 0.5});
  S.nuvens = []; for (let i = 0; i < 34; i++) S.nuvens.push(A.nuvem(T, cena, -420 + A.aleat() * 840, 118 + A.aleat() * 60, -340 + A.aleat() * 250, 16 + A.aleat() * 16, nm));
  // cidade: prédios baixos com janelas acesas
  const chao = new T.Mesh(new T.PlaneGeometry(1600, 1600), std(0x4a515c, {roughness: 1})); chao.rotation.x = -Math.PI / 2; cena.add(chao);
  const cv = document.createElement('canvas'); cv.width = 64; cv.height = 128; const cx = cv.getContext('2d');
  cx.fillStyle = '#3c4656'; cx.fillRect(0, 0, 64, 128);
  for (let y = 4; y < 128; y += 9) for (let x = 4; x < 64; x += 9) { cx.fillStyle = A.aleat() < 0.4 ? '#ffdf9a' : '#5d6c82'; cx.fillRect(x, y, 5, 5); }
  const tex = new T.CanvasTexture(cv); tex.colorSpace = T.SRGBColorSpace;
  const pm = [0xffffff, 0xd8dfe8, 0xf0e4d4].map(c => new T.MeshStandardMaterial({color: c, map: tex, emissiveMap: tex, emissive: 0xffffff, emissiveIntensity: 0.25, roughness: 0.8}));
  for (let i = 0; i < 330; i++) {
    const x = -230 + A.aleat() * 460, z = -300 + A.aleat() * 350;
    if (Math.abs(x - XA) < 13 && Math.abs(z) < 13 || Math.abs(x - XB) < 13 && Math.abs(z) < 13 || (z > 8 && Math.abs(x + 8) < 34)) continue;
    const w = 6 + A.aleat() * 8, h = 6 + A.aleat() * A.aleat() * 44, b = new T.Mesh(new T.BoxGeometry(w, h, w), pm[i % 3]); b.position.set(x, h / 2, z); cena.add(b);
  }
  // torres: NF fatias; seção que alarga em 8 módulos (silhueta própria), vidro esverdeado e quinas claras
  const hf = H / NF;
  const larg = (y) => { const m = (y / H * 8) % 1; return (y < 18 ? 11.5 - y * 0.12 : 8.2 + 1.5 * m) * (y > H * 0.93 ? 0.72 : 1); };
  const criar = (x0) => {
    const g = new T.Group(); g.position.x = x0; cena.add(g); const f = [];
    const vidro = std(0x3f8f96, {metalness: 0.75, roughness: 0.18, transparent: true}), viga = std(0xdfe6ea, {metalness: 0.4, roughness: 0.35, transparent: true}), jan = new T.MeshStandardMaterial({color: 0xffe2a0, emissive: 0xffd27a, emissiveIntensity: 0.8, transparent: true});
    const vidroT = vidro.clone(), vigaT = viga.clone(), janT = jan.clone();
    for (let i = 0; i < NF; i++) {
      const y = i * hf, w = larg(y + 0.01), alto = y > YB - 6 && y < YB + HC + 2, s = new T.Group(); s.userData = {y, alto}; s.position.y = y; g.add(s);
      const b = new T.Mesh(new T.BoxGeometry(w, hf * 0.86, w), alto ? vidroT : vidro); b.position.y = hf * 0.43; s.add(b);
      const l = new T.Mesh(new T.BoxGeometry(w + 0.25, hf * 0.14, w + 0.25), alto ? vigaT : viga); l.position.y = hf * 0.93; s.add(l);
      for (const q of [-1, 1]) for (const p of [-1, 1]) { const c = new T.Mesh(new T.BoxGeometry(0.5, hf, 0.5), alto ? vigaT : viga); c.position.set(q * w / 2, hf / 2, p * w / 2); s.add(c); }
      for (let k = 0; k < 5; k++) if (A.aleat() < 0.45) { const j = new T.Mesh(new T.PlaneGeometry(w * 0.15, hf * 0.4), alto ? janT : jan); j.position.set((k - 2) * w * 0.18, hf * 0.45, w / 2 + 0.02); s.add(j); }
      f.push(s);
    }
    const ag = new T.Mesh(new T.CylinderGeometry(0.12, 0.45, 15, 12), viga); ag.position.y = H + 7; const topo = new T.Group(); topo.add(ag); topo.userData = {y: H, alto: false}; g.add(topo); f.push(topo);
    const luz = A.brilho(T, 0xff3020, 5); luz.position.y = H + 14.5; topo.add(luz);
    return {g, f, mats: [vidroT, vigaT, janT], base: [vidro, viga, jan], luz};
  };
  S.A = criar(XA); S.B = criar(XB);
  // interior do alto da torre B: lajes vazadas, bola, cabos, pistões
  const I = new T.Group(); cena.add(I); S.I = I;
  const conc = std(0xb9c0c8, {roughness: 0.8}), ouro = std(0xf0b030, {metalness: 0.9, roughness: 0.28}), ouro2 = std(0xc98a1c, {metalness: 0.9, roughness: 0.35});
  const anel = (y, ri) => { const sh = new T.Shape(); const w = 4.1; sh.moveTo(-w, -w); sh.lineTo(w, -w); sh.lineTo(w, w); sh.lineTo(-w, w); sh.closePath(); const h = new T.Path(); h.absarc(0, 0, ri, 0, Math.PI * 2, true); sh.holes.push(h);
    const m = new T.Mesh(new T.ExtrudeGeometry(sh, {depth: 0.22, bevelEnabled: false, curveSegments: 40}), conc); m.rotation.x = -Math.PI / 2; m.position.y = y; I.add(m);
    const gr = new T.Mesh(new T.TorusGeometry(ri + 0.08, 0.05, 8, 60), ouro); gr.rotation.x = Math.PI / 2; gr.position.y = y + 0.75; I.add(gr);
    for (let k = 0; k < 24; k++) { const p = new T.Mesh(new T.CylinderGeometry(0.025, 0.025, 0.6, 6), ouro); p.position.set(Math.cos(k / 24 * 6.283) * (ri + 0.08), y + 0.45, Math.sin(k / 24 * 6.283) * (ri + 0.08)); I.add(p); } };
  for (const dy of [-3.4, 0.0, 3.0, 6.0]) anel(dy, 2.35);
  const teto = new T.Mesh(new T.BoxGeometry(8.2, 0.4, 8.2), conc); teto.position.y = HC + 0.2; I.add(teto);
  for (const x of [-3.9, 3.9]) for (const z of [-3.9, 3.9]) { const c = new T.Mesh(new T.BoxGeometry(0.4, HC + 4, 0.4), std(0xe4e9ee, {metalness: 0.5})); c.position.set(x, HC / 2 - 1.7, z); I.add(c); }
  S.bola = new T.Group(); I.add(S.bola);
  for (let k = -8; k <= 8; k++) { const y = k / 8.6 * 1.55, R = Math.sqrt(1.6 * 1.6 - y * y); const d = new T.Mesh(new T.CylinderGeometry(R, R, 0.165, 56), k % 2 ? ouro2 : ouro); d.position.y = y; S.bola.add(d); }   // chapas de aço empilhadas
  const cinta = new T.Mesh(new T.TorusGeometry(1.66, 0.09, 10, 60), std(0x2f353e, {metalness: 0.7})); cinta.rotation.x = Math.PI / 2; cinta.position.y = -0.55; S.bola.add(cinta);
  const cab = std(0x23272e, {metalness: 0.7, roughness: 0.4}); S.cabos = []; for (let q = 0; q < 4; q++) for (const d of [-0.13, 0.13]) { const c = new T.Mesh(new T.CylinderGeometry(0.05, 0.05, 1, 8), cab); I.add(c); S.cabos.push({c, a: q * Math.PI / 2 + Math.PI / 4, d}); }
  S.pMat = std(0xd23c2a, {metalness: 0.4, emissive: 0xff4a10, emissiveIntensity: 0}); S.pist = [];
  for (let q = 0; q < 6; q++) { const a = q / 6 * Math.PI * 2; const cam = new T.Mesh(new T.CylinderGeometry(0.2, 0.2, 1, 16), S.pMat), has = new T.Mesh(new T.CylinderGeometry(0.09, 0.09, 1, 12), std(0xf2f5f8, {metalness: 0.9, roughness: 0.15})); I.add(cam); I.add(has); S.pist.push({a, cam, has}); }
  S.lz = new T.PointLight(0xffe0b0, 160, 30, 1.7); S.lz.position.set(2.5, 5.2, 6.5); I.add(S.lz);
  // vento: riscos de chuva horizontais
  const nV = 420, vg = new T.BufferGeometry(); S.nV = nV; S.vPos = new Float32Array(nV * 6); vg.setAttribute('position', new T.BufferAttribute(S.vPos, 3));
  S.vMat = new T.LineBasicMaterial({color: 0xe8f1ff, transparent: true, opacity: 0.5}); S.vento = new T.LineSegments(vg, S.vMat); S.vento.frustumCulled = false; cena.add(S.vento);
  S.vIni = []; for (let i = 0; i < nV; i++) S.vIni.push([A.aleat(), A.aleat(), A.aleat(), 0.7 + A.aleat() * 0.6]);
  S.va = new T.Vector3(); S.vb = new T.Vector3(); S.up = new T.Vector3(0, 1, 0);
};

function entre(S, m, a, b) { const d = b.clone().sub(a), l = d.length(); m.position.copy(a).addScaledVector(d, 0.5); m.scale.set(1, Math.max(0.01, l), 1); m.quaternion.setFromUnitVectors(S.up, d.normalize()); }

window.posar = (e) => {
  const S = window._S, cam = window._cam, T = S.T;
  for (const [t, d] of [[S.A, e.dA], [S.B, e.dB]]) t.f.forEach(s => { const k = forma(s.userData.y); s.position.x = d * k; s.rotation.z = -d * 1.6 * Math.pow(Math.max(0.001, s.userData.y) / H, 0.6) / H; });
  S.A.g.visible = e.torreA > 0.02;
  const v = e.vidro; S.B.mats.forEach(m => { m.opacity = 0.03 + 0.97 * v; m.depthWrite = v > 0.9; }); S.B.f.forEach(s => { if (s.userData.alto) s.visible = v > 0.02; });
  S.I.visible = v < 0.98; S.I.position.set(XB + e.dB * forma(YB + 2), YB, 0); S.I.rotation.z = -e.dB * 1.4 / H;
  const pisca = Math.max(0, Math.sin(e.t * 4)); S.A.luz.material.opacity = S.B.luz.material.opacity = 0.25 + 0.75 * pisca;
  const b = Math.max(-2.2, Math.min(2.2, e.bola)), yb = HC - Math.sqrt(HC * HC - b * b);
  S.bola.position.set(b, yb, 0); S.bola.rotation.z = b / HC;
  S.cabos.forEach(({c, a, d}) => { const x = Math.cos(a) * 1.25 + d, z = Math.sin(a) * 1.25; S.va.set(b + x, yb + 0.9, z); S.vb.set(x * 1.15, HC, z * 1.15); entre(S, c, S.va.clone(), S.vb.clone()); });
  S.pist.forEach(({a, cam: k, has}) => { const f = new T.Vector3(Math.cos(a) * 3.7, -3.0, Math.sin(a) * 3.7), g = new T.Vector3(b + Math.cos(a) * 1.55, yb - 0.6, Math.sin(a) * 1.55), dir = g.clone().sub(f).normalize(); entre(S, k, f, f.clone().addScaledVector(dir, 1.75)); entre(S, has, f.clone().addScaledVector(dir, 1.2), g); });
  S.pMat.emissiveIntensity = 1.4 * e.calor;
  S.nuvens.forEach((n, i) => { n.position.x += 0; n.position.x = ((n.userData.x0 ??= n.position.x) + e.t * 9 + 420) % 840 - 420; });
  S.vMat.opacity = 0.42 * e.vento; const P = S.vPos, c = e.cam;
  for (let i = 0; i < S.nV; i++) { const [a, bb, cc, vel] = S.vIni[i], D = e.escVento || 60; const x = c[0] - D + ((a + e.t * vel * 1.3) % 1) * D * 2, y = c[1] - D * 0.9 + bb * D * 1.8, z = c[2] - D * 0.25 - cc * D * 1.5, L = D * 0.07 * vel; P[i * 6] = x; P[i * 6 + 1] = y; P[i * 6 + 2] = z; P[i * 6 + 3] = x + L; P[i * 6 + 4] = y - L * 0.1; P[i * 6 + 5] = z; }
  S.vento.geometry.attributes.position.needsUpdate = true;
  cam.fov = e.fov; cam.updateProjectionMatrix(); cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
