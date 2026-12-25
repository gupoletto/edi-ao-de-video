// Tatuzão (TBM) em corte: a cidade em cima, o solo cortado no plano z = 0 (estratos coloridos) e o túnel com o eixo em
// y = YT avançando em +x. Tudo que está "dentro" fica em z <= 0 (meia-casca do escudo, meios-anéis de concreto); só a
// roda de corte é inteira (sobressai do plano de corte). A câmera fica em z > 0.
// Estado: cam, alvo, fov, t, xf (x da frente de escavação), haste (comprimento das hastes dos macacos), xr (x da borda
// dianteira do último anel completo), seg [3] (0 = ausente, 0..1 = erguendo, 1 = no lugar), giro (rad), lama (fase do
// fluxo de entulho), mov (0..1, intensidade das partículas na frente).
const YT = -10, RT = 3, W = 1.5, NANEIS = 140;

function corSolo(T, y) {
  if (y > -0.6) return new T.Color(0x5b4a32);
  if (y > -3.5) return new T.Color(0x7a5a38).lerp(new T.Color(0x6a4c2e), Math.sin(y * 3.1) * 0.5 + 0.5);
  if (y > -7.2) return new T.Color(0xb08a52).lerp(new T.Color(0x9c7a46), Math.sin(y * 2.3) * 0.5 + 0.5);
  return new T.Color(0x6d7480).lerp(new T.Color(0x59606b), Math.sin(y * 1.7) * 0.5 + 0.5);
}

function placa(T, x0, x1, y0, y1) {
  const g = new T.PlaneGeometry(x1 - x0, y1 - y0, 1, Math.max(2, Math.round((y1 - y0) * 3)));
  g.translate((x0 + x1) / 2, (y0 + y1) / 2, 0);
  const p = g.attributes.position, c = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) { const k = corSolo(T, p.getY(i)); c[i * 3] = k.r; c[i * 3 + 1] = k.g; c[i * 3 + 2] = k.b; }
  g.setAttribute('color', new T.BufferAttribute(c, 3));
  return new T.Mesh(g, new T.MeshStandardMaterial({vertexColors: true, roughness: 1}));
}

