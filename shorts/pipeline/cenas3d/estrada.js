// Construção de estrada em corte (1 unidade = 1 m). A estrada corre ao longo de x e termina num corte em x = 20, onde
// as camadas aparecem: solo compactado (fundo da vala, y = -1), sub-base de pedra grossa, base de brita e asfalto com
// abaulamento (para a chuva escorrer para os lados). Na frente do corte há um buraco de obra (x 20..34).
// Estado: cam, alvo, fov, t, p (4 frentes 0..1: sub-base, base, binder, capa), rolo {x, y, on, vib}, vibro (0..1),
// pav {x, on}, vapor 0..1, chuva 0..1, carro {x, on}.
import * as A from 'http://cena.local/ambiente.js';

const XF = 20, XI = 0;            // frente final do corte; onde as camadas começam a ser lançadas
const CAM = [[-1.0, -0.55, 0x8a6a4a, 1.0], [-0.55, -0.25, 0x9a9690, 0.9], [-0.25, -0.10, 0x2e3034, 0.9]];

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.1; camera.far = 2000; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.05;
  A.reiniciar(7);
  A.ceu(T, cena, {sol: [0.6, 0.45, 0.65]});
  A.nuvens(T, cena, {n: 16, z: [-500, 500], x: [-500, -100]});
  A.morros(T, cena, {n: 12, dist: 420});
  const S = {T};
  const terra = new T.MeshStandardMaterial({color: 0x7a5a3c, roughness: 1});
  const terraEsc = new T.MeshStandardMaterial({color: 0x5e4430, roughness: 1});
  const caixa = (x0, x1, y0, y1, z0, z1, mat) => {
    const m = new T.Mesh(new T.BoxGeometry(x1 - x0, y1 - y0, z1 - z0), mat);
    m.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); cena.add(m); return m;
  };
  // grama dos lados (com terra embaixo) e depois do buraco de obra
  const g1 = A.grama(T, cena, {tam: 1200, y: 0}); g1.position.z = -605;
  const g2 = A.grama(T, cena, {tam: 1200, y: 0}); g2.position.z = 605;
  const g3 = new T.Mesh(new T.PlaneGeometry(600, 10), new T.MeshStandardMaterial({color: 0x5f8f3a, roughness: 1}));
  g3.rotation.x = -Math.PI / 2; g3.position.set(34 + 300, 0, 0); cena.add(g3);
  caixa(-300, 60, -4, -0.01, -30, -5, terra);
  caixa(-300, 60, -4, -0.01, 5, 30, terra);
  caixa(34, 60, -4, -0.01, -5, 5, terra);
  caixa(-300, 34, -4, -1.6, -5, 5, terraEsc);             // fundo do buraco (x > 20) e terra sob a estrada
  caixa(-300, XF, -1.6, -1.0, -5, 5, terra);               // subleito (solo compactado)
  // camadas: caixas com comprimento variável (frente avança de XI até XF)
  S.camadas = CAM.map(([y0, y1, cor, rough]) => {
    const m = new T.Mesh(new T.BoxGeometry(1, y1 - y0, 10), new T.MeshStandardMaterial({color: cor, roughness: rough}));
    m.position.y = (y0 + y1) / 2; cena.add(m); return m;
  });
  // pedras aparentes na face do corte (sub-base grossa, base fina)
  const pedra = new T.IcosahedronGeometry(1, 0);
  const matP = [new T.MeshStandardMaterial({color: 0x9b8a78, roughness: 0.9, flatShading: true}), new T.MeshStandardMaterial({color: 0xb5b1aa, roughness: 0.9, flatShading: true})];
  S.pedras = [[], []];
  for (let k = 0; k < 2; k++) {
    const [y0, y1] = CAM[k];
    const n = k === 0 ? 140 : 260, tam = k === 0 ? 0.11 : 0.05;
    for (let i = 0; i < n; i++) {
      const m = new T.Mesh(pedra, matP[k]);
      m.scale.setScalar(tam * (0.7 + A.aleat() * 0.6));
      m.position.set(XF + 0.02 - A.aleat() * 0.05, y0 + tam + A.aleat() * (y1 - y0 - 2 * tam), -4.9 + A.aleat() * 9.8);
      m.rotation.set(A.aleat() * 3, A.aleat() * 3, 0);
      cena.add(m); S.pedras[k].push(m);
    }
  }
  // capa de rolamento com abaulamento (perfil em z-y, extrudado ao longo de x)
  const perfil = new T.Shape();
  perfil.moveTo(-5, -0.10); perfil.lineTo(5, -0.10); perfil.lineTo(5, 0.0); perfil.lineTo(0, 0.25); perfil.lineTo(-5, 0.0); perfil.closePath();
  const capaG = new T.ExtrudeGeometry(perfil, {depth: 1, bevelEnabled: false});
  capaG.rotateY(Math.PI / 2);       // extrusão passa a ser ao longo de +x; perfil (x,y) vira (z,y)
  S.capa = new T.Mesh(capaG, new T.MeshStandardMaterial({color: 0x26282c, roughness: 0.85}));
  cena.add(S.capa);
  S.faixas = new T.Group(); cena.add(S.faixas);
  const amarelo = new T.MeshStandardMaterial({color: 0xf2c230, roughness: 0.6});
  for (let x = -300; x < XF - 2; x += 8) {
    const f = new T.Mesh(new T.BoxGeometry(4, 0.02, 0.18), amarelo); f.position.set(x, 0.255, 0); S.faixas.add(f);
  }
  // rolo compactador (amarelo): tambor na frente (+x), rodas atrás
  const amar = new T.MeshStandardMaterial({color: 0xf2b21c, roughness: 0.5});
  const esc = new T.MeshStandardMaterial({color: 0x24262b, roughness: 0.7});
  S.rolo = new T.Group(); cena.add(S.rolo);
  S.tambor = new T.Mesh(new T.CylinderGeometry(0.75, 0.75, 2.1, 32), new T.MeshStandardMaterial({color: 0x9aa0a8, metalness: 0.7, roughness: 0.4}));
  S.tambor.rotation.x = Math.PI / 2; S.tambor.position.set(1.3, 0.75, 0); S.rolo.add(S.tambor);
  const quadro = new T.Mesh(new T.BoxGeometry(0.4, 1.0, 2.3), amar); quadro.position.set(1.3, 1.2, 0); S.rolo.add(quadro);
  const corpo = new T.Mesh(new T.BoxGeometry(2.6, 1.2, 1.9), amar); corpo.position.set(-0.8, 1.2, 0); S.rolo.add(corpo);
  const cab = new T.Mesh(new T.BoxGeometry(1.2, 1.1, 1.5), new T.MeshStandardMaterial({color: 0x9fd0ff, roughness: 0.2, transparent: true, opacity: 0.6}));
  cab.position.set(-0.4, 2.35, 0); S.rolo.add(cab);
  const teto = new T.Mesh(new T.BoxGeometry(1.5, 0.12, 1.8), amar); teto.position.set(-0.4, 2.95, 0); S.rolo.add(teto);
  for (const z of [-0.85, 0.85]) {
    const w = new T.Mesh(new T.CylinderGeometry(0.6, 0.6, 0.5, 24), esc); w.rotation.x = Math.PI / 2; w.position.set(-1.4, 0.6, z); S.rolo.add(w);
  }
  // vibroacabadora (pavimentadora) de asfalto: caçamba na frente, mesa atrás
  const lar = new T.MeshStandardMaterial({color: 0xe8701c, roughness: 0.5});
  S.pav = new T.Group(); cena.add(S.pav);
  const pc = new T.Mesh(new T.BoxGeometry(4.0, 1.4, 3.0), lar); pc.position.set(0, 1.2, 0); S.pav.add(pc);
  const hop = new T.Mesh(new T.BoxGeometry(1.6, 0.9, 3.2), esc); hop.position.set(2.6, 1.0, 0); S.pav.add(hop);
  const mesa = new T.Mesh(new T.BoxGeometry(1.0, 0.5, 9.6), lar); mesa.position.set(-2.4, 0.35, 0); S.pav.add(mesa);
  const pcab = new T.Mesh(new T.BoxGeometry(1.4, 1.0, 2.0), new T.MeshStandardMaterial({color: 0x9fd0ff, roughness: 0.2, transparent: true, opacity: 0.6})); pcab.position.set(-0.8, 2.4, 0); S.pav.add(pcab);
  const ptet = new T.Mesh(new T.BoxGeometry(1.8, 0.12, 2.6), lar); ptet.position.set(-0.8, 3.0, 0); S.pav.add(ptet);
  for (const z of [-1.2, 1.2]) {
    const est = new T.Mesh(new T.BoxGeometry(3.6, 0.6, 0.5), esc); est.position.set(0.2, 0.3, z); S.pav.add(est);
  }
  // vapor do asfalto quente
  const nV = 90; S.nV = nV; S.vPos = new Float32Array(nV * 3);
  const vg = new T.BufferGeometry(); vg.setAttribute('position', new T.BufferAttribute(S.vPos, 3));
  S.vapor = new T.Points(vg, new T.PointsMaterial({color: 0xf4f4f4, size: 0.32, transparent: true, opacity: 0.5, depthWrite: false}));
  S.vapor.frustumCulled = false; cena.add(S.vapor);
  // chuva (gotas caindo) + água escorrendo do centro para as bordas
  const nC = 500; S.nC = nC; S.cPos = new Float32Array(nC * 3);
  const cg = new T.BufferGeometry(); cg.setAttribute('position', new T.BufferAttribute(S.cPos, 3));
  S.chuva = new T.Points(cg, new T.PointsMaterial({color: 0xcfe6ff, size: 0.06, transparent: true, opacity: 0.8, depthWrite: false}));
  S.chuva.frustumCulled = false; cena.add(S.chuva);
  const nA = 160; S.nA = nA; S.aPos = new Float32Array(nA * 3);
  const ag = new T.BufferGeometry(); ag.setAttribute('position', new T.BufferAttribute(S.aPos, 3));
  S.agua = new T.Points(ag, new T.PointsMaterial({color: 0x4aa8ff, size: 0.16, transparent: true, opacity: 0.95, depthWrite: false}));
  S.agua.frustumCulled = false; cena.add(S.agua);
  // carro
  S.carro = new T.Group(); cena.add(S.carro);
  const cc = new T.MeshStandardMaterial({color: 0xd23a2a, metalness: 0.4, roughness: 0.35});
  const cb = new T.Mesh(new T.BoxGeometry(4.2, 0.7, 1.8), cc); cb.position.y = 0.6; S.carro.add(cb);
  const ct = new T.Mesh(new T.BoxGeometry(2.2, 0.6, 1.6), new T.MeshStandardMaterial({color: 0x9fd0ff, roughness: 0.2})); ct.position.set(-0.2, 1.2, 0); S.carro.add(ct);
  for (const [x, z] of [[1.3, -0.9], [1.3, 0.9], [-1.3, -0.9], [-1.3, 0.9]]) {
    const w = new T.Mesh(new T.CylinderGeometry(0.36, 0.36, 0.3, 16), esc); w.rotation.x = Math.PI / 2; w.position.set(x, 0.36, z); S.carro.add(w);
  }
  // árvores ao longo da estrada
  for (let x = -260; x < 60; x += 17) {
    for (const s of [-1, 1]) {
      const z = s * ((x < -25 ? 13 : 30) + A.aleat() * 10);
      A.arvore(T, cena, x + A.aleat() * 6, z, {altura: 7 + A.aleat() * 4});
    }
  }
  window._S = S; window._cam = camera;
};

