#!/usr/bin/env python3
"""Generate the microSD male edge-adapter Fritzing part.

Geometry and the signal map come from SparkFun's microSD Sniffer Eagle
sources at commit cb837970e6bd69acb9d3e0466fef1f0d04ab7078:

    python3 tools/microsd_edge_adapter.py /path/to/MicroSD_Sniffer

The board hash is pinned so upstream edits cannot silently change the part.
Generated files contain no timestamps or host-specific paths.
"""

from __future__ import annotations

import hashlib
import html
import os
import sys
import xml.etree.ElementTree as ET


SOURCE_COMMIT = "cb837970e6bd69acb9d3e0466fef1f0d04ab7078"
SOURCE_BOARD_SHA256 = "d6975350f9a3792fa400492e108cf80da11cebc960cd4a8e1ecb9dd91b20b314"
SOURCE_URL = f"https://github.com/sparkfun/MicroSD_Sniffer/tree/{SOURCE_COMMIT}"
MODULE_ID = "MicroSDEdgeAdapterModuleID"
STEM = "microsd_edge_adapter"

# pin: (source Eagle pad, public name, description)
PIN_INFO = {
    "1": ("DAT2", "H_DAT2", "Host-side native-SD data lane 2"),
    "2": ("CD/DAT3", "H_DAT3", "Host-side native-SD data lane 3; not the socket's mechanical card-detect switch"),
    "3": ("CMD", "H_CMD", "Host-side native-SD command"),
    "4": ("VCC", "H_VDD", "Host SD supply sense/reference only; never power local FPGA electronics from this connector"),
    "5": ("CLK", "H_CLK", "Host-driven native-SD clock"),
    "6": ("GND", "H_GND", "Host/common signal ground"),
    "7": ("DAT0", "H_DAT0", "Host-side native-SD data lane 0"),
    "8": ("DAT1", "H_DAT1", "Host-side native-SD data lane 1"),
}
PHYSICAL_ORDER = tuple(map(str, range(1, 9)))
SOURCE_PAD_ORDER = tuple(PIN_INFO[pin][0] for pin in PHYSICAL_ORDER)
EXPECTED_SYMBOL_MAP = {
    "DAT2": "DAT2",
    "CD/DAT3": "CD/DAT3",
    "CMD": "CMD",
    "VCC": "VDD",
    "CLK": "CLK",
    "GND": "GND",
    "DAT0": "DAT0",
    "DAT1": "DAT1",
}


if len(sys.argv) != 2:
    sys.exit("usage: microsd_edge_adapter.py <SparkFun MicroSD_Sniffer checkout>")

checkout = os.path.abspath(sys.argv[1])
board_path = os.path.join(checkout, "Hardware", "SparkFun_MicroSD_Sniffer.brd")
schematic_path = os.path.join(checkout, "Hardware", "SparkFun_MicroSD_Sniffer.sch")
out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "microsd-edge-adapter")

for path in (board_path, schematic_path):
    if not os.path.isfile(path):
        sys.exit(f"missing SparkFun source file: {path}")

with open(board_path, "rb") as source_file:
    source_hash = hashlib.sha256(source_file.read()).hexdigest()
if source_hash != SOURCE_BOARD_SHA256:
    sys.exit(
        "SparkFun_MicroSD_Sniffer.brd is not the pinned source from commit "
        f"{SOURCE_COMMIT} (got sha256 {source_hash})"
    )


def find_card_package(root: ET.Element) -> ET.Element:
    """Find the male microSD card footprint, not the socket footprint."""
    wanted = set(SOURCE_PAD_ORDER)
    matches = []
    for package in root.findall(".//package[@name='MICRO-SDCARD']"):
        pads = {pad.get("name") for pad in package.findall("smd")}
        if pads == wanted:
            matches.append(package)
    if len(matches) != 1:
        sys.exit(f"expected one eight-pad MICRO-SDCARD package, found {len(matches)}")
    return matches[0]


board_root = ET.parse(board_path).getroot()
package = find_card_package(board_root)

