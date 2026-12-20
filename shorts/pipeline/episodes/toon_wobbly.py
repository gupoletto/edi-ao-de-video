"""The Wobbly Bridge (cartoon: flat characters in a 3D toon world, shorts/cartoon WobblyShort). Pilot of the cartoon
story format asked by the user on 20/12/2026 ("personagens bonitinhos com o rosto branco"). The images come from the
Remotion project (frames in TOON_PASTA, timed by timing.json written from these segments); captions, voice, music and
the Quark question come from core.render like every other Short.

Story (London Millennium Bridge):
- opened on 10 June 2000; ~90,000 people crossed on the first day, up to ~2,000 on the deck at once;
- it swayed sideways (lateral); walkers widened their stance and stepped in time with the sway, which pushed it more
  ("synchronous lateral excitation");
- closed on 12 June 2000, two days after opening;
- retrofit with dampers (37 viscous dampers + ~50 tuned mass dampers), about 5 million pounds, reopened February 2002;
- Londoners still call it the "Wobbly Bridge".

Usage: python3 episodes/toon_wobbly.py --tempos   (writes shorts/cartoon/src/videos/wobbly/timing.json)
       TOON_PASTA=<frames dir> python3 episodes/toon_wobbly.py <out.mp4>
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


# one Seg per shot (ids 1..10 in shorts/cartoon/src/videos/wobbly/story.ts)
SEGMENTS = [
    seg(["In two thousand, London opened a brand new bridge.", "Two days later, it was closed,",
         "because people were walking on it."], {"title": "THE WOBBLY BRIDGE"}, tail=0.2),           # 1 hook: swaying crowd
    seg(["June tenth. Ninety thousand people come to cross", "the new Millennium Bridge."], tail=0.1),  # 2 aerial
    seg(["Halfway across, the bridge starts to sway.", "Not up and down. Side to side."], tail=0.1),  # 3 sway starts
    seg(["So everyone does what you'd do on a rocking boat.", "Feet apart, stepping with the sway."], tail=0.1),  # 4 feet
    seg(["Which pushes the bridge even harder.", "Two thousand people, walking in perfect step,",
         "and nobody told them to."], tail=0.1),                                                     # 5 big sway
    seg(["Two days later, the bridge is closed."], tail=0.2),                                        # 6 empty bridge
    seg(["You see, it's like a playground swing.", "Push at just the right moment, and it goes higher.",
         "The bridge was the swing. The crowd was pushing."], tail=0.1),                            # 7 park swing
    seg(["The fix? Two years and five million pounds", "of giant shock absorbers."], tail=0.1),     # 8 dampers
    seg(["So people could walk normally on a bridge.", "Londoners still call it the Wobbly Bridge."], tail=0.4),  # 9 calm crowd
]
SEGMENTS.append(pq.seg_pergunta("Would you walk on a wobbly bridge?", "WOULD YOU CROSS?",
                                fundo=lambda ctx, t, s: quadro(ctx, s.t0 + t)))               # 10 question (crane out)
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
    dest = os.path.join(os.path.dirname(__file__), "..", "..", "cartoon", "src", "videos", "wobbly", "timing.json")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w") as f:
        json.dump(out, f, indent=1)
    print(os.path.abspath(dest), out["total"] / FPS, [(s["id"], round((s["b"] - s["a"]) / FPS, 1)) for s in out["shots"]])


if __name__ == "__main__":
    if sys.argv[1] == "--tempos":
        tempos()
    else:
        render(SEGMENTS, sys.argv[1])
