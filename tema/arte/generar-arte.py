#!/usr/bin/env python3
"""Genera el arte de NetRunner Linux como SVG (wallpaper, splash de arranque, fondo de login).

Uso: python3 generar-arte.py <carpeta_salida>
Luego se convierte a PNG con rsvg-convert (lo hace preparar-perfil.sh).
"""
import random
import sys
from pathlib import Path

CIAN = "#00f0ff"
MAGENTA = "#ff2a6d"
AMARILLO = "#f9f002"
VIOLETA = "#7b2cbf"
VERDE = "#05ffa1"
FONDO = "#05000a"


def arte(W, H, titulo=True, semilla=2077):
    rnd = random.Random(semilla)
    hz = int(H * 0.64)            # línea del horizonte
    cx = W / 2
    s = H / 1080                  # escala respecto a 1080p
    out = []
    a = out.append
    a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
    a(f'''<defs>
  <linearGradient id="cielo" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#05000a"/>
    <stop offset="0.55" stop-color="#1a0630"/>
    <stop offset="0.85" stop-color="#4a0d4f"/>
    <stop offset="1" stop-color="{MAGENTA}"/>
  </linearGradient>
  <linearGradient id="sol" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{AMARILLO}"/>
    <stop offset="0.5" stop-color="#ff8a3d"/>
    <stop offset="1" stop-color="{MAGENTA}"/>
  </linearGradient>
  <linearGradient id="suelo" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#1b0329"/>
    <stop offset="1" stop-color="{FONDO}"/>
  </linearGradient>
  <filter id="brillo" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="{6*s:.1f}" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="halo" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="{40*s:.1f}"/>
  </filter>
  <mask id="franjas">
    <rect x="0" y="0" width="{W}" height="{H}" fill="white"/>''')
    # franjas del sol: cada vez más gruesas hacia el horizonte
    r = 250 * s
    top = hz - r * 1.35
    y = hz - r * 0.55
    g = 3 * s
    while y < hz:
        a(f'    <rect x="0" y="{y:.1f}" width="{W}" height="{g:.1f}" fill="black"/>')
        y += g + 14 * s
        g *= 1.35
    a('  </mask>\n</defs>')

    a(f'<rect width="{W}" height="{H}" fill="url(#cielo)"/>')
    # estrellas
    for _ in range(int(140 * W / 1920)):
        x, yy = rnd.uniform(0, W), rnd.uniform(0, hz * 0.7)
        a(f'<circle cx="{x:.0f}" cy="{yy:.0f}" r="{rnd.uniform(0.5, 1.8)*s:.1f}" '
          f'fill="{rnd.choice(["#ffffff", CIAN, "#ffd6f0"])}" opacity="{rnd.uniform(.3, .9):.2f}"/>')
    # sol
    sy = top + r
    a(f'<circle cx="{cx}" cy="{sy:.0f}" r="{r*1.2:.0f}" fill="{MAGENTA}" opacity=".45" filter="url(#halo)"/>')
    a(f'<circle cx="{cx}" cy="{sy:.0f}" r="{r:.0f}" fill="url(#sol)" mask="url(#franjas)"/>')

    # skyline: dos capas de edificios
    for capa, (color, hmax, ancho, ventana) in enumerate([
            ("#12031f", 330, (40, 110), VIOLETA),
            ("#07010d", 250, (30, 90), CIAN)]):
        x = -20.0
        while x < W:
            w = rnd.uniform(*ancho) * s
            h = rnd.uniform(0.25, 1) * hmax * s
            if abs(x + w / 2 - cx) < r * 0.9 and capa == 1:
                h *= 0.45                  # dejar ver el sol
            yb = hz - h
            a(f'<rect x="{x:.0f}" y="{yb:.0f}" width="{w:.0f}" height="{h:.0f}" fill="{color}"/>')
            if rnd.random() < 0.25:        # antena
                a(f'<rect x="{x+w/2:.0f}" y="{yb-30*s:.0f}" width="{2*s:.0f}" height="{30*s:.0f}" fill="{color}"/>')
                a(f'<circle cx="{x+w/2+s:.0f}" cy="{yb-30*s:.0f}" r="{2.5*s:.1f}" fill="{MAGENTA}" filter="url(#brillo)"/>')
            # ventanas
            paso = 9 * s
            for wy in range(int(yb + paso), int(hz - paso), int(paso * 1.6) or 1):
                for wx in range(int(x + paso / 2), int(x + w - paso / 2), int(paso) or 1):
                    if rnd.random() < 0.11:
                        a(f'<rect x="{wx}" y="{wy}" width="{3*s:.1f}" height="{4*s:.1f}" '
                          f'fill="{rnd.choice([ventana, AMARILLO, MAGENTA])}" opacity=".85"/>')
            x += w + rnd.uniform(0, 6) * s

    # suelo y grilla en perspectiva
    a(f'<rect x="0" y="{hz}" width="{W}" height="{H-hz}" fill="url(#suelo)"/>')
    a(f'<g stroke="{MAGENTA}" stroke-width="{2*s:.1f}" filter="url(#brillo)" opacity=".9">')
    a(f'<line x1="0" y1="{hz}" x2="{W}" y2="{hz}" stroke="{CIAN}" stroke-width="{3*s:.1f}"/>')
    d = 6 * s
    yy = hz + d
    while yy < H:
        a(f'<line x1="0" y1="{yy:.1f}" x2="{W}" y2="{yy:.1f}"/>')
        d *= 1.32
        yy += d
    for i in range(-30, 31):
        xb = cx + i * 120 * s
        a(f'<line x1="{cx + i*6*s:.1f}" y1="{hz}" x2="{cx + (xb-cx)*4:.1f}" y2="{H + (H-hz)*3:.0f}"/>')
    a('</g>')

    if titulo:
        fs = 150 * s
        ty = H * 0.88
        fuente = 'font-family="DejaVu Sans Mono, Noto Sans Mono, monospace" font-weight="bold"'
        a(f'<g text-anchor="middle" {fuente} font-size="{fs:.0f}" letter-spacing="{12*s:.0f}">')
        a(f'<text x="{cx - 5*s:.0f}" y="{ty:.0f}" fill="{MAGENTA}" opacity=".8">NETRUNNER</text>')
        a(f'<text x="{cx + 5*s:.0f}" y="{ty:.0f}" fill="{CIAN}" opacity=".8">NETRUNNER</text>')
        a(f'<text x="{cx}" y="{ty:.0f}" fill="#ffffff" filter="url(#brillo)">NETRUNNER</text>')
        a('</g>')
        a(f'<text x="{cx}" y="{ty + 55*s:.0f}" text-anchor="middle" {fuente} '
          f'font-size="{30*s:.0f}" fill="{AMARILLO}" letter-spacing="{8*s:.0f}">// JACK IN · ARCH LINUX · KDE PLASMA</text>')
        # barras de glitch
        for _ in range(6):
            gy = rnd.uniform(ty - fs, ty)
            gx = rnd.uniform(cx - 700 * s, cx + 300 * s)
            a(f'<rect x="{gx:.0f}" y="{gy:.0f}" width="{rnd.uniform(80, 400)*s:.0f}" height="{rnd.uniform(2, 7)*s:.1f}" '
              f'fill="{rnd.choice([CIAN, MAGENTA, VERDE])}" opacity=".7"/>')
    # scanlines
    a(f'<g opacity=".07" fill="#000">')
    for yy in range(0, H, max(3, int(4 * s))):
        a(f'<rect x="0" y="{yy}" width="{W}" height="{max(1, int(1.5*s))}"/>')
    a('</g>')
    a('</svg>')
    return "\n".join(out)


def main():
    dest = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    dest.mkdir(parents=True, exist_ok=True)
    for nombre, (W, H, tit) in {
        "wallpaper-3840x2160": (3840, 2160, True),
        "wallpaper-1920x1080": (1920, 1080, True),
        "login-1920x1080": (1920, 1080, False),
        "splash-640x480": (640, 480, True),
    }.items():
        (dest / f"{nombre}.svg").write_text(arte(W, H, tit))
        print(dest / f"{nombre}.svg")


if __name__ == "__main__":
    main()