# The card footprint names its fingers rather than numbering them. Prove the
# public 1..8 numbering through the sniffer board's one-to-one card/socket
# wiring instead of relying only on conventional microSD knowledge.
elements = {element.get("name"): element for element in board_root.findall(".//board/elements/element")}
card_elements = [name for name, element in elements.items() if element.get("package") == "MICRO-SDCARD"]
socket_elements = [name for name, element in elements.items() if element.get("package") == "MICROSD_1:1"]
if len(card_elements) != 1 or len(socket_elements) != 1:
    sys.exit("expected one MICRO-SDCARD card and one MICROSD_1:1 socket on the source board")
card_element, socket_element = card_elements[0], socket_elements[0]
numeric_map = {}
for signal in board_root.findall(".//board/signals/signal"):
    refs = [(ref.get("element"), ref.get("pad")) for ref in signal.findall("contactref")]
    card_pads = [pad for element, pad in refs if element == card_element and pad in SOURCE_PAD_ORDER]
    socket_pads = [pad for element, pad in refs if element == socket_element and pad in PHYSICAL_ORDER]
    if len(card_pads) == 1 and len(socket_pads) == 1:
        numeric_map[socket_pads[0]] = card_pads[0]
expected_numeric_map = {pin: PIN_INFO[pin][0] for pin in PHYSICAL_ORDER}
if numeric_map != expected_numeric_map:
    sys.exit(f"unexpected card-to-socket numeric pin map: {numeric_map}")

# Stitch the complete straight-line layer-21 outline without relying on XML
# element order.
segments = [
    (
        float(wire.get("x1")),
        float(wire.get("y1")),
        float(wire.get("x2")),
        float(wire.get("y2")),
    )
    for wire in package.findall("wire")
    if wire.get("layer") == "21"
]
if len(segments) != 10:
    sys.exit(f"expected ten microSD outline segments, found {len(segments)}")


def close(a: tuple[float, float], b: tuple[float, float]) -> bool:
    return abs(a[0] - b[0]) < 1e-6 and abs(a[1] - b[1]) < 1e-6


outline = [segments.pop(0)]
while segments:
    end = outline[-1][2:]
    for index, segment in enumerate(segments):
        if close(segment[:2], end):
            outline.append(segments.pop(index))
            break
        if close(segment[2:], end):
            x1, y1, x2, y2 = segments.pop(index)
            outline.append((x2, y2, x1, y1))
            break
    else:
        sys.exit("could not stitch the microSD outline")
if not close(outline[0][:2], outline[-1][2:]):
    sys.exit("microSD outline is not closed")

source_points = [(segment[0], segment[1]) for segment in outline]
min_x = min(point[0] for point in source_points)
max_x = max(point[0] for point in source_points)
min_y = min(point[1] for point in source_points)
max_y = max(point[1] for point in source_points)
width = max_x - min_x
height = max_y - min_y


def drawing_point(x: float, y: float) -> tuple[float, float]:
    """Put the contact edge at the top and the side notch at the left."""
    return x - min_x, y - min_y


def fmt(value: float) -> str:
    return f"{value:.3f}"


outline_points = [drawing_point(x, y) for x, y in source_points]
outline_d = "M " + " L ".join(f"{fmt(x)} {fmt(y)}" for x, y in outline_points) + " Z"

pads: dict[str, dict[str, float]] = {}
for element in package.findall("smd"):
    source_pad = element.get("name")
    if source_pad not in SOURCE_PAD_ORDER:
        continue
    x, y = drawing_point(float(element.get("x")), float(element.get("y")))
    pads[source_pad] = {
        "x": x,
        "y": y,
        "w": float(element.get("dx")),
        "h": float(element.get("dy")),
        "layer": int(element.get("layer")),
    }

if tuple(sorted(pads, key=lambda name: pads[name]["x"])) != SOURCE_PAD_ORDER:
    sys.exit("unexpected left-to-right microSD contact order")
if abs(width - 11.0) > 1e-6 or abs(height - 15.0) > 1e-6:
    sys.exit(f"unexpected microSD outline size {width} x {height} mm")
