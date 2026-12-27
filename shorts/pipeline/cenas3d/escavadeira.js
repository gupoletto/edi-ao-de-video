// Escavadeira hidráulica num canteiro: esteiras, casa com cabine, lança dobrada, braço e caçamba; três cilindros
// (lança, braço, caçamba) ligados aos pontos certos. Raio-x do cilindro da lança: óleo âmbar empurra o pistão.
// Bancada de Pascal ao lado (x = -9): cilindro fino e cilindro 4x mais largo ligados por um cano, cheios de óleo.
// Estado: cam, alvo, fov, t, th [lança, braço, caçamba] (rad; lança a partir da horizontal, os outros relativos),
// pedra [x, y, z] (centro da pedra no mundo), raiox 0..1, brilho [lança, braço, caçamba] 0..1, pascal {p, g}
// (descida do pistão fino e subida do largo, m), setas 0..1.
import * as A from 'http://cena.local/ambiente.js';

const PB = [1.0, 1.95], DOBRA = -0.55, L1 = 3.0, L2 = 2.4, LS = 2.8, Z = 0.35;
const CIL = {   // [ponto A (frame), ponto B (frame), comprimento da camisa, comprimento da haste]
  lanca: ['casa', [1.55, 1.15], 'b1', [1.9, -0.3], 1.55, 0.9, 0.42],
  braco: ['b1', [2.4, 0.45], 'st', [-0.55, 0.32], 1.9, 1.85],
  cacamba: ['st', [0.9, 0.3], 'bk', [-0.22, 0.42], 1.3, 1.2],
};

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.05; camera.far = 2000; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.0;
  const S = {T}; window._S = S;
  A.reiniciar(11);
  A.ceu(T, cena, {sol: [0.5, 0.55, 0.65], neblina: 0xd6e2ec, perto: 150, longe: 800});
  A.nuvens(T, cena, {n: 20, y: [90, 160], x: [-500, 500], z: [-600, -150]});
  A.grama(T, cena, {tam: 2000, cor: 0x7f8f55});
  A.morros(T, cena, {n: 16, dist: 500});
  const terra = new T.Mesh(new T.CircleGeometry(40, 48), new T.MeshStandardMaterial({color: 0x9a7d58, roughness: 1}));
  terra.rotation.x = -Math.PI / 2; terra.position.y = 0.02; cena.add(terra);
  for (let i = 0; i < 14; i++) {   // montes de terra e pedras
    const m = new T.Mesh(new T.SphereGeometry(1 + A.aleat() * 1.5, 14, 10), new T.MeshStandardMaterial({color: 0x8a6e4c, roughness: 1}));
    const a = A.aleat() * Math.PI * 2, d = 14 + A.aleat() * 14; m.scale.y = 0.45; m.position.set(Math.cos(a) * d, 0, Math.sin(a) * d - 6); cena.add(m);
  }
  const amar = new T.MeshStandardMaterial({color: 0xf2b322, metalness: 0.25, roughness: 0.5});
  const preto = new T.MeshStandardMaterial({color: 0x22252a, metalness: 0.4, roughness: 0.6});
  const aco = new T.MeshStandardMaterial({color: 0xf0f3f6, metalness: 0.45, roughness: 0.25});
  // esteiras
  for (const z of [-1.15, 1.15]) {
    const e = new T.Mesh(new T.BoxGeometry(4.4, 0.85, 0.65), preto); e.position.set(0, 0.45, z); cena.add(e);
    for (const x of [-2.2, 2.2]) { const c = new T.Mesh(new T.CylinderGeometry(0.43, 0.43, 0.66, 20), preto); c.rotation.x = Math.PI / 2; c.position.set(x, 0.45, z); cena.add(c); }
    for (let k = 0; k < 5; k++) { const rr = new T.Mesh(new T.CylinderGeometry(0.17, 0.17, 0.7, 12), aco); rr.rotation.x = Math.PI / 2; rr.position.set(-1.4 + k * 0.7, 0.25, z); cena.add(rr); }
  }
  // casa
  S.casa = new T.Group(); cena.add(S.casa);
  const giro = new T.Mesh(new T.CylinderGeometry(1.0, 1.0, 0.3, 24), preto); giro.position.y = 1.0; S.casa.add(giro);
  const casa = new T.Mesh(new T.BoxGeometry(3.0, 1.05, 2.5), amar); casa.position.set(-0.6, 1.65, 0); S.casa.add(casa);
  const contra = new T.Mesh(new T.BoxGeometry(0.6, 1.0, 2.5), new T.MeshStandardMaterial({color: 0x3a3d44, metalness: 0.4, roughness: 0.5})); contra.position.set(-2.25, 1.62, 0); S.casa.add(contra);
  const cab = new T.Mesh(new T.BoxGeometry(1.15, 1.35, 0.95), amar); cab.position.set(0.25, 2.8, -0.72); S.casa.add(cab);
  const vid = new T.Mesh(new T.BoxGeometry(1.0, 1.0, 0.97), new T.MeshStandardMaterial({color: 0x2f4f6a, roughness: 0.1, metalness: 0.3})); vid.position.set(0.3, 2.9, -0.72); S.casa.add(vid);
  const esc = new T.Mesh(new T.CylinderGeometry(0.08, 0.08, 0.8, 10), preto); esc.position.set(-1.6, 2.5, 0.8); S.casa.add(esc);
  // lança (2 partes), braço, caçamba
  const caixa = (comp, alt, larg, mat, x0) => { const m = new T.Mesh(new T.BoxGeometry(comp, alt, larg), mat); m.position.x = x0 + comp / 2; return m; };
  S.b1 = new T.Group(); S.b1.position.set(PB[0], PB[1], Z); S.casa.add(S.b1);
  S.b1.add(caixa(L1 + 0.2, 0.5, 0.5, amar, -0.2));
  S.b2 = new T.Group(); S.b2.position.x = L1; S.b2.rotation.z = DOBRA; S.b1.add(S.b2);
  S.b2.add(caixa(L2 + 0.15, 0.45, 0.48, amar, -0.15));
  S.st = new T.Group(); S.st.position.x = L2; S.b2.add(S.st);
  S.st.add(caixa(LS + 0.65, 0.38, 0.42, amar, -0.65));
  S.bk = new T.Group(); S.bk.position.x = LS; S.st.add(S.bk);
  const cac = new T.Group(); S.bk.add(cac);
  const fundo = new T.Mesh(new T.BoxGeometry(1.05, 0.08, 1.2), preto); fundo.position.set(0.5, -0.55, 0); fundo.rotation.z = 0.25; cac.add(fundo);
  const costas = new T.Mesh(new T.BoxGeometry(0.08, 0.85, 1.2), preto); costas.position.set(0.02, -0.2, 0); cac.add(costas);
  const topo = new T.Mesh(new T.BoxGeometry(0.5, 0.08, 1.2), preto); topo.position.set(0.22, 0.2, 0); topo.rotation.z = -0.4; cac.add(topo);
  for (const zz of [-0.6, 0.6]) { const ld = new T.Mesh(new T.BoxGeometry(1.0, 0.85, 0.06), preto); ld.position.set(0.45, -0.25, zz); cac.add(ld); }
  for (let k = 0; k < 5; k++) { const d = new T.Mesh(new T.ConeGeometry(0.06, 0.25, 8), aco); d.rotation.z = -Math.PI / 2 + 0.25; d.position.set(1.08, -0.42, -0.48 + k * 0.24); cac.add(d); }
  // cilindros
  S.oleoMat = new T.MeshStandardMaterial({color: 0xffa21f, emissive: 0xff8a00, emissiveIntensity: 1.0, transparent: true, opacity: 0.95});
  S.cil = {};
  for (const [nome, def] of Object.entries(CIL)) {
    const mat = new T.MeshStandardMaterial({color: 0x30343a, metalness: 0.5, roughness: 0.4, transparent: true, opacity: 1, emissive: 0x2a9bff, emissiveIntensity: 0});
    const camisa = new T.Mesh(new T.CylinderGeometry(0.13, 0.13, 1, 18), mat); cena.add(camisa);
    const haste = new T.Mesh(new T.CylinderGeometry(0.06, 0.06, 1, 12), aco); cena.add(haste);
    const oleo = new T.Mesh(new T.CylinderGeometry(0.115, 0.115, 1, 16), S.oleoMat); cena.add(oleo);
    const pistao = new T.Mesh(new T.CylinderGeometry(0.115, 0.115, 0.06, 16), new T.MeshStandardMaterial({color: 0x9aa0a8, metalness: 0.7, roughness: 0.3})); cena.add(pistao);
    S.cil[nome] = {def, mat, camisa, haste, oleo, pistao};
  }
  const pinoL = new T.Mesh(new T.CylinderGeometry(0.07, 0.07, 0.5, 10), aco); pinoL.rotation.x = Math.PI / 2; pinoL.position.set(1.9, -0.3, 0.25); S.b1.add(pinoL);
  // pedra
  S.pedra = new T.Mesh(new T.DodecahedronGeometry(0.5, 1), new T.MeshStandardMaterial({color: 0x7d7a74, roughness: 0.95, flatShading: true}));
  S.pedra.scale.set(1.1, 0.85, 1.0); cena.add(S.pedra);
  // bancada de Pascal
  const P = new T.Group(); P.position.set(-9, 0, 0); cena.add(P); S.P = P;
  const vidro = new T.MeshStandardMaterial({color: 0xcfe6ff, roughness: 0.05, transparent: true, opacity: 0.28, depthWrite: false, side: T.DoubleSide});
  const base = new T.Mesh(new T.BoxGeometry(3.4, 0.25, 1.4), new T.MeshStandardMaterial({color: 0x51565e, metalness: 0.4, roughness: 0.6})); base.position.y = 0.12; P.add(base);
  S.pc = [[-1.1, 0.18], [0.75, 0.72]].map(([x, rr]) => {
    const tubo = new T.Mesh(new T.CylinderGeometry(rr, rr, 1.8, 32, 1, true), vidro); tubo.position.set(x, 1.25, 0); P.add(tubo);
    const ol = new T.Mesh(new T.CylinderGeometry(rr * 0.97, rr * 0.97, 1, 32), S.oleoMat); P.add(ol);
    const pist = new T.Mesh(new T.CylinderGeometry(rr * 0.97, rr * 0.97, 0.12, 32), new T.MeshStandardMaterial({color: 0x9aa0a8, metalness: 0.7, roughness: 0.3})); P.add(pist);
    return {x, rr, ol, pist};
  });
  const cano = new T.Mesh(new T.BoxGeometry(1.9, 0.22, 0.22), S.oleoMat); cano.position.set(-0.15, 0.38, 0); P.add(cano);
  S.haste = new T.Mesh(new T.CylinderGeometry(0.05, 0.05, 1.2, 10), aco); P.add(S.haste);
  S.bloco = new T.Mesh(new T.BoxGeometry(1.2, 0.8, 1.0), new T.MeshStandardMaterial({color: 0x3b5f8f, metalness: 0.4, roughness: 0.5})); P.add(S.bloco);
  const seta = (cor, raio, comp) => { const g = new T.Group(), m = new T.MeshBasicMaterial({color: cor});
    const h = new T.Mesh(new T.CylinderGeometry(raio, raio, comp, 12), m); h.position.y = comp / 2; g.add(h);
    const p = new T.Mesh(new T.ConeGeometry(raio * 2.4, raio * 4, 16), m); p.position.y = comp + raio * 2; g.add(p); return g; };
  S.setaP = seta(0xff4a3a, 0.04, 0.5); S.setaP.rotation.z = Math.PI; P.add(S.setaP);
  S.setaG = seta(0x47d16a, 0.16, 0.9); P.add(S.setaG);
  window._cam = camera;
};

