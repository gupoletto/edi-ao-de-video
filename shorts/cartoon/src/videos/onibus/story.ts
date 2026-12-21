// Timeline of "The Bus That Jumped Tower Bridge" (London, 30 December 1952): shots timed to the voice lines written by
// shorts/pipeline/episodes/toon_onibus.py (timing.json). Story physics: the two bascules between the towers (z = +-27)
// rise from their pivots at different speeds; the bus climbs the south one, leaves its tip, flies over the gap and
// lands on the lower north one. tau = story time in seconds (shot 1 is a slow-motion flash-forward of the jump).
import TIMING from "./timing.json";

export const FPS = 30;
export const TOTAL: number = TIMING.total;
export const D0 = 6.0;
export const HALF = 27;
export const FILES = [-1.65, -0.55, 0.55, 1.65];
export const ROW_GAP = 1.3;
export const COUNT = 0;
export const PARK: V3 = [70, D0, -75];
export type V3 = [number, number, number];

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const easeOut = (u: number) => 1 - (1 - clamp01(u)) ** 4;

const SH = TIMING.shots as { id: number; a: number; b: number }[];
const A = (id: number) => SH[id - 1].a, B = (id: number) => SH[id - 1].b;
const lineAt = (id: number, n: number) => {
  const ls = (TIMING.lines as { shot: number; a: number }[]).filter((l) => l.shot === id);
  return ls[Math.min(n, ls.length - 1)].a;
};
const ts = (f: number) => f / FPS;

// ---------------- story clock: key moments in seconds of real time ----------------
export const T_RISE = ts(A(3)) + 0.6;            // bascules start to rise ("the road in front of him starts to rise")
export const T_FLOOR = ts(lineAt(4, 1)) + 0.3;   // "He floors it"
export const T_JUMP = ts(A(5)) + 0.5;            // leaves the south tip ("The bus flies off")
export let FLIGHT = 0.85; // solved below so the arc meets the north deck
export let T_LAND = T_JUMP + FLIGHT;
export let T_STOP = T_LAND + 4.6;              // stopped on the north bank (~z 40)
/** bascule angles (rad): south rises faster than north; they stop rising after the jump (the bridge-master stops them) */
export const angS = (tau: number) => 0.2 * smooth((tau - T_RISE) / (T_JUMP + 0.2 - T_RISE));
export const angN = (tau: number) => 0.135 * smooth((tau - T_RISE - 0.6) / (T_JUMP + 0.6 - T_RISE));
/** a point at distance s (m) from a pivot along a bascule: south pivot z=-27 (tip toward +z), north pivot z=+27 */
export const onS = (s: number, a: number): [number, number] => [-27 + s * Math.cos(a), D0 + s * Math.sin(a)];
export const onN = (s: number, a: number): [number, number] => [27 - s * Math.cos(a), D0 + s * Math.sin(a)];
/** where the deck sample at nominal z ends up (z', y) */
export const deckAt = (z: number, tau: number): [number, number] =>
  Math.abs(z) > 27 ? [z, D0] : z <= 0 ? onS(z + 27, angS(tau)) : onN(27 - z, angN(tau));

