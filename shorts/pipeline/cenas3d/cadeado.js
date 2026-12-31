// Cadeado de 5 pinos em corte. Eixo do miolo = y (a chave entra por baixo), pinos empurram na direção x, corte no plano z = 0.
// Pinos azuis (da chave) ficam no miolo e giram com ele; vermelhos (do corpo) ficam nas câmaras com as molas.
// Estado: cam, alvo, fov, t, d (cm que a chave ainda está para fora; 0 = toda dentro), rot (rad do miolo), arco 0..1 (arco solto),
// capa 0..1 (metade da frente do corpo visível), frente 0..1 (metade da frente do miolo), errada 0/1 (chave com um dente
// errado), linha 0..1 (linha de corte acesa), ok 0..1 (linha verde = alinhada), alerta 0..1 (pino errado aceso), abre 0..1
// (folga didática entre azul e vermelho).
import * as A from 'http://cena.local/ambiente.js';
const R = 2, Y = [1.6, 3.25, 4.9, 6.55, 8.2], C = [0.15, -0.4, 0.5, -0.1, 0.35], ERR = 2, DE = 0.42, REP = -0.95;
const perfil = (s, errada) => { if (s > 9.3 || s < 0) return s < 0 ? 0.95 : -9; let v = 0.95; Y.forEach((y, i) => { v = Math.min(v, C[i] + (errada && i === ERR ? DE : 0) + Math.max(0, Math.abs(s - y) - 0.24) * 1.15); }); return s > 8.45 ? Math.min(v, 0.35 - (s - 8.45) * 1.6) : v; };

// face plana em z = 0 com recortes retangulares [x0, x1, y0, y1] e paredes até z = -prof
function corte(T, [X0, X1, Y0, Y1], furos, prof, mFace, mDentro) {
  const xs = [...new Set([X0, X1, ...furos.flatMap(f => [f[0], f[1]])])].filter(x => x >= X0 && x <= X1).sort((a, b) => a - b), ys = [...new Set([Y0, Y1, ...furos.flatMap(f => [f[2], f[3]])])].filter(y => y >= Y0 && y <= Y1).sort((a, b) => a - b);
  const oco = (x, y) => furos.some(f => x > f[0] && x < f[1] && y > f[2] && y < f[3]), F = [], D = [], q = (v, a, b, c, d) => v.push(...a, ...b, ...c, ...a, ...c, ...d);
  for (let i = 0; i < xs.length - 1; i++) for (let j = 0; j < ys.length - 1; j++) { const a = xs[i], b = xs[i + 1], c = ys[j], d = ys[j + 1], mx = (a + b) / 2, my = (c + d) / 2;
    if (!oco(mx, my)) { q(F, [a, c, 0], [b, c, 0], [b, d, 0], [a, d, 0]); continue; }
    q(D, [a, c, -prof], [b, c, -prof], [b, d, -prof], [a, d, -prof]); const s = (x, y) => x > X0 && x < X1 && y > Y0 && y < Y1 && !oco(x, y);
    if (s(a - 1e-3, my)) q(D, [a, c, 0], [a, c, -prof], [a, d, -prof], [a, d, 0]); if (s(b + 1e-3, my)) q(D, [b, c, -prof], [b, c, 0], [b, d, 0], [b, d, -prof]); if (s(mx, c - 1e-3)) q(D, [a, c, 0], [b, c, 0], [b, c, -prof], [a, c, -prof]); if (s(mx, d + 1e-3)) q(D, [a, d, -prof], [b, d, -prof], [b, d, 0], [a, d, 0]); }
  const g = new T.Group(); for (const [v, m] of [[F, mFace], [D, mDentro]]) { const b = new T.BufferGeometry(); b.setAttribute('position', new T.Float32BufferAttribute(v, 3)); b.computeVertexNormals(); g.add(new T.Mesh(b, m)); } return g;
}

