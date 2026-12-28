// Usina nuclear em corte (reator de água pressurizada), da esquerda para a direita: vaso com o núcleo azul e as barras
// de controle (x = 0), gerador de vapor (x = 7), turbina (x = 13), gerador elétrico (x = 17). Tudo de frente para +z,
// com a metade da frente das carcaças removida. Reação em cadeia: 13 núcleos de urânio na frente do núcleo.
// Estado: cam, alvo, fov, t, nucleo 0..1 (brilho azul), barras 0..1 (1 = todas dentro), reac (s desde o 1º nêutron, < 0 =
// escondida), reacVis 0..1, fluxo (fase da água), bolhas 0..1, vapor 0..1, turb (rad), luz 0..1 (energia no cabo).
import * as A from 'http://cena.local/ambiente.js';

const TG = 0.95;   // s entre gerações da reação em cadeia
const GER = [[[-0.62, 3.25, 1.75]],
  [[-0.12, 3.72, 1.7], [0.05, 3.2, 1.75], [-0.14, 2.7, 1.7]],
  [[0.32, 4.05, 1.6], [0.5, 3.78, 1.8], [0.42, 3.5, 1.65], [0.62, 3.32, 1.8], [0.68, 3.05, 1.65], [0.46, 2.9, 1.8], [0.5, 2.62, 1.65], [0.32, 2.42, 1.8], [0.08, 2.25, 1.65]]];

