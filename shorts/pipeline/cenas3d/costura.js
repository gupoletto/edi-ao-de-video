// Máquina de costura (ponto preso): agulha com o furo na ponta, laçada, gancho giratório e bobina escondida embaixo.
// 1 unidade = 1 cm. A costura corre ao longo de x; tecido (2 panos) com o topo em y = 0, cortado de frente (z = 0) para
// mostrar os fios por dentro. Linha de cima vermelha, linha da bobina azul. O gancho gira no plano xy, em (0, YG).
// Ciclo (fase 0..1): 0 agulha em cima; 0,5 embaixo; 0,5-0,6 sobe um pouco e a linha sobra (laçada); 0,6-0,93 o gancho
// leva a laçada em volta da bobina; 0,93-1,1 o estica-fio aperta e o tecido anda um ponto.
// Estado: cam, alvo, fov, t, fase (contínua: ciclos + fração), corte 0..1 (frente da base transparente), corpo 0..1
// (opacidade da máquina), brGancho / brBobina / brFuro 0..1 (destaques).
import * as A from 'http://cena.local/ambiente.js';

const PASSO = 0.95, ESP = 0.42, YG = -2.75, RB = 0.82, RG = 1.16, XF = 0.0;   // ponto, espessura do pano, gancho, bobina
const sm = (a, b, x) => { const u = Math.min(1, Math.max(0, (x - a) / (b - a))); return u * u * (3 - 2 * u); };
const agulha = (f) => 0.12 + 1.52 * Math.cos(f * 2 * Math.PI);   // altura da ponta
const anda = (f) => Math.floor(f) + sm(0.90, 1.0, f - Math.floor(f)) * 1.0;   // tecido (em pontos)

