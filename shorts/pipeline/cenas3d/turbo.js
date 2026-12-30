// Turbo em corte, ligado a um motor de 1 cilindro (1 unidade = 1 cm no turbo; motor em escala reduzida). Eixo do turbo em x:
// turbina quente em x = -XR (esquerda), compressor frio em x = +XR (direita). O escape desce do motor, entra na turbina e
// sai para a esquerda; o ar entra pela direita, é espremido e sobe até o motor. Metades da frente das carcaças removidas.
// Estado: cam, alvo, fov, t, ang (rad do eixo), quente 0..1 (escape), ar 0..1 (ar entrando e subindo), vai (fase do
// escape), vem (fase do ar, pode andar para trás), man (rad do virabrequim), forca 0..1 (tamanho da explosão), refluxo 0..1
// (ar batendo de volta), brT / brC / brE 0..1 (destaques turbina / compressor / eixo).
import * as A from 'http://cena.local/ambiente.js';
const XR = 3.6, R1 = 2.35, MY = 13.2, RC = 2.6, CUR = 3.6;   // motor: centro do cilindro (0, MY), raio, curso

function rotor(T, m, mH, frente) {   // roda de turbo: cubo curvo + 11 pás torcidas; x = para fora (entrada do ar / saída do gás)
  const g = new T.Group(), n = 26, cub = [], cap = (u) => [0.45 + (R1 - 0.45) * Math.pow(u, 2.1), 1.9 * (1 - u) ** 1.35], cob = (u) => [1.42 + (R1 - 1.42) * Math.pow(u, 1.7), 1.75 - 1.3 * Math.pow(u, 0.9) + 0.02];
  cub.push([0.001, 2.35], [0.3, 2.3], [0.36, 2.05]); for (let i = 0; i <= n; i++) { const [r, x] = cap(i / n); cub.push([r, x]); } cub.push([R1, -0.18], [0.001, -0.18]);
  const l = new T.LatheGeometry(cub.map(p => new T.Vector2(...p)), 60); l.rotateZ(-Math.PI / 2); g.add(new T.Mesh(l, mH));
  const NB = 11, pos = [], idx = []; for (let b = 0; b < NB; b++) for (let lado = 0; lado < 2; lado++) { const k0 = pos.length / 3; for (let i = 0; i <= n; i++) { const u = i / n, [r0, x0] = cap(u), [r1, x1] = cob(u); for (let j = 0; j <= 6; j++) { const v = j / 6, r = r0 + (r1 - r0) * v, x = x0 + (x1 - x0) * v, a = b / NB * 6.2832 + frente * (1.05 * Math.pow(1 - u, 1.6) * (0.75 + 0.25 * v) - 0.35 * u * u) + (lado ? 1 : -1) * 0.045 / Math.max(0.6, r); pos.push(x, r * Math.cos(a), r * Math.sin(a)); } }
    for (let i = 0; i < n; i++) for (let j = 0; j < 6; j++) { const p = k0 + i * 7 + j; idx.push(p, p + 1, p + 7, p + 1, p + 8, p + 7); } }
  const q = new T.BufferGeometry(); q.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); q.setIndex(idx); q.computeVertexNormals(); m.side = T.DoubleSide; g.add(new T.Mesh(q, m)); const mk = new T.Mesh(new T.SphereGeometry(0.17, 16, 12), new T.MeshStandardMaterial({color: 0xffffff, emissive: 0xffffff, emissiveIntensity: 0.5})); mk.position.set(2.05, 0.3, 0); g.add(mk); return g;
}
function caracol(T, m, sent) {   // voluta: tubo cujo raio cresce ao dar a volta; metade de trás (corte no plano z = 0)
  const pos = [], idx = [], N = 110, K = 26; for (let i = 0; i <= N; i++) { const u = i / N, th = Math.PI / 2 + sent * u * 2 * Math.PI, rt = 0.42 + 1.05 * u, Rm = R1 + 0.32 + rt; for (let j = 0; j <= K; j++) { const a = -Math.PI * 0.93 + j / K * Math.PI * 1.86; const r = Rm + rt * Math.cos(a), x = rt * Math.sin(a) * 0.95; pos.push(x, r * Math.sin(th), r * Math.cos(th)); } }
  for (let i = 0; i < N; i++) for (let j = 0; j < K; j++) { const p = i * (K + 1) + j; idx.push(p, p + 1, p + K + 1, p + 1, p + K + 2, p + K + 1); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return new T.Mesh(g, m);
}

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.1; camera.far = 300; camera.updateProjectionMatrix(); r.localClippingEnabled = true; r.toneMappingExposure = 1.05;
  cena.background = new T.Color(0x141c2e); cena.fog = new T.Fog(0x141c2e, 45, 110); A.reiniciar(19); A.reflexos(T, r, cena, {forca: 0.75});
  cena.add(new T.HemisphereLight(0xdfe9ff, 0x2f2a33, 0.9)); const key = new T.DirectionalLight(0xfff1df, 2.2); key.position.set(-5, 14, 16); cena.add(key); const rim = new T.DirectionalLight(0x7fb0ff, 1.2); rim.position.set(12, 4, -8); cena.add(rim);
  const S = {T}; window._S = S; window._cam = camera; const std = (cor, o = {}) => new T.MeshStandardMaterial({color: cor, roughness: 0.4, metalness: 0.6, ...o});
  const corte = [new T.Plane(new T.Vector3(0, 0, -1), 0.02)];
  const chao = new T.Mesh(new T.PlaneGeometry(200, 200), std(0x1c2740, {roughness: 0.35, metalness: 0.5})); chao.rotation.x = -Math.PI / 2; chao.position.y = -7.5; cena.add(chao);
  for (let i = 0; i < 7; i++) { const l = new T.Mesh(new T.BoxGeometry(0.4, 24, 0.2), new T.MeshBasicMaterial({color: i % 2 ? 0x2c4a86 : 0x7a3a2c})); l.position.set(-30 + i * 10, 6, -26); cena.add(l); }
  // carcaças em corte
  S.ferro = std(0x8d6a5a, {metalness: 0.55, roughness: 0.6, side: T.DoubleSide, clippingPlanes: corte, emissive: 0xff3a08, emissiveIntensity: 0}); S.alu = std(0xcfd6de, {metalness: 0.92, roughness: 0.24, side: T.DoubleSide, clippingPlanes: corte});
  const ct = caracol(T, S.ferro, 1); ct.position.x = -XR - 0.2; cena.add(ct); const cc = caracol(T, S.alu, -1); cc.position.x = XR + 0.2; cena.add(cc);
  const lat = (p, m, x, s) => { const g = new T.LatheGeometry(p.map(a => new T.Vector2(...a)), 60); g.rotateZ(-Math.PI / 2 * s); const o = new T.Mesh(g, m); o.position.x = x; cena.add(o); return o; };
  lat([[2.5, 0.5], [1.75, 1.7], [1.62, 2.4], [1.62, 5.2], [1.95, 5.25], [1.95, 2.6], [2.9, 1.2]], S.ferro, -XR, -1); lat([[2.5, 0.5], [1.72, 1.7], [1.6, 2.4], [1.75, 4.2], [2.35, 5.4], [2.6, 5.3], [2.0, 4.1], [1.95, 2.5], [2.9, 1.2]], S.alu, XR, 1);
  const meio = std(0x5d6673, {side: T.DoubleSide, clippingPlanes: corte}); lat([[2.4, -2.7], [2.4, -2.35], [1.15, -2.2], [1.15, 2.2], [2.4, 2.35], [2.4, 2.7]], meio, 0, 1);
  S.eixo = new T.Group(); cena.add(S.eixo); S.mE = std(0xe9eef4, {metalness: 0.95, roughness: 0.15, emissive: 0xffd23c, emissiveIntensity: 0}); const ex = new T.Mesh(new T.CylinderGeometry(0.36, 0.36, 2 * XR, 30), S.mE); ex.rotation.z = Math.PI / 2; S.eixo.add(ex); const fx = new T.Mesh(new T.BoxGeometry(2 * XR - 1, 0.12, 0.12), std(0xffc21f, {metalness: 0.2})); fx.position.y = 0.35; S.eixo.add(fx);
  S.mT = std(0xb5806a, {metalness: 0.75, roughness: 0.35, emissive: 0xff4a10, emissiveIntensity: 0.25}); S.mTh = std(0x8c6556, {metalness: 0.75, roughness: 0.4, emissive: 0xff3a08, emissiveIntensity: 0.15}); S.mC = std(0xf1f5fa, {metalness: 0.92, roughness: 0.16, emissive: 0x3a9cff, emissiveIntensity: 0}); const mCh = std(0xc6d0db, {metalness: 0.92, roughness: 0.2});
  const rt = rotor(T, S.mT, S.mTh, -1); rt.rotation.y = Math.PI; rt.position.x = -XR + 0.35; S.eixo.add(rt); const rc = rotor(T, S.mC, mCh, 1); rc.position.x = XR - 0.35; S.eixo.add(rc);
  // canos: escape (motor -> turbina) e admissão (compressor -> motor), em corte
  const cano = (pts, raio, m) => { const c = new T.CatmullRomCurve3(pts.map(p => new T.Vector3(...p)), false, 'catmullrom', 0.3); cena.add(new T.Mesh(new T.TubeGeometry(c, 140, raio, 26, false), m)); return c; };
  const ZT = 0; S.cE = cano([[-2.0, MY + 5.6, ZT], [-4.6, MY + 6.0, ZT], [-7.4, MY + 4.6, ZT], [-8.0, MY + 0.5, ZT], [-6.6, 7.6, ZT], [-XR - 0.2, 5.6, ZT], [-XR - 0.2, 4.15, ZT]], 1.05, S.ferro); S.cA = cano([[XR + 0.2, 4.15, ZT], [XR + 0.2, 5.6, ZT], [6.6, 7.6, ZT], [8.0, MY + 0.5, ZT], [7.4, MY + 4.6, ZT], [4.6, MY + 6.0, ZT], [2.0, MY + 5.6, ZT]], 1.05, S.alu);
  // motor de 1 cilindro
  S.blo = std(0x707b8b, {metalness: 0.7, side: T.DoubleSide, clippingPlanes: corte}); const M = new T.Group(); M.position.y = MY; cena.add(M);
  const cil = new T.Mesh(new T.CylinderGeometry(RC + 0.05, RC + 0.05, 7.4, 50, 1, true), S.blo); cil.position.y = 1.0; M.add(cil); const c2 = new T.Mesh(new T.CylinderGeometry(RC + 0.65, RC + 0.65, 7.4, 50, 1, true), S.blo); c2.position.y = 1.0; M.add(c2); for (let k = 0; k < 6; k++) { const a = new T.Mesh(new T.RingGeometry(RC + 0.05, RC + 1.15, 50), S.blo); a.rotation.x = -Math.PI / 2; a.position.y = -2.4 + k * 1.3; M.add(a); }
  for (const x of [-RC - 0.35, RC + 0.35]) { const b = new T.Mesh(new T.BoxGeometry(0.6, 7.4, 0.05), std(0xe3e9f0, {metalness: 0.5})); b.position.set(x, 1.0, 0.02); M.add(b); }
  const cab = new T.Mesh(new T.CylinderGeometry(RC + 0.65, RC + 0.65, 0.5, 50), S.blo); cab.position.y = 4.95; M.add(cab);
  S.pis = new T.Group(); M.add(S.pis); const pm = std(0xe2e8ef, {metalness: 0.85, roughness: 0.25}); const p1 = new T.Mesh(new T.CylinderGeometry(RC - 0.03, RC - 0.03, 2.0, 50), pm); S.pis.add(p1); for (const y of [0.35, 0.68]) { const a = new T.Mesh(new T.TorusGeometry(RC - 0.02, 0.07, 8, 50), std(0x2a2f38)); a.rotation.x = Math.PI / 2; a.position.y = y; S.pis.add(a); }
  S.bie = new T.Mesh(new T.BoxGeometry(0.7, 1, 0.5), pm); M.add(S.bie); const vel = new T.Mesh(new T.CylinderGeometry(0.22, 0.12, 1.6, 14), std(0xf4f4f0, {metalness: 0.1})); vel.position.set(0, 5.6, 0); M.add(vel);
  S.fogo = A.brilho(T, 0xff8a20, 1); S.fogo2 = A.brilho(T, 0xfff0b0, 1); M.add(S.fogo); M.add(S.fogo2); S.lz = new T.PointLight(0xff8030, 0, 30, 1.6); S.lz.position.set(0, 3, 4); M.add(S.lz);
  // partículas
  const pts = (n, tam) => { const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('color', new T.BufferAttribute(new Float32Array(n * 3), 3)); const cv = document.createElement('canvas'); cv.width = cv.height = 48; const x = cv.getContext('2d'), q = x.createRadialGradient(24, 24, 0, 24, 24, 24); q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(0.5, 'rgba(255,255,255,0.7)'); q.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = q; x.fillRect(0, 0, 48, 48); const m = new T.Points(g, new T.PointsMaterial({size: tam, map: new T.CanvasTexture(cv), vertexColors: true, transparent: true, depthWrite: false, opacity: 0.95})); m.frustumCulled = false; cena.add(m); return m; };
  S.nE = 620; S.nA = 760; S.pE = pts(S.nE, 0.42); S.pA = pts(S.nA, 0.36); S.v = new T.Vector3(); S.R = []; for (let i = 0; i < 900; i++) S.R.push([A.aleat(), A.aleat(), A.aleat()]);
};

