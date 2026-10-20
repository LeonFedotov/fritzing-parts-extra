# Generates the Open Task Light Control Board (V2 REV2) Fritzing part from the
# board's Eagle/Fusion source, in a checkout of github.com/stevenbennett/Open-Task-Light
# (or a fork):
#
#   python3 tools/otl_control_board.py ~/code/Open-Task-Light
#
# Everything is read from "Open Task Light/Electronics/Control Board/Source/Control Board.brd":
# the outline, top copper (pads, traces, vias), the top silkscreen and the
# nets on the two QT Py sockets and the two Micro-Lock connectors. Component
# bodies are drawn over their footprints at their datasheet sizes.
import math
import os
import sys
import xml.etree.ElementTree as ET

if len(sys.argv) != 2:
    sys.exit('usage: otl_control_board.py <Open-Task-Light checkout>')
BRD = os.path.join(sys.argv[1], 'Open Task Light/Electronics/Control Board/Source/Control Board.brd')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'otl-control-board') + '/'
os.makedirs(OUT, exist_ok=True)

root = ET.parse(BRD).getroot()
board = root.find('drawing/board')
packages = {(lib.get('name'), p.get('name')): p
            for lib in board.find('libraries') for p in lib.find('packages')}
elements = {e.get('name'): e for e in board.find('elements')}

# ---------------------------------------------------------------- geometry

def parse_rot(rot):
    rot = rot or 'R0'
    return 'M' in rot, 'S' in rot, float(rot.lstrip('MSR') or 0)

def place(el, x, y):
    """Package-local point -> board mm (Eagle, y up): mirror, then rotate, then move."""
    mirror, _, ang = parse_rot(el.get('rot'))
    if mirror:
        x = -x
    a = math.radians(ang)
    return (float(el.get('x')) + x * math.cos(a) - y * math.sin(a),
            float(el.get('y')) + x * math.sin(a) + y * math.cos(a))

def arc_center(x1, y1, x2, y2, curve):
    """Centre and radius of an Eagle arc from (x1, y1) to (x2, y2), curve degrees CCW."""
    t = math.radians(curve)
    c = math.hypot(x2 - x1, y2 - y1)
    r = c / (2 * math.sin(abs(t) / 2))
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    d = math.sqrt(max(r * r - c * c / 4, 0)) * (1 if (t > 0) == (abs(t) < math.pi) else -1)
    nx, ny = -(y2 - y1) / c, (x2 - x1) / c  # left normal of the chord
    return mx + nx * d, my + ny * d, r

# The outline: chain the Dimension wires into one closed path.
dim = [w for w in board.find('plain') if w.tag == 'wire' and w.get('layer') == '20']
segs = [(float(w.get('x1')), float(w.get('y1')), float(w.get('x2')), float(w.get('y2')),
         float(w.get('curve') or 0)) for w in dim]
pts = []
for x1, y1, x2, y2, cv in segs:
    if cv:
        cx, cy, r = arc_center(x1, y1, x2, y2, cv)
        a0 = math.atan2(y1 - cy, x1 - cx)
        for k in range(65):
            a = a0 + math.radians(cv) * k / 64
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    else:
        pts += [(x1, y1), (x2, y2)]
X0, X1 = min(p[0] for p in pts), max(p[0] for p in pts)
Y0, Y1 = min(p[1] for p in pts), max(p[1] for p in pts)
W, H = X1 - X0, Y1 - Y0

def sv(x, y):  # board mm (y up) -> drawing mm (y down, origin top-left)
    return x - X0, Y1 - y

def f(v):
    return f'{v:.3f}'

