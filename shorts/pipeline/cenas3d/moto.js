// Contra-esterço: moto numa praça de asfalto com cones (referência de velocidade). O Python integra a trajetória: posição
// (x, z), rumo (rad, 0 = andando para -z), inclinação (rad, + = deita para a direita), esterço (rad, + = roda para a
// direita) e giro das rodas. Piloto simplificado (capacete, tronco, braços até o guidão).
// Estado: cam, alvo, fov, t, moto {x, z, rumo, inc, est, roda}, seta 0..1 (empurrão na manopla direita),
// setaInc 0..1 (seta curva da inclinação), rastro 0..1.
import * as A from 'http://cena.local/ambiente.js';

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.05; camera.far = 2500; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.05;
  A.reiniciar(4);
  A.ceu(T, cena, {sol: [0.4, 0.55, 0.7]});
  A.nuvens(T, cena, {n: 18});
  A.morros(T, cena, {n: 14, dist: 520});
  A.grama(T, cena, {tam: 1600, y: -0.02});
  const S = {T};
  const asf = new T.Mesh(new T.CircleGeometry(260, 64), new T.MeshStandardMaterial({color: 0x3a3d44, roughness: 0.9}));
  asf.rotation.x = -Math.PI / 2; cena.add(asf);
  const cone = new T.ConeGeometry(0.25, 0.7, 14), coneM = new T.MeshStandardMaterial({color: 0xff6a1a, roughness: 0.6});
  const faixaM = new T.MeshStandardMaterial({color: 0xf2f2ea});
  for (let x = -240; x <= 240; x += 16) for (let z = -240; z <= 240; z += 16) {
    if (x * x + z * z > 250 * 250) continue;
    const c = new T.Mesh(cone, coneM); c.position.set(x + 5, 0.35, z + 3); cena.add(c);
    const b = new T.Mesh(new T.CylinderGeometry(0.06, 0.06, 0.12, 8), faixaM); b.position.set(x + 5, 0.36, z + 3); cena.add(b);
  }
  for (let k = 0; k < 40; k++) { const l = new T.Mesh(new T.PlaneGeometry(0.2, 4), faixaM); l.rotation.x = -Math.PI / 2; l.position.set(-1.8, 0.01, 20 - k * 10); cena.add(l); }
  // moto: grupo de rumo -> grupo de inclinação (gira no eixo da frente, local z)
  S.rumo = new T.Group(); cena.add(S.rumo);
  S.inc = new T.Group(); S.rumo.add(S.inc);
  const verm = new T.MeshStandardMaterial({color: 0xd2262a, metalness: 0.4, roughness: 0.35});
  const preto = new T.MeshStandardMaterial({color: 0x1b1d22, roughness: 0.7});
  const cromo = new T.MeshStandardMaterial({color: 0xc8ccd2, metalness: 0.9, roughness: 0.25});
  const roda = () => {
    const g = new T.Group();
    const pneu = new T.Mesh(new T.TorusGeometry(0.33, 0.11, 14, 32), preto); pneu.rotation.y = Math.PI / 2; g.add(pneu);
    const aro = new T.Mesh(new T.TorusGeometry(0.25, 0.025, 8, 32), cromo); aro.rotation.y = Math.PI / 2; g.add(aro);
    for (let i = 0; i < 6; i++) { const r2 = new T.Mesh(new T.BoxGeometry(0.03, 0.5, 0.05), cromo); r2.rotation.x = i / 6 * Math.PI; g.add(r2); }
    return g;
  };
  S.rodaT = roda(); S.rodaT.position.set(0, 0.44, 0.72); S.inc.add(S.rodaT);
  // garfo + roda da frente + guidão (giram juntos no eixo de direção)
  S.dir = new T.Group(); S.dir.position.set(0, 0.95, -0.55); S.inc.add(S.dir);
  S.rodaD = roda(); S.rodaD.position.set(0, -0.51, -0.25); S.dir.add(S.rodaD);
  for (const s of [-1, 1]) { const f = new T.Mesh(new T.CylinderGeometry(0.035, 0.035, 0.75, 8), cromo); f.position.set(s * 0.1, -0.2, -0.12); f.rotation.x = 0.35; S.dir.add(f); }
  const guid = new T.Mesh(new T.CylinderGeometry(0.025, 0.025, 0.78, 8), preto); guid.rotation.z = Math.PI / 2; guid.position.y = 0.25; S.dir.add(guid);
  for (const s of [-1, 1]) { const m = new T.Mesh(new T.CylinderGeometry(0.04, 0.04, 0.14, 10), preto); m.rotation.z = Math.PI / 2; m.position.set(s * 0.38, 0.25, 0); S.dir.add(m); }
  const farol = new T.Mesh(new T.SphereGeometry(0.11, 16, 12), new T.MeshStandardMaterial({color: 0xfff6d8, emissive: 0xfff0c0, emissiveIntensity: 0.6})); farol.position.set(0, 0.08, -0.12); S.dir.add(farol);
  // quadro, tanque, banco, motor, escape
  const tanque = new T.Mesh(new T.SphereGeometry(0.28, 20, 14), verm); tanque.scale.set(0.9, 0.7, 1.4); tanque.position.set(0, 0.95, -0.12); S.inc.add(tanque);
  const banco = new T.Mesh(new T.BoxGeometry(0.3, 0.1, 0.7), preto); banco.position.set(0, 0.93, 0.42); S.inc.add(banco);
  const motor = new T.Mesh(new T.BoxGeometry(0.32, 0.36, 0.5), new T.MeshStandardMaterial({color: 0x5d646d, metalness: 0.6, roughness: 0.4})); motor.position.set(0, 0.52, 0.0); S.inc.add(motor);
  const esc = new T.Mesh(new T.CylinderGeometry(0.06, 0.07, 0.8, 12), cromo); esc.rotation.x = Math.PI / 2 - 0.15; esc.position.set(0.2, 0.45, 0.55); S.inc.add(esc);
  const quadro = new T.Mesh(new T.CylinderGeometry(0.04, 0.04, 1.0, 8), verm); quadro.rotation.x = 1.25; quadro.position.set(0, 0.75, 0.2); S.inc.add(quadro);
  const rabeta = new T.Mesh(new T.BoxGeometry(0.24, 0.12, 0.35), verm); rabeta.position.set(0, 0.95, 0.85); S.inc.add(rabeta);
  // piloto
  const roupa = new T.MeshStandardMaterial({color: 0x2a3a55, roughness: 0.7});
  const tronco = new T.Mesh(new T.CapsuleGeometry(0.17, 0.42, 6, 12), roupa); tronco.position.set(0, 1.42, 0.3); tronco.rotation.x = -0.55; S.inc.add(tronco);
  const capacete = new T.Mesh(new T.SphereGeometry(0.16, 20, 14), new T.MeshStandardMaterial({color: 0xf2f2f0, roughness: 0.3})); capacete.position.set(0, 1.82, 0.08); S.inc.add(capacete);
  const visor = new T.Mesh(new T.SphereGeometry(0.162, 20, 14, -0.9, 1.8, 1.1, 0.7), new T.MeshStandardMaterial({color: 0x1b2a3a, roughness: 0.1, metalness: 0.6})); visor.position.copy(capacete.position); visor.rotation.y = Math.PI; S.inc.add(visor);
  for (const s of [-1, 1]) {
    const perna = new T.Mesh(new T.CapsuleGeometry(0.08, 0.45, 6, 10), roupa); perna.position.set(s * 0.2, 0.8, 0.15); perna.rotation.x = 1.0; S.inc.add(perna);
  }
  S.bracos = [-1, 1].map(s => { const b = new T.Mesh(new T.CapsuleGeometry(0.055, 1, 6, 10), roupa); S.inc.add(b); return b; });
  // seta do empurrão (manopla direita, para frente) e seta da inclinação
  const sm = new T.MeshStandardMaterial({color: 0xf2c230, emissive: 0xf2c230, emissiveIntensity: 0.8});
  S.seta = new T.Group(); S.dir.add(S.seta); S.seta.position.set(0.38, 0.25, 0.35);
  const sh = new T.Mesh(new T.CylinderGeometry(0.03, 0.03, 0.4, 8), sm); sh.rotation.x = Math.PI / 2; sh.position.z = -0.1; S.seta.add(sh);
  const sp = new T.Mesh(new T.ConeGeometry(0.08, 0.18, 12), sm); sp.rotation.x = -Math.PI / 2; sp.position.z = -0.38; S.seta.add(sp);
  S.setaI = new T.Group(); S.rumo.add(S.setaI); S.setaI.position.set(0, 0, 0.0);
  const arco = new T.Mesh(new T.TorusGeometry(2.1, 0.05, 8, 40, 0.8), new T.MeshStandardMaterial({color: 0x48d0ff, emissive: 0x20a8ff, emissiveIntensity: 0.9}));
  arco.rotation.y = Math.PI / 2; arco.rotation.x = 0; arco.position.y = 0; S.setaI.add(arco);
  arco.rotation.z = Math.PI / 2 - 0.1;
  const ponta = new T.Mesh(new T.ConeGeometry(0.14, 0.32, 12), arco.material); S.setaI.add(ponta); S.pontaI = ponta;
  // rastro no asfalto
  const nR = 400; S.nR = nR; S.rPos = new Float32Array(nR * 3);
  const rg = new T.BufferGeometry(); rg.setAttribute('position', new T.BufferAttribute(S.rPos, 3));
  S.rastro = new T.Points(rg, new T.PointsMaterial({color: 0xffe08a, size: 0.12, transparent: true, opacity: 0.8, depthWrite: false}));
  S.rastro.frustumCulled = false; cena.add(S.rastro);
  window._S = S; window._cam = camera;
};

