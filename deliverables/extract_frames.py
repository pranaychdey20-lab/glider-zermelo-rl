"""Extract still frames (first/middle/last) from the demo GIFs into assets/frames/ (videos cannot play in .docx)."""
from pathlib import Path
import imageio.v2 as imageio
from common import RES, ASSETS

DEMOS = ["demo_residual_rl_val10006", "demo_plain_rl_val10006", "demo_3way_val10006", "demo_heldout_gyre_test100000", "demo_rl_failure_val10000"]


def main():
    out = ASSETS / "frames"; out.mkdir(parents=True, exist_ok=True)
    for d in DEMOS:
        g = ASSETS / "demos" / f"{d}.gif"
        if not g.exists():
            print("missing", g); continue
        fr = imageio.mimread(g, memtest=False)
        n = len(fr)
        for tag, i in (("start", 0), ("mid", n // 2), ("end", n - 1)):
            imageio.imwrite(out / f"{d}_{tag}.png", fr[i][..., :3])
        imageio.imwrite(out / f"{d}_poster.png", fr[-1][..., :3])
        from PIL import Image
        ims = [Image.open(out / f"{d}_{t}.png") for t in ("start", "mid", "end")]
        h = min(i.height for i in ims)
        ims = [i.resize((int(i.width * h / i.height), h)) for i in ims]
        W = sum(i.width for i in ims) + 20
        m = Image.new("RGB", (W, h), "white"); x = 0
        for i in ims:
            m.paste(i, (x, 0)); x += i.width + 10
        m.save(out / f"{d}_montage.png")
        print(d, n, "frames")


if __name__ == "__main__":
    main()