function tubo(T, pts, raio, mat) {
  const c = new T.CatmullRomCurve3(pts.map(p => new T.Vector3(...p)), false, 'catmullrom', 0.12);
  const m = new T.Mesh(new T.TubeGeometry(c, 160, raio, 14, false), mat); m.userData.curva = c; return m;
}
function pontosEm(T, n, cor, tam) {
  const pos = new Float32Array(n * 3).fill(-999), g = new T.BufferGeometry();
  g.setAttribute('position', new T.BufferAttribute(pos, 3));
  const m = new T.Points(g, new T.PointsMaterial({color: cor, size: tam, transparent: true, opacity: 0.95, depthWrite: false}));
  m.frustumCulled = false; m.userData.n = n; return m;
}

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.05; camera.far = 300; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.1;
  A.reiniciar(23);
  cena.background = new T.Color(0x0b1322); cena.fog = new T.Fog(0x0b1322, 22, 60);
  A.reflexos(T, r, cena, {forca: 0.55});
  cena.add(new T.HemisphereLight(0xcfe2ff, 0x2a2f3c, 0.9));
  const key = new T.DirectionalLight(0xfff0dc, 2.0); key.position.set(-5, 12, 14); cena.add(key);
  const S = {T}; window._S = S; window._cam = camera;
  const std = (cor, o = {}) => new T.MeshStandardMaterial({color: cor, roughness: 0.4, metalness: 0.3, ...o});
  const aco = std(0xb9c2cd, {metalness: 0.85, roughness: 0.28, side: T.DoubleSide});
  const escuro = std(0x2b3342, {metalness: 0.5, roughness: 0.6});
  // sala: piso, parede de painéis, colunas, passarela
  const piso = new T.Mesh(new T.PlaneGeometry(90, 40), std(0x25304a, {roughness: 0.35, metalness: 0.5})); piso.rotation.x = -Math.PI / 2; piso.position.set(8, 0, 4); cena.add(piso);
  const par = new T.Mesh(new T.PlaneGeometry(90, 26), std(0x1b2740, {roughness: 0.9})); par.position.set(8, 13, -5); cena.add(par);
  for (let x = -12; x <= 30; x += 3) { const c = new T.Mesh(new T.BoxGeometry(0.25, 26, 0.3), escuro); c.position.set(x, 13, -4.85); cena.add(c); }
  for (const y of [3.2, 6.6, 10]) { const c = new T.Mesh(new T.BoxGeometry(90, 0.12, 0.3), escuro); c.position.set(8, y, -4.8); cena.add(c); }
  for (let x = -10; x <= 28; x += 6) { const l = new T.Mesh(new T.BoxGeometry(2.2, 0.12, 0.1), new T.MeshBasicMaterial({color: 0xcfe6ff})); l.position.set(x, 9.4, -4.7); cena.add(l); }
  const faixa = new T.Mesh(new T.PlaneGeometry(60, 0.25), new T.MeshBasicMaterial({color: 0xe0b020})); faixa.rotation.x = -Math.PI / 2; faixa.position.set(8, 0.01, 3.4); cena.add(faixa);

  // ---------- vaso do reator (meia casca de trás) ----------
  const casca = (perfil, mat) => new T.Mesh(new T.LatheGeometry(perfil.map(p => new T.Vector2(...p)), 48, Math.PI / 2, Math.PI), mat);
  const vaso = [[0.02, 0.55]]; for (let i = 1; i <= 12; i++) { const a = i / 12 * Math.PI / 2; vaso.push([1.75 * Math.sin(a), 0.55 + 1.2 * (1 - Math.cos(a))]); }
  vaso.push([1.75, 6.6]); for (let i = 1; i <= 12; i++) { const a = i / 12 * Math.PI / 2; vaso.push([Math.max(0.02, 1.75 * Math.cos(a)), 6.6 + 1.0 * Math.sin(a)]); }
  cena.add(casca(vaso, aco)); cena.add(casca(vaso.map(([a, b]) => [Math.max(0.02, a - 0.16), b < 1.75 ? b + 0.1 : b > 6.6 ? b - 0.1 : b]), std(0x6f7d90, {metalness: 0.7, side: T.DoubleSide})));
  const flange = new T.Mesh(new T.TorusGeometry(1.85, 0.14, 12, 40, Math.PI), aco); flange.rotation.x = -Math.PI / 2; flange.position.y = 6.6; cena.add(flange);
  for (const x of [-1.67, 1.67]) { const b = new T.Mesh(new T.BoxGeometry(0.17, 4.9, 0.06), std(0xe8eef6, {metalness: 0.6})); b.position.set(x, 4.15, 0.02); cena.add(b); }   // borda do corte
  // água do vaso
  S.agua = new T.Mesh(new T.CylinderGeometry(1.57, 1.57, 5.2, 48, 1, false, Math.PI / 2, Math.PI), new T.MeshStandardMaterial({color: 0x1c6fd0, transparent: true, opacity: 0.35, roughness: 0.1, depthWrite: false, side: T.DoubleSide})); S.agua.position.y = 4.0; cena.add(S.agua);
  // varetas de combustível
  S.vareta = new T.MeshStandardMaterial({color: 0x5f86b8, metalness: 0.6, roughness: 0.3, emissive: 0x1470ff, emissiveIntensity: 1});
  const ps = []; for (let i = -7; i <= 7; i++) for (let j = -7; j <= 1; j++) { const x = i * 0.17, z = j * 0.17; if (Math.hypot(x, z) < 1.25) ps.push([x, z]); }
  const vs = new T.InstancedMesh(new T.CylinderGeometry(0.05, 0.05, 2.9, 10), S.vareta, ps.length), m4 = new T.Matrix4();
  ps.forEach(([x, z], i) => { m4.makeTranslation(x, 3.2, z); vs.setMatrixAt(i, m4); }); cena.add(vs);
  for (const y of [1.72, 3.2, 4.68]) { const d = new T.Mesh(new T.CylinderGeometry(1.36, 1.36, 0.07, 40, 1, false, Math.PI / 2, Math.PI), escuro); d.position.y = y; cena.add(d); }
  S.halo = A.brilho(T, 0x2a8cff, 6.5); S.halo.position.set(0, 3.2, 0.5); cena.add(S.halo);
  S.halo2 = A.brilho(T, 0x7fd0ff, 3.0); S.halo2.position.set(0, 3.2, 0.6); cena.add(S.halo2);
  S.luzN = new T.PointLight(0x3a9cff, 40, 14, 1.6); S.luzN.position.set(0, 3.4, 1.6); cena.add(S.luzN);
  // barras de controle: entram por cima, entre as varetas
  S.barras = new T.Group(); cena.add(S.barras);
  const barM = std(0x3b3f48, {metalness: 0.7, roughness: 0.35}), ponta = std(0xff8a2a, {emissive: 0xff6a00, emissiveIntensity: 0.6});
  for (let i = -3; i <= 3; i++) for (const z of [0.255, -0.4]) {
    const x = i * 0.34 + 0.085 * 0; if (Math.hypot(x, z) > 1.15) continue;
    const b = new T.Mesh(new T.CylinderGeometry(0.065, 0.065, 3.0, 12), barM); b.position.set(x, 1.5, z); S.barras.add(b);
    const p = new T.Mesh(new T.CylinderGeometry(0.07, 0.07, 0.22, 12), ponta); p.position.set(x, 0.11, z); S.barras.add(p);
    const h = new T.Mesh(new T.CylinderGeometry(0.03, 0.03, 4.2, 8), aco); h.position.set(x, 5.1, z); S.barras.add(h);
    const g = new T.Mesh(new T.CylinderGeometry(0.09, 0.09, 1.7, 12), std(0x7e8b9d, {metalness: 0.7})); g.position.set(x, 8.35, z); cena.add(g);
  }
  // ---------- gerador de vapor (x = 7) ----------
  const GX = 7, gv = [[1.2, 1.0], [1.2, 5.6], [1.65, 6.5], [1.65, 8.2]]; for (let i = 1; i <= 10; i++) { const a = i / 10 * Math.PI / 2; gv.push([Math.max(0.02, 1.65 * Math.cos(a)), 8.2 + 0.8 * Math.sin(a)]); }
  gv.unshift([0.02, 0.75], [0.8, 0.8]);
  const GV = new T.Group(); GV.position.x = GX; cena.add(GV); GV.add(casca(gv, aco));
  const ag = new T.Mesh(new T.CylinderGeometry(1.12, 1.12, 4.6, 40, 1, false, Math.PI / 2, Math.PI), new T.MeshStandardMaterial({color: 0x3a9ae8, transparent: true, opacity: 0.35, depthWrite: false, side: T.DoubleSide})); ag.position.y = 3.3; GV.add(ag);
  const quente = new T.MeshStandardMaterial({color: 0xff5a36, emissive: 0xff3a10, emissiveIntensity: 0.35, metalness: 0.4, roughness: 0.35});
  const fria = std(0x3a7fe0, {emissive: 0x1a4fb0, emissiveIntensity: 0.25});
  for (let i = 0; i < 4; i++) { const w = 0.95 - i * 0.22, h = 5.0 - i * 0.28; const u = tubo(T, [[-w, 1.1, 0.12 + i * 0.02], [-w, h - 0.7, 0.12], [-w * 0.6, h, 0.12], [w * 0.6, h, 0.12], [w, h - 0.7, 0.12], [w, 1.1, 0.12]], 0.075, quente); GV.add(u); }
  // canos do circuito primário (quente vermelho na ida, frio azul na volta)
  S.q = tubo(T, [[1.7, 5.35, 0], [3.0, 5.35, 0], [4.2, 5.2, 0], [4.6, 3.4, 0], [4.8, 1.5, 0], [5.4, 1.15, 0], [6.1, 1.15, 0]], 0.3, quente); cena.add(S.q);
  S.f = tubo(T, [[7.9, 1.0, 0], [7.9, 0.5, 0.6], [6.4, 0.42, 1.1], [3.6, 0.42, 1.1], [2.8, 1.2, 0.8], [2.6, 4.2, 0.4], [1.7, 4.45, 0]], 0.26, fria); cena.add(S.f);
  // ---------- vapor -> turbina (x = 13) -> gerador (x = 17) ----------
  const branco = new T.MeshStandardMaterial({color: 0xe8eef6, transparent: true, opacity: 0.42, roughness: 0.2, depthWrite: false});
  S.v = tubo(T, [[GX, 8.9, 0], [GX, 9.8, 0], [8.4, 10.1, 0], [10.0, 9.6, 0], [10.9, 8.0, 0], [11.1, 6.4, 0], [11.2, 5.6, 0]], 0.33, branco); cena.add(S.v);
  S.turb = new T.Group(); S.turb.position.set(13, 4.4, 0); cena.add(S.turb);
  const eixo = new T.Mesh(new T.CylinderGeometry(0.17, 0.17, 7.2, 20), aco); eixo.rotation.z = Math.PI / 2; eixo.position.x = 1.4; S.turb.add(eixo);
  const pa = std(0xd7dee8, {metalness: 0.9, roughness: 0.2, side: T.DoubleSide}), paD = std(0xffb03a, {metalness: 0.8, roughness: 0.25, side: T.DoubleSide});
  for (let k = 0; k < 6; k++) {
    const R = 0.8 + k * 0.2, x = -1.75 + k * 0.62, n = 22;
    const cubo = new T.Mesh(new T.CylinderGeometry(0.42 + k * 0.03, 0.42 + k * 0.03, 0.3, 28), aco); cubo.rotation.z = Math.PI / 2; cubo.position.x = x; S.turb.add(cubo);
    const im = new T.InstancedMesh(new T.BoxGeometry(0.05, R - 0.42, 0.17), pa, n), o = new T.Object3D(); o.rotation.order = 'XYZ';
    for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2, rr = (R + 0.42) / 2; o.position.set(x, Math.cos(a) * rr, Math.sin(a) * rr); o.rotation.set(a, 0.6, 0); o.updateMatrix(); im.setMatrixAt(i, o.matrix); }
    S.turb.add(im);
    const mk = new T.Mesh(new T.BoxGeometry(0.07, R - 0.4, 0.2), paD); mk.position.set(x, (R + 0.42) / 2, 0); mk.rotation.y = 0.6; S.turb.add(mk);
  }
  const ct = [[1.0, -2.2], [1.15, -2.1], [2.15, 1.85], [2.0, 1.95]];
  const carc = new T.Mesh(new T.LatheGeometry(ct.map(([a, b]) => new T.Vector2(a, b)), 48, Math.PI / 2, Math.PI), std(0x3f6fb0, {metalness: 0.5, side: T.DoubleSide}));
  const cg = new T.Group(); cg.position.set(13, 4.4, 0); carc.rotation.z = -Math.PI / 2; cg.add(carc); cena.add(cg);
  const ger = new T.Mesh(new T.CylinderGeometry(1.35, 1.35, 2.5, 40), std(0xe07a2a, {metalness: 0.4})); ger.rotation.z = Math.PI / 2; ger.position.set(17.4, 4.4, 0); cena.add(ger);
  for (let i = 0; i < 7; i++) { const a = new T.Mesh(new T.TorusGeometry(1.37, 0.05, 8, 40), escuro); a.rotation.y = Math.PI / 2; a.position.set(16.4 + i * 0.33, 4.4, 0); cena.add(a); }
  for (const x of [11.4, 14.7, 16.6, 18.2]) { const p = new T.Mesh(new T.BoxGeometry(0.5, 3.1, 1.6), escuro); p.position.set(x, 1.55, -0.4); cena.add(p); }
  // cabo com pulsos + raio
  S.cabo = tubo(T, [[17.4, 5.8, 0], [17.4, 7.0, 0], [18.2, 8.4, 0], [20, 9.4, 0], [24, 9.8, 0]], 0.07, std(0x15181f)); cena.add(S.cabo);
  S.pulsos = [0, 1, 2, 3, 4].map(() => { const b = A.brilho(T, 0xffd640, 1.3); cena.add(b); return b; });
  S.haloG = A.brilho(T, 0xffc830, 5); S.haloG.position.set(17.4, 4.4, 1.5); cena.add(S.haloG);
  // partículas
  S.pq = pontosEm(T, 70, 0xffd0b8, 0.13); S.pf = pontosEm(T, 80, 0xcfe6ff, 0.12); S.pv = pontosEm(T, 90, 0xffffff, 0.16);
  S.bol = pontosEm(T, 190, 0xffffff, 0.1); S.vap = pontosEm(T, 160, 0xffffff, 0.2); S.jato = pontosEm(T, 220, 0xffffff, 0.14); S.sobe = pontosEm(T, 120, 0x9fd4ff, 0.06);
  [S.pq, S.pf, S.pv, S.bol, S.vap, S.jato, S.sobe].forEach(p => cena.add(p)); S.vap.material.opacity = 0.5; S.jato.material.opacity = 0.6;
  // ---------- reação em cadeia ----------
  const NB = 34, atomos = GER.flat(); S.at = atomos; S.NB = NB;
  S.nuc = new T.InstancedMesh(new T.SphereGeometry(0.034, 14, 10), new T.MeshStandardMaterial({roughness: 0.35, metalness: 0.1, transparent: true}), NB * atomos.length); S.nuc.frustumCulled = false;
  S.bola = []; for (let i = 0; i < NB; i++) { const y = 1 - 2 * (i + 0.5) / NB, a = i * 2.39996, rr = Math.sqrt(1 - y * y); const k = 0.085 * (i % 3 ? 1 : 0.62); S.bola.push([rr * Math.cos(a) * k, y * k, rr * Math.sin(a) * k]); }
  for (let i = 0; i < NB * atomos.length; i++) S.nuc.setColorAt(i, new T.Color(i % 2 ? 0xff5a4a : 0x5fd06a));
  cena.add(S.nuc);
  S.neu = new T.InstancedMesh(new T.SphereGeometry(0.03, 14, 10), new T.MeshBasicMaterial({color: 0xffe36a}), 40); S.neu.frustumCulled = false; cena.add(S.neu);
  S.flash = atomos.map(() => { const b = A.brilho(T, 0xffe9a0, 0.8); cena.add(b); return b; });
  S.o = new T.Object3D(); S.vt = new T.Vector3();
};