function arco(T, r0, r1, a0, a1, prof) {   // anel parcial no plano yz, extrudado em +x (ângulos: 0 = -z, +90° = +y)
  const s = new T.Shape(), n = 20;
  for (let k = 0; k <= n; k++) { const a = a0 + (a1 - a0) * k / n; s.lineTo(r1 * Math.cos(a), r1 * Math.sin(a)); }
  for (let k = n; k >= 0; k--) { const a = a0 + (a1 - a0) * k / n; s.lineTo(r0 * Math.cos(a), r0 * Math.sin(a)); }
  const g = new T.ExtrudeGeometry(s, {depth: prof, bevelEnabled: false, curveSegments: 1});
  g.rotateY(Math.PI / 2);   // extrusão -> +x ; (u, v) -> (z = -u, y = v)
  return g;
}

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.05; camera.far = 600; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.05;
  cena.background = new T.Color(0x9cc4e8);
  cena.fog = new T.Fog(0x9cc4e8, 90, 260);
  cena.add(new T.HemisphereLight(0xe8f2ff, 0x4a3a2a, 1.5));
  const key = new T.DirectionalLight(0xffffff, 2.2); key.position.set(10, 25, 30); cena.add(key);
  const fill = new T.DirectionalLight(0xffe2b0, 0.6); fill.position.set(-20, -5, 12); cena.add(fill);
  const S = {T};
  // superfície e cidade
  const chao = new T.Mesh(new T.BoxGeometry(600, 0.3, 60), new T.MeshStandardMaterial({color: 0x6f7a62, roughness: 1})); chao.position.set(0, -0.15, -30); cena.add(chao);
  const rua = new T.Mesh(new T.BoxGeometry(600, 0.02, 5), new T.MeshStandardMaterial({color: 0x3b3e44, roughness: 0.9})); rua.position.set(0, 0.01, -3.2); cena.add(rua);
  let sem = 7;
  const rnd = () => { sem = (sem * 16807) % 2147483647; return sem / 2147483647; };
  const cores = [0xd9cbb4, 0xb9c3cc, 0xc7a58a, 0xe3dccf, 0x9fb0bf, 0xcf8f6e, 0xa8b59a];
  for (let x = -200; x < 200; x += 7 + rnd() * 5) {
    for (const zb of [-9, -19]) {
      const w = 5 + rnd() * 4, d = 6 + rnd() * 3, h = 6 + rnd() * (zb === -9 ? 16 : 30);
      const b = new T.Mesh(new T.BoxGeometry(w, h, d), new T.MeshStandardMaterial({color: cores[Math.floor(rnd() * cores.length)], roughness: 0.8}));
      b.position.set(x, h / 2, zb - rnd() * 2); cena.add(b);
      for (let yy = 2; yy < h - 1; yy += 2.6) {   // faixas de janelas na fachada
        const j = new T.Mesh(new T.BoxGeometry(w * 0.84, 0.9, 0.05), new T.MeshStandardMaterial({color: 0x34465a, roughness: 0.3, metalness: 0.3}));
        j.position.set(x, yy, b.position.z + d / 2 + 0.03); cena.add(j);
      }
    }
  }
  // solo em corte (plano z = 0): acima do túnel, abaixo, e o bloco de rocha à frente (anda com xf)
  cena.add(placa(T, -300, 300, YT + RT, 0));
  cena.add(placa(T, -300, 300, -45, YT - RT));
  S.frente = new T.Group(); cena.add(S.frente);
  const fp = placa(T, 0, 300, YT - RT, YT + RT); S.frente.add(fp);
  const face = new T.Mesh(new T.PlaneGeometry(40, 2 * RT), new T.MeshStandardMaterial({color: 0x5f6672, roughness: 1, side: T.DoubleSide}));
  face.rotation.y = Math.PI / 2; face.position.set(0, YT, -20); S.frente.add(face);
  const fundo = new T.Mesh(new T.PlaneGeometry(600, 50), new T.MeshStandardMaterial({color: 0x4a3e30, roughness: 1})); fundo.position.set(0, -20, -40); cena.add(fundo);
  // anéis de concreto (3 meios-segmentos por anel) em InstancedMesh
  const conc = [0xbab5aa, 0xa9a49a, 0xc4bfb3].map(c => new T.MeshStandardMaterial({color: c, roughness: 0.85, side: T.DoubleSide}));
  const angs = [[-Math.PI / 2, -Math.PI / 6], [-Math.PI / 6, Math.PI / 6], [Math.PI / 6, Math.PI / 2]];
  S.aneis = angs.map((a, k) => { const m = new T.InstancedMesh(arco(T, RT - 0.32, RT - 0.04, a[0], a[1], W - 0.05), conc[k], NANEIS); cena.add(m); return m; });
  S.novo = angs.map((a, k) => { const m = new T.Mesh(arco(T, RT - 0.32, RT - 0.04, a[0], a[1], W - 0.05), conc[k]); cena.add(m); return m; });
  // máquina (grupo em x = xf)
  const M = new T.Group(); cena.add(M); S.M = M;
  const aco = new T.MeshStandardMaterial({color: 0x8a929c, metalness: 0.7, roughness: 0.35, side: T.DoubleSide});
  const amarelo = new T.MeshStandardMaterial({color: 0xf0b323, metalness: 0.3, roughness: 0.45});
  const escuro = new T.MeshStandardMaterial({color: 0x2b2f36, metalness: 0.7, roughness: 0.4});
  const escudo = new T.Mesh(new T.CylinderGeometry(RT - 0.01, RT - 0.01, 9.0, 48, 1, true, Math.PI / 2, Math.PI), aco);
  escudo.rotation.z = Math.PI / 2; escudo.position.x = -4.9; M.add(escudo);
  const parede = new T.Mesh(new T.CircleGeometry(RT - 0.02, 40, -Math.PI / 2, Math.PI), aco); parede.rotation.y = Math.PI / 2; parede.position.x = -1.25; M.add(parede);
  // roda de corte: disco + raios + cortadores, gira em x
  S.roda = new T.Group(); S.roda.position.x = -0.25; M.add(S.roda);
  const disco = new T.Mesh(new T.CylinderGeometry(RT - 0.06, RT - 0.06, 0.35, 48), amarelo); disco.rotation.z = Math.PI / 2; S.roda.add(disco);
  const cone = new T.Mesh(new T.ConeGeometry(0.5, 0.6, 24), escuro); cone.rotation.z = -Math.PI / 2; cone.position.x = 0.45; S.roda.add(cone);
  for (let j = 0; j < 6; j++) {
    const a = j / 6 * Math.PI * 2;
    const raio = new T.Group(); raio.rotation.x = a; S.roda.add(raio);
    const viga = new T.Mesh(new T.BoxGeometry(0.3, RT - 0.3, 0.42), amarelo); viga.position.set(0.25, (RT - 0.3) / 2 + 0.2, 0); raio.add(viga);
    for (let k = 0; k < 5; k++) {
      const c = new T.Mesh(new T.CylinderGeometry(0.17, 0.17, 0.07, 20), escuro);
      c.position.set(0.48, 0.65 + k * 0.5 + (j % 2) * 0.22, 0); c.rotation.x = Math.PI / 2; raio.add(c);
    }
  }
  // rosca transportadora (do fundo da câmara até a esteira)
  const p0 = new T.Vector3(-1.4, -RT + 0.55, -0.9), p1 = new T.Vector3(-8.8, -0.7, -0.9);
  const dir = p1.clone().sub(p0), comp = dir.length();
  const tubo = new T.Mesh(new T.CylinderGeometry(0.38, 0.38, comp, 24, 1, true), new T.MeshStandardMaterial({color: 0x4f6a86, metalness: 0.5, roughness: 0.4, transparent: true, opacity: 0.45, side: T.DoubleSide, depthWrite: false}));
  tubo.position.copy(p0.clone().add(p1).multiplyScalar(0.5)); tubo.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), dir.clone().normalize()); M.add(tubo);
  const hel = []; for (let k = 0; k <= 300; k++) { const a = k / 300 * Math.PI * 2 * 16; hel.push(new T.Vector3(0.3 * Math.cos(a), k / 300 * comp - comp / 2, 0.3 * Math.sin(a))); }
  const rosca = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(hel), 600, 0.035, 6, false), escuro);
  rosca.position.copy(tubo.position); rosca.quaternion.copy(tubo.quaternion); M.add(rosca);
  // esteira + pórticos do comboio de apoio
  const ESTY = -1.15, ESTZ = -1.2;
  const est = new T.Mesh(new T.BoxGeometry(60, 0.08, 0.9), new T.MeshStandardMaterial({color: 0x1c1e22, roughness: 0.8})); est.position.set(-39, ESTY - 0.05, ESTZ); M.add(est);
  for (let x = -12; x > -70; x -= 6) {
    const port = new T.Group(); port.position.x = x; M.add(port);
    const mp = new T.MeshStandardMaterial({color: 0x2f6fb5, metalness: 0.4, roughness: 0.5});
    for (const zz of [-0.4, -2.3]) { const pst = new T.Mesh(new T.BoxGeometry(0.15, 4.2, 0.15), mp); pst.position.set(0, -0.6, zz); port.add(pst); }
    const vig = new T.Mesh(new T.BoxGeometry(0.15, 0.15, 2.1), mp); vig.position.set(0, 1.45, -1.35); port.add(vig);
    const deck = new T.Mesh(new T.BoxGeometry(5.6, 0.1, 2.0), new T.MeshStandardMaterial({color: 0x56606a, metalness: 0.5, roughness: 0.6})); deck.position.set(-2.8, -1.9, -1.3); port.add(deck);
    const luz = new T.Mesh(new T.SphereGeometry(0.09, 10, 8), new T.MeshBasicMaterial({color: 0xfff1b0})); luz.position.set(0, 1.35, -0.4); port.add(luz);
  }
  // macacos hidráulicos (6, na meia-casca de trás) — corpo fixo no escudo, haste até o último anel
  S.hastes = [];
  const rodMat = new T.MeshStandardMaterial({color: 0xe8ecf0, metalness: 0.9, roughness: 0.15});
  for (let k = 0; k < 6; k++) {
    const a = -Math.PI / 2 + (k + 0.5) * Math.PI / 6, rr = RT - 0.19, y = rr * Math.sin(a), z = -rr * Math.cos(a);
    const corpo = new T.Mesh(new T.CylinderGeometry(0.13, 0.13, 1.5, 14), amarelo); corpo.rotation.z = Math.PI / 2; corpo.position.set(-6.25, y, z); M.add(corpo);
    const h = new T.Mesh(new T.CylinderGeometry(0.065, 0.065, 1, 10), rodMat); h.rotation.z = Math.PI / 2; h.userData = {y, z}; M.add(h); S.hastes.push(h);
    const sap = new T.Mesh(new T.BoxGeometry(0.08, 0.28, 0.28), escuro); M.add(sap); h.userData.sap = sap;
  }
  // erector (braço giratório no centro do anel novo)
  S.erector = new T.Group(); M.add(S.erector);
  const eixo = new T.Mesh(new T.CylinderGeometry(0.35, 0.35, 0.5, 20), escuro); eixo.rotation.z = Math.PI / 2; eixo.position.z = -0.4; S.erector.add(eixo);
  S.braco = new T.Mesh(new T.BoxGeometry(0.25, 1, 0.25), new T.MeshStandardMaterial({color: 0xd23c2a, metalness: 0.4, roughness: 0.4})); S.erector.add(S.braco);
  // entulho (partículas que seguem o caminho câmara -> rosca -> esteira)
  const cam0 = [[-0.6, -RT + 0.9, -1.4], [-1.0, -RT + 0.6, -1.1]];
  S.cam = [...cam0.map(p => new T.Vector3(...p)), p0.clone(), p1.clone(), new T.Vector3(-9.3, ESTY, ESTZ), new T.Vector3(-69, ESTY, ESTZ)];
  S.cum = [0]; for (let i = 1; i < S.cam.length; i++) S.cum.push(S.cum[i - 1] + S.cam[i].distanceTo(S.cam[i - 1]));
  const nL = 900; S.nL = nL; S.lPos = new Float32Array(nL * 3);
  const lg = new T.BufferGeometry(); lg.setAttribute('position', new T.BufferAttribute(S.lPos, 3));
  S.lama = new T.Points(lg, new T.PointsMaterial({color: 0xc08a48, size: 0.11})); S.lama.frustumCulled = false; M.add(S.lama);
  // poeira na frente de corte
  const nP = 160; S.nP = nP; S.pPos = new Float32Array(nP * 3);
  const pg = new T.BufferGeometry(); pg.setAttribute('position', new T.BufferAttribute(S.pPos, 3));
  S.po = new T.Points(pg, new T.PointsMaterial({color: 0xd8c4a0, size: 0.07, transparent: true, opacity: 0.85})); S.po.frustumCulled = false; M.add(S.po);
  window._S = S; window._cam = camera;
};