function mundo(S, quadro, p) {
  const o = quadro === 'casa' ? S.casa : S[quadro];
  return o.localToWorld(new S.T.Vector3(p[0], p[1], quadro === 'casa' ? Z : 0));
}

function entre(S, m, a, b, raio) {
  const T = S.T, d = b.clone().sub(a), l = d.length();
  m.position.copy(a.clone().add(b).multiplyScalar(0.5)); m.scale.set(1, Math.max(0.001, l), 1);
  m.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), d.normalize());
}

window.posar = (e) => {
  const S = window._S, cam = window._cam, T = S.T;
  S.b1.rotation.z = e.th[0]; S.st.rotation.z = e.th[1]; S.bk.rotation.z = e.th[2];
  S.casa.updateMatrixWorld(true);
  const nomes = ['lanca', 'braco', 'cacamba'];
  nomes.forEach((nome, k) => {
    const c = S.cil[nome], [qa, pa, qb, pb, lc, lh] = c.def;
    const dz = c.def[6] || 0, A = mundo(S, qa, pa), B = mundo(S, qb, pb);
    A.z += dz; B.z += dz;
    const dir = B.clone().sub(A).normalize();
    const P = B.clone().sub(dir.clone().multiplyScalar(lh));    // pistão
    entre(S, c.camisa, A, A.clone().add(dir.clone().multiplyScalar(lc)));
    entre(S, c.haste, P, B);
    entre(S, c.oleo, A.clone().add(dir.clone().multiplyScalar(0.03)), P);
    c.pistao.position.copy(P); c.pistao.quaternion.copy(c.haste.quaternion);
    const rx = k === 0 ? e.raiox : 0;
    c.mat.opacity = 1 - 0.86 * rx; c.mat.depthWrite = rx < 0.05;
    c.oleo.visible = rx > 0.05; c.pistao.visible = rx > 0.05;
    c.mat.emissiveIntensity = 0.9 * e.brilho[k];
  });
  S.pedra.position.set(...e.pedra);
  // Pascal
  const [pf, pg] = S.pc, yf = 1.85 - e.pascal.p, yg = 0.95 + e.pascal.g;
  entre(S, pf.ol, new T.Vector3(pf.x, 0.3, 0), new T.Vector3(pf.x, yf, 0));
  entre(S, pg.ol, new T.Vector3(pg.x, 0.3, 0), new T.Vector3(pg.x, yg, 0));
  pf.pist.position.set(pf.x, yf + 0.06, 0); pg.pist.position.set(pg.x, yg + 0.06, 0);
  S.haste.position.set(pf.x, yf + 0.7, 0);
  S.bloco.position.set(pg.x, yg + 0.52, 0);
  S.setaP.visible = S.setaG.visible = e.setas > 0.02;
  S.setaP.position.set(pf.x, yf + 1.95, 0); S.setaP.scale.setScalar(Math.max(0.02, e.setas));
  S.setaG.position.set(pg.x, yg + 1.0, 0); S.setaG.scale.setScalar(Math.max(0.02, e.setas));
  cam.fov = e.fov; cam.updateProjectionMatrix();
  cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
