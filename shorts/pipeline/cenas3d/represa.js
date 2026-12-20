// Como se constrói uma represa: túnel de desvio pela montanha (visão de raio X), duas ensecadeiras de terra fecham o
// rio e o leito seca, a barragem sobe em camadas, o túnel é tampado e o vale vira lago. Rio ao longo de x (corre para
// +x); vale em V entre duas encostas.
// Estado: cam, alvo, fov, t, raiox 0..1, fluxo 0..1 (água no túnel), ensec 0..1, meio (nível do trecho do meio),
// barragem 0..1, tampa 0..1, lago (nível a montante).
import * as A from 'http://cena.local/ambiente.js';

const ANG = 0.75, VALE = 20;   // inclinação das encostas (rad) e meia-largura do fundo do vale

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.far = 4000; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.05;
  const S = {T};
  A.reiniciar(53);
  S.ceu = A.ceu(T, cena, {sol: [0.3, 0.6, 0.75], neblina: 0xd2e2ee, perto: 500, longe: 2600});
  // encostas
  S.encMats = [];
  for (const s of [-1, 1]) {
    const mat = new T.MeshStandardMaterial({color: 0x7f8f5a, roughness: 1, transparent: true, opacity: 1});
    S.encMats.push(mat);
    const m = new T.Mesh(new T.BoxGeometry(3000, 20, 400), mat);
    m.rotation.x = -s * ANG;
    m.position.set(0, 200 * Math.sin(ANG) - 10 * Math.cos(ANG), s * (VALE + 200 * Math.cos(ANG)) + s * 10 * Math.sin(ANG));
    cena.add(m);
    for (let i = 0; i < 60; i++) {   // árvores na encosta
      const x = -900 + A.aleat() * 1800, d = 30 + A.aleat() * 200;
      const y = d * Math.tan(ANG);
      if (y > 260) continue;
      const g = new T.Group(); A.arvore(T, g, 0, 0, {altura: 7 + A.aleat() * 5, copa: 3 + A.aleat() * 2});
      g.position.set(x, y, s * (VALE + d)); cena.add(g);
    }
  }
  S.esq = S.encMats[0];
  const leito = new T.Mesh(new T.PlaneGeometry(3000, VALE * 2 + 6), new T.MeshStandardMaterial({color: 0x8a7a5c, roughness: 1}));
  leito.rotation.x = -Math.PI / 2; cena.add(leito);
  A.morros(T, cena, {n: 16, dist: 1400});
  // água: montante (vira lago), meio (seca), jusante
  const agua = () => new T.MeshStandardMaterial({color: 0x2f6f8f, roughness: 0.12, metalness: 0.15, transparent: true, opacity: 0.9});
  S.montante = new T.Mesh(new T.PlaneGeometry(1500, 600), agua()); S.montante.rotation.x = -Math.PI / 2; S.montante.position.set(-750 - 52, 1, 0); cena.add(S.montante);
  S.lagoMeio = new T.Mesh(new T.PlaneGeometry(50, 600), agua()); S.lagoMeio.rotation.x = -Math.PI / 2; S.lagoMeio.position.set(-27, 1, 0); cena.add(S.lagoMeio);
  S.meio = new T.Mesh(new T.PlaneGeometry(100, VALE * 2 + 6), agua()); S.meio.rotation.x = -Math.PI / 2; cena.add(S.meio);
  S.jusante = new T.Mesh(new T.PlaneGeometry(1500, VALE * 2 + 6), agua()); S.jusante.rotation.x = -Math.PI / 2; S.jusante.position.set(800, 1, 0); cena.add(S.jusante);
  // túnel de desvio dentro da encosta esquerda (z < 0)
  const ZT = -45, YT = 9;
  S.tunel = new T.Mesh(new T.CylinderGeometry(5, 5, 170, 24, 1, true), new T.MeshStandardMaterial({color: 0x3a4250, roughness: 0.8, side: T.DoubleSide, transparent: true, opacity: 0, depthWrite: false}));
  S.tunel.rotation.z = Math.PI / 2; S.tunel.position.set(0, YT, ZT); cena.add(S.tunel);
  S.bocas = [];
  for (const x of [-85, 85]) {
    const b = new T.Mesh(new T.CircleGeometry(6.5, 24), new T.MeshStandardMaterial({color: 0x111317}));
    b.rotation.y = x < 0 ? -Math.PI / 2 : Math.PI / 2; b.position.set(x, YT, ZT); cena.add(b); S.bocas.push(b);
  }
  S.tampa = new T.Mesh(new T.CircleGeometry(6.6, 24), new T.MeshStandardMaterial({color: 0x9aa0a6, roughness: 0.8}));
  S.tampa.rotation.y = -Math.PI / 2; S.tampa.position.set(-85.2, YT, ZT); cena.add(S.tampa);
  const nP = 300; S.nP = nP; S.pPos = new Float32Array(nP * 3);
  const pg = new T.BufferGeometry(); pg.setAttribute('position', new T.BufferAttribute(S.pPos, 3));
  S.part = new T.Points(pg, new T.PointsMaterial({color: 0x9fe4ff, size: 2.6, transparent: true, opacity: 0.9, depthWrite: false}));
  S.part.frustumCulled = false; cena.add(S.part);
  S.pIni = []; for (let i = 0; i < nP; i++) S.pIni.push([A.aleat(), A.aleat(), A.aleat()]);
  S.ZT = ZT; S.YT = YT;
  // ensecadeiras de terra
  const terra = new T.MeshStandardMaterial({color: 0x8a6a45, roughness: 1});
  S.ensec = [];
  for (const x of [-52, 52]) {
    const m = new T.Mesh(new T.BoxGeometry(10, 9, VALE * 2 + 30), terra); m.position.set(x, 4.5, 0); cena.add(m); S.ensec.push(m);
  }
  // barragem em camadas (trapézio no corte, V no vale)
  const conc = new T.MeshStandardMaterial({color: 0xcfd1d3, roughness: 0.85});
  const conc2 = new T.MeshStandardMaterial({color: 0xbfc2c5, roughness: 0.85});
  S.camadas = [];
  const NC = 14, HC = 5;
  for (let i = 0; i < NC; i++) {
    const y0 = i * HC, larg = VALE * 2 + 2 * (y0 + HC) / Math.tan(ANG) + 8;
    const esp = 26 - 18 * (i / (NC - 1));
    const m = new T.Mesh(new T.BoxGeometry(esp, HC, larg), i % 2 ? conc : conc2);
    m.position.set(-esp / 2 + 6, y0 + HC / 2, 0); cena.add(m); S.camadas.push(m);
  }
  S.NC = NC; S.HC = HC;
  window._S = S; window._cam = camera;
};

