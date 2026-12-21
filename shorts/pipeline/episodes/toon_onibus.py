"""The Bus That Jumped Tower Bridge (cartoon: flat characters in a 3D toon world, shorts/cartoon OnibusShort).
Story (London, 30 December 1952): bus driver Albert Gunter was driving a No. 78 double-decker across Tower Bridge when
the bascules began to rise (the warning and the gate failed). Unable to stop safely, he accelerated: the bus jumped
the gap (about 3 ft) from the rising south bascule and dropped about 6 ft onto the north one, which had risen less.
About 20 passengers, minor injuries; the conductor broke a leg. Gunter was given 10 pounds and a day off.

Usage: python3 episodes/toon_onibus.py --tempos   (writes shorts/cartoon/src/videos/onibus/timing.json)
       TOON_PASTA=<frames dir> python3 episodes/toon_onibus.py <out.mp4>
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core  # noqa: E402
import personagem as pq  # noqa: E402
from core import FPS, Seg, render  # noqa: E402

core.MUSICA = "alegre"
PASTA = os.environ.get("TOON_PASTA", "")
_cache = {}


def quadro(ctx, t):
    """Frame of the cartoon render at global time t (JPEG sequence 00000.jpg ... from Remotion)."""
    import cairo
    import numpy as np
    from PIL import Image
    if not PASTA:
        return
    i = max(0, int(round(t * FPS)))
    n = len([f for f in os.listdir(PASTA) if f.endswith(".jpg")]) if "n" not in _cache else _cache["n"]
    _cache["n"] = n
    i = min(i, n - 1)
    if _cache.get("i") != i:
        rgb = np.asarray(Image.open(os.path.join(PASTA, f"{i:05d}.jpg")).convert("RGB").resize((core.W, core.H)))
        bgra = np.ascontiguousarray(np.dstack([rgb[..., 2], rgb[..., 1], rgb[..., 0], np.full(rgb.shape[:2], 255, np.uint8)]))
        _cache.update(i=i, s=cairo.ImageSurface.create_for_data(memoryview(bgra), cairo.FORMAT_RGB24, core.W, core.H, core.W * 4), b=bgra)
    ctx.set_source_surface(_cache["s"], 0, 0)
    ctx.paint()


def tela(ctx, t, s):
    quadro(ctx, s.t0 + t)


def seg(itens, header=None, **kw):
    s = Seg(itens, tela, header, **kw)
    s.continuo = True
    return s


# one Seg per shot (ids 1..9 in shorts/cartoon/src/videos/onibus/story.ts)
SEGMENTS = [
    seg(["In nineteen fifty two, a London bus driver", "had to jump his bus over a bridge.", "While it was opening."],
        {"title": "THE BUS THAT JUMPED"}, tail=0.2),                                                   # 1 hook: bus mid-air
    seg(["December thirtieth. Albert Gunter drives the number seventy eight", "onto Tower Bridge."], tail=0.1),  # 2 aerial
    seg(["Halfway across, the road in front of him starts to rise.", "The bridge is opening for a ship."], tail=0.1),  # 3 road rises
    seg(["Brake, and the bus slides back into the gap.", "So Albert does the opposite. He floors it."], tail=0.1),  # 4 driver
    seg(["The bus flies off the rising road,", "over the gap, and drops two meters onto the other side."], tail=0.2),  # 5 jump
    seg(["You see, the far side was rising slower.", "It was lower, so it caught the bus like a ramp."], tail=0.1),  # 6 explain
    seg(["Twenty passengers. A few bruises,", "and a broken leg for the conductor."], tail=0.1),             # 7 aftermath
    seg(["His reward? Ten pounds.", "And one day off."], tail=0.5),                                         # 8 reward
]
SEGMENTS.append(pq.seg_pergunta("Would you have braked, or jumped?", "BRAKE OR JUMP?",
                                fundo=lambda ctx, t, s: quadro(ctx, s.t0 + t)))               # 9 question
SEGMENTS[-1].continuo = True


def tempos():
    core.setup()
    segs = core.preparar(SEGMENTS)
    out = {"fps": FPS, "shots": [], "lines": []}
    for k, s in enumerate(segs):
        out["shots"].append({"id": k + 1, "a": round(s.t0 * FPS), "b": round((s.t0 + s.dur) * FPS)})
        for (a, b, words) in s.lines:
            out["lines"].append({"shot": k + 1, "a": round((s.t0 + a) * FPS), "b": round((s.t0 + b) * FPS),
                                 "words": [[round((s.t0 + a + w0) * FPS), w] for w0, w in words]})
    out["total"] = out["shots"][-1]["b"]
    dest = os.path.join(os.path.dirname(__file__), "..", "..", "cartoon", "src", "videos", "onibus", "timing.json")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w") as f:
        json.dump(out, f, indent=1)
    print(os.path.abspath(dest), out["total"] / FPS, [(s["id"], round((s["b"] - s["a"]) / FPS, 1)) for s in out["shots"]])


if __name__ == "__main__":
    if sys.argv[1] == "--tempos":
        tempos()
    else:
        render(SEGMENTS, sys.argv[1])
