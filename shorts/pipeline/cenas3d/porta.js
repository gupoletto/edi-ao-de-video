// Avião em cruzeiro acima das nuvens com a porta dianteira em destaque: a pressão da cabine empurra a porta para fora
// (setas), a porta "plug" não sai do batente; depois o mesmo avião parado no pátio, onde a porta recua e abre.
// Estado vindo do Python: cam, alvo, fov, pos [x,y,z], solo (bool: no chão), destaque 0..1 (contorno da porta),
// pressao 0..1 (setas), alavanca (rad), tremor (m), dentro 0..1 (porta recua para dentro), abre 0..1 (gira para fora).
import * as A from 'http://cena.local/ambiente.js';

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.far = 5000; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.05;
  const S = {T};
  A.reiniciar(23);
  S.ceu = A.ceu(T, cena, {sol: [0.6, 0.45, 0.65], neblina: 0xcfe0f2, perto: 500, longe: 2600});
  // camada de nuvens abaixo do avião (cruzeiro em y = 1000) e algumas na altura dele
  A.nuvens(T, cena, {n: 90, y: [930, 965], x: [-1500, 6000], z: [-900, 900], tam: [20, 42]});
  A.nuvens(T, cena, {n: 14, y: [990, 1040], x: [-1500, 6000], z: [-900, -250], tam: [14, 26]});
  // chão (só aparece de verdade na cena do pátio)
  A.grama(T, cena, {tam: 8000, cor: 0x6f9c4a});
  const patio = new T.Mesh(new T.PlaneGeometry(400, 160), new T.MeshStandardMaterial({color: 0x8d9198, roughness: 0.95}));
  patio.rotation.x = -Math.PI / 2; patio.position.set(0, 0.02, 0); cena.add(patio);
  const amarelo = new T.MeshStandardMaterial({color: 0xf2c230, roughness: 0.7});
  for (let x = -60; x < 60; x += 8) {
    const f = new T.Mesh(new T.PlaneGeometry(4, 0.3), amarelo); f.rotation.x = -Math.PI / 2; f.position.set(x, 0.04, 12); cena.add(f);
  }
  const term = new T.Mesh(new T.BoxGeometry(160, 14, 30), new T.MeshStandardMaterial({color: 0xd9dde3, roughness: 0.6}));
  term.position.set(0, 7, -70); cena.add(term);
  const vid = new T.Mesh(new T.BoxGeometry(160, 6, 0.2), new T.MeshStandardMaterial({color: 0x2a3a50, metalness: 0.5, roughness: 0.15}));
  vid.position.set(0, 8, -54.9); cena.add(vid);
  A.morros(T, cena, {n: 22, dist: 900});

  // ---------- avião (corredor único, ~38 m), eixo +x = nariz ----------
  S.av = new T.Group(); cena.add(S.av);
  const casco = new T.MeshStandardMaterial({color: 0xf4f6f8, metalness: 0.3, roughness: 0.35});
  const azul = new T.MeshStandardMaterial({color: 0x1f4fa8, metalness: 0.3, roughness: 0.4});
  const cinza = new T.MeshStandardMaterial({color: 0x9aa3ad, metalness: 0.7, roughness: 0.35});
  const escuro = new T.MeshStandardMaterial({color: 0x1d2026, metalness: 0.3, roughness: 0.7});
  const YC = 4.3, RF = 2.0;
  S.YC = YC; S.RF = RF;
  const fus = new T.Mesh(new T.CylinderGeometry(RF, RF, 28, 48), casco); fus.rotation.z = Math.PI / 2;
  fus.position.set(0, YC, 0); S.av.add(fus);
  const nariz = new T.Mesh(new T.SphereGeometry(RF, 40, 24, 0, Math.PI * 2, 0, Math.PI / 2), casco);
  nariz.scale.set(1, 2.3, 1); nariz.rotation.z = -Math.PI / 2; nariz.position.set(14, YC, 0); S.av.add(nariz);
  const cauda = new T.Mesh(new T.CylinderGeometry(RF, 0.45, 9, 40), casco); cauda.rotation.z = Math.PI / 2;
  cauda.position.set(-18.5, YC + 0.6, 0); S.av.add(cauda);
  const faixa = new T.Mesh(new T.CylinderGeometry(RF + 0.02, RF + 0.02, 27, 40, 1, true, Math.PI * 0.42, Math.PI * 0.16), azul);
  faixa.rotation.z = Math.PI / 2; faixa.position.set(0, YC, 0); S.av.add(faixa);
  const vidros = new T.Mesh(new T.BoxGeometry(1.4, 0.45, 2.6), new T.MeshStandardMaterial({color: 0x1b2533, metalness: 0.4, roughness: 0.1}));
  vidros.position.set(15.4, YC + 1.15, 0); S.av.add(vidros);
  for (let x = -11; x < 9.6; x += 1.1) for (const z of [-1, 1]) {   // janelas (param antes da porta)
    const j = new T.Mesh(new T.BoxGeometry(0.35, 0.45, 0.05), escuro);
    j.position.set(x, YC + 0.7, z * (RF + 0.03)); S.av.add(j);
  }
  for (const z of [-1, 1]) {
    const asa = new T.Mesh(new T.BoxGeometry(5.5, 0.35, 15), casco);
    asa.position.set(-4.5, YC - 1.3, z * 8.8); asa.rotation.y = -z * 0.42; asa.rotation.x = z * 0.07; S.av.add(asa);
    const ponta = new T.Mesh(new T.BoxGeometry(1.2, 2.0, 0.15), azul);
    ponta.position.set(-9.6, YC - 0.2, z * 16.2); ponta.rotation.z = 0.3; S.av.add(ponta);
    const mot = new T.Mesh(new T.CylinderGeometry(1.0, 0.85, 4.2, 28), cinza); mot.rotation.z = Math.PI / 2;
    mot.position.set(1.0, YC - 2.6, z * 5.4); S.av.add(mot);
    const pilone = new T.Mesh(new T.BoxGeometry(3.0, 1.0, 0.3), casco); pilone.position.set(0.2, YC - 1.8, z * 5.4); S.av.add(pilone);
    const estab = new T.Mesh(new T.BoxGeometry(3.0, 0.2, 6.5), casco);
    estab.position.set(-20.5, YC + 0.9, z * 3.5); estab.rotation.y = -z * 0.45; S.av.add(estab);
  }
  const deriva = new T.Mesh(new T.BoxGeometry(4.2, 6.5, 0.3), azul); deriva.position.set(-20.5, YC + 4.6, 0);
  deriva.rotation.z = 0.5; S.av.add(deriva);
  const car = new T.Mesh(new T.SphereGeometry(1, 30, 16), casco); car.scale.set(6.5, 1.3, 2.3);
  car.position.set(-2.5, YC - 1.25, 0); S.av.add(car);
  // trem de pouso (só no chão)
  S.trem = new T.Group(); S.av.add(S.trem);
  const pneu = new T.MeshStandardMaterial({color: 0x15171a, roughness: 0.9});
  for (const [x, z, h, rr] of [[-2.8, 3.6, 2.6, 0.62], [-2.8, -3.6, 2.6, 0.62], [11.5, 0, 2.9, 0.42]]) {
    const p = new T.Mesh(new T.CylinderGeometry(0.18, 0.18, h, 12), cinza); p.position.set(x, YC - 1.5 - h / 2, z); S.trem.add(p);
    for (const dz of [-0.4, 0.4]) {
      const w = new T.Mesh(new T.CylinderGeometry(rr, rr, 0.38, 24), pneu); w.rotation.x = Math.PI / 2;
      w.position.set(x, YC - 1.5 - h - 0.05 + rr * 0.2, z + dz); S.trem.add(w);
    }
  }

  // ---------- porta dianteira esquerda (lado +z), tipo plug, dobradiça na borda da frente ----------
  const XD = 11.0, LD = 1.0, TH0 = -0.45, DTH = 1.0;     // centro em x, largura, faixa angular (altura ~1,9 m)
  S.dob = new T.Group(); S.dob.position.set(XD + LD / 2, YC, RF); S.av.add(S.dob);
  // vão da porta (aparece quando a porta sai do lugar): interior escuro da cabine
  const vao = new T.Mesh(new T.CylinderGeometry(RF + 0.012, RF + 0.012, LD, 24, 1, true, TH0, DTH),
                         new T.MeshStandardMaterial({color: 0x23262e, roughness: 0.9}));
  vao.rotation.z = Math.PI / 2; vao.position.set(XD, YC, 0); S.av.add(vao);
  S.portaMat = new T.MeshStandardMaterial({color: 0xf8f9fb, metalness: 0.35, roughness: 0.3, emissive: 0xffc23a, emissiveIntensity: 0});
  const porta = new T.Mesh(new T.CylinderGeometry(RF + 0.035, RF + 0.035, LD, 24, 1, true, TH0, DTH), S.portaMat);
  porta.rotation.z = Math.PI / 2; porta.position.set(-LD / 2, 0, 0);
  S.portaGrupo = new T.Group(); S.portaGrupo.add(porta); S.dob.add(S.portaGrupo);
  const jan = new T.Mesh(new T.BoxGeometry(0.32, 0.42, 0.05), escuro);
  const yj = RF * Math.sin(0.4), zj = RF * Math.cos(0.4);
  jan.position.set(-LD / 2, yj + 0.0, zj + 0.06); jan.rotation.x = -0.4; S.portaGrupo.add(jan);
  S.alav = new T.Mesh(new T.BoxGeometry(0.42, 0.07, 0.07), new T.MeshStandardMaterial({color: 0xffc23a, emissive: 0xffa000, emissiveIntensity: 0.6}));
  const ya = RF * Math.sin(0.0), za = RF * Math.cos(0.0);
  S.alav.position.set(-LD / 2, ya, za + 0.08); S.portaGrupo.add(S.alav);
  // contorno brilhante do batente
  S.contMat = new T.MeshStandardMaterial({color: 0xffc23a, emissive: 0xffb000, emissiveIntensity: 0, transparent: true, opacity: 0});
  const ret = (w, h, x, th) => {
    const m = new T.Mesh(new T.BoxGeometry(w, h, 0.06), S.contMat);
    m.position.set(x, YC + RF * Math.sin(th), RF * Math.cos(th) + 0.05); m.rotation.x = -th; S.av.add(m);
  };
  for (const th of [TH0, TH0 + DTH]) ret(LD + 0.12, 0.06, XD, th);
  for (let k = 0; k <= 10; k++) {
    const th = TH0 + DTH * k / 10;
    for (const x of [XD - LD / 2 - 0.03, XD + LD / 2 + 0.03]) ret(0.06, 0.2, x, th);
  }
  // setas de pressão (de dentro para fora, normais à porta)
  S.setaMat = new T.MeshStandardMaterial({color: 0x46c8ff, emissive: 0x2aa8ff, emissiveIntensity: 0.9, transparent: true, opacity: 0});
  S.setas = [];
  for (const th of [-0.3, 0.05, 0.4]) for (const dx of [-0.3, 0.0, 0.3]) {
    const g = new T.Group();
    const haste = new T.Mesh(new T.CylinderGeometry(0.04, 0.04, 0.7, 8), S.setaMat); haste.position.y = 0.35; g.add(haste);
    const cab = new T.Mesh(new T.ConeGeometry(0.11, 0.25, 12), S.setaMat); cab.position.y = 0.82; g.add(cab);
    g.position.set(XD + dx, YC + RF * Math.sin(th), RF * Math.cos(th) + 0.05);
    g.rotation.x = Math.PI / 2 - th;   // aponta para fora (normal da fuselagem)
    S.av.add(g); S.setas.push({g, fase: (dx + th) * 3});
  }
  window._S = S; window._cam = camera;
};

window.posar = (e) => {
  const S = window._S, cam = window._cam;
  S.av.position.set(...e.pos);
  S.trem.visible = !!e.solo;
  S.portaMat.emissiveIntensity = 0.35 * e.destaque;
  S.contMat.opacity = e.destaque; S.contMat.emissiveIntensity = 1.4 * e.destaque;
  S.alav.rotation.z = e.alavanca;
  S.portaGrupo.position.set(0, 0, -S.RF - 0.06 * e.dentro + e.tremor);
  S.dob.rotation.y = 1.7 * e.abre;
  S.setas.forEach(({g, fase}) => {
    const p = e.pressao;
    const puls = 1 + 0.18 * Math.sin(e.t * 9 + fase);
    g.scale.set(1, Math.max(0.001, p * puls), 1);
  });
  S.setaMat.opacity = Math.min(1, e.pressao * 1.5);
  cam.fov = e.fov; cam.updateProjectionMatrix();
  cam.position.set(...e.cam); cam.lookAt(...e.alvo);
  S.ceu.ceu.position.set(...e.cam);
};