window.posar = (e) => {
  const S = window._S, cam = window._cam;
  S.esq.opacity = 1 - 0.6 * e.raiox; S.esq.depthWrite = e.raiox < 0.05;
  S.tunel.material.opacity = 0.5 * e.raiox;
  S.tampa.visible = e.tampa > 0.5;
  const F = S.pPos;
  for (let i = 0; i < S.nP; i++) {
    const [a, b, c] = S.pIni[i];
    if (e.fluxo < 0.05) { F[i * 3 + 1] = -999; continue; }
    const u = (a + e.t * 0.35) % 1;
    F[i * 3] = -85 + 170 * u;
    F[i * 3 + 1] = S.YT - 3 + 4 * b;
    F[i * 3 + 2] = S.ZT + (c - 0.5) * 6;
  }
  S.part.geometry.attributes.position.needsUpdate = true;
  S.part.material.opacity = 0.9 * Math.min(1, e.fluxo) * Math.max(0.15, e.raiox);
  S.ensec.forEach(m => { m.scale.y = Math.max(0.01, e.ensec); m.position.y = 4.5 * e.ensec; m.visible = e.ensec > 0.01; });
  S.meio.position.set(0, e.meio, 0); S.meio.visible = e.meio > -0.4;
  S.montante.position.y = e.lago;
  S.lagoMeio.position.y = e.lago; S.lagoMeio.visible = e.lago > 8;
  const n = e.barragem * S.NC;
  S.camadas.forEach((m, i) => {
    const k = Math.min(1, Math.max(0, n - i));
    m.visible = k > 0;
    m.scale.y = Math.max(0.01, k); m.position.y = i * S.HC + S.HC * k / 2;
  });
  cam.fov = e.fov; cam.updateProjectionMatrix();
  cam.position.set(...e.cam); cam.lookAt(...e.alvo);
  S.ceu.ceu.position.set(...e.cam);
};
