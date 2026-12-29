// Avião jogando combustível fora: jato de longo curso sobre um tapete de nuvens, tanques visíveis dentro das asas,
// névoa saindo de dois bicos perto das pontas; depois o circuito de espera sobre o aeroporto e o pouso.
// O avião fica perto da origem no plano xz (as nuvens correm); no pouso ele anda de verdade sobre a pista.
// Estado: cam, alvo, fov, t, pos [x,y,z], rumo, rola, arfa (rad), fan (rad), nivel 0..1, raiox 0..1 (asa transparente),
// jorro 0..1, trem 0..1, roda (rad), nuv (m, deslocamento das nuvens), chao 0..1 (1 = aeroporto visível), volta 0..1
// (rastro do circuito de espera), fumaca (s desde o toque, < 0 = não), toqueX.
import * as A from 'http://cena.local/ambiente.js';
const YP = -160;   // pista
window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.5; camera.far = 5000; camera.updateProjectionMatrix();
  r.toneMappingExposure = 0.95;
  A.reiniciar(77);
  const S = {T}; window._S = S; window._cam = camera;
  S.ceu = A.ceu(T, cena, {sol: [-0.45, 0.5, 0.6], neblina: 0xcfe0f0, perto: 500, longe: 2600});
  A.reflexos(T, r, cena, {forca: 0.45});
  S.j = A.jato(T, {tanques: true}); cena.add(S.j.g);
  // mar de nuvens
  const nm = new T.MeshStandardMaterial({color: 0xffffff, roughness: 1, emissive: 0xa9bdd2, emissiveIntensity: 0.35}); S.nuv = [];
  for (let i = 0; i < 95; i++) { const n = A.nuvem(T, cena, -1100 + A.aleat() * 2200, -85 - A.aleat() * 45, -900 + A.aleat() * 1300, 22 + A.aleat() * 30, nm); n.userData.x0 = n.position.x; S.nuv.push(n); }
  // aeroporto
  const P = new T.Group(); P.position.y = YP; cena.add(P); S.P = P;
  const gr = A.grama(T, P, {tam: 6000, cor: 0x6f9c4a}); gr.position.y = -0.3;
  const asf = new T.Mesh(new T.PlaneGeometry(2600, 60), new T.MeshStandardMaterial({color: 0x41454c, roughness: 0.95})); asf.rotation.x = -Math.PI / 2; asf.position.set(900, 0, 0); P.add(asf);
  const br = new T.MeshStandardMaterial({color: 0xf4f4f4, roughness: 0.8}); const fx = (w, h, x, z) => { const f = new T.Mesh(new T.PlaneGeometry(w, h), br); f.rotation.x = -Math.PI / 2; f.position.set(x, 0.08, z); P.add(f); };
  for (let x = -260; x < 2100; x += 60) fx(36, 1.1, x, 0); for (let k = -8; k <= 8; k++) if (k) fx(34, 1.9, -370, k * 3.1); for (const z of [-28.5, 28.5]) fx(2580, 0.9, 900, z); for (const z of [-9, 9]) fx(50, 7, -80, z);
  const tx = new T.Mesh(new T.PlaneGeometry(1900, 26), new T.MeshStandardMaterial({color: 0x4b5058, roughness: 0.95})); tx.rotation.x = -Math.PI / 2; tx.position.set(850, 0.02, -120); P.add(tx);
  const cz = new T.MeshStandardMaterial({color: 0xdfe5ea, roughness: 0.6}), vd = new T.MeshStandardMaterial({color: 0x3a5f80, metalness: 0.6, roughness: 0.15});
  for (let i = 0; i < 5; i++) { const b = new T.Mesh(new T.BoxGeometry(150, 22, 46), cz); b.position.set(200 + i * 175, 11, -215); P.add(b); const v = new T.Mesh(new T.BoxGeometry(146, 11, 0.6), vd); v.position.set(200 + i * 175, 11, -191.7); P.add(v); }
  const tr = new T.Mesh(new T.CylinderGeometry(6, 8, 58, 20), cz); tr.position.set(60, 29, -215); P.add(tr); const tp = new T.Mesh(new T.CylinderGeometry(13, 9, 10, 20), vd); tp.position.set(60, 62, -215); P.add(tp);
  for (let i = 0; i < 150; i++) { const x = -900 + A.aleat() * 2800, z = (A.aleat() < 0.5 ? 1 : -1) * (70 + A.aleat() * 520); if (z < -90 && z > -260 && x > -40) continue; A.arvore(T, P, x, z, {altura: 13 + A.aleat() * 8, copa: 6 + A.aleat() * 3}); }
  A.morros(T, P, {n: 26, dist: 1700, cor: 0x86a878});
  // rastro do circuito de espera (oval)
  const pts = []; for (let i = 0; i <= 200; i++) pts.push(new T.Vector3(...oval(i / 200))); S.ovalG = new T.TubeGeometry(new T.CatmullRomCurve3(pts), 500, 1.6, 8, false); S.ovalM = new T.MeshBasicMaterial({color: 0xffd23c, transparent: true, opacity: 0}); S.ov = new T.Mesh(S.ovalG, S.ovalM); S.ov.frustumCulled = false; cena.add(S.ov);
  // névoa de combustível: dois rastros de partículas macias
  const cv = document.createElement('canvas'); cv.width = cv.height = 64; const x = cv.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,0.95)'); g.addColorStop(0.5, 'rgba(255,255,255,0.35)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64);
  const n = 3600, bg = new T.BufferGeometry(); S.n = n; S.pp = new Float32Array(n * 3); S.pa = new Float32Array(n * 4); S.ps = new Float32Array(n); bg.setAttribute('position', new T.BufferAttribute(S.pp, 3)); bg.setAttribute('cor', new T.BufferAttribute(S.pa, 4)); bg.setAttribute('tam', new T.BufferAttribute(S.ps, 1));
  S.nev = new T.Points(bg, new T.ShaderMaterial({transparent: true, depthWrite: false, uniforms: {m: {value: new T.CanvasTexture(cv)}, k: {value: 1900}}, vertexShader: 'attribute vec4 cor; attribute float tam; varying vec4 c; uniform float k; void main(){ c = cor; vec4 v = modelViewMatrix * vec4(position, 1.0); gl_PointSize = min(320.0, tam * k / max(0.1, -v.z)); gl_Position = projectionMatrix * v; }', fragmentShader: 'varying vec4 c; uniform sampler2D m; void main(){ vec4 q = texture2D(m, gl_PointCoord); gl_FragColor = vec4(c.rgb, c.a * q.a); }'})); S.nev.frustumCulled = false; S.j.g.add(S.nev);
  S.fum = []; for (let i = 0; i < 16; i++) { const s = new T.Sprite(new T.SpriteMaterial({map: S.nev.material.uniforms.m.value, color: 0xeef1f4, transparent: true, depthWrite: false})); P.add(s); S.fum.push(s); }
};
export function oval(u) { const a = ((u % 1) + 1) % 1, L = 130, R = 75, per = 2 * L + 2 * Math.PI * R, s = a * per; let x, z, p; if (s < L) { x = -L / 2 + s; z = R; p = 0; } else if (s < L + Math.PI * R) { const q = (s - L) / R; x = L / 2 + R * Math.sin(q); z = R * Math.cos(q); p = q; } else if (s < 2 * L + Math.PI * R) { x = L / 2 - (s - L - Math.PI * R); z = -R; p = Math.PI; } else { const q = (s - 2 * L - Math.PI * R) / R; x = -L / 2 - R * Math.sin(q); z = -R * Math.cos(q); p = Math.PI + q; } return [x, 0, z, p]; }
window.posar = (e) => {
  const S = window._S, cam = window._cam, j = S.j;
  let pos = e.pos, rumo = e.rumo; if (e.volta > 0) { const o = oval(e.ovalU); pos = [o[0], 0, o[2]]; rumo = o[3]; }
  j.g.position.set(...pos); j.g.rotation.order = 'YZX'; j.g.rotation.set(e.rola, rumo, e.arfa);
  j.fans.forEach(f => { f.rotation.x = e.fan; }); j.nivel(e.nivel); j.asaM.opacity = 1 - 0.8 * e.raiox; j.asaM.depthWrite = e.raiox < 0.1;
  j.trem.visible = e.trem > 0.02; j.trem.scale.y = Math.max(0.02, e.trem); j.trem.position.y = -2.2 * (1 - e.trem); j.rodas.forEach(w => { w.rotation.z = -e.roda; });
  S.nuv.forEach(n => { n.position.x = ((n.userData.x0 - e.nuv + 1100) % 2200 + 2200) % 2200 - 1100; n.visible = e.chao < 0.5; }); S.P.visible = e.chao > 0.01;
  S.ovalM.opacity = 0.85 * e.volta; S.ov.visible = e.volta > 0.02; S.ovalG.setDrawRange(0, Math.floor(500 * Math.min(1, e.ovalR || 0)) * 48);
  for (let i = 0; i < S.n; i++) {   // névoa: jato denso perto do bico, abre, afunda um pouco e some
    const l = i % 2, u = (((i * 0.61803) % 1) + e.t * 0.62) % 1, d = u * 150, ab = 0.3 + 6.5 * Math.pow(u, 0.8), b = j.bicos[l], a1 = i * 2.39996, r1 = Math.sqrt((i * 0.7548) % 1) * ab * 0.6, on = ((i * 0.5698) % 1) < e.jorro;
    S.pp[i * 3] = b.x - d; S.pp[i * 3 + 1] = b.y - 1.2 * u - 6 * u * u + Math.cos(a1) * r1; S.pp[i * 3 + 2] = b.z + Math.sin(a1) * r1;
    const am = Math.max(0, 1 - u * 1.6); S.pa[i * 4] = 1; S.pa[i * 4 + 1] = 0.93 + 0.05 * (1 - am); S.pa[i * 4 + 2] = 0.62 + 0.36 * (1 - am); S.pa[i * 4 + 3] = on ? 0.85 * Math.pow(1 - u, 1.2) : 0; S.ps[i] = 0.7 + ab * 0.85;
  }
  ['position', 'cor', 'tam'].forEach(k => { S.nev.geometry.attributes[k].needsUpdate = true; }); S.nev.visible = e.jorro > 0.01;
  S.fum.forEach((s, i) => { const f = e.fumaca - (i % 4) * 0.05; s.visible = e.fumaca >= 0 && f > 0 && f < 1.8; if (s.visible) { s.position.set(e.toqueX - 3.5 + (i % 5) * 1.2 + f * 9, 1 + f * (2 + (i % 3)), (i % 2 ? 4.6 : -4.6) + ((i * 0.37) % 1 - 0.5) * 3); s.scale.setScalar(3 + f * 9); s.material.opacity = 0.7 * (1 - f / 1.8); } });
  cam.fov = e.fov; cam.updateProjectionMatrix(); cam.position.set(...e.cam); cam.lookAt(...e.alvo); S.ceu.ceu.position.set(e.cam[0], 0, e.cam[2]); S.ceu.ceu.scale.setScalar(4);
};
