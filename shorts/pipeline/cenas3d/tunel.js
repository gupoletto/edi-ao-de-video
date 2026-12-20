// Túnel submerso (método de tubos imersos): o bloco de concreto, fechado nas pontas, flutua até o lugar puxado por
// rebocadores, afunda na vala do fundo do mar ao lado do bloco anterior, a água da junta é bombeada e o próprio mar
// aperta um contra o outro; no fim, carros passando por dentro. O túnel corre ao longo de z.
// Estado vindo do Python: cam, alvo, fov, t, yb (centro do bloco novo em y), zb (centro em z), junta 0..1 (brilho da
// vedação), seta 0..1 (setas de pressão), tampas 0..1 (anteparos visíveis), interior (bool: luzes e carros),
// cabos 0..1, rebocador 0..1.
import * as A from 'http://cena.local/ambiente.js';

const W = 30, HT = 9, LB = 100, FUNDO = -34, LEITO = -25;   // largura, altura e comprimento do bloco; vala e leito

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.far = 3000; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.05;
  const S = {T, cena};
  A.reiniciar(41);
  S.ceu = A.ceu(T, cena, {sol: [0.4, 0.6, 0.7], neblina: 0xcfe0ee, perto: 300, longe: 1800});
  S.fogCeu = cena.fog;
  S.fogMar = new T.Fog(0x0e5577, 25, 420);
  S.fogTunel = new T.Fog(0x15181d, 30, 260);
  // mar: superfície (dos dois lados) e fundo com a vala
  S.mar = new T.Mesh(new T.PlaneGeometry(4000, 4000), new T.MeshStandardMaterial({color: 0x1f6f8f, roughness: 0.15, metalness: 0.1, transparent: true, opacity: 0.6, side: T.DoubleSide}));
  S.mar.rotation.x = -Math.PI / 2; cena.add(S.mar);
  const areia = new T.MeshStandardMaterial({color: 0x9c8a62, roughness: 1});
  const brita = new T.MeshStandardMaterial({color: 0x6f6a62, roughness: 1});
  for (const s of [-1, 1]) {
    const m = new T.Mesh(new T.BoxGeometry(800, 10, 1600), areia);
    m.position.set(s * (W / 2 + 6 + 400), LEITO - 5, 0); cena.add(m);
    const talude = new T.Mesh(new T.BoxGeometry(14, 0.6, 1600), areia);
    talude.position.set(s * (W / 2 + 3), (LEITO + FUNDO) / 2, 0); talude.rotation.z = s * 0.9; cena.add(talude);
  }
  const fundo = new T.Mesh(new T.PlaneGeometry(W + 12, 1600), brita);
  fundo.rotation.x = -Math.PI / 2; fundo.position.set(0, FUNDO, 0); cena.add(fundo);
  // costa ao longe com morros
  const terra = new T.Mesh(new T.BoxGeometry(2000, 30, 600), new T.MeshStandardMaterial({color: 0x6f9a52, roughness: 1}));
  terra.position.set(0, -12, -900); cena.add(terra);
  A.morros(T, cena, {n: 14, dist: 1100});
  // pedras e algas no leito
  const pedra = new T.MeshStandardMaterial({color: 0x7c7467, roughness: 1});
  for (let i = 0; i < 140; i++) {
    const x = (A.aleat() < 0.5 ? -1 : 1) * (W / 2 + 10 + A.aleat() * 120), z = -400 + A.aleat() * 800;
    const p = new T.Mesh(new T.DodecahedronGeometry(0.6 + A.aleat() * 1.6), pedra);
    p.position.set(x, LEITO + 0.3, z); cena.add(p);
  }

  // blocos de concreto ocos (dois tubos de tráfego), anteparos laranja nas pontas
  const conc = new T.MeshStandardMaterial({color: 0xc6c8ca, roughness: 0.85});
  const dentro = new T.MeshStandardMaterial({color: 0xdfe2e6, roughness: 0.7});
  const asf = new T.MeshStandardMaterial({color: 0x34373d, roughness: 0.9});
  const laranja = new T.MeshStandardMaterial({color: 0xff8a1f, metalness: 0.4, roughness: 0.5});
  S.luzMat = new T.MeshStandardMaterial({color: 0xfff1c8, emissive: 0xffe3a0, emissiveIntensity: 0});
  const bloco = (zc) => {
    const g = new T.Group();
    const add = (w, h, d, x, y, mat) => { const m = new T.Mesh(new T.BoxGeometry(w, h, d), mat); m.position.set(x, y, 0); g.add(m); return m; };
    add(W, 1.2, LB, 0, -HT / 2 + 0.6, conc);        // laje de fundo
    add(W, 1.2, LB, 0, HT / 2 - 0.6, conc);         // laje de cima
    add(1.2, HT, LB, -W / 2 + 0.6, 0, conc);        // paredes
    add(1.2, HT, LB, W / 2 - 0.6, 0, conc);
    add(1.0, HT, LB, 0, 0, dentro);                 // parede do meio
    for (const x of [-7.6, 7.6]) {
      add(12.4, 0.05, LB, x, -HT / 2 + 1.23, asf);  // pista
      add(0.6, 0.08, LB, x, HT / 2 - 1.25, S.luzMat); // luminárias
    }
    for (const x of [-W / 2 + 1.25, W / 2 - 1.25, -0.55, 0.55]) add(0.05, HT - 2.4, LB, x, 0, dentro);
    g.tampas = [];
    for (const s of [-1, 1]) {
      const tp = new T.Mesh(new T.BoxGeometry(W, HT, 0.5), laranja); tp.position.set(0, 0, s * (LB / 2 - 0.25)); g.add(tp); g.tampas.push(tp);
    }
    g.position.set(0, FUNDO + HT / 2, zc); cena.add(g); return g;
  };
  S.velhos = [bloco(-50), bloco(-150), bloco(-250)];
  S.velhos.forEach(b => b.tampas[1].visible = false);   // já unidos: só o anteparo da ponta livre aparece
  S.velhos.forEach(b => b.tampas[0].visible = false);
  S.velhos[0].tampas[1].visible = true;                // o último colocado ainda está fechado na ponta
  S.novo = bloco(50);
  // aterro de pedra sobre os blocos antigos
  const aterro = new T.Mesh(new T.BoxGeometry(W + 4, 2.5, 200), brita); aterro.position.set(0, FUNDO + HT + 1.2, -200); cena.add(aterro);
  // vedação (gaxeta) em volta da ponta do bloco novo
  S.junMat = new T.MeshStandardMaterial({color: 0x222222, emissive: 0x33ff88, emissiveIntensity: 0, roughness: 0.6});
  S.jun = new T.Mesh(new T.BoxGeometry(W + 0.6, HT + 0.6, 0.4), S.junMat);
  cena.add(S.jun);
  // setas da pressão da água empurrando o bloco contra o anterior (na ponta livre)
  S.setaMat = new T.MeshStandardMaterial({color: 0x46c8ff, emissive: 0x2aa8ff, emissiveIntensity: 1, transparent: true, opacity: 0});
  S.setas = [];
  for (const x of [-9, 0, 9]) for (const y of [-2, 2]) {
    const g = new T.Group();
    const h = new T.Mesh(new T.CylinderGeometry(0.35, 0.35, 6, 10), S.setaMat); h.position.y = 3; g.add(h);
    const c = new T.Mesh(new T.ConeGeometry(1.0, 2.2, 14), S.setaMat); c.position.y = 7; g.add(c);
    g.rotation.x = -Math.PI / 2;   // aponta para -z
    g.userData = {x, y}; cena.add(g); S.setas.push(g);
  }
  // rebocadores e balsas com cabos
  const casco = new T.MeshStandardMaterial({color: 0xd23a2a, roughness: 0.6});
  const branco = new T.MeshStandardMaterial({color: 0xf2f2f2, roughness: 0.6});
  S.barcos = [];
  for (const [x, z, rot] of [[-11, 0, 0.15], [11, 0, -0.15], [0, 0, 0]]) {
    const g = new T.Group();
    const h = new T.Mesh(new T.BoxGeometry(5, 2.2, 13), casco); h.position.y = 0.4; g.add(h);
    const cab = new T.Mesh(new T.BoxGeometry(3.6, 2.6, 4.5), branco); cab.position.set(0, 2.8, -1.5); g.add(cab);
    g.position.set(x, 0, z); g.rotation.y = rot; cena.add(g); S.barcos.push(g);
  }
  S.balsas = []; S.cabos = [];
  const cinza = new T.MeshStandardMaterial({color: 0x8d949c, metalness: 0.5, roughness: 0.5});
  const caboMat = new T.MeshStandardMaterial({color: 0x222326, roughness: 0.5});
  for (const z of [20, 80]) {
    const b = new T.Mesh(new T.BoxGeometry(W + 8, 2.5, 12), cinza); b.position.set(0, 0.6, z); cena.add(b); S.balsas.push(b);
    for (const x of [-10, 10]) {
      const c = new T.Mesh(new T.CylinderGeometry(0.18, 0.18, 1, 8), caboMat); c.userData = {x, z}; cena.add(c); S.cabos.push(c);
    }
  }
  // carros dentro do túnel (aparecem no plano interno)
  S.carros = [];
  const cores = [0xd23a2a, 0x2a62d2, 0xf0f0f0, 0x222222, 0xf2c230];
  const farol = new T.MeshStandardMaterial({color: 0xff2a2a, emissive: 0xff2020, emissiveIntensity: 2});
  for (let i = 0; i < 12; i++) {
    const g = new T.Group();
    const corpo = new T.Mesh(new T.BoxGeometry(1.9, 1.3, 4.4), new T.MeshStandardMaterial({color: cores[i % 5], metalness: 0.5, roughness: 0.35}));
    corpo.position.y = 0.65; g.add(corpo);
    const teto = new T.Mesh(new T.BoxGeometry(1.7, 0.7, 2.2), new T.MeshStandardMaterial({color: 0x20252c, roughness: 0.2}));
    teto.position.set(0, 1.6, 0.2); g.add(teto);
    for (const x of [-0.65, 0.65]) { const l = new T.Mesh(new T.BoxGeometry(0.4, 0.2, 0.1), farol); l.position.set(x, 0.9, -2.22); g.add(l); }
    g.userData = {faixa: i % 2 ? -10.5 : -4.7, z0: 100 - i * 37, v: 18 + (i % 3) * 3};
    g.rotation.y = Math.PI;   // de costas para a câmera, indo para -z
    cena.add(g); S.carros.push(g);
  }
  S.carroY = FUNDO + 1.23;
  window._S = S; window._cam = camera;
};