window.posar = (e) => {
  const S = window._S, cam = window._cam;
  const frente = (p) => XI + (XF - XI) * p;
  S.camadas.forEach((m, k) => {
    const h = e.h[k], [y0, y1] = CAM[k], x0 = -300;
    m.visible = h > 0.001;
    m.scale.x = XF - x0; m.position.x = (x0 + XF) / 2;
    m.scale.y = Math.max(0.001, h); m.position.y = y0 + (y1 - y0) * h / 2;
  });
  S.pedras[0].forEach(m => { m.visible = e.h[0] > 0.98; });
  S.pedras[1].forEach(m => { m.visible = e.h[1] > 0.98; });
  const pc = e.p, xc = frente(pc);
  S.capa.visible = pc > 0.001;
  S.capa.scale.x = Math.max(0.01, xc + 300); S.capa.position.x = -300;
  S.faixas.visible = pc > 0.999;
  S.rolo.visible = e.rolo.on;
  S.rolo.position.set(e.rolo.x, e.rolo.y + 0.02 * Math.sin(e.t * 90) * e.rolo.vib, 0);
  S.tambor.rotation.y = -e.rolo.x / 0.75;
  S.pav.visible = e.pav.on;
  S.pav.position.set(e.pav.x, -0.25, 0);
  for (let i = 0; i < S.nV; i++) {
    if (e.vapor < 0.02) { S.vPos[i * 3 + 1] = -999; continue; }
    const u = ((i * 0.618) + e.t * 0.35) % 1;
    S.vPos[i * 3] = e.pav.x - 3 - u * 9 + Math.sin(i) * 0.6;
    S.vPos[i * 3 + 1] = 0.1 + u * 2.4;
    S.vPos[i * 3 + 2] = ((i * 0.37) % 1 - 0.5) * 9 + Math.sin(e.t + i) * 0.3;
  }
  S.vapor.geometry.attributes.position.needsUpdate = true;
  S.vapor.material.opacity = 0.45 * e.vapor;
  for (let i = 0; i < S.nC; i++) {
    if (e.chuva < 0.02) { S.cPos[i * 3 + 1] = -999; continue; }
    const u = ((i * 0.618) + e.t * 1.7) % 1;
    S.cPos[i * 3] = XF - 14 + ((i * 0.377) % 1) * 22;
    S.cPos[i * 3 + 1] = 0.15 + (1 - u) * 9;
    S.cPos[i * 3 + 2] = ((i * 0.731) % 1 - 0.5) * 12;
  }
  S.chuva.geometry.attributes.position.needsUpdate = true;
  S.chuva.material.opacity = 0.8 * e.chuva;
  for (let i = 0; i < S.nA; i++) {
    if (e.chuva < 0.02) { S.aPos[i * 3 + 1] = -999; continue; }
    const u = ((i * 0.618) + e.t * 0.5) % 1, s = i % 2 ? 1 : -1;
    const z = s * (0.2 + u * 5.2);
    S.aPos[i * 3] = XF - 0.3 - ((i * 0.377) % 1) * 14;
    S.aPos[i * 3 + 1] = Math.abs(z) <= 5 ? 0.27 - Math.abs(z) * 0.05 : 0.0 - (Math.abs(z) - 5) * 0.4;
    S.aPos[i * 3 + 2] = z;
  }
  S.agua.geometry.attributes.position.needsUpdate = true;
  S.agua.material.opacity = 0.95 * e.chuva;
  S.carro.visible = e.carro.on;
  S.carro.position.set(e.carro.x, 0.08, -2.2);
  cam.fov = e.fov; cam.updateProjectionMatrix();
  cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
