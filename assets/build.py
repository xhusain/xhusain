"""Generate the dot-matrix SVG assets for the profile README.

Every glyph is drawn as individual circles on a 5x7 grid, so the SVGs use no
font file at all and render identically everywhere (GitHub serves README
images in a sandbox that cannot load external fonts).

Run from the repo root:   python assets/build.py
To change the wording, edit header(), footer() or SECTIONS below.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent

RED = "#D71921"     # Nothing red
WHITE = "#F2F2F2"
INK = "#0A0A0A"
GREY = "#8A8A8A"
RULE = "#6E6E6E"
OFF = "#161616"     # unlit LED

# 5x7 dot-matrix font, rows top to bottom.
FONT = {
    "A": ["01110", "10001", "10001", "10001", "11111", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "10001", "11001", "10101", "10011", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "10101", "01010"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "10001", "01010", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    " ": ["00000"] * 7,
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    "/": ["00000", "00001", "00010", "00100", "01000", "10000", "00000"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    "·": ["00000", "00000", "00000", "00100", "00000", "00000", "00000"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    "&": ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
}


def columns(text):
    """Text -> list of 7-bit columns (one blank column between glyphs)."""
    cols = []
    for i, ch in enumerate(text.upper()):
        g = FONT[ch]
        for c in range(5):
            cols.append([g[r][c] == "1" for r in range(7)])
        if i < len(text) - 1:
            cols.append([False] * 7)
    return cols


def width(text, pitch):
    return len(columns(text)) * pitch


def dots(text, x0, y0, pitch, r, fill, sweep=None):
    """Draw text as circles. sweep=(start, step, total) animates an LED
    power-on sweep left to right; without SMIL it simply shows lit."""
    out = []
    for ci, col in enumerate(columns(text)):
        cx = x0 + ci * pitch + pitch / 2
        circles = "".join(
            f'<circle cx="{cx:.1f}" cy="{y0 + ri * pitch + pitch / 2:.1f}" r="{r}"/>'
            for ri, on in enumerate(col) if on
        )
        if not circles:
            continue
        if sweep:
            start, step, total = sweep
            t = (start + ci * step) / total
            t2 = min(t + 0.08, 1)
            anim = (f'<animate attributeName="opacity" values="0.06;0.06;1;1" '
                    f'keyTimes="0;{t:.3f};{t2:.3f};1" dur="{total}s" fill="freeze"/>')
            out.append(f'<g fill="{fill}">{anim}{circles}</g>')
        else:
            out.append(f'<g fill="{fill}">{circles}</g>')
    return "".join(out)


def pulse(cx, cy, r, fill=RED):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}">'
            f'<animate attributeName="opacity" values="1;0.15;1" dur="1.6s" '
            f'repeatCount="indefinite"/></circle>')


def card(w, h, body, grid_pitch=11, title=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{title}">
<title>{title}</title>
<defs>
<pattern id="g" width="{grid_pitch}" height="{grid_pitch}" patternUnits="userSpaceOnUse">
<circle cx="{grid_pitch / 2}" cy="{grid_pitch / 2}" r="1.5" fill="{OFF}"/>
</pattern>
<clipPath id="c"><rect width="{w}" height="{h}" rx="28"/></clipPath>
</defs>
<g clip-path="url(#c)">
<rect width="{w}" height="{h}" fill="#000"/>
<rect width="{w}" height="{h}" fill="url(#g)"/>
</g>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="28" fill="none" stroke="#222"/>
{body}
</svg>
'''


def header():
    W, H, P = 1200, 340, 11
    name = "HUSSAIN ABDULLAH"
    x0 = 66  # multiple of the grid pitch so lit dots sit on unlit ones
    body = []
    body.append(dots("XHUSAIN / GITHUB", 60, 46, 4, 1.4, GREY))
    label = "BUILDING"
    lw = width(label, 4)
    body.append(dots(label, 1110 - lw - 18, 46, 4, 1.4, GREY))
    body.append(pulse(1122, 60, 7))
    body.append(dots(name, x0, 110, P, 4.3, WHITE, sweep=(0.15, 0.02, 3.0)))
    body.append(dots("FULL-STACK DEVELOPER · AI APPLICATIONS", 66, 222, 4, 1.5, WHITE))
    body.append(dots("MERN / TYPESCRIPT / PYTHON / JAVA", 66, 280, 4, 1.5, RED))
    est = "EST 2024"
    body.append(dots(est, 1134 - width(est, 4), 280, 4, 1.5, GREY))
    return card(W, H, "\n".join(body), P, "Hussain Abdullah, full-stack developer, AI applications")


def heading(index, title, ink):
    W, H, P = 1200, 64, 6
    x = 0
    body = [dots(index, x, 11, P, 2.3, RED)]
    x += width(index, P) + 9 * P   # clear gap between the number and the title
    body.append(dots(title, x, 11, P, 2.3, ink))
    x += width(title, P) + 6 * P
    rule = "".join(f'<circle cx="{cx}" cy="32" r="2"/>' for cx in range(int(x), W - 4, 14))
    body.append(f'<g fill="{RULE}">{rule}</g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" '
            f'height="{H}" role="img" aria-label="{index} {title}"><title>{index} {title}</title>'
            + "".join(body) + "</svg>\n")


def footer():
    W, H = 1200, 150
    text = "THANKS FOR STOPPING BY"
    P = 7
    tw = width(text, P)
    x0 = (W - tw - 40) / 2
    body = dots(text, x0, 50, P, 2.7, WHITE) + pulse(x0 + tw + 30, 50 + 3.5 * P, 8)
    return card(W, H, body, 11, "Thanks for stopping by")


SECTIONS = [("01", "ABOUT ME", "about"), ("02", "FEATURED PROJECTS", "projects"),
            ("03", "TECH STACK", "stack"), ("04", "GITHUB STATS", "stats"),
            ("05", "LET'S CONNECT", "connect")]

if __name__ == "__main__":
    # spacer.svg: a wide, transparent 1px strip. Floated across the tech-stack
    # table it makes GitHub stretch that table to the full README width.
    spacer = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 4000 1" '
              'width="4000" height="1"></svg>\n')
    files = {"header.svg": header(), "footer.svg": footer(), "spacer.svg": spacer}
    for idx, title, slug in SECTIONS:
        files[f"h-{slug}-dark.svg"] = heading(idx, title, WHITE)
        files[f"h-{slug}-light.svg"] = heading(idx, title, INK)
    for name, svg in files.items():
        (OUT / name).write_text(svg, encoding="utf-8", newline="\n")
        print(f"{name:24} {len(svg.encode()):>7} bytes")