// bus: distance travelled along the road from z0 = -75 (south bank), speeds in m/s
const Z0 = -75;
const V1 = 9, V2 = 5.5;   // cruising, slowing when the road starts to rise
const dist = (tau: number) => {
  // integrate a piecewise speed: V1 until T_RISE, eases down to V2 over 1.4 s, floors to 13 m/s from T_FLOOR
  const n = 200, t0 = 0; let d = 0;
  const v = (t: number) => {
    if (t < T_RISE) return V1;
    if (t < T_FLOOR) return V1 + (V2 - V1) * smooth((t - T_RISE) / 1.4);
    return V2 + (13 - V2) * smooth((t - T_FLOOR) / 1.2);
  };
  const h = Math.max(0, tau - t0) / n;
  for (let i = 0; i < n; i++) d += v(t0 + (i + 0.5) * h) * h;
  return d;
};
// the bus must reach the south tip at T_JUMP: shift the start so dist(T_JUMP) = 27 - Z0 ... + 27 (tip at s = 27)
const D_TIP = dist(T_JUMP);
const START = -D_TIP; // nominal road coordinate at t = 0, so that the bus is at the south tip (s = 27) at T_JUMP
{ // landing: first u where the ballistic arc from the south tip meets the north bascule surface
  const aS = 0.2, v = 13, [z0, y0] = [-27 + 27 * Math.cos(aS), D0 + 27 * Math.sin(aS)];
  for (let u = 0.05; u < 2; u += 0.005) {
    const z = z0 + v * Math.cos(aS) * u, y = y0 + v * Math.sin(aS) * u - 4.9 * u * u;
    const yd = z < 27 ? D0 + (27 - z) * Math.tan(0.135) : D0;
    if (y <= yd) { FLIGHT = u; break; }
  }
  T_LAND = T_JUMP + FLIGHT; T_STOP = T_LAND + 4.6;
}
export type BusState = { z: number; y: number; pitch: number; wheel: number; air: boolean; dust: number };
export const busAt = (tau: number): BusState => {
  if (tau < T_JUMP) {
    const zn = START + dist(tau); // nominal road coordinate
    if (zn < -27) return { z: zn, y: D0, pitch: 0, wheel: zn / 0.5, air: false, dust: -1 };
    const [z, y] = onS(zn + 27, angS(tau));
    return { z, y, pitch: angS(tau), wheel: zn / 0.5, air: false, dust: -1 };
  }
  const aS = angS(T_JUMP), aN = angN(T_LAND);
  const [z0, y0] = onS(27, aS);
  const v = 13, vz = v * Math.cos(aS), vy = v * Math.sin(aS);
  if (tau < T_LAND) {
    const u = tau - T_JUMP;
    return { z: z0 + vz * u, y: y0 + vy * u - 4.9 * u * u, pitch: aS - 0.35 * u, wheel: (D_TIP + v * u) / 0.5, air: true, dust: -1 };
  }
  // landed on the north bascule, rolls down to the bank and stops
  const zl = z0 + vz * FLIGHT, u = tau - T_LAND, D = T_STOP - T_LAND;
  const roll = u < D ? vz * (u - (u * u) / (2 * D)) : vz * D / 2;
  const z = zl + roll;
  const s = 27 - z;
  const y = z < 27 ? onN(s, aN)[1] : D0;
  const bounce = 0.35 * Math.exp(-5 * u) * Math.abs(Math.sin(u * 14));
  return { z, y: y + bounce, pitch: z < 27 ? -aN : 0, wheel: (D_TIP + v * FLIGHT + roll) / 0.5, air: false, dust: u };
};

// ---------------- shots ----------------
export type Light = "day" | "golden";
export type Crowd = "bank" | "none" | "after" | "reward";
export type ShotDef = { id: number; a: number; b: number; light: Light; crowd: Crowd; tau: (t: number) => number; towns?: boolean };
const real = (t: number) => t;
const sd = (id: number, crowd: Crowd, tau: (t: number) => number = real, towns = false): ShotDef =>
  ({ id, a: A(id), b: B(id), light: "day", crowd, tau, towns });
// shot 1: slow-motion flash-forward of the flight; shot 6: slow replay of the jump from the side
const slow1 = (t: number) => T_JUMP - 0.25 + (t - ts(A(1))) * 0.22;
const slow6 = (t: number) => T_JUMP - 0.4 + (t - ts(A(6))) * 0.42;
export const SHOTS: ShotDef[] = [
  sd(1, "bank", slow1, true), sd(2, "bank", real, true), sd(3, "none"), sd(4, "none"), sd(5, "bank", real, true),
  sd(6, "none", slow6), sd(7, "after", (t) => Math.max(t, T_STOP + 0.5)), sd(8, "reward", (t) => Math.max(t, T_STOP + 0.5)),
  sd(9, "bank", (t) => Math.max(t, T_STOP + 0.5), true),
];
export const XFADE: Record<number, number> = { 6: 8, 7: 8 };
export const FLASH_AT = A(2);