def outline_path():
    chain, todo = [], list(segs)
    cur = todo.pop(0)
    chain.append(cur)
    while todo:
        ex, ey = chain[-1][2], chain[-1][3]
        for i, (x1, y1, x2, y2, cv) in enumerate(todo):
            if math.hypot(x1 - ex, y1 - ey) < 1e-3:
                chain.append(todo.pop(i)); break
            if math.hypot(x2 - ex, y2 - ey) < 1e-3:
                todo.pop(i); chain.append((x2, y2, x1, y1, -cv)); break
        else:
            sys.exit('outline does not close')
    x, y = sv(chain[0][0], chain[0][1])
    d = [f'M{f(x)},{f(y)}']
    for x1, y1, x2, y2, cv in chain:
        x, y = sv(x2, y2)
        if cv:
            _, _, r = arc_center(x1, y1, x2, y2, cv)
            d.append(f'A{f(r)},{f(r)} 0 {int(abs(cv) > 180)} {int(cv < 0)} {f(x)},{f(y)}')
        else:
            d.append(f'L{f(x)},{f(y)}')
    return ' '.join(d) + ' Z'

# ---------------------------------------------------------------- what's on the board

def pads_of(name):
    el = elements[name]
    pkg = packages[(el.get('library'), el.get('package'))]
    return {p.get('name'): (p, place(el, float(p.get('x')), float(p.get('y'))))
            for p in pkg if p.tag in ('pad', 'smd')}

# The connectors: the two QT Py sockets, then the 24 V input and LED output.
# HEADER2 is the QT Py's A0..TX side, HEADER1 its 5V..RX side (USB toward the stem).
CONNECTORS = [
    ('HEADER2', '1', 'A0', 'QT Py A0 socket, not connected on the board'),
    ('HEADER2', '2', 'DIMMER', "QT Py A1 (the ESP32-S2's DAC): through Schottky D3 to the RCD-24 driver's analogue dimming pin. 0.13 V full on, 2.6 V full off"),
    ('HEADER2', '3', 'PWRBTN', 'QT Py A2: capacitive touch, the POWER spring contact on the underside'),
    ('HEADER2', '4', 'BTN-', 'QT Py A3: capacitive touch, the BTN- spring contact on the underside'),
    ('HEADER2', '5', 'SDA', 'QT Py SDA: I2C data to the TMP75 and VEML7700, 5.6k pull-up to 3V3'),
    ('HEADER2', '6', 'SCL', 'QT Py SCL: I2C clock to the TMP75 and VEML7700, 5.6k pull-up to 3V3'),
    ('HEADER2', '7', 'BTN+', 'QT Py TX: capacitive touch, the BTN+ spring contact on the underside'),
    ('HEADER1', '7', '5V', "QT Py 5V: the board's 5 V buck (R-78K5.0) through Schottky D1, about 4.6 V, powers the controller"),
    ('HEADER1', '6', 'GND', 'QT Py GND'),
    ('HEADER1', '5', '3V3', "QT Py 3V: the controller's 3.3 V output powers the TMP75, the VEML7700 and the I2C pull-ups"),
    ('HEADER1', '4', 'MO', 'QT Py MO socket, not connected on the board'),
    ('HEADER1', '3', 'MI', 'QT Py MI socket, not connected on the board'),
    ('HEADER1', '2', 'SCK', 'QT Py SCK socket, not connected on the board'),
    ('HEADER1', '1', 'TOGGLE', 'QT Py RX: TS12A4515 switch input. Low (5.6k pull-down, at boot) holds the dimming pin at 5 V, LED off; drive it high to hand dimming to DIMMER'),
    ('MICROLOCK-RIGHT-ANGLE', '2', '24V', '24 V supply in (Molex Micro-Lock Plus, right angle), through the PTC fuse'),
    ('MICROLOCK-RIGHT-ANGLE', '1', 'GND', '24 V supply ground (Molex Micro-Lock Plus, right angle)'),
    ('MICROLOCK-VERTICAL', '2', 'LED+', 'LED anode, RCD-24-0.70 constant-current output, 700 mA (Molex Micro-Lock Plus, vertical)'),
    ('MICROLOCK-VERTICAL', '1', 'LED-', 'LED cathode, RCD-24-0.70 constant-current output (Molex Micro-Lock Plus, vertical)'),
]
SOCKET = 14  # the first 14 connectors are socket contacts

