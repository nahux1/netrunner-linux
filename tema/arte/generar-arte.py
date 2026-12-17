#!/usr/bin/env python3
"""Genera el arte de NetRunner Linux como SVG: una calle cyberpunk de noche,
con carteles de neón, niebla, un vehículo volador y la pasarela iluminada.

La escena se dibuja en un lienzo de 1920x1080 y se recorta (slice) para
otras proporciones.

Uso: python3 generar-arte.py <carpeta_salida>
Luego se convierte a PNG con rsvg-convert (lo hace preparar-perfil.sh).
"""
import math
import random
import sys
from pathlib import Path

CIAN = "#00f0ff"
MAGENTA = "#ff2a6d"
ROSA = "#ff4fd8"
AMARILLO = "#f9f002"
NARANJA = "#ff8a3d"
VERDE = "#39ff88"
LIMA = "#c6ff4a"
AZUL = "#4a7bff"
ROJO = "#ff2440"

VW, VH = 1920, 1080          # lienzo de diseño
VP = (1010, 560)             # punto de fuga
SUELO = 712                  # línea del piso de la plaza
SANS = 'font-family="DejaVu Sans, Noto Sans, sans-serif" font-weight="bold"'
JP = 'font-family="Noto Sans CJK JP, Noto Sans JP, sans-serif" font-weight="bold"'
MONO = 'font-family="DejaVu Sans Mono, Noto Sans Mono, monospace" font-weight="bold"'


def sesgo(x, y):
    """Ángulo (grados) de la línea que va de (x, y) al punto de fuga."""
    return math.degrees(math.atan2(VP[1] - y, VP[0] - x))


def neon(txt, x, y, tam, color, fuente=SANS, ancla="middle", extra=""):
    """Texto de neón: halo de color + tubo claro."""
    base = f'x="{x}" y="{y}" font-size="{tam}" text-anchor="{ancla}" {fuente} {extra}'
    return (f'<text {base} fill="{color}" filter="url(#haloN)" opacity=".95">{txt}</text>'
            f'<text {base} fill="#fff" fill-opacity=".9" stroke="{color}" stroke-width="{max(1, tam/22):.1f}">{txt}</text>')


def marco(x, y, w, h, color, r=6, ancho=4, relleno="#05040c"):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{relleno}" fill-opacity=".85" '
            f'stroke="{color}" stroke-width="{ancho}" filter="url(#haloN)"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="{ancho/3:.1f}"/>')


def persona(cx, pie, h, color="#030308", capa=False, borde=None):
    """Silueta de espaldas: cabeza, cuello, hombros redondeados, brazos y piernas (o abrigo largo)."""
    def P(dx, dy):
        return dx * h, pie - dy * h
    # mitad izquierda, de arriba (cuello) hacia abajo; se espeja para la derecha
    izq = [P(-.035, .86), P(-.06, .84), P(-.13, .82), P(-.155, .76),   # cuello y hombro
           P(-.17, .62), P(-.175, .50), P(-.145, .49),                  # brazo hasta la mano
           P(-.125, .62), P(-.115, .66), P(-.105, .50)]                 # axila y cadera
    if capa:
        izq += [P(-.15, .12), P(-.17, 0), P(-.02, 0)]
    else:
        izq += [P(-.10, .30), P(-.095, 0), P(-.03, 0), P(-.015, .40)]
    der = [(-x, y) for x, y in reversed(izq)]
    pts = izq + ([P(0, .42)] if not capa else []) + der
    d = "M" + " L".join(f"{cx + x:.1f},{y:.1f}" for x, y in pts) + " Z"
    cy = pie - h * .925
    if capa:   # capucha
        cabeza = (f'<path d="M{cx-h*.08:.1f},{pie-h*.84:.1f} Q{cx-h*.085:.1f},{pie-h*1.01:.1f} {cx:.1f},{pie-h*1.02:.1f} '
                  f'Q{cx+h*.085:.1f},{pie-h*1.01:.1f} {cx+h*.08:.1f},{pie-h*.84:.1f} Z" fill="{color}"/>')
    else:
        cabeza = f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{h*.058:.1f}" ry="{h*.072:.1f}" fill="{color}"/>'
    trazo = f' stroke="{borde}" stroke-opacity=".35" stroke-width="{max(1.2, h/220):.1f}" stroke-linejoin="round"' if borde else ""
    return f'<g{trazo}><path d="{d}" fill="{color}"/>{cabeza}</g>'


