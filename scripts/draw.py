"""Shared drawing helpers. Text becomes outlines, because GitHub does not load fonts inside images."""
from html import escape
from pathlib import Path
import uharfbuzz as hb

ROOT = Path(__file__).resolve().parent.parent
BG, DARK, CARD, PINK, ROSE, INK, MUTED, LINE = '#1C1C1F', '#27272B', '#303036', '#F28AB2', '#D96C98', '#F4F1F3', '#AAA5AB', '#414047'
_faces = {n: hb.Face(hb.Blob.from_file_path(str(ROOT / 'fonts' / f'{n}.ttf'))) for n in ('Anybody', 'HankenGrotesk')}


def _shape(s, font, wght, wdth):
    f = hb.Font(_faces[font])
    f.set_variations({'wght': wght, 'wdth': wdth} if font == 'Anybody' else {'wght': wght})
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(f, buf)
    return f, buf


def width(s, size, font='HankenGrotesk', wght=400, wdth=100):
    f, buf = _shape(s, font, wght, wdth)
    return sum(p.x_advance for p in buf.glyph_positions) * size / f.face.upem


def text(s, x, y, size, fill=INK, font='HankenGrotesk', wght=400, wdth=100, anchor='start'):
    f, buf = _shape(s, font, wght, wdth)
    k = size / f.face.upem
    if anchor != 'start':
        w = sum(p.x_advance for p in buf.glyph_positions) * k
        x -= w / 2 if anchor == 'middle' else w
    out = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        ox, oy = x + pos.x_offset * k, y - pos.y_offset * k
        n = lambda px, py: f'{ox + px * k:.1f} {oy - py * k:.1f}'

        class Pen:
            def moveTo(self, p): out.append('M' + n(*p))
            def lineTo(self, p): out.append('L' + n(*p))
            def qCurveTo(self, *p): out.append('Q' + ' '.join(n(*q) for q in p))
            def curveTo(self, *p): out.append('C' + ' '.join(n(*q) for q in p))
            def closePath(self): out.append('Z')
            def endPath(self): pass
        f.draw_glyph_with_pen(info.codepoint, Pen())
        x += pos.x_advance * k
    return f'<path fill="{fill}" d="{"".join(out)}"/>'


def display(s, x, y, size, fill=INK, wght=760, wdth=100):
    return text(s, x, y, size, fill, 'Anybody', wght, wdth)


def name(word, x, y, size, widths, weights, fill=INK):
    """The brand lettering: each letter has its own width and weight, like the portfolio."""
    out = []
    for ch, wd, wg in zip(word, widths, weights):
        out.append(display(ch, x, y, size, fill, wg, wd))
        x += width(ch, size, 'Anybody', wg, wd) - size * 0.035
    return ''.join(out)


def rect(x, y, w, h, fill, r=0, stroke=None, extra=''):
    s = f' stroke="{stroke}"' if stroke else ''
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}" fill="{fill}"{s} {extra}/>'


def svg(w, h, title, body, style='', bg=BG):
    css = f'<style>{style}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>' if style else ''
    frame = rect(0.5, 0.5, w - 1, h - 1, bg, 14, LINE) if bg else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">'
            f'<title>{escape(title)}</title>{css}{frame}{body}</svg>\n')


def save(file, content):
    (ROOT / 'assets' / file).write_text(content, encoding='utf-8')