# Check the names against the board's nets.
nets = {}
for s in board.find('signals'):
    for c in s.findall('contactref'):
        nets[(c.get('element'), c.get('pad'))] = s.get('name')
EXPECT = {'DIMMER': 'DIMMER', 'PWRBTN': 'PWRBTN', 'BTN-': 'BTN-', 'SDA': 'SDA', 'SCL': 'SCL', 'BTN+': 'BTN+',
          '5V': 'QTPY5V', 'GND': 'GND', '3V3': '+3.3V', 'TOGGLE': 'TOGGLE', '24V': '24V_IN',
          'LED+': 'LED+', 'LED-': 'LED-'}
for el, pad, name, _ in CONNECTORS:
    net = nets.get((el, pad))
    if EXPECT.get(name) != net:
        sys.exit(f'{el}.{pad} is {net}, expected {EXPECT.get(name)} for {name}')

CPOS = [sv(*pads_of(el)[pad][1]) for el, pad, _, _ in CONNECTORS]

# ---------------------------------------------------------------- breadboard

MASK, TRACE, SILK, GOLD, GOLD_D, HOLE = '#1f4a30', '#2f6a3f', '#f2f2f2', '#d8b456', '#9c7a2a', '#1a1a1a'
FONT = "font-family='OCRA, Droid Sans Mono, monospace'"

def text_svg(t, layer_fill):
    """An Eagle text as SVG: size is cap height, rotation CCW, non-spin text kept readable."""
    x, y = sv(float(t.get('x')), float(t.get('y')))
    size = float(t.get('size'))
    mirror, spin, ang = parse_rot(t.get('rot'))
    align = t.get('align') or 'bottom-left'
    va, ha = ('center', 'center') if align == 'center' else align.split('-')
    if not spin and 90 < ang <= 270:  # Eagle turns these the right way up
        ang -= 180
        ha = {'left': 'right', 'right': 'left'}.get(ha, ha)
        va = {'top': 'bottom', 'bottom': 'top'}.get(va, va)
    fs = size / 0.72
    lines = (t.text or '').split('\n')
    pitch = size * (1 + float(t.get('distance') or 50) / 100)
    total = size + pitch * (len(lines) - 1)
    top = {'top': size, 'center': size - total / 2, 'bottom': size - total}[va]
    anchor = {'left': 'start', 'center': 'middle', 'right': 'end'}[ha]
    out = []
    for i, line in enumerate(lines):
        out.append(f"<text x='0' y='{f(top + i * pitch)}' {FONT} font-size='{f(fs)}' fill='{layer_fill}' "
                   f"text-anchor='{anchor}'>{line.replace('&', '&amp;').replace('<', '&lt;')}</text>")
    return f"<g transform='translate({f(x)},{f(y)}) rotate({f(-ang)})'>" + ''.join(out) + '</g>'

def element_wires(name, layers):
    el = elements[name]
    pkg = packages[(el.get('library'), el.get('package'))]
    out = []
    for w in pkg.findall('wire'):
        if w.get('layer') not in layers:
            continue
        x1, y1 = sv(*place(el, float(w.get('x1')), float(w.get('y1'))))
        x2, y2 = sv(*place(el, float(w.get('x2')), float(w.get('y2'))))
        out.append(f"<line x1='{f(x1)}' y1='{f(y1)}' x2='{f(x2)}' y2='{f(y2)}'/>")
    for c in pkg.findall('circle'):
        if c.get('layer') not in layers:
            continue
        cx, cy = sv(*place(el, float(c.get('x')), float(c.get('y'))))
        out.append(f"<circle cx='{f(cx)}' cy='{f(cy)}' r='{c.get('radius')}' fill='none'/>")
    return out

