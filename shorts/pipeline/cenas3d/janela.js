// O furinho da janela do avião em corte. 1 unidade = 10 cm. Cabine em +z, lado de fora em -z. A parede e as 3 lâminas são
// metades: a da direita (x > 0) sai de cena e mostra o corte; o furo da lâmina do meio fica em x = 0, perto da base.
// Lâminas: de dentro (plástico) z = ZI; do meio (com o furo) z = ZM; de fora z = ZO. Vãos exagerados.
// Estado: cam, alvo, fov, t, corte 0..1, ar 0..1 (pressão entre a do meio e a de fora), fluxo 0..1 (ar passando no furo),
// forca {z, k} (setas vermelhas empurrando a lâmina em z), brI / brM / brO 0..1 (destaque), racha 0..1 (lâmina de fora
// quebra), gelo 0..1 (anel de gelo no furo), halo 0..1 (brilho no furo), pts 0..1 (moléculas de ar visíveis).
import * as A from 'http://cena.local/ambiente.js';
const ZI = -0.25, ZM = -1.15, ZO = -2.05, W = 1.45, H = 2.05, YF = -1.05, RF = 0.1;

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.05; camera.far = 5000; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.0;
  A.reiniciar(8);
  const S = {T}; window._S = S; window._cam = camera;
  A.ceu(T, cena, {sol: [-0.5, 0.42, -0.62], topo: [0.07, 0.22, 0.60], meio: [0.33, 0.60, 0.92], baixo: [0.90, 0.95, 1.0], neblina: 0xdcebf8, perto: 700, longe: 3600});
  A.reflexos(T, r, cena, {forca: 0.5});
  const nm = new T.MeshStandardMaterial({color: 0xffffff, roughness: 1, emissive: 0xb4c6da, emissiveIntensity: 0.4}); S.nuv = [];
  for (let i = 0; i < 80; i++) { const n = A.nuvem(T, cena, -1300 + A.aleat() * 2600, -190 - A.aleat() * 70, -180 - A.aleat() * 1300, 30 + A.aleat() * 45, nm); n.userData.x0 = n.position.x; S.nuv.push(n); }
  const std = (cor, o = {}) => new T.MeshStandardMaterial({color: cor, roughness: 0.55, metalness: 0.05, ...o});
  // asa lá fora
  const as = new T.Shape(); as.moveTo(-46, 0); as.lineTo(34, 0); as.lineTo(-52, 190); as.lineTo(-70, 190); as.closePath();
  const ag = new T.ExtrudeGeometry(as, {depth: 3, bevelEnabled: true, bevelSize: 1.2, bevelThickness: 1.2, bevelSegments: 3}); ag.rotateX(-Math.PI / 2); const asa = new T.Mesh(ag, std(0xe3e9ef, {metalness: 0.4, roughness: 0.35})); asa.position.set(34, -26, -52); asa.rotation.set(0.10, 0, 0); cena.add(asa);
  // luz da cabine
  const lc = new T.PointLight(0xffe2bd, 90, 60, 1.6); lc.position.set(3, 7, 9); cena.add(lc); const l2 = new T.DirectionalLight(0xfff2e0, 0.9); l2.position.set(6, 5, 10); cena.add(l2);
  // formas: retângulo arredondado; metade esquerda/direita
  const rr = (w, h, q, P = T.Shape) => { const s = new P(); s.moveTo(-w + q, -h); s.lineTo(w - q, -h); s.absarc(w - q, -h + q, q, -Math.PI / 2, 0); s.lineTo(w, h - q); s.absarc(w - q, h - q, q, 0, Math.PI / 2); s.lineTo(-w + q, h); s.absarc(-w + q, h - q, q, Math.PI / 2, Math.PI); s.lineTo(-w, -h + q); s.absarc(-w + q, -h + q, q, Math.PI, Math.PI * 1.5); return s; };
  const meia = (w, h, q, l, furo) => { const s = new T.Shape(); s.moveTo(0, -h); if (l > 0) { s.lineTo(w - q, -h); s.absarc(w - q, -h + q, q, -Math.PI / 2, 0); s.lineTo(w, h - q); s.absarc(w - q, h - q, q, 0, Math.PI / 2); s.lineTo(0, h); } else { s.lineTo(-w + q, -h); s.absarc(-w + q, -h + q, q, Math.PI * 1.5, Math.PI, true); s.lineTo(-w, h - q); s.absarc(-w + q, h - q, q, Math.PI, Math.PI / 2, true); s.lineTo(0, h); } if (furo) { s.lineTo(0, YF + RF); s.absarc(0, YF, RF, Math.PI / 2, -Math.PI / 2, l > 0 ? true : false); } s.lineTo(0, -h); return s; };
  S.dir = []; const grupo = [new T.Group(), new T.Group()]; grupo.forEach(g => cena.add(g)); S.grD = grupo[1];
  const mats = (cor, o) => { const a = std(cor, {transparent: true, ...o}), b = a.clone(); S.dir.push([b, a.opacity]); return [a, b]; };
  // parede (3 janelas) em metades: placa com furo
  const parede = mats(0xf1ece4), borda = mats(0xe3ddd3), casca = mats(0xbfc8d1, {metalness: 0.7, roughness: 0.35}), esp = mats(0xe8c9a0, {roughness: 1});
  const placa = (l, q, z, d, m) => { const s = new T.Shape(), X = 14 * l; s.moveTo(0, -9); s.lineTo(X, -9); s.lineTo(X, 9); s.lineTo(0, 9); s.lineTo(0, H + q); const n = 14, w = W + q, R = 0.95 + q; const a = []; for (let i = 0; i <= n; i++) { const t = i / n * Math.PI / 2; a.push([w - R + R * Math.sin(t), H + q - R + R * Math.cos(t)]); } for (let i = 0; i <= n; i++) { const t = i / n * Math.PI / 2; a.push([w - R + R * Math.cos(t), -H - q + R - R * Math.sin(t)]); } a.forEach(([x, y]) => s.lineTo(x * l, y)); s.lineTo(0, -H - q); s.closePath(); const h = rr(w, H + q, R, T.Path); const h2 = new T.Path(h.getPoints(12).map(p => new T.Vector2(p.x + 6.4 * l, p.y))); s.holes.push(h2);
    const g = new T.Mesh(new T.ExtrudeGeometry(s, {depth: d, bevelEnabled: false, curveSegments: 12}), m); g.position.z = z; return g; };
  [-1, 1].forEach((l, i) => { const g = grupo[i]; g.add(placa(l, 0.16, 0.0, 0.16, parede[i])); g.add(placa(l, 0.30, -0.62, 0.55, esp[i])); g.add(placa(l, 0.02, -2.5, 0.32, casca[i]));
    // moldura saliente da janela
    const c = []; const w = W + 0.24, h = H + 0.24, R = 1.1; for (let k = 0; k <= 16; k++) { const t = k / 16 * Math.PI / 2; c.push(new T.Vector3((w - R + R * Math.sin(t)) * l, h - R + R * Math.cos(t), 0.17)); } for (let k = 0; k <= 16; k++) { const t = k / 16 * Math.PI / 2; c.push(new T.Vector3((w - R + R * Math.cos(t)) * l, -h + R - R * Math.sin(t), 0.17)); } c.unshift(new T.Vector3(0, h, 0.17)); c.push(new T.Vector3(0, -h, 0.17));
    g.add(new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(c, false, 'catmullrom', 0.05), 140, 0.17, 14, false), borda[i])); });
  // lâminas
  const vid = (cor, op) => { const a = new T.MeshPhysicalMaterial({color: cor, transparent: true, opacity: op, roughness: 0.05, metalness: 0.0, clearcoat: 1, emissive: cor, emissiveIntensity: 0, side: T.DoubleSide, depthWrite: false}), b = a.clone(); S.dir.push([b, op]); return [a, b]; };
  S.mI = vid(0xd9c6a4, 0.26); S.mM = vid(0x59d08a, 0.24); S.mO = vid(0x4fa8ff, 0.26);
  S.faceM = []; const lam = (m, w, h, z, d, furo) => [-1, 1].forEach((l, i) => { const g = new T.Mesh(new T.ExtrudeGeometry(meia(w, h, 0.95, l, furo), {depth: d, bevelEnabled: false, curveSegments: 20}), m[i]); g.position.z = z - d / 2; grupo[i].add(g); return g; });
  S.lO = []; lam(S.mI, W, H, ZI, 0.09, false); lam(S.mM, W, H, ZM, 0.2, true);
  [-1, 1].forEach((l, i) => { const g = new T.Mesh(new T.ExtrudeGeometry(meia(W + 0.08, H + 0.08, 0.98, l, false), {depth: 0.34, bevelEnabled: false, curveSegments: 20}), S.mO[i]); g.position.z = ZO - 0.17; grupo[i].add(g); S.lO.push(g); });
  // faces do corte (cor cheia no plano x = 0), para as lâminas lerem de lado
  S.cor = [[ZI, 0.09, H, 0xf0c886, false], [ZM, 0.2, H, 0x46d884, true], [ZO, 0.34, H + 0.08, 0x3c9cff, false]].map(([z, d, h, c, f]) => { const m = new T.MeshStandardMaterial({color: c, emissive: c, emissiveIntensity: 0.35, transparent: true, side: T.DoubleSide}); const g = new T.Group(); const fx = (y0, y1) => { const p = new T.Mesh(new T.PlaneGeometry(d, y1 - y0), m); p.rotation.y = Math.PI / 2; p.position.set(0.006, (y0 + y1) / 2, z); g.add(p); }; if (f) { fx(-h, YF - RF); fx(YF + RF, h); } else fx(-h, h); cena.add(g); return {m, g}; });
  // vedação
  for (const s of [-1, 1]) for (const [z, i] of [[ZM, 0], [ZO, 0]]) { const b = new T.Mesh(new T.BoxGeometry(0.14, 0.24, 0.42), std(0x2b2f36)); b.position.set(-0.08, s * (H + 0.17), z); cena.add(b); }
  // gelo ao redor do furo
  const cv = document.createElement('canvas'); cv.width = cv.height = 256; const x = cv.getContext('2d'); x.translate(128, 128); for (let i = 0; i < 260; i++) { const a = i * 2.39996, r0 = 20 + ((i * 0.618) % 1) * 26, l = 10 + ((i * 0.377) % 1) * 62 * (0.6 + 0.4 * Math.sin(a * 3)); x.strokeStyle = `rgba(255,255,255,${0.25 + 0.5 * ((i * 0.27) % 1)})`; x.lineWidth = 1.2; x.beginPath(); x.moveTo(Math.cos(a) * r0, Math.sin(a) * r0); x.lineTo(Math.cos(a + 0.05) * (r0 + l), Math.sin(a + 0.05) * (r0 + l)); x.stroke(); }
  S.gelo = new T.Mesh(new T.PlaneGeometry(1.7, 1.7), new T.MeshBasicMaterial({map: new T.CanvasTexture(cv), transparent: true, depthWrite: false})); S.gelo.position.set(0, YF, ZM + 0.13); cena.add(S.gelo);
  S.anel = new T.Mesh(new T.TorusGeometry(RF + 0.035, 0.018, 10, 40), new T.MeshBasicMaterial({color: 0xffd23c, transparent: true, depthTest: false})); S.anel.position.set(0, YF, ZM + 0.12); cena.add(S.anel);
  S.halo = A.brilho(T, 0xffd23c, 0.55); S.halo.position.set(0, YF, ZM + 0.2); cena.add(S.halo);
  // moléculas
  S.N = 900; const g = new T.InstancedMesh(new T.SphereGeometry(0.045, 10, 8), new T.MeshStandardMaterial({color: 0xffffff, emissive: 0xffffff, emissiveIntensity: 0.25, transparent: true}), S.N); g.frustumCulled = false; const q = new T.Color(0xff8a4a); for (let i = 0; i < S.N; i++) g.setColorAt(i, q); cena.add(g); S.mol = g; S.o = new T.Object3D(); S.ini = []; for (let i = 0; i < S.N; i++) S.ini.push([A.aleat(), A.aleat(), A.aleat(), A.aleat() * 6.28, A.aleat() * 6.28]); S.c1 = new T.Color(0xff8a3c); S.c2 = new T.Color(0x7ec8ff);
  // setas de força
  S.set = []; S.sM = new T.MeshStandardMaterial({color: 0xff3b30, emissive: 0xff2010, emissiveIntensity: 0.6, transparent: true}); for (let i = 0; i < 5; i++) { const s = new T.Group(), c = new T.Mesh(new T.CylinderGeometry(0.06, 0.06, 0.5, 14), S.sM), p = new T.Mesh(new T.ConeGeometry(0.15, 0.28, 18), S.sM); c.rotation.x = p.rotation.x = -Math.PI / 2; c.position.z = 0.53; p.position.z = 0.14; s.add(c); s.add(p); s.position.set(-0.32, 1.55 - i * 0.68, 0); cena.add(s); S.set.push(s); }
  // rachadura e cacos
  const rc = []; for (let k = 0; k < 11; k++) { let a = k / 11 * 6.283, px = 0, py = 0.35; for (let s = 0; s < 7; s++) { a += (A.aleat() - 0.5) * 0.7; const nx = px + Math.cos(a) * 0.36, ny = py + Math.sin(a) * 0.36; rc.push(px - 0.02, py, 0, nx - 0.02, ny, 0); px = nx; py = ny; if (Math.abs(ny) > H || Math.abs(nx) > W) break; } }
  const rg = new T.BufferGeometry(); rg.setAttribute('position', new T.Float32BufferAttribute(rc, 3)); S.rach = new T.LineSegments(rg, new T.LineBasicMaterial({color: 0xffffff, transparent: true})); S.rach.position.z = ZO + 0.19; cena.add(S.rach);
  S.cac = []; for (let i = 0; i < 46; i++) { const s = new T.Shape(), n = 3 + i % 3; for (let k = 0; k < n; k++) { const a = k / n * 6.283 + A.aleat() * 0.6, d = 0.12 + A.aleat() * 0.2; k ? s.lineTo(Math.cos(a) * d, Math.sin(a) * d) : s.moveTo(Math.cos(a) * d, Math.sin(a) * d); } const m = new T.Mesh(new T.ExtrudeGeometry(s, {depth: 0.1, bevelEnabled: false}), S.mO[0].clone()); m.material.opacity = 0.7; m.material.depthWrite = true; m.userData = {x: -A.aleat() * W, y: -H + A.aleat() * 2 * H, a: A.aleat() * 6, v: 0.6 + A.aleat()}; cena.add(m); S.cac.push(m); }
};