window.montar = (THREE, cena, camera, r) => {
  const T = THREE;
  camera.near = 0.05; camera.far = 200; camera.updateProjectionMatrix();
  r.toneMappingExposure = 1.0;
  cena.background = new T.Color(0x1d2a44); cena.fog = new T.Fog(0x1d2a44, 40, 95);
  A.reflexos(T, r, cena, {forca: 0.6});
  cena.add(new T.HemisphereLight(0xe6efff, 0x3a3340, 1.0));
  const key = new T.DirectionalLight(0xfff0dc, 2.3); key.position.set(-6, 14, 14); cena.add(key);
  const rim = new T.DirectionalLight(0x8fb6ff, 1.0); rim.position.set(10, 6, -8); cena.add(rim);
  const S = {T}; window._S = S; window._cam = camera;
  const std = (cor, o = {}) => new T.MeshStandardMaterial({color: cor, roughness: 0.4, metalness: 0.2, ...o});
  const aco = std(0xdfe5ec, {metalness: 0.9, roughness: 0.2}), escuro = std(0x39414e, {metalness: 0.6, roughness: 0.4});
  // mesa
  const mesa = new T.Mesh(new T.BoxGeometry(120, 1, 60), std(0x8a5f3c, {roughness: 0.55})); mesa.position.set(0, -6.6, 0); cena.add(mesa);
  // ---------- corpo da máquina ----------
  S.corpoM = []; const cm = (cor, o) => { const m = std(cor, {transparent: true, ...o}); S.corpoM.push(m); return m; };
  const creme = cm(0xf3efe6, {roughness: 0.25}), azul = cm(0x2f9e8f, {roughness: 0.3}), cinza = cm(0x59626f, {metalness: 0.5});
  const cxa = (w, h, d, x, y, z, m, raio = 0.5) => { const s = new T.Shape(), a = w / 2, b = h / 2, q = Math.min(raio, a, b); s.moveTo(-a + q, -b); s.lineTo(a - q, -b); s.quadraticCurveTo(a, -b, a, -b + q); s.lineTo(a, b - q); s.quadraticCurveTo(a, b, a - q, b); s.lineTo(-a + q, b); s.quadraticCurveTo(-a, b, -a, b - q); s.lineTo(-a, -b + q); s.quadraticCurveTo(-a, -b, -a + q, -b);
    const g = new T.ExtrudeGeometry(s, {depth: d - 0.3, bevelEnabled: true, bevelThickness: 0.15, bevelSize: 0.15, bevelSegments: 4, curveSegments: 10}); g.translate(0, 0, -(d - 0.3) / 2); const o = new T.Mesh(g, m); o.position.set(x, y, z); cena.add(o); return o; };
  cxa(5.0, 8.2, 5.6, -0.2, 7.9, -0.6, creme, 0.9);                  // cabeça
  cxa(24, 4.4, 5.2, 10.5, 9.9, -0.6, creme, 1.0);                    // braço
  cxa(5.6, 18, 5.4, 20.4, 3.0, -0.6, creme, 0.9);                    // coluna
  cxa(23, 0.5, 0.2, 10.5, 9.2, 2.15, azul, 0.2);
  const vol = new T.Mesh(new T.CylinderGeometry(2.3, 2.3, 1.0, 48), azul); vol.rotation.z = Math.PI / 2; vol.position.set(23.9, 9.6, -0.6); cena.add(vol); S.vol = vol;
  for (let i = 0; i < 3; i++) { const d = new T.Mesh(new T.CylinderGeometry(0.7, 0.7, 0.4, 32), cinza); d.rotation.x = Math.PI / 2; d.position.set(6.5 + i * 3.6, 10.6, 2.3); cena.add(d); const p = new T.Mesh(new T.BoxGeometry(0.12, 0.6, 0.1), creme); p.position.set(6.5 + i * 3.6, 10.8, 2.55); cena.add(p); }
  const car = new T.Mesh(new T.CylinderGeometry(0.85, 0.95, 2.4, 32), new T.MeshStandardMaterial({color: 0xe23b3b, roughness: 0.8})); car.position.set(12, 13.4, -0.6); cena.add(car);
  // base (braço livre) em duas metades: atrás fixa; frente some no corte
  const fundo = new T.Mesh(new T.BoxGeometry(30, 5.4, 0.3), std(0xcfc9bd)); fundo.position.set(9, -3.3, -2.9); cena.add(fundo);
  const chB = new T.Mesh(new T.BoxGeometry(30, 0.3, 6), std(0xcfc9bd)); chB.position.set(9, -5.95, -0.2); cena.add(chB);
  const latE = new T.Mesh(new T.BoxGeometry(0.3, 5.4, 6), std(0xd9d3c7)); latE.position.set(-5.9, -3.3, -0.2); cena.add(latE);
  S.frenteM = std(0xf3efe6, {transparent: true, roughness: 0.25}); const fr = new T.Mesh(new T.BoxGeometry(30.2, 5.6, 0.35), S.frenteM); fr.position.set(9, -3.3, 2.85); cena.add(fr);
  S.chapaM = std(0xc8d0da, {metalness: 0.85, roughness: 0.25});
  for (const [w, x] of [[5.5, -3.15], [23.4, 12.1]]) { const c = new T.Mesh(new T.BoxGeometry(w, 0.16, 2.9), S.chapaM); c.position.set(x, -ESP - 0.1, -1.47); cena.add(c); }
  for (const z of [-1.95]) { const c = new T.Mesh(new T.BoxGeometry(0.85, 0.16, 1.9), S.chapaM); c.position.set(0, -ESP - 0.1, z); cena.add(c); }
  // ---------- agulha, barra e calcador ----------
  S.ag = new T.Group(); cena.add(S.ag);
  const pn = [[0.0, 0], [0.03, 0.12], [0.075, 0.45], [0.085, 0.9], [0.085, 4.2], [0.15, 4.4], [0.15, 6.0], [0, 6.0]].map(p => new T.Vector2(...p));
  const n = new T.Mesh(new T.LatheGeometry(pn, 24), aco); S.ag.add(n);
  S.furoM = std(0x0b0d12, {emissive: 0xffd23c, emissiveIntensity: 0}); const furo = new T.Mesh(new T.CylinderGeometry(0.04, 0.04, 0.2, 14), S.furoM); furo.rotation.x = Math.PI / 2; furo.scale.set(1, 1, 2.4); furo.position.y = 0.42; S.ag.add(furo);
  S.anelF = new T.Mesh(new T.TorusGeometry(0.24, 0.022, 10, 40), new T.MeshBasicMaterial({color: 0xffd23c, transparent: true, depthTest: false})); S.anelF.position.set(0, 0.42, 0.2); S.ag.add(S.anelF);
  const bar = new T.Mesh(new T.CylinderGeometry(0.28, 0.28, 6, 24), aco); bar.position.y = 8.6; S.ag.add(bar); const pre = new T.Mesh(new T.CylinderGeometry(0.42, 0.42, 0.9, 24), escuro); pre.position.y = 5.7; S.ag.add(pre);
  const calc = new T.Group(); cena.add(calc); for (const x of [-0.42, 0.42]) { const p = new T.Mesh(new T.BoxGeometry(0.46, 0.14, 2.6), aco); p.position.set(x, 0.09, -0.9); calc.add(p); } const pz = new T.Mesh(new T.BoxGeometry(1.3, 0.14, 1.2), aco); pz.position.set(0, 0.09, -1.8); calc.add(pz); const h = new T.Mesh(new T.CylinderGeometry(0.17, 0.17, 5, 16), aco); h.position.set(0, 2.6, -1.4); calc.add(h);
  // estica-fio (alavanca na frente da cabeça)
  S.est = new T.Mesh(new T.BoxGeometry(0.5, 0.3, 0.22), aco); cena.add(S.est);
  // ---------- tecido ----------
  const listra = document.createElement('canvas'); listra.width = 256; listra.height = 64; const c2 = listra.getContext('2d'); c2.fillStyle = '#3f5f97'; c2.fillRect(0, 0, 256, 64); for (let i = 0; i < 900; i++) { c2.strokeStyle = i % 2 ? 'rgba(255,255,255,0.10)' : 'rgba(10,20,50,0.14)'; const x = (i * 37) % 256, y = (i * 23) % 64; c2.beginPath(); c2.moveTo(x, y); c2.lineTo(x + 5, y + 5); c2.stroke(); }
  S.tx = [0, 1].map(k => { const t = new T.CanvasTexture(listra); t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(9, 3); t.colorSpace = T.SRGBColorSpace; return t; });
  const pano = (y, cor, t) => { const m = new T.Mesh(new T.BoxGeometry(26, ESP / 2 - 0.015, 9), std(cor, {map: t, roughness: 0.95, metalness: 0})); m.position.set(0, y, -4.5); cena.add(m); return m; };
  pano(-ESP * 0.25, 0xffffff, S.tx[0]); pano(-ESP * 0.75, 0xd8c7ff, S.tx[1]);
  // ---------- gancho e bobina ----------
  S.gan = new T.Group(); S.gan.position.set(0, YG, 0); cena.add(S.gan);
  S.ganM = std(0xe9b949, {metalness: 0.9, roughness: 0.22, emissive: 0xffa000, emissiveIntensity: 0, side: T.DoubleSide});
  const sh = new T.Shape(), a0 = 0.0, a1 = Math.PI * 1.55;       // crescente: ponta afiada no ângulo 0 (sentido horário na frente)
  sh.moveTo((RG + 0.24) * Math.cos(a0), (RG + 0.24) * Math.sin(a0) + 0.0); for (let i = 1; i <= 50; i++) { const a = a0 + (a1 - a0) * i / 50, R = RG + 0.24 - 0.0; sh.lineTo(R * Math.cos(a), R * Math.sin(a)); }
  for (let i = 50; i >= 1; i--) { const u = i / 50, a = a0 + (a1 - a0) * u, R = RG + 0.2 - 0.26 * Math.min(1, u * 3.2); sh.lineTo(R * Math.cos(a), R * Math.sin(a)); }
  const gg = new T.ExtrudeGeometry(sh, {depth: 0.34, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.03, bevelSegments: 2, curveSegments: 40}); gg.translate(0, 0, -0.17); S.gan.add(new T.Mesh(gg, S.ganM));
  const disco = new T.Mesh(new T.CylinderGeometry(RG + 0.1, RG + 0.1, 0.12, 48), escuro); disco.rotation.x = Math.PI / 2; disco.position.set(0, YG, -0.62); cena.add(disco);
  const ex = new T.Mesh(new T.CylinderGeometry(0.22, 0.22, 2.2, 20), aco); ex.rotation.x = Math.PI / 2; ex.position.set(0, YG, -1.7); cena.add(ex);
  S.bob = new T.Group(); S.bob.position.set(0, YG, 0); cena.add(S.bob);
  S.fioAz = new T.MeshStandardMaterial({color: 0x2a86ff, roughness: 0.55, emissive: 0x1050ff, emissiveIntensity: 0.15});
  const rolo = new T.Mesh(new T.CylinderGeometry(RB - 0.12, RB - 0.12, 0.42, 48), S.fioAz); rolo.rotation.x = Math.PI / 2; S.bob.add(rolo);
  for (let i = 0; i < 7; i++) { const q = new T.Mesh(new T.TorusGeometry(RB - 0.12, 0.035, 8, 60), S.fioAz); q.position.z = -0.19 + i * 0.063; S.bob.add(q); }
  for (const z of [-0.25, 0.25]) { const f = new T.Mesh(new T.RingGeometry(0.18, RB, 48), new T.MeshStandardMaterial({color: 0xe6ecf3, metalness: 0.7, roughness: 0.2, side: T.DoubleSide, transparent: true, opacity: z > 0 ? 0.42 : 1})); f.position.z = z; S.bob.add(f); for (let k = 0; k < 5; k++) { const o = new T.Mesh(new T.CircleGeometry(0.08, 16), std(0x39414e)); o.position.set(0.42 * Math.cos(k * 1.257), 0.42 * Math.sin(k * 1.257), z + 0.003 * Math.sign(z)); S.bob.add(o); } }
  S.halo = A.brilho(T, 0x3aa0ff, 4.4); S.halo.position.set(0, YG, -0.4); cena.add(S.halo);
  // ---------- fios (tubos refeitos a cada quadro) ----------
  S.verM = new T.MeshStandardMaterial({color: 0xff3b36, roughness: 0.5, emissive: 0xff1a10, emissiveIntensity: 0.22});
  S.fio = (m) => { const o = new T.Mesh(new T.BufferGeometry(), m); o.frustumCulled = false; cena.add(o); return o; };
  S.f1 = S.fio(S.verM); S.f2 = S.fio(S.verM); S.f3 = S.fio(S.fioAz); S.f4 = S.fio(S.verM); S.f5 = S.fio(S.fioAz);
};

