// Porta-aviões no mar (1 unidade = 1 m). Navio ao longo de x (proa em +x), convés em y = 20, ilha a boreste (+z).
// Catapulta no lado de bombordo da proa (z = -12, x de 55 a 150). Pista angulada: começa em P0 e segue a direção U
// (9 graus para bombordo); 4 cabos de parada atravessam a pista angulada perto da popa.
// Estado: cam, alvo, fov, t, jato {p:[x,y,z], rumo (rad em torno de y), pitch, gas 0..1, gancho 0..1},
// cabo (-1 = nenhum preso, ou índice do cabo preso ao gancho), vapor 0..1.
import * as A from 'http://cena.local/ambiente.js';

const ANG = 9 * Math.PI / 180;
const U = [Math.cos(ANG), 0, -Math.sin(ANG)], N = [Math.sin(ANG), 0, Math.cos(ANG)];
const P0 = [-150, 20, 14];
const CABOS = [40, 52, 64, 76];
window.PORTA = {U, N, P0, CABOS};

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.5; camera.far = 3000; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.05;
  A.reiniciar(5);
  A.ceu(T, cena, {sol: [0.35, 0.45, -0.8], neblina: 0xc6dcef, perto: 300, longe: 2200});
  A.nuvens(T, cena, {n: 22, y: [120, 220], x: [-900, 900], z: [-900, -300], tam: [20, 40]});
  const S = {T};
  // mar
  const mg = new T.PlaneGeometry(6000, 6000, 160, 160); mg.rotateX(-Math.PI / 2);
  S.marG = mg;
  S.mar = new T.Mesh(mg, new T.MeshStandardMaterial({color: 0x1d5f8a, roughness: 0.35, metalness: 0.15, flatShading: true}));
  cena.add(S.mar);
  // casco + convés
  const cinza = new T.MeshStandardMaterial({color: 0x7d858f, roughness: 0.7});
  const cinzaE = new T.MeshStandardMaterial({color: 0x5d646d, roughness: 0.75});
  const conves = new T.MeshStandardMaterial({color: 0x3c4148, roughness: 0.9});
  const casco = new T.Shape();   // planta do convés (x, z): popa reta, proa afilada, saliência da pista angulada
  casco.moveTo(-160, -20); casco.lineTo(40, -40); casco.lineTo(150, -16); casco.lineTo(160, 0); casco.lineTo(150, 18);
  casco.lineTo(-40, 38); casco.lineTo(-160, 36); casco.closePath();
  const cg = new T.ExtrudeGeometry(casco, {depth: 2, bevelEnabled: false});
  cg.rotateX(Math.PI / 2);   // plano x-y vira x-(-z); extrusão para baixo
  const deck = new T.Mesh(cg, conves); deck.position.y = 20; cena.add(deck);

  const hullS = new T.Shape();
  hullS.moveTo(-150, -16); hullS.lineTo(40, -22); hullS.lineTo(140, -12); hullS.lineTo(158, 0); hullS.lineTo(140, 12);
  hullS.lineTo(-40, 22); hullS.lineTo(-150, 18); hullS.closePath();
  const hg = new T.ExtrudeGeometry(hullS, {depth: 30, bevelEnabled: false}); hg.rotateX(Math.PI / 2);
  const hull = new T.Mesh(hg, cinza); hull.position.y = 18; cena.add(hull);
  // linhas do convés: eixo da pista angulada (branco tracejado), bordas e catapulta
  const branco = new T.MeshStandardMaterial({color: 0xeeeeea, roughness: 0.6});
  const amarelo = new T.MeshStandardMaterial({color: 0xf2c230, roughness: 0.6});
  const faixa = (a, b, larg, mat, y = 20.06) => {
    const dx = b[0] - a[0], dz = b[2] - a[2], L = Math.hypot(dx, dz);
    const m = new T.Mesh(new T.BoxGeometry(L, 0.05, larg), mat);
    m.position.set((a[0] + b[0]) / 2, y, (a[2] + b[2]) / 2); m.rotation.y = -Math.atan2(dz, dx); cena.add(m); return m;
  };
  const em = (s, o = 0) => [P0[0] + U[0] * s + N[0] * o, 20, P0[2] + U[2] * s + N[2] * o];
  for (let s = 0; s < 210; s += 12) faixa(em(s), em(s + 6), 0.8, branco);
  for (const o of [-13, 13]) faixa(em(0, o), em(205, o), 0.5, branco);
  faixa([55, 0, -12], [150, 0, -12], 0.7, cinzaE, 20.05);     // trilho da catapulta
  faixa([50, 0, -11.2], [150, 0, -11.2], 0.25, amarelo);
  faixa([50, 0, -12.8], [150, 0, -12.8], 0.25, amarelo);
  // cabos de parada (retos) + suportes
  S.cabos = [];
  const cabMat = new T.MeshStandardMaterial({color: 0x23262b, metalness: 0.6, roughness: 0.4});
  CABOS.forEach(s => {
    const a = em(s, -15), b = em(s, 15);
    const seg = () => { const m = new T.Mesh(new T.CylinderGeometry(0.12, 0.12, 1, 8), cabMat); cena.add(m); return m; };
    S.cabos.push({a, b, s1: seg(), s2: seg()});
    for (const p of [a, b]) { const sup = new T.Mesh(new T.BoxGeometry(1.2, 0.5, 1.2), amarelo); sup.position.set(p[0], 20.25, p[2]); cena.add(sup); }
  });
  // ilha (boreste, meia-nau)
  const ilha = new T.Group(); ilha.position.set(-5, 20, 30); cena.add(ilha);
  const i1 = new T.Mesh(new T.BoxGeometry(34, 14, 10), cinza); i1.position.y = 7; ilha.add(i1);
  const i2 = new T.Mesh(new T.BoxGeometry(22, 10, 8), cinza); i2.position.set(-2, 19, 0); ilha.add(i2);
  const vid = new T.Mesh(new T.BoxGeometry(22.2, 2, 8.2), new T.MeshStandardMaterial({color: 0x1b2a3a, roughness: 0.2, metalness: 0.5})); vid.position.set(-2, 22, 0); ilha.add(vid);
  const mastro = new T.Mesh(new T.CylinderGeometry(0.6, 0.9, 16, 10), cinzaE); mastro.position.set(-2, 32, 0); ilha.add(mastro);
  const radar = new T.Mesh(new T.BoxGeometry(1, 3, 8), cinzaE); radar.position.set(-2, 36, 0); ilha.add(radar);
  // aviões estacionados (silhuetas) perto da ilha
  S.jatoGeo = (cor) => {
    const g = new T.Group();
    const casca = new T.MeshStandardMaterial({color: cor, roughness: 0.55, metalness: 0.3});
    const fus = new T.Mesh(new T.CylinderGeometry(0.9, 1.1, 13, 16), casca); fus.rotation.z = -Math.PI / 2; g.add(fus);
    const nariz = new T.Mesh(new T.ConeGeometry(0.9, 4, 16), casca); nariz.rotation.z = -Math.PI / 2; nariz.position.x = 8.5; g.add(nariz);
    const cab = new T.Mesh(new T.SphereGeometry(0.85, 16, 10), new T.MeshStandardMaterial({color: 0x2a4a6a, roughness: 0.1, metalness: 0.6}));
    cab.scale.set(2.6, 0.9, 0.8); cab.position.set(4.2, 0.85, 0); g.add(cab);
    const asaS = new T.Shape(); asaS.moveTo(2, 0); asaS.lineTo(-3.5, 6.2); asaS.lineTo(-5.5, 6.2); asaS.lineTo(-4.5, 0); asaS.closePath();
    for (const s of [-1, 1]) {
      const ag = new T.ExtrudeGeometry(asaS, {depth: 0.25, bevelEnabled: false}); ag.rotateX(Math.PI / 2);
      const asa = new T.Mesh(ag, casca); asa.scale.z = s; asa.position.y = -0.1; g.add(asa);
      const est = new T.Mesh(new T.BoxGeometry(2.6, 3.2, 0.2), casca); est.position.set(-5.2, 1.9, s * 1.3); est.rotation.x = s * 0.35; g.add(est);
      const lem = new T.Mesh(new T.ExtrudeGeometry((() => { const q = new T.Shape(); q.moveTo(-4.5, 0); q.lineTo(-7, 3.2); q.lineTo(-7.5, 3.2); q.lineTo(-7, 0); q.closePath(); return q; })(), {depth: 0.2, bevelEnabled: false}), casca);
      lem.rotation.x = Math.PI / 2; lem.scale.z = s; lem.position.y = 0; g.add(lem);
    }
    return g;
  };
  for (let i = 0; i < 5; i++) { const j = S.jatoGeo(0x8a929c); j.position.set(-40 + i * 16, 21.6, 22); j.rotation.y = -2.4; cena.add(j); }
  for (let i = 0; i < 3; i++) { const j = S.jatoGeo(0x8a929c); j.position.set(90 + i * 15, 21.6, 10); j.rotation.y = 2.6; cena.add(j); }
  // o jato principal
  S.jato = new T.Group(); cena.add(S.jato);
  S.jatoCorpo = S.jatoGeo(0xa3abb5); S.jato.add(S.jatoCorpo);
  S.fogoMat = new T.MeshBasicMaterial({color: 0xffa040, transparent: true, opacity: 0.9});
  S.fogo = new T.Mesh(new T.ConeGeometry(0.85, 6, 16, 1, true), S.fogoMat); S.fogo.rotation.z = Math.PI / 2; S.fogo.position.x = -9.5; S.jato.add(S.fogo);
  S.ganchoPiv = new T.Group(); S.ganchoPiv.position.set(-6.2, -0.8, 0); S.jato.add(S.ganchoPiv);
  const gancho = new T.Mesh(new T.BoxGeometry(3.2, 0.18, 0.18), amarelo); gancho.position.x = -1.6; S.ganchoPiv.add(gancho);
  // vapor da catapulta
  const nV = 120; S.nV = nV; S.vPos = new Float32Array(nV * 3);
  const vg = new T.BufferGeometry(); vg.setAttribute('position', new T.BufferAttribute(S.vPos, 3));
  S.vapor = new T.Points(vg, new T.PointsMaterial({color: 0xffffff, size: 1.3, transparent: true, opacity: 0.6, depthWrite: false}));
  S.vapor.frustumCulled = false; cena.add(S.vapor);
  window._S = S; window._cam = camera;
};