def rect(el_name, cx, cy, w, h, ang_extra=0, **attrs):
    """A rectangle centred on a package-local point, turned with the element."""
    el = elements[el_name]
    _, _, ang = parse_rot(el.get('rot'))
    x, y = sv(*place(el, cx, cy))
    a = ' '.join(f"{k.replace('_', '-')}='{v}'" for k, v in attrs.items())
    return (f"<rect transform='translate({f(x)},{f(y)}) rotate({f(-(ang + ang_extra))})' "
            f"x='{f(-w / 2)}' y='{f(-h / 2)}' width='{f(w)}' height='{f(h)}' {a}/>")

def label(el_name, cx, cy, text, size, fill='#e8e8e8', ang_extra=0):
    el = elements[el_name]
    _, _, ang = parse_rot(el.get('rot'))
    x, y = sv(*place(el, cx, cy))
    a = ang + ang_extra
    if 90 < a % 360 <= 270:
        a -= 180
    return (f"<text transform='translate({f(x)},{f(y)}) rotate({f(-a)})' x='0' y='{f(size * 0.36)}' {FONT} "
            f"font-size='{f(size)}' fill='{fill}' text-anchor='middle'>{text}</text>")

def bodies():
    """Component bodies at their datasheet sizes, over the footprints."""
    s = []
    by_pkg = {}
    for n, e in elements.items():
        by_pkg.setdefault(e.get('package'), []).append(n)
    top = [n for n, e in elements.items() if not parse_rot(e.get('rot'))[0]]
    for n in top:
        pkg = elements[n].get('package')
        if pkg == 'RESC3116X65N':  # 1206 resistor
            s.append(rect(n, 0, 0, 3.2, 1.6, fill='#c9c9c9', rx='0.15'))
            s.append(rect(n, 0, 0, 2.3, 1.6, fill='#1b1b1b'))
            s.append(label(n, 0, 0, '562', 0.9))
        elif pkg == 'CAPC3216X100N':  # 1206 ceramic
            s.append(rect(n, 0, 0, 3.2, 1.6, fill='#c9c9c9', rx='0.15'))
            s.append(rect(n, 0, 0, 2.3, 1.6, fill='#b58a5a'))
        elif pkg == 'SOD-123':
            s.append(rect(n, 0, 0, 2.7, 1.6, fill='#1b1b1b', rx='0.1'))
            s.append(rect(n, -0.95, 0, 0.35, 1.6, fill='#9a9a9a'))  # cathode band, pad C
        elif pkg == 'SODFL3619X98N':  # SMF TVS, cathode is pad 1
            s.append(rect(n, 0, 0, 2.8, 1.8, fill='#1b1b1b', rx='0.1'))
            s.append(rect(n, -1.0, 0, 0.35, 1.8, fill='#9a9a9a'))
        elif pkg == 'SMD2016B100TF/33':  # 2016 PTC fuse, 5.1 x 4.3 mm
            s.append(rect(n, 0, 0, 5.1, 4.3, fill='#d8c27e', rx='0.2'))
            s.append(label(n, 0, 0, 'PTC', 1.0, fill='#5a4a1a'))
        elif pkg in ('D8-L', 'D8_TEX'):  # SOIC-8
            for side in (-1, 1):
                for k in range(4):
                    s.append(rect(n, side * 2.6, -1.905 + 1.27 * k, 1.1, 0.42, fill='#c9c9c9'))
            s.append(rect(n, 0, 0, 3.9, 4.9, ang_extra=0, fill='#1b1b1b', rx='0.15'))
            el = elements[n]
            dx, dy = sv(*place(el, -1.3, 1.8))
            s.append(f"<circle cx='{f(dx)}' cy='{f(dy)}' r='0.3' fill='#3a3a3a'/>")
            s.append(label(n, 0, 0, 'TMP75' if n == 'TMP75' else '4515', 0.8, fill='#9a9a9a', ang_extra=90))
        elif pkg == 'CAP_EEEFTH101XAP':  # Panasonic FTH size F, 8 mm can on a 8.3 mm base
            s.append(rect(n, 0, 0, 8.3, 8.3, fill='#262626', rx='0.4'))
            el = elements[n]
            cx, cy = sv(*place(el, 0, 0))
            s.append(f"<circle cx='{f(cx)}' cy='{f(cy)}' r='4' fill='#c4c8cc' stroke='#8d9399' stroke-width='0.15'/>")
            s.append(f"<circle cx='{f(cx)}' cy='{f(cy)}' r='3.1' fill='none' stroke='#a7adb3' stroke-width='0.12'/>")
            # the negative marking on the can, toward pad 2 (minus, which is GND on this board)
            nx, ny = sv(*place(el, 2.6, 0))
            s.append(f"<circle cx='{f(nx)}' cy='{f(ny)}' r='1.1' fill='#2a2a2a'/>")
            s.append(f"<text x='{f(cx)}' y='{f(cy + 0.5)}' {FONT} font-size='1.3' fill='#4a4f55' text-anchor='middle'>100</text>")
        elif pkg == 'RCD24030':  # RECOM RCD-24, 22.1 x 12.6 mm
            s.append(rect(n, 8.89, -3.81, 22.1, 12.6, fill='#161616', rx='0.4'))
            s.append(label(n, 8.89, -1.9, 'RECOM', 2.0, fill='#e8e8e8'))
            s.append(label(n, 8.89, -5.2, 'RCD-24-0.70/VREF', 1.25, fill='#bdbdbd'))
        elif pkg == 'R-78K5.0-1.0_RCP':  # RECOM R-78K, 11.5 x 7.5 mm
            s.append(rect(n, 2.54, 1.77, 11.5, 7.5, fill='#161616', rx='0.3'))
            s.append(label(n, 2.54, 2.6, 'RECOM', 1.5, fill='#e8e8e8'))
            s.append(label(n, 2.54, 0.6, 'R-78K5.0-1.0', 1.0, fill='#bdbdbd'))
        elif pkg == '2200980271':  # Micro-Lock Plus 2-pin, right angle
            s.append(rect(n, 0, 0.65, 4.4, 4.9, fill='#ece6d6', stroke='#b9b19c', stroke_width='0.12', rx='0.2'))
            s.append(rect(n, 0, 1.2, 3.0, 2.2, fill='#5a5548', rx='0.15'))
        elif pkg == 'CONN_2200970000-SD_02_MOL':  # Micro-Lock Plus 2-pin, vertical
            s.append(rect(n, 0.625, 0.52, 4.4, 3.9, fill='#ece6d6', stroke='#b9b19c', stroke_width='0.12', rx='0.2'))
            s.append(rect(n, 0.625, 0.3, 3.2, 2.2, fill='#5a5548', rx='0.15'))
        elif pkg == 'SAMTEC-CES-107-01-X-S':  # 7-way socket strip, 0.1 in
            s.append(rect(n, 0, 0, 17.78, 2.54, fill='#141414', rx='0.15'))
            for k in range(7):
                s.append(rect(n, -7.62 + 2.54 * k, 0, 1.1, 1.1, fill='#2c2c2c', stroke='#000000', stroke_width='0.1'))
    return s

