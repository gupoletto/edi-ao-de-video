// Timeline of "The River That Froze" (Thames Frost Fair, February 1814): shots timed to the voice lines written by
// shorts/pipeline/episodes/toon_gelo.py (timing.json), the ice state (frozen, cracking, gone), the elephant walk and
// the cameras. Names other modules import from the original bridge story are kept as inert stubs.
import TIMING from "./timing.json";

export const FPS = 30;
export const TOTAL: number = TIMING.total;
export const D0 = 6.0; // bank top + deck height (m)
export const HALF = 27;
export const FILES = [-1.65, -0.55, 0.55, 1.65];
export const ROW_GAP = 1.3;
export const COUNT = 0;
export const PARK: V3 = [70, D0, -75];
export type V3 = [number, number, number];

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const easeOut = (u: number) => 1 - (1 - clamp01(u)) ** 4;

// ---------------- shots from the voice timing ----------------
const SH = TIMING.shots as { id: number; a: number; b: number }[];
const A = (id: number) => SH[id - 1].a, B = (id: number) => SH[id - 1].b;
/** frame at fraction k of shot id */
const at = (id: number, k: number) => Math.round(A(id) + (B(id) - A(id)) * k);
/** first frame of the voice line n (0-based) of shot id */
const lineAt = (id: number, n: number) => {
  const ls = (TIMING.lines as { shot: number; a: number }[]).filter((l) => l.shot === id);
  return ls[Math.min(n, ls.length - 1)].a;
};

// ---------------- story physics: lateral sway ----------------
export const SWAY_HZ = 0.95; // the walkers' left-right rhythm (2 steps/s -> ~1 Hz sideways)
export const marchPhase = (tau: number) => ((tau * SWAY_HZ) % 1 + 1) % 1;
/** sway amplitude (m at mid-span) per shot, ramping inside the shot */
export const swayAmp = (_id: number, _f: number) => 0;
/** synced = the crowd steps in time with the sway (the feedback loop) */
export const synced = (_id: number, _f: number) => false;
export const shapeZ = (z: number) => (Math.abs(z) < 30 ? Math.cos((Math.PI * z) / 60) : 0);
export type BridgeState = { bounce: number; drop: number; snap: number; collapsed: boolean; sway: number };
export const deckY = (_z: number, _b: BridgeState) => D0;
export const swayX = (z: number, b: BridgeState) => b.sway * shapeZ(z);
export const bridgeState = (id: number, t: number): BridgeState => {
  const f = t * FPS;
  return { bounce: 0, drop: 0, snap: 0, collapsed: false, sway: swayAmp(id, f) * Math.sin(2 * Math.PI * SWAY_HZ * t) };
};
/** dampers bolted under the deck: 0 before shot 8, pop in during shot 8, 1 after */
export const dampersK = (_id: number, _f: number) => 0;

// inert stubs kept for modules shared with the original bridge short
export const front = (_tau: number) => 0;
export const stomp = (_tau: number) => 0;
export const SNAP = 1e9, DROP0 = 1e9, DROP1 = 1e9, DROP_H = 0;
export const dropW = (_z: number) => 0;
export const dropU = (_tau: number) => 0;
export const ANCHOR: V3 = [-2.7, D0 + 0.62, -37];
export const snapEnd = (_snap: number): V3 => ANCHOR;

// ---------------- the frozen river ----------------
/** ice: 1 frozen (shots 1-5), cracking in shot 6, gone in 7-8 */
export const iceK = (id: number, f: number) => (id <= 5 ? 1 : id === 6 ? 1 - 0.75 * smooth((f - lineAt(6, 1)) / (B(6) - lineAt(6, 1))) : 0);
export const crackK = (id: number, f: number) => (id === 6 ? smooth((f - lineAt(6, 1) + 4) / 30) : 0);
/** the elephant walks across the river (along z) at x = ELE_X; shots 1 and 5 */
export const ELE_X = 30;
export const elephantZ = (id: number, f: number) => (id === 1 ? -9 + 1.1 * (f - A(1)) / FPS : id === 5 ? -14 + 1.2 * (f - A(5)) / FPS : 999);

