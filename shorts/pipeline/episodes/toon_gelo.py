"""The River That Froze (cartoon: flat characters in a 3D toon world, shorts/cartoon GeloShort).
Story (London, 1-5 February 1814): the last River Thames Frost Fair. The river froze above the old London Bridge,
whose 19 narrow arches and wide starlings slowed the tide enough to let it freeze in hard winters. Londoners set up
booths on the ice (games, gin, gingerbread, printing presses selling souvenirs "printed on the Thames"), and an
elephant was led across the river below Blackfriars Bridge. A thaw and rain broke the ice after a few days. The old
bridge was replaced in 1831 (and the embankments came later); the river has flowed too fast to freeze over in central
London since, so 1814 was the last Frost Fair. No one is hurt in the animation.

Usage: python3 episodes/toon_gelo.py --tempos   (writes shorts/cartoon/src/videos/gelo/timing.json)
       TOON_PASTA=<frames dir> python3 episodes/toon_gelo.py <out.mp4>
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


# one Seg per shot (ids 1..8 in shorts/cartoon/src/videos/gelo/story.ts)
SEGMENTS = [
    seg(["In eighteen fourteen, the River Thames froze so hard,", "someone walked an elephant across it."],
        {"title": "THE RIVER THAT FROZE"}, tail=0.2),                                                 # 1 hook
    seg(["London's river had turned into a street.", "They called it the Frost Fair."], tail=0.1),            # 2 aerial
    seg(["You see, the old London Bridge had nineteen narrow arches.", "They slowed the water so much, it could freeze solid."], tail=0.1),  # 3 bridge
    seg(["So people set up stalls on the ice.", "Games, gin, gingerbread, even printing presses selling souvenirs."], tail=0.1),  # 4 fair
    seg(["And on the fourth day,", "an elephant was led across the frozen river."], tail=0.2),                # 5 elephant
    seg(["Then the rain came.", "The ice cracked, and the whole fair ran for the banks."], tail=0.1),         # 6 thaw
    seg(["It was the last Frost Fair ever.", "The old bridge came down, and the river never froze over again."], tail=0.5),  # 7 last
]
SEGMENTS.append(pq.seg_pergunta("Would you walk across a frozen river?", "WOULD YOU WALK ON IT?",
                                fundo=lambda ctx, t, s: quadro(ctx, s.t0 + t)))               # 8 question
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
    dest = os.path.join(os.path.dirname(__file__), "..", "..", "cartoon", "src", "videos", "gelo", "timing.json")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w") as f:
        json.dump(out, f, indent=1)
    print(os.path.abspath(dest), out["total"] / FPS, [(s["id"], round((s["b"] - s["a"]) / FPS, 1)) for s in out["shots"]])


if __name__ == "__main__":
    if sys.argv[1] == "--tempos":
        tempos()
    else:
        render(SEGMENTS, sys.argv[1])
