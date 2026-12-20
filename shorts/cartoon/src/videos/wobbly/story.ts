// Timeline of "The Wobbly Bridge" (London Millennium Bridge, June 2000): shots timed to the voice lines written by
// shorts/pipeline/episodes/toon_wobbly.py (timing.json), story physics (lateral sway of the deck, crowd stepping in
// time with it) and the camera grammar of the bridge short (slow push-ins, smootherstep glides, cuts on big reframes).
// The swing explanation reuses the park of the original world. Names the rest of the code imports from the original
// bridge story are kept as inert stubs (no march, no snap, no drop here).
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
export const swayAmp = (id: number, f: number) => {
  const u = (f - A(id)) / Math.max(1, B(id) - A(id));
  switch (id) {
    case 1: return 0.55;
    case 3: return 0.04 + 0.26 * smooth(u * 1.3);
    case 4: return 0.32;
    case 5: return 0.34 + 0.34 * smooth(u);
    default: return 0;
  }
};
/** synced = the crowd steps in time with the sway (the feedback loop) */
export const synced = (id: number, f: number) => id === 1 || id === 4 || id === 5 || (id === 3 && f > lineAt(3, 1));
export const shapeZ = (z: number) => (Math.abs(z) < 30 ? Math.cos((Math.PI * z) / 60) : 0);
export type BridgeState = { bounce: number; drop: number; snap: number; collapsed: boolean; sway: number };
export const deckY = (_z: number, _b: BridgeState) => D0;
export const swayX = (z: number, b: BridgeState) => b.sway * shapeZ(z);
export const bridgeState = (id: number, t: number): BridgeState => {
  const f = t * FPS;
  return { bounce: 0, drop: 0, snap: 0, collapsed: false, sway: swayAmp(id, f) * Math.sin(2 * Math.PI * SWAY_HZ * t) };
};
/** dampers bolted under the deck: 0 before shot 8, pop in during shot 8, 1 after */
export const dampersK = (id: number, f: number) => (id < 8 ? 0 : id > 8 ? 1 : smooth((f - A(8) - 8) / ((B(8) - A(8)) * 0.6)));

// inert stubs kept for modules shared with the original bridge short
export const front = (_tau: number) => 0;
export const stomp = (_tau: number) => 0;
export const SNAP = 1e9, DROP0 = 1e9, DROP1 = 1e9, DROP_H = 0;
export const dropW = (_z: number) => 0;
export const dropU = (_tau: number) => 0;
export const ANCHOR: V3 = [-2.7, D0 + 0.62, -37];
export const snapEnd = (_snap: number): V3 => ANCHOR;

// ---------------- shots ----------------
export type Light = "day" | "golden";
export type Crowd = "sway" | "walk" | "none" | "calm";
export type ShotDef = { id: number; a: number; b: number; light: Light; crowd: Crowd; tau: (t: number) => number; towns?: boolean };
const sd = (id: number, light: Light, crowd: Crowd, towns = false): ShotDef => ({ id, a: A(id), b: B(id), light, crowd, tau: (t) => t, towns });
export const SHOTS: ShotDef[] = [
  sd(1, "day", "sway"), sd(2, "day", "walk", true), sd(3, "day", "sway"), sd(4, "day", "sway"), sd(5, "day", "sway"),
  sd(6, "golden", "none"), sd(7, "day", "none"), sd(8, "day", "calm"), sd(9, "day", "calm", true), sd(10, "day", "calm", true),
];
/** crossfades (frames) at place/time changes; a white 4-frame flash after the hook */
export const XFADE: Record<number, number> = { 6: 8, 7: 8, 8: 8, 9: 6 };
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