def breadboard():
    s = [f"<?xml version='1.0' encoding='UTF-8'?>",
         "<!-- Open Task Light Control Board V2 REV2, top side. Outline, top copper, silkscreen and pad",
         "     positions from the board's Eagle source (Control Board.brd); bodies at datasheet sizes. -->",
         f"<svg xmlns='http://www.w3.org/2000/svg' width='{W / 25.4:.5f}in' height='{H / 25.4:.5f}in' viewBox='0 0 {f(W)} {f(H)}'>",
         "<g id='breadboard'>",
         f"<path d='{outline_path()}' fill='{MASK}' stroke='#163822' stroke-width='0.2'/>"]
    # top traces and vias under the mask
    s.append(f"<g stroke='{TRACE}' stroke-linecap='round' fill='none'>")
    for sig in board.find('signals'):
        for w in sig.findall('wire'):
            if w.get('layer') != '1':
                continue
            x1, y1 = sv(float(w.get('x1')), float(w.get('y1')))
            x2, y2 = sv(float(w.get('x2')), float(w.get('y2')))
            s.append(f"<line x1='{f(x1)}' y1='{f(y1)}' x2='{f(x2)}' y2='{f(y2)}' stroke-width='{w.get('width')}'/>")
    s.append('</g>')
    for sig in board.find('signals'):
        for v in sig.findall('via'):
            x, y = sv(float(v.get('x')), float(v.get('y')))
            d = float(v.get('drill'))
            s.append(f"<circle cx='{f(x)}' cy='{f(y)}' r='{f(d / 2 + 0.2)}' fill='{TRACE}'/>"
                     f"<circle cx='{f(x)}' cy='{f(y)}' r='{f(d / 2)}' fill='{HOLE}'/>")
    # exposed copper: through-hole pads of every element, SMD pads of top-side ones
    for n, el in elements.items():
        mirror, _, ang = parse_rot(el.get('rot'))
        for pname, (p, (bx, by)) in pads_of(n).items():
            x, y = sv(bx, by)
            if p.tag == 'pad':
                drill = float(p.get('drill'))
                dia = float(p.get('diameter') or drill * 1.6)
                if p.get('shape') == 'square':
                    s.append(f"<rect x='{f(x - dia / 2)}' y='{f(y - dia / 2)}' width='{f(dia)}' height='{f(dia)}' fill='{GOLD}'/>")
                else:
                    s.append(f"<circle cx='{f(x)}' cy='{f(y)}' r='{f(dia / 2)}' fill='{GOLD}'/>")
                s.append(f"<circle cx='{f(x)}' cy='{f(y)}' r='{f(drill / 2)}' fill='{HOLE}'/>")
            elif not mirror:
                _, _, pr = parse_rot(p.get('rot'))
                dx, dy = float(p.get('dx')), float(p.get('dy'))
                s.append(f"<rect transform='translate({f(x)},{f(y)}) rotate({f(-(ang + pr))})' x='{f(-dx / 2)}' "
                         f"y='{f(-dy / 2)}' width='{f(dx)}' height='{f(dy)}' fill='{GOLD}'/>")
    # silkscreen: package outlines, then the board's own lines and text
    s.append(f"<g stroke='{SILK}' stroke-width='0.15' stroke-linecap='round' fill='none'>")
    for n, el in elements.items():
        if not parse_rot(el.get('rot'))[0]:
            s += element_wires(n, ('21',))
    for w in board.find('plain'):
        if w.tag == 'wire' and w.get('layer') == '21':
            x1, y1 = sv(float(w.get('x1')), float(w.get('y1')))
            x2, y2 = sv(float(w.get('x2')), float(w.get('y2')))
            s.append(f"<line x1='{f(x1)}' y1='{f(y1)}' x2='{f(x2)}' y2='{f(y2)}'/>")
    s.append('</g>')
    for t in board.find('plain'):
        if t.tag == 'text' and t.get('layer') in ('21', '25'):
            s.append(text_svg(t, SILK))
    s += bodies()
    # connectors: socket contacts and Micro-Lock pins
    for i, (x, y) in enumerate(CPOS):
        if i < SOCKET:
            s.append(f"<rect id='connector{i}pin' x='{f(x - 0.55)}' y='{f(y - 0.55)}' width='1.1' height='1.1' fill='#2c2c2c' stroke='#000000' stroke-width='0.1'/>")
        else:
            s.append(f"<rect id='connector{i}pin' x='{f(x - 0.35)}' y='{f(y - 0.35)}' width='0.7' height='0.7' fill='{GOLD}' stroke='{GOLD_D}' stroke-width='0.08'/>")
    s += ['</g>', '</svg>', '']
    return '\n'.join(s)