window.posar = (e) => {
  const S = window._S, cam = window._cam, O = S.o, k = e.corte, T = S.T;
  S.grD.position.x = 3.2 * k; S.grD.visible = k < 0.97; S.dir.forEach(([m, op]) => { m.opacity = op * (1 - k); });
  S.cor.forEach(({m, g}, i) => { const b = [e.brI, e.brM, e.brO][i]; m.opacity = Math.min(1, k * 1.5); g.visible = k > 0.03 && !(i === 2 && e.racha > 0.5); m.emissiveIntensity = 0.25 + 0.9 * b; });
  [[S.mI, e.brI], [S.mM, e.brM], [S.mO, e.brO]].forEach(([p, b]) => p.forEach(m => { m.emissiveIntensity = 0.35 * b; })); S.mI[0].opacity = 0.05 + 0.21 * k + 0.3 * e.brI; S.mM[0].opacity = 0.05 + 0.19 * k + 0.3 * e.brM; S.mO[0].opacity = 0.05 + 0.21 * k + 0.3 * e.brO; for (const m of [S.mI, S.mM, S.mO]) m[1].opacity = 0.05 * (1 - k);
  S.nuv.forEach(n => { n.position.x = ((n.userData.x0 - e.t * 55 + 1300) % 2600 + 2600) % 2600 - 1300; });
  S.gelo.material.opacity = 0.85 * e.gelo; S.anel.material.opacity = e.halo; S.anel.visible = e.halo > 0.02; S.anel.scale.setScalar(1 + 0.25 * Math.sin(e.t * 6) ** 2); S.halo.material.opacity = 0.16 * e.halo;
  // moléculas: 0-55 % cabine; 55-68 % vão 1 (entre a de dentro e a do meio); 68-84 % vão 2; 84-92 % jato no furo; resto fora
  let n = 0; const por = (x, y, z, s = 1) => { O.position.set(x, y, z); O.scale.setScalar(s * e.pts); O.updateMatrix(); S.mol.setMatrixAt(n, O.matrix); };
  for (let i = 0; i < S.N; i++) { const [a, b, c, p, q] = S.ini[i], u = i / S.N, tr = 0.09; const jx = tr * Math.sin(e.t * 5 + p), jy = tr * Math.sin(e.t * 4.3 + q), jz = tr * 0.6 * Math.sin(e.t * 5.7 + p + q); n = i;
    if (e.pts < 0.02) { por(0, -99, 0, 0.001); continue; }
    if (u < 0.55) por(-a * 2.6 - 0.05 + jx, -H + b * 2 * H + jy, 0.35 + c * 2.8 + jz);
    else if (u < 0.68) por(-a * 1.35 - 0.04 + jx * 0.5, -H + 0.08 + b * (2 * H - 0.16) + jy * 0.4, ZI - 0.13 - c * 0.56 + jz * 0.4);
    else if (u < 0.84) { const on = (u - 0.68) / 0.16 < (e.racha > 0.5 ? 0 : e.ar); por(on ? -a * 1.35 - 0.04 + jx * 0.5 : 0, on ? -H + 0.08 + b * (2 * H - 0.16) + jy * 0.4 : -99, ZM - 0.2 - c * 0.4 + jz * 0.4); }
    else if (u < 0.93) { const w = (a + e.t * 0.9) % 1, on = e.fluxo > (i % 10) / 10; const z = ZI - 0.2 + (ZO + 0.3 - ZI + 0.2) * w, ab = Math.pow(Math.abs(w - 0.47) * 2, 1.4); por(on ? -0.02 - 0.5 * ab * b : 0, on ? YF + (c - 0.45) * 1.3 * ab + 0.6 * Math.max(0, w - 0.6) : -99, z, 0.85); }
    else por(-a * 2.4 + jx, -H + b * 2 * H + jy, ZO - 0.5 - c * 2.4);
  }
  if (!S.pint || S.pint !== 1) { for (let i = Math.floor(0.93 * S.N); i < S.N; i++) S.mol.setColorAt(i, S.c2); S.mol.instanceColor.needsUpdate = true; S.pint = 1; }
  S.mol.instanceMatrix.needsUpdate = true;
  S.set.forEach((s, i) => { s.visible = e.forca.k > 0.02; s.position.z = e.forca.z + 0.12 + 0.05 * Math.sin(e.t * 8 + i * 0.7); s.scale.set(1, 1, Math.max(0.01, e.forca.k) * (1 - 0.16 * Math.abs(i - 2))); }); S.sM.opacity = Math.min(1, e.forca.k * 1.5);
  const rq = e.racha; S.rach.material.opacity = rq > 0 && rq < 0.5 ? Math.min(1, rq * 5) : 0; S.lO.forEach(m => { m.visible = rq < 0.5; });
  S.cac.forEach(m => { const d = m.userData, u = (rq - 0.5) * 2; m.visible = u > 0; if (u > 0) { m.position.set(d.x - u * 2.2 * d.v, d.y - 3 * u * u, ZO - u * 7 * d.v); m.rotation.set(d.a + u * 5 * d.v, u * 4, d.a); m.material.opacity = 0.7 * (1 - u); } });
  cam.fov = e.fov; cam.updateProjectionMatrix(); cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