// caminho de uma partícula: cano -> voluta -> roda -> bocal (u 0..1). Compressor usa o mesmo caminho ao contrário.
function passo(S, u, curva, x0, sx, sent, q, out) {
  const [a, b, c] = q, d = (Math.sqrt(a) * 0.8), an = b * 6.283;
  if (u < 0.42) { curva.getPointAt(Math.min(1, u / 0.42), S.v); out[0] = S.v.x + d * Math.cos(an); out[1] = S.v.y + d * Math.sin(an) * 0.8; out[2] = -0.15 - d * 0.8 * c; return; }
  if (u < 0.68) { const k = (u - 0.42) / 0.26, th = Math.PI / 2 + sent * (1 - k) * 2 * Math.PI * (0.35 + 0.65 * c), rt = 0.42 + 1.05 * (1 - k), R = R1 + 0.3 + rt * (0.4 + 0.9 * a) * (1 - 0.7 * k); out[0] = x0 + (b - 0.5) * rt * 1.2; out[1] = R * Math.sin(th); out[2] = R * Math.cos(th); return; }
  if (u < 0.82) { const k = (u - 0.68) / 0.14, th = Math.PI / 2 - sent * (k * 2.2) + b * 6.283, R = (R1 + 0.2) * (1 - k) + (0.6 + 0.75 * a) * k; out[0] = x0 + sx * (0.25 + 1.9 * k * k); out[1] = R * Math.sin(th); out[2] = R * Math.cos(th); return; }
  const k = (u - 0.82) / 0.18, th = b * 6.283 - sent * (2.2 + k * 1.5), R = 0.5 + 0.95 * a; out[0] = x0 + sx * (2.2 + 5.5 * k); out[1] = R * Math.sin(th); out[2] = R * Math.cos(th);
}

