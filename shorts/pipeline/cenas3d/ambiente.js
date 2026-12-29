// Peças de cenário reaproveitáveis nas cenas 3D (importe com: import * as A from 'http://cena.local/ambiente.js').
// Tudo procedural: céu em gradiente com sol, nuvens de esferas, chão de grama, estrada, árvores, morros.

let semente = 11;
export const aleat = () => { semente = (semente * 16807) % 2147483647; return semente / 2147483647; };
export const reiniciar = (s) => { semente = s; };

export function ceu(T, cena, {sol = [0.55, 0.35, -0.75], topo = [0.10, 0.32, 0.72], meio = [0.42, 0.66, 0.93],
                              baixo = [0.82, 0.90, 0.98], neblina = 0xbfd8f2, perto = 120, longe = 700} = {}) {
  const s = new T.Vector3(...sol).normalize();
  const m = new T.Mesh(new T.SphereGeometry(900, 48, 24), new T.ShaderMaterial({
    side: T.BackSide, depthWrite: false, fog: false,
    uniforms: {sol: {value: s}, topo: {value: new T.Vector3(...topo)}, meio: {value: new T.Vector3(...meio)},
               baixo: {value: new T.Vector3(...baixo)}},
    vertexShader: 'varying vec3 v; void main(){ v = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: `varying vec3 v; uniform vec3 sol, topo, meio, baixo;
      void main(){
        float h = clamp(v.y * 0.5 + 0.5, 0.0, 1.0);
        vec3 c = h > 0.5 ? mix(meio, topo, (h - 0.5) * 2.0) : mix(baixo, meio, h * 2.0);
        float d = max(dot(normalize(v), sol), 0.0);
        c += vec3(1.0, 0.92, 0.75) * (pow(d, 600.0) * 3.0 + pow(d, 12.0) * 0.25);
        gl_FragColor = vec4(c, 1.0);
      }`}));
  cena.add(m);
  cena.fog = new T.Fog(neblina, perto, longe);
  cena.add(new T.HemisphereLight(0xdfeaff, 0x7d8f6a, 1.5));
  const luz = new T.DirectionalLight(0xfff3dd, 3.2);
  luz.position.copy(s.clone().multiplyScalar(100));
  cena.add(luz);
  const preenche = new T.DirectionalLight(0xbfd6ff, 0.9);
  preenche.position.set(-s.x * 60, 30, -s.z * 60);
  cena.add(preenche);
  return {ceu: m, luz};
}

export function nuvem(T, cena, x, y, z, tam, mat) {
  const bola = new T.SphereGeometry(1, 16, 12);
  const g = new T.Group();
  const n = 7 + Math.floor(aleat() * 6);
  for (let i = 0; i < n; i++) {
    const m = new T.Mesh(bola, mat);
    const rr = tam * (0.45 + aleat() * 0.55);
    m.scale.set(rr * 1.3, rr * 0.8, rr);
    m.position.set((aleat() - 0.5) * tam * 3.2, (aleat() - 0.2) * tam * 0.7, (aleat() - 0.5) * tam * 1.8);
    g.add(m);
  }
  g.position.set(x, y, z);
  cena.add(g);
  return g;
}

export function nuvens(T, cena, {n = 20, y = [40, 70], x = [-400, 400], z = [-400, -150], tam = [8, 16]} = {}) {
  const mat = new T.MeshStandardMaterial({color: 0xffffff, roughness: 1, emissive: 0x9fb4c8, emissiveIntensity: 0.3});
  const lista = [];
  for (let i = 0; i < n; i++) {
    lista.push(nuvem(T, cena, x[0] + aleat() * (x[1] - x[0]), y[0] + aleat() * (y[1] - y[0]),
                     z[0] + aleat() * (z[1] - z[0]), tam[0] + aleat() * (tam[1] - tam[0]), mat));
  }
  return lista;
}

export function grama(T, cena, {tam = 1200, cor = 0x5f8f3a, y = 0} = {}) {
  // chão com variação de cor por vértice (manchas), para não ficar chapado
  const g = new T.PlaneGeometry(tam, tam, 120, 120);
  g.rotateX(-Math.PI / 2);
  const c = new T.Color(cor), cores = [];
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i);
    const k = 0.85 + 0.15 * Math.sin(x * 0.07) * Math.cos(z * 0.05) + 0.08 * (aleat() - 0.5);
    cores.push(c.r * k, c.g * k, c.b * k);
  }
  g.setAttribute('color', new T.Float32BufferAttribute(cores, 3));
  const m = new T.Mesh(g, new T.MeshStandardMaterial({vertexColors: true, roughness: 1}));
  m.position.y = y;
  cena.add(m);
  return m;
}

export function estrada(T, cena, {comp = 1200, larg = 7, y = 0.01} = {}) {
  // ao longo de x; faixa central tracejada e linhas brancas laterais
  const asfalto = new T.Mesh(new T.PlaneGeometry(comp, larg), new T.MeshStandardMaterial({color: 0x34373d, roughness: 0.9}));
  asfalto.rotation.x = -Math.PI / 2; asfalto.position.y = y; cena.add(asfalto);
  const branco = new T.MeshStandardMaterial({color: 0xf2f2ea, roughness: 0.6});
  const amarelo = new T.MeshStandardMaterial({color: 0xf2c230, roughness: 0.6});
  for (const z of [-larg / 2 + 0.25, larg / 2 - 0.25]) {
    const l = new T.Mesh(new T.PlaneGeometry(comp, 0.15), branco);
    l.rotation.x = -Math.PI / 2; l.position.set(0, y + 0.005, z); cena.add(l);
  }
  for (let x = -comp / 2; x < comp / 2; x += 6) {
    const t = new T.Mesh(new T.PlaneGeometry(3, 0.15), amarelo);
    t.rotation.x = -Math.PI / 2; t.position.set(x, y + 0.005, 0); cena.add(t);
  }
  return asfalto;
}

export function arvore(T, cena, x, z, {altura = 6, copa = 2.6, tronco = 0.35, cor = 0x3f7a2e} = {}) {
  // tronco com casca irregular + copa de esferas; devolve {grupo, copa} para animar (balançar)
  const g = new T.Group();
  const tg = new T.CylinderGeometry(tronco * 0.8, tronco * 1.15, altura * 0.55, 14, 8);
  const p = tg.attributes.position;
  for (let i = 0; i < p.count; i++) {  // casca: pequenas irregularidades
    const k = 1 + 0.08 * Math.sin(p.getY(i) * 9 + Math.atan2(p.getZ(i), p.getX(i)) * 5);
    p.setX(i, p.getX(i) * k); p.setZ(i, p.getZ(i) * k);
  }
  tg.computeVertexNormals();
  const t = new T.Mesh(tg, new T.MeshStandardMaterial({color: 0x6b4a32, roughness: 0.95}));
  t.position.y = altura * 0.275; g.add(t);
  const copaG = new T.Group(); copaG.position.y = altura * 0.62;
  const folha = new T.MeshStandardMaterial({color: cor, roughness: 0.9, flatShading: true});
  const bola = new T.IcosahedronGeometry(1, 1);
  for (let i = 0; i < 9; i++) {
    const m = new T.Mesh(bola, folha);
    const r = copa * (0.45 + aleat() * 0.35);
    m.scale.setScalar(r);
    m.position.set((aleat() - 0.5) * copa * 1.3, (aleat() - 0.2) * copa * 0.9, (aleat() - 0.5) * copa * 1.3);
    copaG.add(m);
  }
  g.add(copaG);
  g.position.set(x, 0, z);
  cena.add(g);
  return {grupo: g, copa: copaG, tronco: t};
}

export function morros(T, cena, {n = 14, dist = 380, cor = 0x7fa86a} = {}) {
  const mat = new T.MeshStandardMaterial({color: cor, roughness: 1, flatShading: true});
  for (let i = 0; i < n; i++) {
    const a = -Math.PI * 0.95 + aleat() * Math.PI * 0.9;
    const r = 60 + aleat() * 70;
    const m = new T.Mesh(new T.SphereGeometry(1, 12, 8, 0, Math.PI * 2, 0, Math.PI / 2), mat);
    m.scale.set(r, 20 + aleat() * 40, r * 0.7);
    m.position.set(Math.cos(a) * dist, 0, Math.sin(a) * dist);
    cena.add(m);
  }
}

export function reflexos(T, r, cena, {forca = 0.6, ceuC = 0xbfd6f2, chaoC = 0x3a3d44, luzC = 0xffffff} = {}) {
  // mapa de reflexo simples (caixa com painéis de luz): sem ele os metais (metalness alto) saem quase pretos
  const s = new T.Scene();
  const cx = (w, h, d, x, y, z, cor, k = 1) => {
    const m = new T.Mesh(new T.BoxGeometry(w, h, d), new T.MeshBasicMaterial({color: new T.Color(cor).multiplyScalar(k), side: T.DoubleSide}));
    m.position.set(x, y, z); s.add(m);
  };
  cx(20, 0.1, 20, 0, -5, 0, chaoC); cx(20, 0.1, 20, 0, 8, 0, ceuC);
  for (const [x, z, w, d] of [[-10, 0, 0.1, 20], [10, 0, 0.1, 20], [0, -10, 20, 0.1], [0, 10, 20, 0.1]]) cx(w, 14, d, x, 1, z, ceuC, 0.55);
  cx(6, 0.1, 3, -2, 7.5, 3, luzC, 9); cx(0.1, 5, 3, 9.5, 2, 4, luzC, 5); cx(3, 5, 0.1, -5, 2, 9.5, luzC, 4);
  const g = new T.PMREMGenerator(r);
  cena.environment = g.fromScene(s, 0.04).texture;
  cena.environmentIntensity = forca;
  g.dispose();
}

export function brilho(T, cor, tam) {   // halo aditivo (sprite radial)
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.35, 'rgba(255,255,255,0.35)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g; x.fillRect(0, 0, 128, 128);
  const m = new T.SpriteMaterial({map: new T.CanvasTexture(c), color: cor, transparent: true, depthWrite: false, blending: T.AdditiveBlending});
  const sp = new T.Sprite(m); sp.scale.setScalar(tam); return sp;
}

export function jato(T, {cor = 0xf4f7fa, faixa = 0x1c4fa3, cauda = 0x1c4fa3, tanques = false} = {}) {
  // jato de longo curso (~62 m, nariz em +x, centro da fuselagem na origem). Devolve {g, asaM (materiais das asas),
  // fans, trem (grupo), rodas, bicos [Vector3] (saídas de combustível), nivel(f) (combustível 0..1)}
  const g = new T.Group(), RF = 3.05;
  const std = (c, o = {}) => new T.MeshStandardMaterial({color: c, metalness: 0.35, roughness: 0.28, ...o});
  const casco = std(cor), azul = std(faixa), rabo = std(cauda), cinza = std(0xaab3bd, {metalness: 0.8, roughness: 0.25}), escuro = std(0x161b24, {metalness: 0.5, roughness: 0.2});
  const pf = [[0.02, 31.5], [0.75, 31.2], [1.5, 30.2], [2.2, 28.6], [2.75, 26.4], [RF, 23.5], [RF, -12], [2.85, -17], [2.3, -23], [1.5, -28], [0.55, -31.5], [0.05, -32]].map(p => new T.Vector2(...p));
  const c = new T.CatmullRomCurve3(pf.map(p => new T.Vector3(p.x, p.y, 0)), false, 'catmullrom', 0.2).getPoints(90).map(p => new T.Vector2(Math.max(0.01, p.x), p.y));
  const lg = new T.LatheGeometry(c, 56); lg.rotateZ(-Math.PI / 2); const p = lg.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i); if (x < -12) p.setY(i, p.getY(i) + (-12 - x) * 0.055); if (x > 24) p.setY(i, p.getY(i) - (x - 24) * 0.08); } lg.computeVertexNormals();
  g.add(new T.Mesh(lg, casco));
  for (const z of [-1, 1]) {
    for (let x = 21; x > -19; x -= 1.02) { if (Math.abs(x - 6) < 0.6) continue; const j = new T.Mesh(new T.BoxGeometry(0.36, 0.52, 0.06), escuro); j.position.set(x, 0.75, z * (RF * 0.975)); j.rotation.x = -z * 0.24; g.add(j); }
    const f = new T.Mesh(new T.BoxGeometry(38, 0.32, 0.05), azul); f.position.set(2.5, -0.35, z * (RF + 0.005)); g.add(f);
    const v = new T.Mesh(new T.BoxGeometry(1.7, 0.75, 0.1), escuro); v.position.set(28.0, 1.0, z * 1.72); v.rotation.set(-z * 0.5, z * 0.52, -0.22); g.add(v);
  }
  const vf = new T.Mesh(new T.BoxGeometry(0.1, 0.8, 1.9), escuro); vf.position.set(29.1, 0.95, 0); vf.rotation.z = 0.9; g.add(vf);
  // superfície afilada com perfil: seções (x da ponta de ataque, corda, y, z, espessura)
  const sup = (secs, mat) => {
    const N = 22, pos = [], idx = [], per = []; for (let i = 0; i < N; i++) { const a = i / N * Math.PI * 2, u = 0.5 + 0.5 * Math.cos(a), e = 0.6 * (0.2969 * Math.sqrt(1 - u) - 0.126 * (1 - u) - 0.3516 * (1 - u) ** 2 + 0.2843 * (1 - u) ** 3 - 0.1036 * (1 - u) ** 4) * 5; per.push([u, (Math.sin(a) >= 0 ? 1 : -0.7) * Math.max(0, e)]); }
    secs.forEach(([x, cd, y, z, esp, vert]) => per.forEach(([u, h]) => pos.push(x - cd * (1 - u), vert ? y : y + h * esp, vert ? z + h * esp : z)));
    for (let s = 0; s < secs.length - 1; s++) for (let i = 0; i < N; i++) { const a = s * N + i, b = s * N + (i + 1) % N; idx.push(a, b, a + N, b, b + N, a + N); }
    const o = secs.length - 1; for (let i = 1; i < N - 1; i++) idx.push(o * N, o * N + i, o * N + i + 1);
    const q = new T.BufferGeometry(); q.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); q.setIndex(idx); q.computeVertexNormals(); mat.side = T.DoubleSide; return new T.Mesh(q, mat);
  };
  const asaM = std(0xdfe5ec, {transparent: true}), secA = (l) => [[9.5, 13.5, -1.5, l * 2.2, 1.7], [3.2, 8.2, -1.05, l * 10.5, 1.05], [-8.6, 3.4, 0.35, l * 29, 0.42], [-10.4, 1.5, 1.2, l * 31.5, 0.15]];
  const fans = [], bicos = [], comb = []; const combM = new T.MeshStandardMaterial({color: 0xffa51f, emissive: 0xff8000, emissiveIntensity: 0.75, roughness: 0.25, transparent: true, opacity: 0.95});
  for (const l of [-1, 1]) {
    g.add(sup(secA(l), asaM)); bicos.push(new T.Vector3(-11.4, 0.1, l * 26.5));
    if (tanques) for (let k = 0; k < 4; k++) {   // 4 tanques por asa, com nível que baixa
      const z0 = 3.4 + k * 5.4, z1 = z0 + 4.9, sx = (z) => z < 10.5 ? [9.5 + (z - 2.2) / 8.3 * -6.3, 13.5 - (z - 2.2) / 8.3 * 5.3, -1.5 + (z - 2.2) / 8.3 * 0.45] : [3.2 - (z - 10.5) / 18.5 * 11.8, 8.2 - (z - 10.5) / 18.5 * 4.8, -1.05 + (z - 10.5) / 18.5 * 1.4];
      const v = []; for (const y of [0, 1]) for (const z of [z0, z1]) { const [x, cd, yy] = sx(z), e = 0.9 - 0.13 * k; for (const u of [0.18, 0.68]) v.push([x - cd * u, yy - e * 0.42 + y * e, l * z]); }
      const q = new T.BufferGeometry(); q.setAttribute('position', new T.Float32BufferAttribute(v.flat(), 3)); q.setIndex([0, 1, 2, 1, 3, 2, 4, 6, 5, 5, 6, 7, 0, 4, 1, 1, 4, 5, 2, 3, 6, 3, 7, 6, 0, 2, 4, 2, 6, 4, 1, 5, 3, 3, 5, 7]); const nn = q.toNonIndexed(); nn.computeVertexNormals(); const mm = combM; mm.side = T.DoubleSide; const m = new T.Mesh(nn, mm); m.renderOrder = -1; g.add(m); comb.push({m, base: nn.attributes.position.array.slice(), k});
    }
    g.add(sup([[-22.5, 6.2, 1.1, l * 0.9, 0.55], [-28.0, 2.4, 1.7, l * 10.4, 0.2]], casco));
    // motor
    const M = new T.Group(); M.position.set(6.4, -3.1, l * 9.6); g.add(M);
    const nf = [[1.42, 2.7], [1.62, 2.75], [1.78, 2.2], [1.82, 0.6], [1.62, -1.6], [1.3, -2.5], [1.2, -2.5], [1.4, 0], [1.45, 2.2], [1.42, 2.7]].map(a => new T.Vector2(...a)); const ng = new T.LatheGeometry(nf, 44); ng.rotateZ(-Math.PI / 2); casco.side = T.DoubleSide; M.add(new T.Mesh(ng, casco));
    const lab = new T.Mesh(new T.TorusGeometry(1.52, 0.13, 12, 44), cinza); lab.rotation.y = Math.PI / 2; lab.position.x = 2.66; M.add(lab);
    const cone = new T.Mesh(new T.CylinderGeometry(0.85, 0.35, 2.6, 28), cinza); cone.rotation.z = Math.PI / 2 * -1; cone.scale.y = -1; cone.position.x = -3.1; M.add(cone);
    const F = new T.Group(); F.position.x = 1.9; M.add(F); for (let i = 0; i < 20; i++) { const b = new T.Mesh(new T.BoxGeometry(0.06, 1.05, 0.34), cinza), a = i / 20 * 6.2832; b.position.set(0, Math.cos(a) * 0.88, Math.sin(a) * 0.88); b.rotation.set(a, 0.7, 0, 'XYZ'); F.add(b); } const cb = new T.Mesh(new T.SphereGeometry(0.4, 20, 14), escuro); F.add(cb); const fdo = new T.Mesh(new T.CircleGeometry(1.4, 36), escuro); fdo.rotation.y = Math.PI / 2; fdo.position.x = 1.6; M.add(fdo); fans.push(F);
    const pil = new T.Mesh(new T.BoxGeometry(5.2, 1.4, 0.4), casco); pil.position.set(-1.0, 1.9, 0); pil.rotation.z = -0.12; M.add(pil);
  }
  g.add(sup([[-20.5, 9.2, 2.6, 0, 0.6, 1], [-28.6, 3.6, 12.4, 0, 0.28, 1]], rabo));
  // trem de pouso
  const trem = new T.Group(); g.add(trem); const rodas = [], pneu = std(0x15171b, {roughness: 0.9, metalness: 0});
  const perna = (x, z, h, n, R) => { const q = new T.Mesh(new T.CylinderGeometry(0.22, 0.22, h, 12), cinza); q.position.set(x, -2.2 - h / 2, z); trem.add(q); for (let i = 0; i < n; i++) for (const d of [-0.62, 0.62]) { const w = new T.Group(); w.position.set(x + (i - (n - 1) / 2) * 1.55, -2.2 - h, z + d); const a = new T.Mesh(new T.CylinderGeometry(R, R, 0.5, 26), pneu); a.rotation.x = Math.PI / 2; w.add(a); const c3 = new T.Mesh(new T.CylinderGeometry(R * 0.5, R * 0.5, 0.52, 18), cinza); c3.rotation.x = Math.PI / 2; w.add(c3); const mk = new T.Mesh(new T.BoxGeometry(R * 0.9, 0.12, 0.54), azul); w.add(mk); trem.add(w); rodas.push(w); } };
  perna(23, 0, 3.4, 1, 0.55); perna(-3.5, 4.6, 3.25, 3, 0.7); perna(-3.5, -4.6, 3.25, 3, 0.7);
  const nivel = (f) => comb.forEach(({m, base, k}) => { const a = m.geometry.attributes.position, ff = Math.min(1, Math.max(0.03, f)); let lo = 1e9, hi = -1e9; m.visible = f > 0.01; for (let i = 1; i < base.length; i += 3) { lo = Math.min(lo, base[i]); hi = Math.max(hi, base[i]); } const e = 0.9 - 0.13 * k; for (let i = 0; i < base.length; i += 3) { const x = base[i], z = Math.abs(base[i + 2]), yy = z < 10.5 ? -1.5 + (z - 2.2) / 8.3 * 0.45 : -1.05 + (z - 10.5) / 18.5 * 1.4, y0 = yy - e * 0.42; a.array[i + 1] = y0 + (base[i + 1] - y0) * ff; } a.needsUpdate = true; });
  return {g, asaM, casco, fans, trem, rodas, bicos, nivel, base: -2.2 - 3.25 - 0.7};
}

export function varrer(T, mundo, perfil, s0, s1, passo, mat) {   // perfil fechado [[z, y]...] ao longo do caminho
  const n = Math.ceil((s1 - s0) / passo), m = perfil.length, pos = [], idx = [];
  for (let i = 0; i <= n; i++) for (const [z, y] of perfil) pos.push(...mundo(s0 + (s1 - s0) * i / n, 0, y, z));
  for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const a = i * m + j, b = i * m + (j + 1) % m; idx.push(a, b, a + m, b, b + m, a + m); }
  let g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g = g.toNonIndexed(); g.computeVertexNormals();
  const o = new T.Mesh(g, mat); o.userData = {s0, s1, n, m}; mat.side = T.DoubleSide; return o;
}

export function vagoes(T, mm) {   // fábrica de vagões de 13,2 m (frente em +x, trilho em y = 0); mm(cor, opções) cria os materiais
  const verm = mm(0xd62f2a, {metalness: 0.35, roughness: 0.25}), cinza = mm(0xe9edf1, {metalness: 0.4, roughness: 0.3}), vid = mm(0x16202e, {metalness: 0.7, roughness: 0.08}), preto = mm(0x23272e, {roughness: 0.8}), farol = mm(0xfff4cf, {emissive: 0xfff0b8, emissiveIntensity: 2});
  const secao = (k) => { const s = new T.Shape(), w = 1.42 * k, y0 = 0.75, y1 = 0.75 + 2.75 * k, q = 0.42 * k; s.moveTo(-w, y0); s.lineTo(w, y0); s.lineTo(w, y1 - q); s.quadraticCurveTo(w, y1, w - q, y1); s.lineTo(-w + q, y1); s.quadraticCurveTo(-w, y1, -w, y1 - q); s.closePath(); return s; };
  return (cab) => {
    const g = new T.Group(), L = 13.2;
    const corpo = new T.Mesh(new T.ExtrudeGeometry(secao(1), {depth: cab ? L - 3.2 : L, bevelEnabled: false, curveSegments: 10}), cinza); corpo.rotation.y = Math.PI / 2; corpo.position.x = -L / 2; g.add(corpo);
    if (cab) {   // frente aerodinâmica: casca contínua entre seções cada vez menores
      const N = 40, q = secao(1).getSpacedPoints(140), m = q.length, pos = [], idx = [];
      for (let i = 0; i <= N; i++) { const u = i / N, k = Math.max(0.03, Math.pow(1 - Math.pow(u, 2.3), 0.5)), x = L / 2 - 3.2 + 3.4 * u; for (const v of q) pos.push(x, 0.75 + (v.y - 0.75) * (0.42 + 0.58 * k) * (u > 0.999 ? 0.9 : 1) - 0.0 + 0.12 * (1 - k), v.x * (0.25 + 0.75 * k)); }
      for (let i = 0; i < N; i++) for (let j = 0; j < m - 1; j++) { const c0 = i * m + j; idx.push(c0, c0 + m, c0 + 1, c0 + 1, c0 + m, c0 + m + 1); }
      const cor = []; for (let i = 0; i <= N; i++) for (let j = 0; j < m; j++) { const y = pos[(i * m + j) * 3 + 1], z = Math.abs(pos[(i * m + j) * 3 + 2]), u = i / N, vd = u > 0.3 && u < 0.9 && y > 2.25 && z < 1.12; cor.push(...(vd ? [0.012, 0.02, 0.035] : y < 1.05 ? [0.75, 0.78, 0.8] : [0.66, 0.03, 0.025])); }
      const cen = pos.length / 3; pos.push(L / 2 + 0.24, 1.35, 0); for (let j = 0; j < m - 1; j++) idx.push(N * m + j, cen, N * m + j + 1);
      const g3 = new T.BufferGeometry(); g3.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); cor.push(0.66, 0.03, 0.025); g3.setAttribute('color', new T.Float32BufferAttribute(cor, 3)); g3.setIndex(idx); g3.computeVertexNormals(); g.add(new T.Mesh(g3, mm(0xffffff, {vertexColors: true, side: T.DoubleSide, metalness: 0.35, roughness: 0.2})));
      for (const z of [-0.72, 0.72]) { const f = new T.Mesh(new T.SphereGeometry(0.17, 16, 12), farol); f.position.set(L / 2 - 0.42, 1.3, z); g.add(f); } }
    for (const z of [-1.43, 1.43]) { const w = new T.Mesh(new T.BoxGeometry(cab ? L - 4.4 : L - 0.8, 0.85, 0.03), vid); w.position.set(cab ? -1.7 : 0, 2.35, z); g.add(w); const f = new T.Mesh(new T.BoxGeometry(cab ? L - 3.2 : L, 0.42, 0.035), verm); f.position.set(cab ? -1.6 : 0, 1.35, z); g.add(f); }
    if (!cab) { const fo = new T.Mesh(new T.BoxGeometry(0.5, 2.4, 2.5), preto); fo.position.set(L / 2 + 0.2, 2.0, 0); g.add(fo); }
    for (const x of cab ? [-4.3] : [-4.3, 4.3]) { const q = new T.Mesh(new T.BoxGeometry(3.2, 0.45, 2.3), preto); q.position.set(x, 0.62, 0); g.add(q); for (const dx of [-1.1, 1.1]) for (const z of [-0.78, 0.78]) { const rd = new T.Mesh(new T.CylinderGeometry(0.46, 0.46, 0.13, 24), preto); rd.rotation.x = Math.PI / 2; rd.position.set(x + dx, 0.46, z); g.add(rd); } }
    if (cab) { const q = new T.Mesh(new T.BoxGeometry(3.2, 0.4, 2.3), preto); q.position.set(3.2, 0.95, 0); g.add(q); }
    return g;
  };
}