# ---------------------------------------------------------------- schematic

def schematic():
    # Fritzing's grid: 0.1 in pins. Controller side left, power side right.
    left = ['5V', '3V3', 'GND', 'DIMMER', 'TOGGLE', 'PWRBTN', 'BTN+', 'BTN-', 'SDA', 'SCL', '', 'A0', 'MO', 'MI', 'SCK']
    right = ['24V', 'GND', '', 'LED+', 'LED-']
    ids = {}
    for i, (_, _, name, _) in enumerate(CONNECTORS):
        ids.setdefault(name, []).append(i)
    used = {k: 0 for k in ids}
    def cid(name):
        i = ids[name][used[name]]; used[name] += 1; return i
    U = 100  # viewBox units per inch
    pin, w = 0.1 * U, 1.2 * U
    rows = max(len(left), len(right)) + 4
    h = rows * 0.1 * U
    s = [f"<?xml version='1.0' encoding='UTF-8'?>",
         f"<svg xmlns='http://www.w3.org/2000/svg' width='{(w + 2 * pin) / U:.3f}in' height='{h / U:.3f}in' viewBox='0 0 {w + 2 * pin:.1f} {h:.1f}'>",
         "<g id='schematic'>",
         f"<rect x='{pin}' y='0' width='{w}' height='{h}' fill='#ffffff' stroke='#000' stroke-width='1'/>",
         f"<text x='{pin + w / 2}' y='{h - 13}' font-family='Droid Sans' font-size='8' text-anchor='middle'>OTL Control Board</text>",
         f"<text x='{pin + w / 2}' y='{h - 4}' font-family='Droid Sans' font-size='6' text-anchor='middle'>QT Py socket</text>"]
    for side, names in (('l', left), ('r', right)):
        for k, name in enumerate(names):
            if not name:
                continue
            y = (k + 1) * 0.1 * U
            i = cid(name)
            x0 = 0 if side == 'l' else pin + w
            s.append(f"<line id='connector{i}pin' x1='{x0}' y1='{y}' x2='{x0 + pin}' y2='{y}' stroke='#000' stroke-width='1'/>")
            tx = x0 if side == 'l' else x0 + pin - 1
            s.append(f"<rect id='connector{i}terminal' x='{tx}' y='{y - 0.5}' width='1' height='1' fill='none'/>")
            lx = pin + 2 if side == 'l' else pin + w - 2
            txt = name if i >= SOCKET or name not in ('A0', 'MO', 'MI', 'SCK') else f'{name} (nc)'
            s.append(f"<text x='{lx}' y='{y + 2.5}' font-family='Droid Sans' font-size='7' text-anchor='{'start' if side == 'l' else 'end'}'>{txt}</text>")
    s += ['</g>', '</svg>', '']
    return '\n'.join(s)