export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const layersAt = (f: number): { id: number; alpha: number }[] => {
  for (const s of SHOTS) {
    const x = XFADE[s.id];
    if (x && f >= s.a - x / 2 && f < s.a + x / 2) return [{ id: s.id - 1, alpha: 1 }, { id: s.id, alpha: (f - (s.a - x / 2) + 1) / (x + 1) }];
  }
  return [{ id: shotAt(f).id, alpha: 1 }];
};

// inert stubs used by shared modules
export type BridgeState = { bounce: number; drop: number; snap: number; collapsed: boolean; tau: number };
export const bridgeState = (id: number, t: number): BridgeState => ({ bounce: 0, drop: 0, snap: 0, collapsed: false, tau: SHOTS[id - 1].tau(t) });
export const deckY = (_z: number, _b: BridgeState) => D0;
export const shapeZ = (_z: number) => 0;
export const front = (_tau: number) => 0;
export const marchPhase = (tau: number) => ((tau % 1) + 1) % 1;
export const stomp = (_tau: number) => 0;
export const SNAP = 1e9, DROP0 = 1e9, DROP1 = 1e9, DROP_H = 0;
export const dropW = (_z: number) => 0;
export const dropU = (_tau: number) => 0;
export const ANCHOR: V3 = [-2.7, D0 + 0.62, -37];
export const snapEnd = (_snap: number): V3 => ANCHOR;

// ---------------- camera ----------------
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
type Shot = Partial<Cam> & { pos: V3; look: V3 };
type Key = { f: number; dur?: number; cut?: boolean; s: (f: number) => Shot };
export const glide = (u: number) => { const x = clamp01(u); return x * x * x * (x * (6 * x - 15) + 10); };
const mix = (a: Cam, b: Cam, k: number): Cam => ({
  pos: a.pos.map((v, i) => v + (b.pos[i] - v) * k) as V3, look: a.look.map((v, i) => v + (b.look[i] - v) * k) as V3,
  fov: a.fov + (b.fov - a.fov) * k, roll: a.roll + (b.roll - a.roll) * k,
});
const full = (c: Shot): Cam => ({ fov: 40, roll: 0, ...c });
const run = (keys: Key[], f: number) => {
  let cur = full(keys[0].s(f));
  for (let i = 1; i < keys.length; i++) {
    const k = keys[i];
    if (f < k.f) break;
    cur = k.cut ? full(k.s(f)) : mix(cur, full(k.s(f)), glide((f - k.f) / (k.dur ?? 24)));
  }
  return cur;
};
const pushK = (f: number, f0: number, rate: number) => Math.exp(-rate * Math.max(0, f - f0));
const dolly = (pos: V3, look: V3, k: number, rest: Partial<Cam> = {}): Shot =>
  ({ pos: [look[0] + (pos[0] - look[0]) * k, look[1] + (pos[1] - look[1]) * k, look[2] + (pos[2] - look[2]) * k], look, ...rest });
const zoom = (pos: V3, look: V3, fov: number, k: number, rest: Partial<Cam> = {}): Shot =>
  ({ pos, look, fov: (360 / Math.PI) * Math.atan(Math.tan((fov * Math.PI) / 360) * k), ...rest });