window.posar = (e) => {
  const S = window._S, cam = window._cam, T = S.T;
  S.novo.position.set(0, e.yb, e.zb);
  S.novo.tampas.forEach(tp => { tp.visible = e.tampas > 0.5; });
  S.velhos[0].tampas[1].visible = e.tampas > 0.5;
  S.jun.position.set(0, e.yb, e.zb - LB / 2 - 0.2);
  S.junMat.emissiveIntensity = 4 * e.junta;
  S.setas.forEach(g => {
    const k = e.seta, p = 1 + 0.15 * Math.sin(e.t * 9 + g.userData.x);
    g.position.set(g.userData.x, e.yb + g.userData.y, e.zb + LB / 2 + 1 + 11 * (1 - k) + 1.5 * Math.sin(e.t * 6));
    g.scale.setScalar(Math.max(0.001, k * p));
  });
  S.setaMat.opacity = Math.min(1, e.seta * 1.4);
  S.barcos.forEach((b, i) => {
    b.visible = e.rebocador > 0.01;
    b.position.y = 0.2 * Math.sin(e.t * 1.3 + i);
    const pos = [[-11, e.zb - LB / 2 - 26], [11, e.zb - LB / 2 - 34], [0, e.zb + LB / 2 + 14]][i];
    b.position.x = pos[0]; b.position.z = pos[1];
  });
  S.balsas.forEach(b => { b.visible = e.cabos > 0.01; b.position.y = 0.6 + 0.15 * Math.sin(e.t * 1.1); });
  S.cabos.forEach(c => {
    c.visible = e.cabos > 0.01;
    const topo = 0.0, base = e.yb + HT / 2;
    const L = Math.max(0.1, topo - base);
    c.scale.set(1, L, 1); c.position.set(c.userData.x, base + L / 2, c.userData.z - 50 + e.zb);
  });
  S.luzMat.emissiveIntensity = e.interior ? 2.2 : 0.0;
  S.carros.forEach(g => {
    g.visible = !!e.interior;
    const u = g.userData;
    g.position.set(u.faixa, S.carroY, ((u.z0 - e.t * u.v) % 300 + 300) % 300 - 200);
  });
  // ambiente: céu, debaixo d'água ou dentro do túnel
  const sub = e.cam[1] < 0;
  if (e.interior) { S.cena.fog = S.fogTunel; S.cena.background = new T.Color(0x15181d); S.ceu.ceu.visible = false; }
  else if (sub) { S.cena.fog = S.fogMar; S.cena.background = new T.Color(0x0e5577); S.ceu.ceu.visible = false; }
  else { S.cena.fog = S.fogCeu; S.cena.background = null; S.ceu.ceu.visible = true; }
  S.mar.visible = !e.interior;
  cam.fov = e.fov; cam.updateProjectionMatrix();
  cam.position.set(...e.cam); cam.lookAt(...e.alvo);
  S.ceu.ceu.position.set(...e.cam);
};
