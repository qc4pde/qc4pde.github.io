"""Generate the QC4PDE logo set (mark, light and dark lockups) as SVG + PNG.

The mark is a ket |u> holding a nonlinear (Burgers-steepened) wave sampled at
8 cell centres: a PDE solution field encoded as the amplitudes of a 3-qubit
state. Palette and type follow the qc4pde.github.io site (ink #1a1f2e, paper
#f7f4ed, rust #b3401f / #d97550; Fraunces + Inter). Text is converted to
outlines, so the SVGs need no installed fonts.

Usage: make_logo.py [--fonts DIR]   (DIR holds fraunces/ and inter/ VF ttfs)
"""
import argparse
import math
import subprocess
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).resolve().parent
FONTS = Path.home() / "proj/src/ext/google-fonts"

INK, INK_SOFT = "#1a1f2e", "#3a4255"
PAPER = "#f7f4ed"
RUST, RUST_SOFT = "#b3401f", "#d97550"

TAU = 0.10          # Burgers time, 2*pi*TAU < 1 so no shock yet
NCELL = 8           # 2^3 amplitudes, a 3-qubit register


def burgers_u(x: float, tau: float = TAU) -> float:
    """Inviscid Burgers u(x, tau) for u0 = sin(2 pi x), by bisection."""
    lo, hi = -1.0, 1.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if mid - math.sin(2 * math.pi * (x - mid * tau)) > 0:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def mark(fg: str = PAPER, dot: str = RUST_SOFT, tile: str = INK) -> str:
    """Mark in a 512 x 512 box, returned as an SVG fragment."""
    x0, cw, yb, amp = 120.0, 36.0, 256.0, 112.0
    px = lambda x: x0 + NCELL * cw * x  # noqa: E731
    py = lambda u: yb - amp * u  # noqa: E731
    out = [f'<rect width="512" height="512" rx="96" fill="{tile}"/>']
    grid = [f'M{x0 + i * cw:.1f} 136V376' for i in range(NCELL + 1)]
    grid += [f'M{x0:.1f} {yb + k:.1f}H{px(1):.1f}' for k in (-112, -56, 56, 112)]
    out.append(f'<path d="{" ".join(grid)}" stroke="{fg}" stroke-opacity="0.10" '
               'stroke-width="2" fill="none"/>')
    out.append(f'<path d="M{x0:.1f} {yb:.1f}H{px(1):.1f}" stroke="{fg}" '
               'stroke-opacity="0.30" stroke-width="3"/>')
    # Continuous solution, traced along characteristics x = s + tau*u0(s).
    pts = []
    for i in range(241):
        s = i / 240
        u = math.sin(2 * math.pi * s)
        pts.append(f'{px(s + TAU * u):.2f} {py(u):.2f}')
    out.append(f'<path d="M{" L".join(pts)}" stroke="{fg}" stroke-opacity="0.85" '
               'stroke-width="6" stroke-linejoin="round" fill="none"/>')
    # Cell-centred samples = state amplitudes.
    stems, dots = [], []
    for i in range(NCELL):
        xc = (i + 0.5) / NCELL
        x, y = px(xc), py(burgers_u(xc))
        stems.append(f'M{x:.2f} {yb:.1f}V{y:.2f}')
        dots.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="14" fill="{dot}"/>')
    out.append(f'<path d="{" ".join(stems)}" stroke="{dot}" stroke-width="10" '
               'stroke-linecap="round"/>')
    out += dots
    # Ket |u>.
    out.append(f'<path d="M88 120V392M412 120L448 256L412 392" stroke="{fg}" '
               'stroke-width="16" stroke-linecap="round" stroke-linejoin="round" '
               'fill="none"/>')
    return "\n".join(out)


class Face:
    """A static instance of a variable font, for text-to-outline."""

    def __init__(self, path: Path, axes: dict[str, float]) -> None:
        self.font = instantiateVariableFont(TTFont(path), axes)
        self.upm = self.font["head"].unitsPerEm
        self.cap = self.font["OS/2"].sCapHeight
        self.gs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.hmtx = self.font["hmtx"]

    def width(self, text: str, size: float, track: float = 0.0) -> float:
        adv = sum(self.hmtx[self.cmap[ord(c)]][0] for c in text)
        return adv * size / self.upm + track * size * (len(text) - 1)

    def runs(self, text: str, size: float, x: float, y: float,
             track: float = 0.0) -> list[str]:
        """One path-data string per character, laid out from (x, y)."""
        s, out = size / self.upm, []
        for c in text:
            g = self.cmap[ord(c)]
            pen = SVGPathPen(self.gs, ntos=lambda v: f"{v:.1f}")
            self.gs[g].draw(TransformPen(pen, (s, 0, 0, -s, x, y)))
            out.append(pen.getCommands())
            x += self.hmtx[g][0] * s + track * size
        return out


def svg_doc(w: float, h: float, body: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" '
            f'height="{h:.0f}" viewBox="0 0 {w:.1f} {h:.1f}">\n{body}\n</svg>\n')


def lockup(serif: Face, sans: Face, four: Face, text_c: str, sub_c: str,
           four_c: str, tile: str) -> str:
    """Mark left, QC4PDE wordmark right (sans rust "4"), descriptor beneath."""
    pad, icon, gap, cap = 20.0, 200.0, 40.0, 104.0
    tx, base = pad + icon + gap, pad + 124.0
    body = [f'<g transform="translate({pad} {pad}) scale({icon / 512})">',
            mark(tile=tile), "</g>"]
    x = tx
    for c in "QC4PDE":
        f = four if c == "4" else serif
        size = cap * f.upm / f.cap
        d = f.runs(c, size, x, base)[0]
        body.append(f'<path d="{d}" fill="{four_c if c == "4" else text_c}"/>')
        x += f.width(c, size)
    ww = x - tx
    # Descriptor: one line, set to the wordmark's width.
    text, track = "Quantum Computing for Partial Differential Equations", 0.01
    ssize = ww / sans.width(text, 1.0, track)
    d = " ".join(sans.runs(text, ssize, tx, base + 50.0, track))
    body.append(f'<path d="{d}" fill="{sub_c}"/>')
    return svg_doc(tx + ww + pad, 2 * pad + icon, "\n".join(body))


def png(svg: Path, width: int) -> None:
    subprocess.run(["rsvg-convert", "-w", str(width), str(svg), "-o",
                    str(svg.with_suffix(".png"))], check=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fonts", type=Path, default=FONTS)
    a = ap.parse_args()
    serif = Face(a.fonts / "fraunces/Fraunces-VF.ttf",
                 {"wght": 600, "opsz": 72, "SOFT": 0, "WONK": 0})
    sans = Face(a.fonts / "inter/Inter-VF.ttf", {"wght": 500, "opsz": 24})
    four = Face(a.fonts / "inter/Inter-VF.ttf", {"wght": 600, "opsz": 32})
    files = {
        "qc4pde-mark.svg": (svg_doc(512, 512, mark()), 1024),
        "qc4pde-logo.svg": (lockup(serif, sans, four, INK, INK_SOFT, RUST, INK), 2000),
        "qc4pde-logo-dark.svg": (
            lockup(serif, sans, four, PAPER, "#c9c4b8", RUST_SOFT,
                   "#262c3d"), 2000),
    }
    for name, (text, w) in files.items():
        p = HERE / name
        p.write_text(text)
        png(p, w)
        print(p, p.with_suffix(".png"))


if __name__ == "__main__":
    main()