// ---------------- shots ----------------
export type Light = "day" | "golden";
export type Crowd = "fair" | "run" | "bank" | "none" | "sway" | "walk" | "calm";
export type ShotDef = { id: number; a: number; b: number; light: Light; crowd: Crowd; tau: (t: number) => number; towns?: boolean };
const sd = (id: number, light: Light, crowd: Crowd, towns = false): ShotDef => ({ id, a: A(id), b: B(id), light, crowd, tau: (t) => t, towns });
export const SHOTS: ShotDef[] = [
  sd(1, "day", "fair"), sd(2, "day", "fair"), sd(3, "day", "none"), sd(4, "day", "fair"), sd(5, "day", "fair"),
  sd(6, "day", "run"), sd(7, "golden", "bank"), sd(8, "golden", "bank"),
];
/** crossfades (frames) at place/time changes; a white 4-frame flash after the hook */
export const XFADE: Record<number, number> = { 3: 8, 7: 10 };
export const FLASH_AT = A(2);

export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const layersAt = (f: number): { id: number; alpha: number }[] => {
  for (const s of SHOTS) {
    const x = XFADE[s.id];
    if (x && f >= s.a - x / 2 && f < s.a + x / 2) return [{ id: s.id - 1, alpha: 1 }, { id: s.id, alpha: (f - (s.a - x / 2) + 1) / (x + 1) }];
  }
  return [{ id: shotAt(f).id, alpha: 1 }];
};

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

const L1 = lineAt(1, 1), L3 = lineAt(3, 1), L4 = lineAt(4, 1), L6 = lineAt(6, 1);
const EZ = (id: number, f: number) => elephantZ(id, f);
const CAMS: Record<number, Key[]> = {
  1: [
    { f: A(1), s: (f) => dolly([ELE_X + 13, 2.4, EZ(1, f) - 10], [ELE_X, 1.7, EZ(1, f) + 1], pushK(f, A(1), 0.002), { fov: 42 }) },
    { f: L1, cut: true, s: (f) => dolly([ELE_X + 6.5, 1.3, EZ(1, f) + 5.5], [ELE_X, 1.9, EZ(1, f)], pushK(f, L1, 0.002), { fov: 42, roll: -0.03 }) },
  ],
  2: [{ f: A(2), s: (f) => zoom([95, 32, -58], [22, 0, 2], 44, pushK(f, A(2), 0.0025)) }],
  3: [
    { f: A(3), s: (f) => dolly([24, 3.2, -16], [0, 2.4, -5], pushK(f, A(3), 0.0018), { fov: 42 }) },
    { f: L3, dur: 30, s: (f) => dolly([21, 2.2, -10], [0, 2.0, 0], pushK(f, L3, 0.002), { fov: 42 }) },
  ],
  4: [
    { f: A(4), s: (f) => dolly([48, 2.2, 10], [34, 1.4, 2], pushK(f, A(4), 0.002), { fov: 42 }) },
    { f: L4, cut: true, s: (f) => dolly([38, 2.6, 0], [24, 1.2, -9], pushK(f, L4, 0.0025), { fov: 44 }) },
  ],
  5: [{ f: A(5), s: (f) => dolly([ELE_X + 10, 3.2, EZ(5, f) - 6], [ELE_X, 1.8, EZ(5, f) + 1], pushK(f, A(5), 0.002), { fov: 44 }) }],
  6: [
    { f: A(6), s: (f) => dolly([52, 5.5, -22], [30, 0.6, -2], pushK(f, A(6), 0.0025), { fov: 44 }) },
    { f: L6, dur: 20, s: (f) => dolly([46, 3.2, -16], [30, 0.6, -4], pushK(f, L6, 0.003), { fov: 44, roll: 0.03 }) },
  ],
  7: [{ f: A(7), s: (f) => zoom([62, 9.5, -42], [12, 3, 0], 44, pushK(f, A(7), 0.0018)) }],
  8: [{ f: A(8), s: (f) => zoom([62, 9.5, -42], [12, 3, 0], 44, pushK(f, A(7), 0.0018)) }],
};

export const kickAt = (_t: number) => 0;
export const camAt = (id: number, f: number): Cam => run(CAMS[id], f);
export const keyEnd = (id: number, f: number) => {
  let e = 0;
  for (const k of CAMS[id]) if (f >= k.f) e = k.f + (k.cut ? 0 : k.dur ?? 24);
  return Math.max(f, e);
};

// ---------------- lens ----------------
export type Dof = { f: number; dur?: number; cInf: number; focus?: (f: number) => V3 };
export const DOF: Dof[] = [
  { f: 0, cInf: 0 },
  { f: L1, cInf: 10 },
  { f: A(2), cInf: 0 },
  { f: L4, cInf: 3 },
  { f: A(5), cInf: 0 },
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
export const PARK_SHOT = -1;
export const PUSH0_F = 0;