if {pad["layer"] for pad in pads.values()} != {16}:
    sys.exit("expected every microSD card contact on Eagle bottom layer 16")
if not pads["VCC"]["h"] > pads["CMD"]["h"]:
    sys.exit("expected the VDD contact to be longer than the CMD contact")
if not pads["GND"]["h"] > pads["CLK"]["h"]:
    sys.exit("expected the VSS contact to be longer than the CLK contact")

# Confirm that the male card device maps every named copper finger to the
# expected schematic signal.
schematic_root = ET.parse(schematic_path).getroot()
source_map = {}
for device in schematic_root.findall(".//device[@package='MICRO-SDCARD']"):
    mapping = {
        connect.get("pad"): connect.get("pin")
        for connect in device.findall("connects/connect")
    }
    if set(mapping) == set(SOURCE_PAD_ORDER):
        source_map = mapping
        break
if source_map != EXPECTED_SYMBOL_MAP:
    sys.exit(f"unexpected microSD pin map in the source schematic: {source_map}")

os.makedirs(out_dir, exist_ok=True)


def svg_header(group: str) -> list[str]:
    return [
        "<?xml version='1.0' encoding='UTF-8'?>",
        (
            "<!-- Geometry derived from SparkFun microSD Sniffer commit "
            f"{SOURCE_COMMIT}; CC BY-SA 4.0. -->"
        ),
        (
            f"<svg xmlns='http://www.w3.org/2000/svg' width='{width / 25.4:.5f}in' "
            f"height='{height / 25.4:.5f}in' viewBox='0 0 {fmt(width)} {fmt(height)}'>"
        ),
        f"<g id='{group}'>",
    ]


def breadboard(group: str = "breadboard") -> str:
    body = "#174d3c"
    body_edge = "#0d3328"
    gold = "#d9b24c"
    gold_edge = "#9d7724"
    pale = "#e5f2ed"
    lines = svg_header(group)
    lines += [
        f"<path d='{outline_d}' fill='{body}' stroke='{body_edge}' stroke-width='0.140'/>",
        "<path d='M 1.150 5.350 L 10.500 5.350' stroke='#26705a' stroke-width='0.090'/>",
        (
            "<text x='6.050' y='11.300' font-family='Droid Sans' font-size='1.350' "
            f"font-weight='bold' text-anchor='middle' fill='{pale}'>microSD</text>"
        ),
        (
            "<text x='6.050' y='12.650' font-family='Droid Sans' font-size='0.720' "
            "text-anchor='middle' fill='#9bc9b9'>EDGE ADAPTER</text>"
        ),
        (
            "<text x='6.050' y='14.180' font-family='Droid Sans Mono' font-size='0.450' "
            "text-anchor='middle' fill='#84b5a5'>CONTACT SIDE</text>"
        ),
    ]
    for pin in PHYSICAL_ORDER:
        pad = pads[PIN_INFO[pin][0]]
        connector = int(pin) - 1
        x = pad["x"] - pad["w"] / 2
        y = pad["y"] - pad["h"] / 2
        lines.append(
            f"<rect id='connector{connector}pin' x='{fmt(x)}' y='{fmt(y)}' "
            f"width='{fmt(pad['w'])}' height='{fmt(pad['h'])}' "
            f"fill='{gold}' stroke='{gold_edge}' stroke-width='0.060'/>"
        )
        lines.append(
            f"<line x1='{fmt(x + 0.100)}' y1='{fmt(y + 0.120)}' "
            f"x2='{fmt(x + pad['w'] - 0.100)}' y2='{fmt(y + 0.120)}' "
            "stroke='#f5d982' stroke-width='0.055'/>"
        )
        lines.append(
            f"<text x='{fmt(pad['x'])}' y='4.720' font-family='Droid Sans Mono' "
            f"font-size='0.560' text-anchor='middle' fill='{pale}'>{pin}</text>"
        )
    lines += ["</g>", "</svg>", ""]
    return "\n".join(lines)