window.posar = (e) => {
  const S = window._S, cam = window._cam;
  // ondas do mar
  const p = S.marG.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i);
    p.setY(i, 0.9 * Math.sin(x * 0.02 + e.t * 0.9) + 0.6 * Math.cos(z * 0.027 - e.t * 0.7));
  }
  p.needsUpdate = true; S.marG.computeVertexNormals();
  const j = e.jato;
  S.jato.position.set(...j.p);
  S.jato.rotation.set(0, j.rumo, j.pitch, 'YXZ');
  S.fogo.visible = j.gas > 0.05;
  S.fogo.scale.set(1, 0.4 + j.gas, 1); S.fogo.position.x = -7 - 3 * (0.4 + j.gas) * 0.5;
  S.fogoMat.opacity = 0.35 + 0.55 * j.gas;
  S.ganchoPiv.rotation.z = 0.15 + 0.45 * j.gancho;
  // ponta do gancho em coordenadas do mundo
  S.jato.updateMatrixWorld(true);
  const ponta = new S.T.Vector3(-3.2, 0, 0); S.ganchoPiv.children[0].localToWorld(ponta.set(-1.6, 0, 0));
  S.cabos.forEach((c, k) => {
    const meio = (k === e.cabo) ? [ponta.x, 20.15, ponta.z] : [(c.a[0] + c.b[0]) / 2, 20.15, (c.a[2] + c.b[2]) / 2];
    const liga = (m, a, b) => {
      const v = new S.T.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
      m.scale.y = v.length(); m.position.set((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2);
      m.quaternion.setFromUnitVectors(new S.T.Vector3(0, 1, 0), v.normalize());
    };
    liga(c.s1, [c.a[0], 20.15, c.a[2]], meio); liga(c.s2, meio, [c.b[0], 20.15, c.b[2]]);
  });
  for (let i = 0; i < S.nV; i++) {
    if (e.vapor < 0.02) { S.vPos[i * 3 + 1] = -999; continue; }
    const u = ((i * 0.618) + e.t * 0.4) % 1;
    S.vPos[i * 3] = 55 + ((i * 0.377) % 1) * 95;
    S.vPos[i * 3 + 1] = 20.3 + u * 7;
    S.vPos[i * 3 + 2] = -12 + Math.sin(i * 1.7) * (1 + u * 4);
  }
  S.vapor.geometry.attributes.position.needsUpdate = true;
  S.vapor.material.opacity = 0.55 * e.vapor;
  cam.fov = e.fov; cam.updateProjectionMatrix();
  cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