window.posar = (e) => {
  const S = window._S, T = S.T, cam = window._cam;
  S.M.position.set(e.xf, YT, 0);
  S.frente.position.x = e.xf;
  S.roda.rotation.x = e.giro;
  // anéis completos: i-ésimo de trás para frente termina em xr - i*W
  const m4 = new T.Matrix4();
  S.aneis.forEach(m => {
    let n = 0;
    for (let i = 0; i < NANEIS; i++) { const x0 = e.xr - (i + 1) * W; if (x0 < e.xf - 230) break; m4.makeTranslation(x0, YT, 0); m.setMatrixAt(n++, m4); }
    m.count = n; m.instanceMatrix.needsUpdate = true;
  });
  // anel em montagem: cada segmento sai de baixo (perto do eixo) e gira até o lugar; centros a = -60°, 0°, +60°
  const centros = [-Math.PI / 3, 0, Math.PI / 3], fator = s => 0.55 + 0.45 * Math.min(1, s * 1.4);
  let ativo = -1, angAtivo = -Math.PI / 2, radAtivo = 0.4;
  S.novo.forEach((m, k) => {
    const s = e.seg[k], q = s * s * (3 - 2 * s);
    m.visible = s > 0;
    const b0 = -Math.PI / 2 - centros[k], rad = fator(q);
    m.position.set(e.xr, YT, 0); m.scale.set(1, rad, rad); m.rotation.x = b0 * (1 - q);
    if (s > 0 && s < 1) { ativo = k; angAtivo = centros[k] + b0 * (1 - q); radAtivo = rad; }
  });
  // braço do erector aponta para o centro do segmento ativo
  S.erector.position.set(e.xr + W / 2 - e.xf, 0, 0);
  const L = ativo >= 0 ? (RT - 0.45) * radAtivo : 1.0;
  S.braco.scale.y = L; S.braco.rotation.x = angAtivo - Math.PI / 2;
  S.braco.position.set(0, L / 2 * Math.sin(angAtivo), -L / 2 * Math.cos(angAtivo));
  // hastes dos macacos: do corpo (x local -7.0) para trás
  S.hastes.forEach(h => {
    const L2 = Math.max(0.02, e.haste);
    h.scale.y = L2; h.position.set(-7.0 - L2 / 2, h.userData.y, h.userData.z);
    h.userData.sap.position.set(-7.0 - L2, h.userData.y, h.userData.z);
  });
  // entulho ao longo do caminho
  const tot = S.cum[S.cum.length - 1];
  for (let k = 0; k < S.nL; k++) {
    let d = ((k / S.nL) * tot + e.lama * 6) % tot;
    let i = 1; while (i < S.cum.length - 1 && S.cum[i] < d) i++;
    const a = S.cam[i - 1], b = S.cam[i], u = (d - S.cum[i - 1]) / (S.cum[i] - S.cum[i - 1]);
    const j = ((k * 7919) % 1000) / 1000 - 0.5, j2 = ((k * 104729) % 1000) / 1000 - 0.5;
    const larg = i <= 3 ? 0.42 : 0.3;
    S.lPos[k * 3] = a.x + (b.x - a.x) * u + j * 0.1; S.lPos[k * 3 + 1] = a.y + (b.y - a.y) * u + (i <= 3 ? j2 * larg : 0.06 + Math.abs(j2) * 0.12); S.lPos[k * 3 + 2] = a.z + (b.z - a.z) * u + j * larg;
  }
  S.lama.geometry.attributes.position.needsUpdate = true;
  for (let k = 0; k < S.nP; k++) {
    const a = k * 2.399 + e.giro, rr = 0.4 + ((k * 0.618) % 1) * (RT - 0.6), f = (k * 0.37 + e.t * 1.7) % 1;
    const on = e.mov > 0.05;
    S.pPos[k * 3] = on ? 0.55 - f * 0.4 : -999; S.pPos[k * 3 + 1] = rr * Math.sin(a) - f * 0.5; S.pPos[k * 3 + 2] = -rr * Math.cos(a);
  }
  S.po.geometry.attributes.position.needsUpdate = true;
  cam.fov = e.fov; cam.updateProjectionMatrix();
  cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