function tubo(S, o, pts, n, raio = 0.05, tens = 0.35) {
  const T = S.T, c = new T.CatmullRomCurve3(pts.map(p => new T.Vector3(...p)), false, 'catmullrom', tens);
  o.geometry.dispose(); o.geometry = new T.TubeGeometry(c, n, raio, 8, false);
}

window.posar = (e) => {
  const S = window._S, cam = window._cam, f = e.fase, k = Math.floor(f), u = f - k, y = agulha(u), furo = y + 0.42;
  S.ag.position.set(0, y, 0.0);
  const mv = anda(f); S.tx.forEach((t, i) => { t.offset.x = -((mv * PASSO) / 26) * 9; });
  S.corpoM.forEach(m => { m.opacity = e.corpo; m.depthWrite = e.corpo > 0.6; m.visible = e.corpo > 0.02; });
  S.frenteM.opacity = 1 - e.corte; S.frenteM.visible = e.corte < 0.98; S.frenteM.depthWrite = e.corte < 0.4;
  S.vol.rotation.x = f * 2 * Math.PI;
  // gancho: ponta no topo (90°) quando u = 0,6; gira no sentido horário, 2 voltas por ponto (uma vazia)
  const ang = u < 0.6 ? Math.PI / 2 + (0.6 - u) / 0.6 * 2 * Math.PI : u < 0.93 ? Math.PI / 2 - (u - 0.6) / 0.33 * 1.75 * Math.PI : Math.PI / 2 - 1.75 * Math.PI - (u - 0.93) / 0.07 * 0.25 * Math.PI;
  S.gan.rotation.z = ang; S.bob.rotation.z = -mv * 0.5;
  S.ganM.emissiveIntensity = 0.5 * e.brGancho; S.halo.material.opacity = 0.55 * e.brBobina; S.fioAz.emissiveIntensity = 0.15 + 0.6 * e.brBobina;
  S.furoM.emissiveIntensity = 1.5 * e.brFuro; S.anelF.material.opacity = e.brFuro; S.anelF.scale.setScalar(1 + 0.15 * Math.sin(e.t * 7));
  // estica-fio: desce enquanto a laçada cresce e sobe rápido no fim (aperta o ponto)
  const est = u < 0.93 ? 6.4 - 2.4 * sm(0.1, 0.85, u) : 4.0 + 2.4 * sm(0.93, 1.0, u); S.est.position.set(-1.6, est + 2.2, 2.6);
  // último ponto pronto: fica em x = -PASSO * (fração já andada)
  const xa = -PASSO * (mv - k), zf = 0.11, yM = -ESP / 2;   // xa: onde está o furo do ponto anterior (0 -> -PASSO)
  // linha de cima: carretel -> estica-fio -> guia -> furo da agulha
  tubo(S, S.f1, [[3.2, 12.4, 2.4], [-1.2, 11.0, 2.7], [-1.6, est + 2.2, 2.75], [-0.35, 5.2, 1.6], [0.02, Math.max(furo + 1.4, 2.2), 0.3], [0.02, furo + 0.5, 0.17], [0, furo, 0.1]], 60, 0.05);
  // do furo da agulha até o ponto anterior, passando pela laçada / gancho
  const ant = [xa - PASSO, yM + 0.03, zf], sai = [xa - PASSO + 0.09, 0.06, zf + 0.04];
  let pts;
  if (u < 0.27) { const folga = 0.25 * (1 - sm(0, 0.27, u)); pts = [ant, sai, [(xa - PASSO) * 0.5, Math.max(0.1, furo * 0.45) + folga * 0.2, zf + 0.12], [0, furo, 0.1]]; }
  else if (u < 0.6) {   // desce pelo pano; na volta sobra linha e a laçada estufa para a direita
    const b = sm(0.5, 0.6, u), lo = agulha(0.5) + 0.42;
    pts = [ant, sai, [-0.16, 0.07, zf + 0.05], [-0.1, -0.1, zf], [-0.1, -ESP - 0.05, zf], [-0.1 + 0.62 * b, (furo + lo) / 2 + 0.12, zf + 0.16 * b], [0.02 + 0.42 * b, lo - 0.12 * b, zf + 0.1 * b], [0, furo, 0.1]];
  } else if (u < 0.93) {   // o gancho leva a laçada em volta da bobina: um lado passa na frente, o outro atrás
    const a = ang + 0.02, R = RG + 0.2, g = sm(0.6, 0.66, u), fim = sm(0.86, 0.93, u);
    let px = R * Math.cos(a), py = YG + R * Math.sin(a); px = 0.3 * (1 - g) + px * g; py = (agulha(0.5) + 0.35) * (1 - g) + py * g; py += (0 - ESP - py) * fim * 0.9; px *= 1 - fim;
    const lado = (z) => [px * 0.5 + (px > 0 ? 0.1 : -0.1), (py - ESP) / 2, z];
    S.vai = [[-0.1, -ESP - 0.1, zf], lado(0.46 * (1 - fim) + zf * fim), [px, py, 0.25 * (1 - fim)]];
    pts = [ant, sai, [-0.16, 0.07, zf + 0.05], [-0.1, -0.1, zf], ...S.vai, lado(-0.5 * (1 - fim) + 0.02), [0.05, -ESP - 0.08, 0.02], [0.03, Math.min(-0.05, furo - 0.25), 0.08], [0, furo, 0.1]];
    if (furo > -ESP) pts = [ant, sai, [-0.16, 0.07, zf + 0.05], [-0.1, -0.1, zf], ...S.vai, lado(-0.5 * (1 - fim) + 0.02), [0.05, -ESP - 0.08, 0.02], [0.05, -0.05, 0.05], [0.03, Math.max(0.1, furo * 0.5), 0.08], [0, Math.max(furo, 0.16), 0.1]];
  } else {   // aperta: o nó sobe para o meio do pano e o tecido anda
    const w = sm(0.93, 0.985, u), dep = (-ESP - 0.18) * (1 - w) + (yM - 0.02) * w, xf = xa;
    pts = [ant, sai, [xf - 0.12, 0.06, zf + 0.04], [xf - 0.05, dep * 0.5, zf], [xf, dep, zf], [xf + 0.06, dep * 0.5, zf], [xf + 0.12, 0.1, zf + 0.04], [(xf) * 0.4, Math.max(0.2, furo * 0.5), 0.12], [0, furo, 0.1]];
  }
  tubo(S, S.f2, pts, 110, 0.05, 0.3);
  // linha da bobina: da bobina ao último nó, por baixo do pano
  const ab = 1.15, bx = (RB - 0.1) * Math.cos(ab), by = YG + (RB - 0.1) * Math.sin(ab), xn = u >= 0.93 ? xa : xa - PASSO;
  tubo(S, S.f3, [[xn, yM + 0.0, zf + 0.05], [xn + 0.1, -ESP - 0.05, zf + 0.02], [xn * 0.4 + 0.12, -ESP - 0.32, zf], [bx + 0.05, by + 0.5, 0.05], [bx, by, 0.0]], 40, 0.05);
  // pontos prontos: vermelho por cima mergulhando até o meio, azul por baixo subindo até o meio
  const p4 = [], p5 = [], x0 = u >= 0.93 ? xa : xa - PASSO;
  for (let i = 0; i < 11; i++) { const x = x0 - i * PASSO; p4.push([x, yM + 0.02, zf], [x - 0.12, 0.05, zf + 0.04], [x - PASSO / 2, 0.075, zf + 0.05], [x - PASSO + 0.12, 0.05, zf + 0.04]); p5.push([x, yM - 0.02, zf + 0.03], [x - 0.12, -ESP - 0.04, zf + 0.04], [x - PASSO / 2, -ESP - 0.06, zf + 0.05], [x - PASSO + 0.12, -ESP - 0.04, zf + 0.04]); }
  tubo(S, S.f4, p4, 330, 0.05, 0.4); tubo(S, S.f5, p5, 330, 0.05, 0.4);
  cam.fov = e.fov; cam.updateProjectionMatrix(); cam.position.set(...e.cam); cam.lookAt(...e.alvo);
};