def ventanas(rnd, x, y, w, h, colores, prob=0.12, paso=10):
    out = []
    for wy in range(int(y + paso), int(y + h - paso), int(paso * 1.5)):
        for wx in range(int(x + paso / 2), int(x + w - paso / 2), paso):
            if rnd.random() < prob:
                out.append(f'<rect x="{wx}" y="{wy}" width="4" height="5" fill="{rnd.choice(colores)}" '
                           f'opacity="{rnd.uniform(.35, .9):.2f}"/>')
    return out


def escena(rnd, oscurecer=0.0):
    o = []
    a = o.append
    vx, vy = VP

    a(f'''<defs>
  <linearGradient id="cielo" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#01010a"/><stop offset=".35" stop-color="#060d2e"/>
    <stop offset=".6" stop-color="#1d3a8a"/><stop offset="1" stop-color="#0a1030"/>
  </linearGradient>
  <radialGradient id="resplandor" cx="{vx/VW}" cy="{(vy-80)/VH}" r=".35">
    <stop offset="0" stop-color="#9fb8ff" stop-opacity=".75"/>
    <stop offset=".4" stop-color="#5a6cff" stop-opacity=".35"/>
    <stop offset="1" stop-color="#5a6cff" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="rosado" cx=".62" cy=".5" r=".22">
    <stop offset="0" stop-color="{ROSA}" stop-opacity=".45"/><stop offset="1" stop-color="{ROSA}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="niebla" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#3b5bd0" stop-opacity="0"/>
    <stop offset=".75" stop-color="#5470e0" stop-opacity=".55"/>
    <stop offset="1" stop-color="#2a3a90" stop-opacity=".2"/>
  </linearGradient>
  <linearGradient id="paredI" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#020208"/><stop offset="1" stop-color="#0b0f26"/>
  </linearGradient>
  <linearGradient id="paredD" x1="1" y1="0" x2="0" y2="0">
    <stop offset="0" stop-color="#020208"/><stop offset="1" stop-color="#0d0d26"/>
  </linearGradient>
  <linearGradient id="piso" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#151a3a"/><stop offset=".3" stop-color="#07081a"/><stop offset="1" stop-color="#020208"/>
  </linearGradient>
  <linearGradient id="haz" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#d8e6ff" stop-opacity=".55"/><stop offset="1" stop-color="#9ab4ff" stop-opacity="0"/>
  </linearGradient>
  <radialGradient id="vineta" cx=".5" cy=".5" r=".75">
    <stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".75"/>
  </radialGradient>
  <filter id="haloN" x="-30%" y="-30%" width="160%" height="160%">
    <feGaussianBlur stdDeviation="5" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="haloXL" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="22"/></filter>
  <filter id="difuso" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3"/></filter>
</defs>''')

    # ---- cielo y resplandor de la ciudad ----
    a(f'<rect width="{VW}" height="{VH}" fill="url(#cielo)"/>')
    a(f'<rect width="{VW}" height="{VH}" fill="url(#resplandor)"/>')
    a(f'<rect width="{VW}" height="{VH}" fill="url(#rosado)"/>')

    # ---- torres lejanas (se pierden en la niebla) ----
    for capa, (col, n, hmin, hmax, op) in enumerate([
            ("#2a3f86", 26, 180, 420, .55), ("#16224f", 18, 120, 520, .8)]):
        for _ in range(n):
            w = rnd.uniform(40, 110)
            x = rnd.uniform(560, 1480 - w)
            top = SUELO - rnd.uniform(hmin, hmax) - (0 if capa else 60)
            a(f'<rect x="{x:.0f}" y="{top:.0f}" width="{w:.0f}" height="{SUELO-top:.0f}" fill="{col}" opacity="{op}"/>')
            o.extend(ventanas(rnd, x, top, w, SUELO - top, ["#bcd4ff", CIAN, ROSA, AMARILLO], .10 + .05 * capa))
    a(f'<rect x="0" y="300" width="{VW}" height="{SUELO-300+30}" fill="url(#niebla)"/>')

    # ---- torres medias con acentos de neón ----
    torres = [(700, 150, 120), (835, 40, 95), (1180, 90, 130), (1330, 230, 90), (960, 260, 70)]
    for x, top, w in torres:
        a(f'<rect x="{x}" y="{top}" width="{w}" height="{SUELO-top}" fill="#0c1233"/>')
        o.extend(ventanas(rnd, x, top, w, SUELO - top, ["#8fb0ff", CIAN, "#ffffff"], .16, 9))
        a(f'<rect x="{x+w-6}" y="{top+20}" width="3" height="{SUELO-top-40}" fill="{rnd.choice([VERDE, CIAN, ROSA])}" '
          f'filter="url(#haloN)" opacity=".8"/>')
    # rascacielos central con escalera de neón verde (como una costura de luz)
    a(f'<rect x="1040" y="0" width="120" height="{SUELO}" fill="#0e1640"/>')
    o.extend(ventanas(rnd, 1040, 0, 120, SUELO, ["#a8c2ff", CIAN], .18, 9))
    for yy in range(60, 640, 26):
        a(f'<line x1="1048" y1="{yy}" x2="1080" y2="{yy+14}" stroke="{VERDE}" stroke-width="2.5" filter="url(#haloN)" opacity=".75"/>')

    # carteles lejanos y holograma
    a(marco(905, 380, 62, 190, NARANJA, 4, 3))
    o.append(neon("ネ", 936, 425, 36, AMARILLO, JP))
    o.append(neon("オ", 936, 470, 36, AMARILLO, JP))
    o.append(neon("ン", 936, 515, 36, AMARILLO, JP))
    o.append(neon("24H", 936, 555, 22, NARANJA, MONO))
    a(f'<rect x="1195" y="330" width="120" height="70" fill="{MAGENTA}" opacity=".25" filter="url(#difuso)"/>')
    o.append(neon("DATA", 1255, 378, 34, MAGENTA, MONO))
    a(f'<g opacity=".8" filter="url(#haloN)">{persona(1110, 640, 170, ROSA)}</g>')
    a(f'<ellipse cx="1110" cy="645" rx="60" ry="10" fill="{ROSA}" opacity=".5" filter="url(#haloN)"/>')
    a(marco(1200, 560, 150, 46, CIAN, 4, 3))
    o.append(neon("SKY·LINE", 1275, 592, 24, CIAN, MONO))

    # ---- pared izquierda ----
    a(f'<polygon points="0,0 640,250 640,705 0,905" fill="url(#paredI)"/>')
    a('<polygon points="0,0 520,0 640,250" fill="#020208"/>')
    # bajo de la estructura con focos y haces de luz
    for i, fx in enumerate([90, 220, 340, 450]):
        fy = 250 + fx * 0.16
        a(f'<polygon points="{fx-8},{fy} {fx+8},{fy} {fx+70},{fy+330} {fx-60},{fy+330}" fill="url(#haz)" opacity=".5"/>')
        a(f'<ellipse cx="{fx}" cy="{fy}" rx="11" ry="5" fill="#e8f0ff" filter="url(#haloN)"/>')
    # carteles en perspectiva
    def en_pared(x, y, contenido):
        return f'<g transform="translate({x},{y}) skewY({sesgo(x, y):.1f})">{contenido}</g>'
    a(en_pared(40, 70, marco(0, 0, 70, 230, MAGENTA, 5, 4) +
               "".join(neon(c, 35, 45 + i * 46, 38, ROSA) for i, c in enumerate("HOTEL"))))
    a(en_pared(150, 330, marco(0, 0, 380, 110, CIAN, 8, 5) + neon("GHOST", 190, 70, 66, CIAN) +
               neon("BAR", 300, 102, 30, ROJO)))
    a(en_pared(320, 210, marco(0, 0, 160, 54, AMARILLO, 5, 3) + neon("MARKET", 80, 38, 30, AMARILLO, MONO)))
    a(en_pared(250, 520, marco(0, 0, 160, 80, LIMA, 6, 3) +
               '<path d="M40,30 q40,40 80,0 z" fill="none" stroke="#ff7a3d" stroke-width="4" filter="url(#haloN)"/>' +
               f'<path d="M55,22 q5,-12 0,-18 M80,22 q5,-12 0,-18 M105,22 q5,-12 0,-18" stroke="{ROJO}" stroke-width="3" fill="none" filter="url(#haloN)"/>' +
               neon("RAMEN", 80, 72, 22, NARANJA)))
    # vidrieras iluminadas con siluetas
    for x0, w in [(10, 130), (150, 90), (440, 150)]:
        y0 = 760 - x0 * 0.12
        a(en_pared(x0, y0, f'<rect x="0" y="-90" width="{w}" height="90" fill="#d8ff9a" opacity=".55" filter="url(#difuso)"/>'
                   + persona(w * .4, 0, 70, "#1a2a10") + persona(w * .75, 0, 64, "#1a2a10")))
    # baranda izquierda
    a('<g stroke="#2a1830" stroke-width="5">')
    a('<line x1="0" y1="880" x2="640" y2="716"/>')
    for i in range(8):
        px = i * 85
        a(f'<line x1="{px}" y1="{880-px*.256:.0f}" x2="{px}" y2="{930-px*.32:.0f}"/>')
    a('</g>')
    a(f'<line x1="0" y1="884" x2="640" y2="720" stroke="{MAGENTA}" stroke-width="2.5" filter="url(#haloN)" opacity=".8"/>')

    # ---- pared derecha ----
    a(f'<polygon points="1920,0 1400,240 1400,710 1920,985" fill="url(#paredD)"/>')
    a('<polygon points="1920,0 1480,0 1400,240" fill="#020208"/>')
    a(en_pared(1690, 610, marco(0, 0, 210, 74, AZUL, 6, 3) +
               neon("JACK IN", 105, 34, 30, CIAN, MONO) + neon("AVAILABLE NOW", 105, 62, 16, "#ffffff", MONO)))
    a(en_pared(1440, 470, f'<path d="M0,0 l60,-20 l-20,28 l70,-10 l-90,50 l25,-30 z" fill="{MAGENTA}" filter="url(#haloN)"/>'))
    a(en_pared(1770, 160, marco(0, 0, 120, 140, NARANJA, 60, 4) + neon("ソバ", 60, 70, 40, AMARILLO, JP) +
               neon("24H", 60, 116, 28, VERDE, MONO)))
    # cartel saliente (de frente) con el nombre de la distro
    a(marco(1545, 90, 104, 610, MAGENTA, 8, 5))
    for i, c in enumerate("NETRUNNER"):
        o.append(neon(c, 1597, 152 + i * 64, 56, CIAN, MONO))
    a(f'<rect x="1590" y="700" width="18" height="40" fill="#05040c"/>')
    # baranda derecha
    a(f'<line x1="1380" y1="716" x2="1920" y2="900" stroke="#2a1830" stroke-width="5"/>')
    a(f'<line x1="1380" y1="720" x2="1920" y2="904" stroke="{MAGENTA}" stroke-width="2.5" filter="url(#haloN)" opacity=".8"/>')

    # ---- cables y vehículo volador ----
    for x1, y1, x2, y2, cy in [(420, 150, 1500, 120, 390), (560, 230, 1450, 200, 360),
                               (300, 120, 1600, 60, 280), (640, 260, 1400, 250, 420)]:
        a(f'<path d="M{x1},{y1} Q{(x1+x2)/2},{cy} {x2},{y2}" fill="none" stroke="#04050f" stroke-width="3"/>')
    hx, hy = 1185, 300
    a(f'<polygon points="{hx-40},{hy+20} {hx+40},{hy+20} {hx+170},{SUELO} {hx-150},{SUELO}" fill="url(#haz)" opacity=".35"/>')
    a(f'<path d="M{hx-75},{hy} Q{hx-60},{hy-45} {hx},{hy-50} Q{hx+60},{hy-45} {hx+75},{hy} '
      f'L{hx+55},{hy+30} L{hx-55},{hy+30} Z" fill="#05060e"/>')
    for dx in (-32, 32):
        a(f'<circle cx="{hx+dx}" cy="{hy+12}" r="13" fill="#eef4ff" filter="url(#haloN)"/>')
    a(f'<rect x="{hx-60}" y="{hy-8}" width="120" height="4" fill="{ROJO}" filter="url(#haloN)" opacity=".8"/>')

    # ---- plaza, baranda del fondo y gente ----
    a(f'<polygon points="0,905 640,705 1400,710 1920,985 1920,1080 0,1080" fill="url(#piso)"/>')
    a(f'<rect x="560" y="{SUELO-38}" width="840" height="5" fill="#1a1030"/>')
    a(f'<rect x="560" y="{SUELO-34}" width="840" height="3" fill="{MAGENTA}" filter="url(#haloN)" opacity=".7"/>')
    for px in range(570, 1400, 55):
        a(f'<rect x="{px}" y="{SUELO-38}" width="4" height="38" fill="#120a20"/>')
    for x, h, capa in [(880, 62, False), (930, 70, False), (1000, 58, True), (1050, 66, False),
                       (1240, 64, False), (1290, 72, False), (1330, 60, True), (760, 56, False)]:
        a(persona(x, SUELO + 2, h, "#04040c", capa))

    # ---- pasarela con líneas de neón rojo y charcos ----
    a(f'<polygon points="560,1080 935,{SUELO+4} 1105,{SUELO+4} 1520,1080" fill="#05050d"/>')
    for _ in range(14):
        cx = rnd.uniform(900, 1300)
        cy = rnd.uniform(760, 1060)
        w = (cy - SUELO) * rnd.uniform(.25, .6)
        a(f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{w:.0f}" ry="{w*.07:.0f}" '
          f'fill="{rnd.choice([AZUL, CIAN, ROSA])}" opacity="{rnd.uniform(.08, .22):.2f}" filter="url(#haloN)"/>')
    for x1, x2 in [(560, 935), (1520, 1105)]:
        a(f'<line x1="{x1}" y1="1080" x2="{x2}" y2="{SUELO+4}" stroke="{ROJO}" stroke-width="16" filter="url(#haloXL)" opacity=".9"/>')
        a(f'<line x1="{x1}" y1="1080" x2="{x2}" y2="{SUELO+4}" stroke="{ROJO}" stroke-width="6" filter="url(#haloN)"/>')
        a(f'<line x1="{x1}" y1="1080" x2="{x2}" y2="{SUELO+4}" stroke="#ffd0d8" stroke-width="1.5"/>')
    # reflejo de los carteles en el piso mojado
    a(f'<rect x="1545" y="760" width="104" height="220" fill="{CIAN}" opacity=".12" filter="url(#haloXL)"/>')
    a(f'<rect x="150" y="860" width="380" height="150" fill="{CIAN}" opacity=".08" filter="url(#haloXL)"/>')

    # figuras en primer plano
    a(persona(330, 1130, 470, "#020206", False, MAGENTA))
    a(persona(1420, 1020, 330, "#020206", True, ROJO))
    a(persona(1240, 905, 190, "#03030a", False, ROJO))
    a(persona(1185, 900, 175, "#03030a", True, ROJO))

    # ---- lluvia, viñeta ----
    a('<g stroke="#aac4ff" stroke-width="1.2" opacity=".18">')
    for _ in range(420):
        x, y = rnd.uniform(-100, VW), rnd.uniform(-50, VH)
        l = rnd.uniform(14, 34)
        a(f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x - l*.25:.0f}" y2="{y + l:.0f}"/>')
    a('</g>')
    a(f'<rect width="{VW}" height="{VH}" fill="url(#vineta)"/>')
    if oscurecer:
        a(f'<rect width="{VW}" height="{VH}" fill="#000" opacity="{oscurecer}"/>')
    return o


def arte(W, H, oscurecer=0.0, semilla=2077):
    rnd = random.Random(semilla)
    cuerpo = "\n".join(escena(rnd, oscurecer))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
            f'viewBox="0 0 {VW} {VH}" preserveAspectRatio="xMidYMid slice">\n{cuerpo}\n</svg>')


def main():
    dest = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    dest.mkdir(parents=True, exist_ok=True)
    for nombre, (W, H, osc) in {
        "wallpaper-3840x2160": (3840, 2160, 0.0),
        "wallpaper-1920x1080": (1920, 1080, 0.0),
        "login-1920x1080": (1920, 1080, 0.35),   # más oscuro para que se lea el login
        "splash-640x480": (640, 480, 0.15),
    }.items():
        (dest / f"{nombre}.svg").write_text(arte(W, H, osc))
        print(dest / f"{nombre}.svg")


if __name__ == "__main__":
    main()