function correr(S, p, curva, fase, espalha, forca) {
  const a = p.geometry.attributes.position.array, n = p.userData.n;
  for (let i = 0; i < n; i++) {
    const u = ((i / n) + fase) % 1; curva.getPointAt(u, S.vt);
    const j = Math.sin(i * 12.9898) * espalha, l = Math.sin(i * 78.233) * espalha;
    const on = forca > 0.02 && (i * 0.618) % 1 < forca;
    a[i * 3] = on ? S.vt.x + j : -999; a[i * 3 + 1] = S.vt.y + l; a[i * 3 + 2] = S.vt.z + 0.34;
  }
  p.geometry.attributes.position.needsUpdate = true;
}

window.posar = (e) => {
  const S = window._S, cam = window._cam, O = S.o;
  const tr = 0.92 + 0.08 * Math.sin(e.t * 7) * Math.sin(e.t * 3.1), k = e.nucleo * tr;
  S.vareta.emissiveIntensity = 0.08 + 0.95 * k; S.halo.material.opacity = 0.42 * k; S.halo2.material.opacity = 0.1 * k; S.luzN.intensity = 4 + 16 * k;
  S.barras.position.y = 4.95 - 3.15 * e.barras;
  correr(S, S.pq, S.q.userData.curva, e.fluxo % 1, 0.12, 1); correr(S, S.pf, S.f.userData.curva, (e.fluxo * 0.8) % 1, 0.1, 1);
  correr(S, S.pv, S.v.userData.curva, (e.fluxo * 1.6) % 1, 0.15, e.vapor);
  let a = S.sobe.geometry.attributes.position.array;    // água subindo pelo núcleo
  for (let i = 0; i < 120; i++) { const u = (i * 0.618 + e.t * 0.35) % 1; a[i * 3] = Math.sin(i * 7.7) * 1.25; a[i * 3 + 1] = 1.6 + 4.6 * u; a[i * 3 + 2] = 0.35; }
  S.sobe.geometry.attributes.position.needsUpdate = true;
  a = S.bol.geometry.attributes.position.array;    // bolhas no gerador de vapor
  for (let i = 0; i < 190; i++) { const u = (i * 0.618 + e.t * (0.3 + 0.2 * ((i * 0.37) % 1))) % 1, on = (i % 19) / 19 < e.bolhas; a[i * 3] = on ? 7 + Math.sin(i * 5.3) * 1.0 + 0.05 * Math.sin(e.t * 6 + i) : -999; a[i * 3 + 1] = 1.6 + 4.0 * u; a[i * 3 + 2] = 0.3; }
  S.bol.geometry.attributes.position.needsUpdate = true;
  a = S.vap.geometry.attributes.position.array;    // vapor acima da água
  for (let i = 0; i < 160; i++) { const u = (i * 0.618 + e.t * 0.35) % 1, on = (i % 16) / 16 < e.vapor; const w = (u < 0.7 ? 1.3 : 1.3 * (1 - (u - 0.7) / 0.32)); a[i * 3] = on ? 7 + Math.sin(i * 9.1 + e.t) * w : -999; a[i * 3 + 1] = 5.6 + 3.2 * u; a[i * 3 + 2] = 0.3 + 0.3 * Math.sin(i); }
  S.vap.geometry.attributes.position.needsUpdate = true;
  a = S.jato.geometry.attributes.position.array;    // vapor atravessando a turbina em espiral
  for (let i = 0; i < 220; i++) { const u = (i * 0.618 + e.t * 0.8) % 1, on = (i % 20) / 20 < e.vapor, an = i * 2.4 + e.t * 5 + u * 4, R = 0.55 + u * 1.25; a[i * 3] = on ? 10.9 + 4.0 * u : -999; a[i * 3 + 1] = 4.4 + R * Math.cos(an); a[i * 3 + 2] = R * Math.sin(an); }
  S.jato.geometry.attributes.position.needsUpdate = true;
  S.turb.rotation.x = e.turb;
  S.pulsos.forEach((b, i) => { S.cabo.userData.curva.getPointAt((i / 5 + e.t * 0.7) % 1, b.position); b.material.opacity = e.luz; });
  S.haloG.material.opacity = 0.45 * e.luz * (0.8 + 0.2 * Math.sin(e.t * 20));
  // reação em cadeia
  const vis = e.reacVis, TGp = TG; S.nuc.visible = S.neu.visible = vis > 0.02; S.nuc.material.opacity = vis;
  let idx = 0, nn = 0; const at = S.at;
  const neutron = (p0, p1, u) => { if (u < 0 || u > 1 || nn >= 40) return; O.position.set(p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, p0[2] + (p1[2] - p0[2]) * u); O.scale.setScalar(1); O.rotation.set(0, 0, 0); O.updateMatrix(); S.neu.setMatrixAt(nn++, O.matrix); };
  GER.forEach((gen, g) => gen.forEach((p, j) => {
    const tf = 0.5 + g * TGp, dt = e.reac - tf, sep = dt > 0 ? 0.32 * (1 - Math.exp(-dt * 2.2)) : 0, treme = dt < 0 ? 0.004 : 0.008;
    const pula = dt < 0 ? Math.max(0, 1 + dt * 5) * 0.25 : 0, som = dt > 0 ? Math.max(0, 1 - Math.max(0, dt - 0.9) / 1.2) : 1;
    S.bola.forEach((b, i) => {
      const lado = b[1] > 0 ? 1 : -1, w = S.NB;
      O.position.set(p[0] + b[0] * (1 + pula) + Math.sin(e.t * 9 + i) * treme - sep * 0.15, p[1] + b[1] * (1 - pula * 0.4) + lado * sep, p[2] + b[2]);
      O.scale.setScalar(Math.max(0.001, som * vis)); O.updateMatrix(); S.nuc.setMatrixAt(idx * w + i, O.matrix);
    });
    const f = S.flash[idx]; f.position.set(p[0], p[1], p[2] + 0.12); f.material.opacity = dt > 0 && dt < 0.5 ? vis * (1 - dt / 0.5) : 0; f.scale.setScalar(0.4 + Math.max(0, dt) * 1.6);
    if (g === 0) neutron([-1.5, 3.15, 1.8], p, (e.reac) / 0.5);
    for (let q = 0; q < 3; q++) {
      const alvo = g < 2 ? GER[g + 1][j * 3 + q] : [p[0] + 0.9 + q * 0.1, p[1] + (q - 1) * 0.7 + (p[1] - 3.2) * 0.5, p[2]];
      if (dt > 0) neutron(p, alvo, dt / TGp);
    }
    idx++;
  }));
  O.scale.setScalar(0.0001); O.position.set(0, -99, 0); O.updateMatrix(); for (; nn < 40; nn++) S.neu.setMatrixAt(nn, O.matrix);
  S.nuc.instanceMatrix.needsUpdate = S.neu.instanceMatrix.needsUpdate = true;
  cam.fov = e.fov; cam.updateProjectionMatrix(); cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