# ---------------------------------------------------------------- pcb

def pcb():
    s = [f"<?xml version='1.0' encoding='UTF-8'?>",
         f"<svg xmlns='http://www.w3.org/2000/svg' width='{W / 25.4:.5f}in' height='{H / 25.4:.5f}in' viewBox='0 0 {f(W)} {f(H)}'>",
         f"<g id='silkscreen'><path d='{outline_path()}' fill='none' stroke='#000' stroke-width='0.2'/></g>"]
    for layer in ('copper0', 'copper1'):
        s.append(f"<g id='{layer}'>")
        for i, (el, pad, _, _) in enumerate(CONNECTORS):
            p = pads_of(el)[pad][0]
            x, y = CPOS[i]
            drill = float(p.get('drill'))
            dia = float(p.get('diameter') or drill * 1.6)
            ring = (dia - drill) / 2
            s.append(f"<circle id='connector{i}pad' cx='{f(x)}' cy='{f(y)}' r='{f(drill / 2 + ring / 2)}' fill='none' stroke='#F7BD13' stroke-width='{f(ring)}'/>")
        s.append('</g>')
    s += ['</svg>', '']
    return '\n'.join(s)

# ---------------------------------------------------------------- fzp

MODULE_ID = 'OpenTaskLightControlBoardV2Rev2ModuleID'