const busF = (id: number, f: number) => busAt(SHOTS[id - 1].tau(f / FPS));
const L4 = lineAt(4, 1), L8 = lineAt(8, 1);
const CAMS: Record<number, Key[]> = {
  // hook: low side view of the bus in the air over the gap
  1: [{ f: A(1), s: (f) => { const b = busF(1, f); return dolly([26, b.y + 1.5, b.z + 4], [0, b.y + 1.0, b.z + 1], pushK(f, A(1), 0.0015), { fov: 44, roll: -0.04 }); } }],
  2: [{ f: A(2), s: (f) => zoom([22, 16, -78], [0, 7, -20], 44, pushK(f, A(2), 0.002)) }],
  // behind the bus, the road ahead tilting up
  3: [{ f: A(3), s: (f) => { const b = busF(3, f); return { pos: [3.5, b.y + 10, b.z - 20], look: [0, D0 + 2, b.z + 24], fov: 46 }; } }],
  // the driver through the windscreen, then a low front 3/4 as he floors it
  4: [
    { f: A(4), s: (f) => { const b = busF(4, f); return { pos: [0.9, b.y + 2.2, b.z + 8.2], look: [0.6, b.y + 1.95, b.z + 3.9], fov: 34 }; } },
    { f: L4, cut: true, s: (f) => { const b = busF(4, f); return { pos: [5, b.y + 1.0, b.z + 13], look: [0, b.y + 1.6, b.z], fov: 42, roll: 0.04 }; } },
  ],
  // the jump: wide side, fixed, the bus crosses the frame
  5: [{ f: A(5), s: (f) => dolly([23, D0 + 5, 4], [0, D0 + 4, 4], pushK(f, A(5), 0.0012), { fov: 46 }) }],
  // replay, slow, wider and higher so both bascule angles read
  6: [{ f: A(6), s: (f) => dolly([30, D0 + 9, 0], [0, D0 + 3.5, 2], pushK(f, A(6), 0.0012), { fov: 46 }) }],
  7: [{ f: A(7), s: (f) => { const z = busF(7, f).z; return dolly([10, D0 + 3.0, z + 16], [0, D0 + 1.4, z + 3], pushK(f, A(7), 0.0025), { fov: 44 }); } }],
  8: [
    { f: A(8), s: (f) => { const z = busF(8, f).z; return dolly([2.4, D0 + 1.8, z + 12.2], [-1.6, D0 + 1.5, z + 6.6], pushK(f, A(8), 0.003), { fov: 38 }); } },
    { f: L8, dur: 20, s: (f) => { const z = busF(8, f).z; return dolly([1.8, D0 + 1.8, z + 11], [-1.6, D0 + 1.55, z + 6.6], pushK(f, L8, 0.003), { fov: 36, roll: 0.035 }); } },
  ],
  9: [{ f: A(9), s: (f) => { const z = busF(9, f).z, u = glide((f - A(9)) / Math.max(30, B(9) - A(9))); return { pos: [10 - 2 * u, D0 + 3 + 16 * u, z + 16 + 2 * u], look: [0, D0 + 1.4, z + 3 - 14 * u], fov: 44 + 4 * u }; } }],
};
export const kickAt = (_t: number) => 0;
export const camAt = (id: number, f: number): Cam => run(CAMS[id], f);
export const keyEnd = (id: number, f: number) => {
  let e = 0;
  for (const k of CAMS[id]) if (f >= k.f) e = k.f + (k.cut ? 0 : k.dur ?? 24);
  return Math.max(f, e);
};

export type Dof = { f: number; dur?: number; cInf: number; focus?: (f: number) => V3 };
export const DOF: Dof[] = [
  { f: 0, cInf: 0 },
  { f: A(4), cInf: 12 },
  { f: L4, cInf: 0 },
  { f: A(8), cInf: 12 },
  { f: A(9), cInf: 0 },
];
export const dofAt = (f: number) => {
  let i = 0; while (i + 1 < DOF.length && f >= DOF[i + 1].f) i++;
  const d = DOF[i], p = DOF[Math.max(0, i - 1)];
  const k = d.dur ? Math.min(1, (f - d.f) / d.dur) : 1;
  return { cInf: p.cInf + (d.cInf - p.cInf) * k, focus: d.focus };
};
export const focusAt = (id: number, f: number): V3 => {
  const d = dofAt(f);
  return d.focus ? d.focus(f) : camAt(id, f).look;
};
export type Fg = { a: number; b: number; kit: string; pos: V3; s?: number; yaw?: number };
export const FOREGROUND: Fg[] = [];
export const DRIVER_SHOTS = [4, 8];