const L1 = lineAt(1, 1), L3 = lineAt(3, 1), L5 = lineAt(5, 1), L7 = lineAt(7, 1);
const CRANE: V3[] = [[0, 18, -16], [17, 15, -44], [0, 7, 2]];
const S9b = (f: number) => dolly([-1.3, D0 + 1.6, -13], [0, D0 + 1.5, -7.5], pushK(f, A(9) + 40, 0.0015), { fov: 38 });
const CAMS: Record<number, Key[]> = {
  1: [
    { f: A(1), s: (f) => dolly([7, D0 + 3.0, -16], [0, D0 + 1.3, -2], pushK(f, A(1), 0.0025), { fov: 44 }) },
    { f: L1, cut: true, s: (f) => dolly([0.6, D0 + 1.65, -9.5], [0, D0 + 1.45, -3], pushK(f, L1, 0.003), { fov: 40, roll: -0.035 }) },
  ],
  2: [{ f: A(2), s: (f) => zoom([17, 13, -52], [0, 8, 4], 44, pushK(f, A(2), 0.002)) }],
  3: [
    { f: A(3), s: (f) => dolly([12, D0 + 2.6, -2], [0, D0 + 1.2, 0], pushK(f, A(3), 0.002)) },
    { f: L3, cut: true, s: (f) => dolly([0, D0 + 2.0, -24], [0, D0 + 1.0, 2], pushK(f, L3, 0.0025), { fov: 40 }) },
  ],
  4: [{ f: A(4), s: (f) => dolly([0.7, D0 + 0.55, -9], [0, D0 + 0.5, -2], pushK(f, A(4), 0.002), { fov: 38, roll: 0.03 }) }],
  5: [
    { f: A(5), s: (f) => dolly([5.5, D0 + 7, -22], [0, D0, 2], pushK(f, A(5), 0.002), { fov: 44, roll: -0.03 }) },
    { f: L5, cut: true, s: (f) => dolly([0, D0 + 2.4, -27], [0, D0 + 1.2, 4], pushK(f, L5, 0.002), { fov: 44 }) },
  ],
  6: [{ f: A(6), s: (f) => zoom([14, 10.5, -47], [-1, 7, -4], 40, pushK(f, A(6), 0.0016)) }],
  7: [
    { f: A(7), s: (f) => dolly([PARK[0] + 0.55, D0 + 1.5, PARK[2] - 8], [PARK[0] + 0.55, D0 + 1.75, PARK[2]], pushK(f, A(7), 0.001), { fov: 40 }) },
    { f: L7, dur: 28, s: (f) => dolly([PARK[0] - 1.6, D0 + 1.9, PARK[2] - 9.5], [PARK[0] + 0.4, D0 + 1.95, PARK[2]], pushK(f, L7, 0.0015), { fov: 42 }) },
  ],
  8: [{ f: A(8), s: (f) => dolly([8.5, D0 - 2.2, -7], [0, D0 - 0.9, 3], pushK(f, A(8), 0.0025), { fov: 42 }) }],
  9: [
    { f: A(9), s: (f) => dolly([1.7, D0 + 1.75, -15.5], [0, D0 + 1.5, -9], pushK(f, A(9), 0.0025), { fov: 40 }) },
    { f: A(9) + 40, dur: 30, s: S9b },
  ],
  10: [
    { f: A(10), s: (f): Shot => {
      const a = S9b(A(10)), s = glide((f - A(10)) / Math.max(30, B(10) - A(10))), r = 1 - s, [C, Bz, Lk] = CRANE;
      return { pos: [0, 1, 2].map((i) => r * r * a.pos[i] + 2 * s * r * C[i] + s * s * Bz[i]) as V3,
        look: [0, 1, 2].map((i) => a.look[i] + (Lk[i] - a.look[i]) * s) as V3, fov: (a.fov ?? 40) + (44 - (a.fov ?? 40)) * s, roll: 0 };
    } },
  ],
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
  { f: L1, cInf: 12, focus: () => [0, D0 + 1.6, -4.5] }, // MS of the swaying faces
  { f: A(2), cInf: 0 },
  { f: A(4), cInf: 14 }, // feet CU, focus = look
  { f: A(5), cInf: 0 },
  { f: A(7), cInf: 7 }, // park
  { f: A(8), cInf: 0 },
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
export const FOREGROUND: Fg[] = [
  { a: A(7), b: B(7), kit: "plant_bushDetailed", pos: [69.65, D0, -79.4], s: 1.2, yaw: 0.4 },
];
export const PARK_SHOT = 7;
export const PUSH0_F = A(7) + 30; // first push 1 s into the swing shot