window.montar = (THREE, cena, camera, r) => {
  const T = THREE; camera.near = 0.3; camera.far = 400; camera.updateProjectionMatrix(); r.toneMappingExposure = 1.0;
  cena.background = new T.Color(0x16233c); cena.fog = new T.Fog(0x16233c, 70, 190); A.reiniciar(5); A.reflexos(T, r, cena, {forca: 0.7});
  cena.add(new T.HemisphereLight(0xe6eeff, 0x3a3340, 1.0)); const k = new T.DirectionalLight(0xfff0dc, 2.3); k.position.set(-12, 24, 26); cena.add(k); const k2 = new T.DirectionalLight(0x86b4ff, 1.1); k2.position.set(20, 6, 10); cena.add(k2);
  const S = {T}; window._S = S; window._cam = camera; const std = (c, o = {}) => new T.MeshStandardMaterial({color: c, metalness: 0.75, roughness: 0.3, side: T.DoubleSide, ...o});
  for (let i = 0; i < 9; i++) { const b = new T.Mesh(new T.BoxGeometry(1.0, 90, 0.3), new T.MeshBasicMaterial({color: i % 2 ? 0x223a66 : 0x1d3158})); b.position.set(-52 + i * 13, 8, -45); b.rotation.z = -0.35; cena.add(b); }
  const latao = std(0xe0a93e), face = std(0xf0c060, {metalness: 0.15, roughness: 0.6}), dentro = std(0x6b4518, {metalness: 0.2, roughness: 0.8}), aco = std(0xdfe6ee, {metalness: 0.92, roughness: 0.17});
  const caixa = (z0, z1, m, bz = 0) => { const s = new T.Shape(), a = 7, c = 1.1; s.moveTo(-a + c, 0); s.lineTo(a - c, 0); s.quadraticCurveTo(a, 0, a, c); s.lineTo(a, 15 - c); s.quadraticCurveTo(a, 15, a - c, 15); s.lineTo(-a + c, 15); s.quadraticCurveTo(-a, 15, -a, 15 - c); s.lineTo(-a, c); s.quadraticCurveTo(-a, 0, -a + c, 0); const g = new T.ExtrudeGeometry(s, {depth: z1 - z0 - bz, bevelEnabled: bz > 0, bevelSize: 0, bevelOffset: 0, bevelThickness: 0, curveSegments: 10}); g.translate(0, 0, z0); return new T.Mesh(g, m); };
  // corpo: metade de trás com a face em corte
  const furos = [[-R, R, -1, 9.6], [-2.6, 2.6, 9.6, 13], [-3.9, -2.6, 10.6, 12.6], [2.6, 3.9, 10.6, 12.6], [3.9, 5.9, 10, 16], [-5.9, -3.9, 3, 16], ...Y.map(y => [R, 6.4, y - 0.46, y + 0.46])];
  const tras = caixa(-4.2, -2.1, latao); cena.add(tras); const fc = corte(T, [-6.45, 6.45, 0, 15], furos, 2.05, face, dentro); cena.add(fc); const bordas = new T.Group(); for (const l of [-1, 1]) { const b = new T.Mesh(new T.BoxGeometry(0.55, 15, 2.1), latao); b.position.set(l * 6.725, 7.5, -1.05); bordas.add(b); } cena.add(bordas);
  S.mCapa = std(0xf6c552, {transparent: true, roughness: 0.36, emissive: 0x5a3a08, emissiveIntensity: 0.5}); S.capa = new T.Group(); const cp = caixa(0.03, 4.2, S.mCapa); S.capa.add(cp); const plc = new T.Mesh(new T.BoxGeometry(8.6, 1.0, 0.1), std(0xb67f22, {transparent: true})); plc.position.set(0, 11.2, 4.25); S.capa.add(plc); const plc2 = plc.clone(); plc2.scale.x = 0.55; plc2.position.y = 9.3; S.capa.add(plc2); S.mPl = plc.material; for (const [x, y, w, h] of [[0, 14.1, 12, 0.22], [0, 0.9, 12, 0.22], [-6, 7.5, 0.22, 13.4], [6, 7.5, 0.22, 13.4]]) { const f = new T.Mesh(new T.BoxGeometry(w, h, 0.14), S.mPl); f.position.set(x, y, 4.25); S.capa.add(f); } cena.add(S.capa);
  // arco
  S.arco = new T.Group(); cena.add(S.arco); const c1 = [], RA = 4.9; c1.push(new T.Vector3(-RA, 3.6, 0), new T.Vector3(-RA, 10, 0), new T.Vector3(-RA, 17.5, 0)); for (let i = 1; i < 14; i++) { const a = Math.PI - i / 14 * Math.PI; c1.push(new T.Vector3(RA * Math.cos(a), 17.8 + RA * 1.05 * Math.sin(a), 0)); } c1.push(new T.Vector3(RA, 17.5, 0), new T.Vector3(RA, 14, 0), new T.Vector3(RA, 10.3, 0));
  S.arco.add(new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(c1, false, 'catmullrom', 0.3), 160, 0.97, 28, false), aco)); for (const [x, y] of [[-RA, 3.6], [RA, 10.3]]) { const p = new T.Mesh(new T.SphereGeometry(0.97, 24, 16), aco); p.scale.y = 0.35; p.position.set(x, y, 0); S.arco.add(p); } for (const l of [-1, 1]) { const n = new T.Mesh(new T.SphereGeometry(1.0, 20, 14), std(0x4b525c)); n.scale.set(0.35, 1, 1); n.position.set(l * 3.95, 11.6, 0); S.arco.add(n); }
  S.bolas = [-1, 1].map(l => { const b = new T.Mesh(new T.SphereGeometry(0.93, 28, 20), aco); b.position.set(l * 3.25, 11.6, 0); cena.add(b); return b; });
  // miolo
  S.mio = new T.Group(); cena.add(S.mio); const mM = std(0xc98f2c), mF = std(0xffd98a, {metalness: 0.15, roughness: 0.55}), sl = [[-1.45, 1.05, -1, 9.35], ...Y.map(y => [1.05, R + 1, y - 0.46, y + 0.46])];
  S.mio.add(corte(T, [-R, R, 0, 9.6], sl, 0.55, mF, std(0x7a5320, {metalness: 0.2, roughness: 0.8}))); const meia = (a0, m) => { const g = new T.Group(); g.add(new T.Mesh(new T.CylinderGeometry(R - 0.01, R - 0.01, 9.6, 40, 1, true, a0, Math.PI), m)); g.children[0].position.y = 4.8; for (const y of [0, 9.6]) { const c = new T.Mesh(new T.CircleGeometry(R - 0.01, 40, 0, Math.PI), m); c.rotation.x = Math.PI / 2; if (a0 > 0) c.rotation.x = -Math.PI / 2; c.position.y = y; g.add(c); } return g; };
  S.mio.add(meia(Math.PI / 2, mM)); S.mFr = std(0xd9a13a, {transparent: true}); S.fr = meia(-Math.PI / 2, S.mFr); S.mio.add(S.fr);
  const cs = new T.Shape(); cs.absellipse(0, 0, 2.3, 1.3, 0, Math.PI * 2); const cg = new T.ExtrudeGeometry(cs, {depth: 2.6, bevelEnabled: false, curveSegments: 40}); cg.rotateX(-Math.PI / 2); const came = new T.Mesh(cg, std(0x59c98a, {metalness: 0.4})); came.position.y = 10.0; S.mio.add(came); const hs = new T.Mesh(new T.CylinderGeometry(0.7, 0.7, 0.6, 20), mM); hs.position.y = 9.8; S.mio.add(hs);
  // pinos
  S.mAz = std(0x2f86ff, {metalness: 0.45, roughness: 0.25, emissive: 0x0a3a9c, emissiveIntensity: 0.45}); S.mVm = std(0xff4d4d, {metalness: 0.45, roughness: 0.25, emissive: 0x8c1010, emissiveIntensity: 0.45}); S.mAl = S.mAz.clone();
  const cil = (r0, r1, h, m) => { const c = new T.Mesh(new T.CylinderGeometry(r1, r0, h, 26), m); c.geometry.rotateZ(-Math.PI / 2); return c; };
  S.pin = Y.map((y, i) => { const len = R - C[i], a = new T.Group(), m = i === ERR ? S.mAl : S.mAz; const p = cil(0.14, 0.4, 0.32, m); p.position.x = 0.16; a.add(p); const q = cil(0.4, 0.4, len - 0.34, m); q.position.x = 0.32 + (len - 0.34) / 2; a.add(q); a.position.y = y; S.mio.add(a); const v = cil(0.4, 0.4, 1.96, S.mVm); v.position.y = y; cena.add(v); return {len, a, v}; });
  const hel = []; for (let i = 0; i <= 150; i++) hel.push(new T.Vector3(i / 150, 0.33 * Math.cos(i / 150 * 6.2832 * 6), 0.33 * Math.sin(i / 150 * 6.2832 * 6))); const hg = new T.TubeGeometry(new T.CatmullRomCurve3(hel), 220, 0.05, 6, false); S.molas = Y.map(y => { const m = new T.Mesh(hg, aco); m.position.y = y; cena.add(m); return m; });
  // chave certa e chave errada
  const chave = (err, cor) => { const s = new T.Shape(); s.moveTo(-1.35, -1.2); s.lineTo(-1.35, 8.9); s.lineTo(-1.05, 9.25); for (let i = 0; i <= 400; i++) { const u = 9.25 * (1 - i / 400); s.lineTo(perfil(u, err), u); } s.lineTo(1.35, 0); s.lineTo(1.35, -1.2); s.lineTo(-1.35, -1.2); const m = std(cor, {metalness: 0.8, roughness: 0.22}), g = new T.Group(), e = new T.ExtrudeGeometry(s, {depth: 0.5, bevelEnabled: false}); e.translate(0, 0, -0.25); g.add(new T.Mesh(e, m)); const f = new T.Mesh(new T.BoxGeometry(0.22, 8.6, 0.54), std(0x8b95a3)); f.position.set(-0.85, 4.2, 0); g.add(f);
    const h = new T.Shape(); h.absellipse(0, -4.0, 3.3, 3.0, 0, Math.PI * 2); const o = new T.Path(); o.absellipse(0, -5.3, 0.85, 0.75, 0, Math.PI * 2); h.holes.push(o); const hg2 = new T.ExtrudeGeometry(h, {depth: 0.44, bevelEnabled: true, bevelSize: 0.12, bevelThickness: 0.1, curveSegments: 40}); hg2.translate(0, 0, -0.22); g.add(new T.Mesh(hg2, m)); S.mio.add(g); return g; };
  S.kc = chave(0, 0xe9eef5); S.ke = chave(1, 0xb9a7e8);
  S.mL = new T.MeshBasicMaterial({color: 0xffffff, transparent: true, opacity: 0}); S.lin = new T.Mesh(new T.BoxGeometry(0.09, 9.2, 0.06), S.mL); S.lin.position.set(R, 4.9, 0.5); cena.add(S.lin); S.hal = A.brilho(T, 0xff3030, 3.2); cena.add(S.hal);
};
window.posar = (e) => {
  const S = window._S, cam = window._cam;
  S.mio.rotation.y = -e.rot; S.arco.position.y = 3.1 * e.arco; const w = Math.sqrt(1 / ((Math.cos(e.rot) / 2.3) ** 2 + (Math.sin(e.rot) / 1.3) ** 2)); S.bolas.forEach((b, i) => { b.position.x = (i ? 1 : -1) * (w + 0.95); });
  S.kc.visible = !e.errada && e.d < 30; S.ke.visible = !!e.errada && e.d < 30; S.kc.position.y = S.ke.position.y = -e.d;
  S.pin.forEach((p, i) => { let x = Math.max(REP, perfil(Y[i] + e.d, e.errada)); if (perfil(Y[i] + e.d, e.errada) < -5) x = REP; p.a.position.x = x; let v = x + p.len + 0.03 + 0.42 * e.abre; if (e.rot > 0.2) v = R + 0.03; p.v.position.x = v + 0.98; const m0 = v + 1.96; S.molas[i].position.x = m0; S.molas[i].scale.x = Math.max(0.2, 6.4 - m0); });
  S.capa.visible = e.capa > 0.01; S.mCapa.opacity = S.mPl.opacity = e.capa; S.mCapa.depthWrite = e.capa > 0.6; S.fr.visible = e.frente > 0.01; S.mFr.opacity = e.frente; S.mFr.depthWrite = e.frente > 0.6;
  S.mL.opacity = e.linha; S.mL.color.setRGB(1 - 0.8 * e.ok, 1, 1 - 0.55 * e.ok); S.lin.visible = e.linha > 0.01;
  S.mAl.color.setRGB(0.03 + 0.95 * e.alerta, 0.24 + 0.36 * e.alerta, 1 - 0.97 * e.alerta); S.mAl.emissive.setRGB(0.04 + 0.9 * e.alerta, 0.04 + 0.4 * e.alerta, 0.33 * (1 - e.alerta)); S.mAl.emissiveIntensity = 0.45; S.hal.position.set(R + 0.2, Y[ERR], 0.9); S.hal.material.opacity = 0.4 * e.alerta;
  cam.fov = e.fov; cam.updateProjectionMatrix(); cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