def schematic() -> str:
    scale = 100.0
    pin_length = 10.0
    body_width = 150.0
    total_width = pin_length + body_width
    total_height = 90.0
    lines = [
        "<?xml version='1.0' encoding='UTF-8'?>",
        (
            "<!-- Pin order and names verified against SparkFun microSD Sniffer commit "
            f"{SOURCE_COMMIT}. -->"
        ),
        (
            f"<svg xmlns='http://www.w3.org/2000/svg' width='{total_width / scale:.3f}in' "
            f"height='{total_height / scale:.3f}in' viewBox='0 0 {total_width:.1f} {total_height:.1f}'>"
        ),
        "<g id='schematic'>",
        (
            f"<rect x='{pin_length:.1f}' y='0.5' width='{body_width - 0.5:.1f}' "
            f"height='{total_height - 1:.1f}' fill='#ffffff' stroke='#000000' stroke-width='1.0'/>"
        ),
        (
            "<text x='156.0' y='86.0' font-family='Droid Sans' font-size='6.5' "
            "text-anchor='end'>microSD EDGE</text>"
        ),
    ]
    for row, pin in enumerate(PHYSICAL_ORDER, start=1):
        connector = int(pin) - 1
        y = row * 10.0
        label = f"{pin}  {PIN_INFO[pin][1]}"
        lines += [
            (
                f"<line id='connector{connector}pin' x1='0' y1='{y:.1f}' "
                f"x2='{pin_length:.1f}' y2='{y:.1f}' stroke='#000000' stroke-width='1.0'/>"
            ),
            (
                f"<rect id='connector{connector}terminal' x='0' y='{y - 0.5:.1f}' "
                "width='1' height='1' fill='none'/>"
            ),
            (
                f"<text x='14.0' y='{y + 2.6:.1f}' font-family='Droid Sans' "
                f"font-size='7.0'>{html.escape(label)}</text>"
            ),
        ]
    lines += ["</g>", "</svg>", ""]
    return "\n".join(lines)


def top_view_y(y: float) -> float:
    """Fritzing draws every PCB view from the top, looking through the board
    at the bottom-layer contacts. That is Eagle's own (y-up) view, so flip the
    contact-side drawing vertically: the contact edge goes to the bottom, the
    notch stays at the left and pins still run 1 to 8 left to right."""
    return height - y


top_outline_d = "M " + " L ".join(f"{fmt(x)} {fmt(top_view_y(y))}" for x, y in outline_points) + " Z"
top_pins_x = [pads[PIN_INFO[pin][0]]["x"] for pin in PHYSICAL_ORDER]
if top_pins_x != sorted(top_pins_x):
    sys.exit("PCB top view must keep pins 1 to 8 left to right")
if not all(top_view_y(pads[name]["y"]) > height / 2 for name in SOURCE_PAD_ORDER):
    sys.exit("PCB top view must put the contact edge at the bottom")


def pcb() -> str:
    lines = [
        "<?xml version='1.0' encoding='UTF-8'?>",
        (
            "<!-- Top view of the bottom-side contacts, from SparkFun microSD Sniffer commit "
            f"{SOURCE_COMMIT}; CC BY-SA 4.0. -->"
        ),
        (
            f"<svg xmlns='http://www.w3.org/2000/svg' width='{width / 25.4:.5f}in' "
            f"height='{height / 25.4:.5f}in' viewBox='0 0 {fmt(width)} {fmt(height)}'>"
        ),
        "<g id='silkscreen'>",
        f"<path d='{top_outline_d}' fill='none' stroke='#000000' stroke-width='0.140'/>",
        (
            "<text x='6.050' y='4.100' font-family='Droid Sans' font-size='0.950' "
            "text-anchor='middle' fill='#000000'>microSD EDGE</text>"
        ),
        "</g>",
        "<g id='copper0'>",
    ]
    for pin in PHYSICAL_ORDER:
        pad = pads[PIN_INFO[pin][0]]
        connector = int(pin) - 1
        x = pad["x"] - pad["w"] / 2
        y = top_view_y(pad["y"]) - pad["h"] / 2
        lines.append(
            f"<rect id='connector{connector}pad' x='{fmt(x)}' y='{fmt(y)}' "
            f"width='{fmt(pad['w'])}' height='{fmt(pad['h'])}' fill='#f7bd13'/>"
        )
    lines += ["</g>", "</svg>", ""]
    return "\n".join(lines)