def fzp(stem):
    cons = []
    for i, (_, _, name, desc) in enumerate(CONNECTORS):
        cons.append(f"""  <connector id='connector{i}' name='{name}' type='{'female' if i < SOCKET else 'male'}'>
   <description>{desc}</description>
   <views>
    <breadboardView><p layer='breadboard' svgId='connector{i}pin'/></breadboardView>
    <schematicView><p layer='schematic' svgId='connector{i}pin' terminalId='connector{i}terminal'/></schematicView>
    <pcbView><p layer='copper0' svgId='connector{i}pad'/><p layer='copper1' svgId='connector{i}pad'/></pcbView>
   </views>
  </connector>""")
    gnd = [i for i, c in enumerate(CONNECTORS) if c[2] == 'GND']
    bus = ''.join(f"<nodeMember connectorId='connector{i}'/>" for i in gnd)
    return f"""<?xml version='1.0' encoding='UTF-8'?>
<module fritzingVersion='1.0.0' moduleId='{MODULE_ID}'>
 <version>1</version>
 <title>Open Task Light Control Board V2</title>
 <label>PCB</label>
 <date>2026-10-12</date>
 <author>fritzing-parts-extra, from the Open Task Light Control Board's Eagle source</author>
 <url>https://github.com/stevenbennett/Open-Task-Light</url>
 <tags><tag>Open Task Light</tag><tag>OTL</tag><tag>control board</tag><tag>LED driver</tag><tag>QT Py</tag><tag>RCD-24</tag></tags>
 <properties>
  <property name='family'>Open Task Light</property>
  <property name='variant'>V2 REV2</property>
 </properties>
 <description>The Open Task Light's Control Board (V2 REV2, by Steven Bennett): 24 V in, a RECOM R-78K5.0 5 V buck, a RECOM RCD-24-0.70/VREF 700 mA LED driver with analogue dimming, a TS12A4515 switch that keeps the LED off until the controller takes over, a TMP75 temperature sensor and a VEML7700 light sensor on I2C, and three capacitive-touch spring contacts. An Adafruit QT Py ESP32-S2 plugs into the two 7-way sockets (USB toward the stem); the connectors are those socket contacts, named by what the board does with them, so another controller can be wired in their place. Geometry from the board's Eagle source (Control Board.brd).</description>
 <views>
  <iconView><layers image='icon/{stem}_breadboard.svg'><layer layerId='icon'/></layers></iconView>
  <breadboardView><layers image='breadboard/{stem}_breadboard.svg'><layer layerId='breadboard'/></layers></breadboardView>
  <schematicView><layers image='schematic/{stem}_schematic.svg'><layer layerId='schematic'/></layers></schematicView>
  <pcbView><layers image='pcb/{stem}_pcb.svg'><layer layerId='copper0'/><layer layerId='silkscreen'/><layer layerId='copper1'/></layers></pcbView>
 </views>
 <connectors>
{chr(10).join(cons)}
 </connectors>
 <buses>
  <bus id='gnd'>{bus}</bus>
 </buses>
</module>
"""

stem = 'otl_control_board_v2'
open(OUT + f'part.{stem}.fzp', 'w').write(fzp(stem))
bb = breadboard()
open(OUT + f'svg.breadboard.{stem}_breadboard.svg', 'w').write(bb)
open(OUT + f'svg.icon.{stem}_breadboard.svg', 'w').write(bb.replace("<g id='breadboard'>", "<g id='icon'>"))
open(OUT + f'svg.schematic.{stem}_schematic.svg', 'w').write(schematic())
open(OUT + f'svg.pcb.{stem}_pcb.svg', 'w').write(pcb())
print(f'board {W:.2f} x {H:.2f} mm')
for i, ((el, pad, name, _), (x, y)) in enumerate(zip(CONNECTORS, CPOS)):
    print(f'  connector{i:<3} {name:7} {el}.{pad}  ({x:.2f}, {y:.2f}) mm')