window.posar = (e) => {
  const S = window._S, cam = window._cam, T = S.T;
  const m = e.moto;
  S.rumo.position.set(m.x, 0, m.z); S.rumo.rotation.y = -m.rumo;
  S.inc.rotation.z = -m.inc;
  S.dir.rotation.y = -m.est;
  S.rodaT.rotation.x = -m.roda; S.rodaD.rotation.x = -m.roda;
  // braços: do ombro até as manoplas (no referencial da inclinação)
  S.inc.updateMatrixWorld(true);
  [-1, 1].forEach((s, i) => {
    const mao = new T.Vector3(s * 0.38, 0.25, 0); S.dir.localToWorld(mao); S.inc.worldToLocal(mao);
    const ombro = new T.Vector3(s * 0.2, 1.6, 0.2);
    const v = mao.clone().sub(ombro), L = v.length();
    const b = S.bracos[i]; b.scale.set(1, L / 1.1, 1); b.position.copy(ombro).add(mao).multiplyScalar(0.5);
    b.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), v.normalize());
  });
  S.seta.visible = e.seta > 0.02; S.seta.scale.setScalar(Math.max(0.01, e.seta));
  S.setaI.visible = e.setaInc > 0.02; S.setaI.scale.setScalar(Math.max(0.01, e.setaInc));
  S.pontaI.position.set(2.1 * Math.sin(0.8) * 0, 1.95, 0);
  S.pontaI.position.set(Math.sin(0.7) * 2.1, Math.cos(0.7) * 2.1, 0); S.pontaI.rotation.z = -0.7 - Math.PI / 2;
  for (let i = 0; i < S.nR; i++) {
    const p = e.rastro && e.rastro[i];
    if (!p) { S.rPos[i * 3 + 1] = -999; continue; }
    S.rPos[i * 3] = p[0]; S.rPos[i * 3 + 1] = 0.03; S.rPos[i * 3 + 2] = p[1];
  }
  S.rastro.geometry.attributes.position.needsUpdate = true;
  cam.fov = e.fov; cam.updateProjectionMatrix();
  cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