def fzp() -> str:
    connectors = []
    for pin in PHYSICAL_ORDER:
        connector = int(pin) - 1
        _, name, description = PIN_INFO[pin]
        connectors.append(
            f"""  <connector id='connector{connector}' name='{html.escape(name)}' type='male'>
   <description>microSD pin {pin}: {html.escape(description)}</description>
   <views>
    <breadboardView><p layer='breadboard' svgId='connector{connector}pin'/></breadboardView>
    <schematicView><p layer='schematic' svgId='connector{connector}pin' terminalId='connector{connector}terminal'/></schematicView>
    <pcbView><p layer='copper0' svgId='connector{connector}pad'/></pcbView>
   </views>
  </connector>"""
        )
    return f"""<?xml version='1.0' encoding='UTF-8'?>
<module fritzingVersion='1.0.0' moduleId='{MODULE_ID}'>
 <version>1</version>
 <title>ADSM302 microSD Host Edge Adapter</title>
 <label>ADSM302 microSD edge</label>
 <date>2026-12-14</date>
 <author>fritzing-parts-extra, derived from SparkFun's microSD Sniffer Eagle source</author>
 <url>{SOURCE_URL}</url>
 <tags><tag>microSD</tag><tag>SD card</tag><tag>card edge</tag><tag>adapter</tag><tag>native SD</tag><tag>ADSM302</tag></tags>
 <properties>
  <property name='family'>microSD card</property>
  <property name='variant'>ADSM302 host male edge adapter</property>
 </properties>
 <description>An eight-contact ADSM302 microscope-host microSD male edge shown from the contact side, with the contact edge up and the side notch at left; the PCB view is the usual top view, so there the contact edge is down. Connectors are H_DAT2, H_DAT3, H_CMD, H_VDD (sense/reference only), H_CLK, H_GND, H_DAT0 and H_DAT1. Outline and contact geometry are derived from SparkFun's microSD Sniffer Eagle package at commit {SOURCE_COMMIT}, licensed CC BY-SA 4.0.</description>
 <views>
  <iconView><layers image='icon/{STEM}_breadboard.svg'><layer layerId='icon'/></layers></iconView>
  <breadboardView><layers image='breadboard/{STEM}_breadboard.svg'><layer layerId='breadboard'/></layers></breadboardView>
  <schematicView><layers image='schematic/{STEM}_schematic.svg'><layer layerId='schematic'/></layers></schematicView>
  <pcbView><layers image='pcb/{STEM}_pcb.svg'><layer layerId='silkscreen'/><layer layerId='copper0'/></layers></pcbView>
 </views>
 <connectors>
{chr(10).join(connectors)}
 </connectors>
</module>
"""


files = {
    f"part.{STEM}.fzp": fzp(),
    f"svg.breadboard.{STEM}_breadboard.svg": breadboard(),
    f"svg.icon.{STEM}_breadboard.svg": breadboard("icon"),
    f"svg.schematic.{STEM}_schematic.svg": schematic(),
    f"svg.pcb.{STEM}_pcb.svg": pcb(),
}
for filename, contents in files.items():
    with open(os.path.join(out_dir, filename), "w", encoding="utf-8", newline="\n") as output_file:
        output_file.write(contents)

print(f"source board sha256 {source_hash}")
print(f"card outline {width:.2f} x {height:.2f} mm")
print("contact-side order " + ", ".join(PHYSICAL_ORDER))
for pin in PHYSICAL_ORDER:
    pad = pads[PIN_INFO[pin][0]]
    print(
        f"  pin {pin} {PIN_INFO[pin][1]:7}: center ({pad['x']:.3f}, {pad['y']:.3f}) mm, "
        f"{pad['w']:.2f} x {pad['h']:.2f} mm"
    )
print(f"wrote {len(files)} files to {os.path.abspath(out_dir)}")