window.posar = (e) => {
  const S = window._S, cam = window._cam, T = S.T, o = [0, 0, 0];
  S.eixo.rotation.x = e.ang; const tr = 0.9 + 0.1 * Math.sin(e.t * 23);
  S.ferro.emissiveIntensity = 0.28 * e.quente * tr; S.mT.emissiveIntensity = 0.12 + 0.55 * e.quente * (0.6 + 0.4 * e.brT) * tr; S.mTh.emissiveIntensity = 0.08 + 0.35 * e.quente * tr; S.mC.emissiveIntensity = 0.35 * e.brC; S.mE.emissiveIntensity = 0.7 * e.brE;
  const fazer = (P, n, fase, forca, curva, x0, sx, sent, inv, cor) => { const p = P.geometry.attributes.position.array, c = P.geometry.attributes.color.array; for (let i = 0; i < n; i++) { const q = S.R[i]; let u = (((i * 0.61803) % 1) + fase) % 1; if (u < 0) u += 1; const w = inv ? 1 - u : u, on = ((i * 0.7548) % 1) < forca; if (on) { passo(S, w, curva, x0, sx, sent, q, o); p[i * 3] = o[0]; p[i * 3 + 1] = o[1]; p[i * 3 + 2] = o[2]; } else p[i * 3 + 1] = -999; const k = cor(w, q); c[i * 3] = k[0]; c[i * 3 + 1] = k[1]; c[i * 3 + 2] = k[2]; } P.geometry.attributes.position.needsUpdate = P.geometry.attributes.color.needsUpdate = true; };
  if (!S.cAi) { S.cAi = {getPointAt: (u, v) => S.cA.getPointAt(1 - u, v)}; }
  fazer(S.pE, S.nE, e.vai, e.quente, S.cE, -XR - 0.2, -1, 1, false, (w, q) => { const k = Math.min(1, w * 1.05); return [1, 0.72 - 0.5 * k + 0.12 * q[2], 0.25 - 0.18 * k]; });
  fazer(S.pA, S.nA, e.vem, e.ar, S.cAi, XR + 0.2, 1, -1, true, (w, q) => { const k = 1 - w; return e.refluxo > 0.3 && w < 0.72 ? [1, 0.22 + 0.3 * q[2], 0.55] : [0.55 - 0.35 * k, 0.86 - 0.22 * k, 1]; });
  // motor: 4 tempos simplificados, explosão a cada 2 voltas
  const y = 2.2 + CUR / 2 * Math.cos(e.man) - 2.1; S.pis.position.y = y; const px = 1.8 * Math.sin(e.man), py = -5.6 + 1.8 * Math.cos(e.man), dx = -px * 0.35, dy = y - 0.4 - py; S.bie.position.set(px * 0.6, (y - 0.4 + py) / 2, 0); S.bie.scale.y = Math.max(1, dy); S.bie.rotation.z = Math.atan2(px * 0.5, dy);
  const c4 = ((e.man / (4 * Math.PI)) % 1 + 1) % 1, ex = c4 < 0.25 ? Math.exp(-c4 * 6.5) * Math.min(1, c4 * 60) * Math.min(1, (0.25 - c4) * 16) : 0, h = 4.7 - (y + 1), F = e.forca;
  S.fogo.position.set(0, 4.6 - h * 0.5, 1.0); S.fogo.scale.set(9.5 * (0.35 + 0.65 * F), (3.4 + h * 1.9) * (0.4 + 0.6 * F), 1); S.fogo.material.opacity = ex * (0.35 + 0.65 * F); S.fogo2.position.set(0, 4.4 - h * 0.4, 1.1); S.fogo2.scale.setScalar(5.2 * (0.35 + 0.85 * F)); S.fogo2.material.opacity = ex * (0.3 + 0.7 * F); S.lz.intensity = 260 * ex * F;
  cam.fov = e.fov; cam.updateProjectionMatrix(); cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
