#!/usr/bin/env python3
"""Generate the 1BitSquared iCEBreaker v1.0e Fritzing part.

The geometry is read from the exact upstream KiCad PCB.  The breadboard
artwork is a deterministic, orthographic top render of that board, committed
next to the generated part so rebuilding does not depend on a particular
KiCad/OpenGL renderer.

Usage:
    python3 tools/icebreaker_v1_0e.py /path/to/icebreaker

The checkout must be at upstream commit 7ac3d6c14d49333f3d588c4c2785ff4d2ee8614a.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import html
import math
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "icebreaker-v1.0e"
STEM = "icebreaker_v1_0e"
MODULE_ID = "1BitSquaredICEBreakerV1_0eModuleID"
UPSTREAM_COMMIT = "7ac3d6c14d49333f3d588c4c2785ff4d2ee8614a"
PCB_SHA256 = "099b778c061d184700e1ee118be2a47a6e7b096818200b1fe0fcbac4b022ba4f"
IMAGE_SHA256 = "e46336116e766a67ad0086041ee589056f95834dff34cc9dc013a45185187065"
SOURCE_IMAGE = OUT / "source.icebreaker_v1_0e_top.png"

# The committed render is 1610 x 850 pixels.  Least-squares registration of
# 72 through-hole centres in the render against their KiCad coordinates gives
# this orthographic transform (the tiny cross terms are retained).
IMAGE_W, IMAGE_H = 1610.0, 850.0
PX_A, PX_B, PX_C = 21.1235936, -0.00348647475, -600.268180
PY_A, PY_B, PY_C = -0.000131092222, 21.1234777, -578.637027
MM_X0 = -PX_C / PX_A
MM_Y0 = -PY_C / PY_B
PCB_W = IMAGE_W / PX_A
PCB_H = IMAGE_H / PY_B


@dataclass(frozen=True)
class Connector:
    ref: str
    pin: str
    label: str
    description: str
    kind: str
    expected_net: str | None


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def fmt(value: float) -> str:
    value = 0.0 if abs(value) < 0.0000005 else value
    return f"{value:.4f}".rstrip("0").rstrip(".")


def balanced_blocks(text: str, token: str) -> Iterable[str]:
    """Yield balanced s-expression blocks beginning with *token*.

    KiCad strings are skipped so parentheses in descriptions cannot disturb
    the balance count.
    """
    start = 0
    while True:
        pos = text.find(token, start)
        if pos < 0:
            return
        depth = 0
        in_string = False
        escaped = False
        end = None
        for index in range(pos, len(text)):
            char = text[index]
            if in_string:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    in_string = False
            elif char == '"':
                in_string = True
            elif char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                if depth == 0:
                    end = index + 1
                    break
        if end is None:
            raise ValueError(f"unbalanced KiCad expression at byte {pos}")
        yield text[pos:end]
        start = end


def transform_point(x: float, y: float, angle: float) -> tuple[float, float]:
    """KiCad footprint-local to board coordinates (KiCad's clockwise angle)."""
    radians = math.radians(angle)
    return (
        x * math.cos(radians) + y * math.sin(radians),
        -x * math.sin(radians) + y * math.cos(radians),
    )


def parse_number_pair(block: str, keyword: str) -> tuple[float, float, float]:
    match = re.search(
        rf"^\s*\({re.escape(keyword)}\s+(-?[\d.]+)\s+(-?[\d.]+)(?:\s+(-?[\d.]+))?",
        block,
        re.MULTILINE,
    )
    if not match:
        raise ValueError(f"missing ({keyword} ...) in KiCad block")
    return float(match.group(1)), float(match.group(2)), float(match.group(3) or 0.0)


def parse_pcb(pcb: Path):
    text = pcb.read_text(encoding="utf-8")
    pads: dict[tuple[str, str], dict[str, object]] = {}
    npth: list[tuple[float, float, float]] = []
    for footprint in balanced_blocks(text, "(footprint "):
        ref_match = re.search(r'\(property\s+"Reference"\s+"([^"]+)"', footprint)
        if not ref_match:
            continue
        ref = ref_match.group(1)
        fx, fy, rotation = parse_number_pair(footprint, "at")
        for pad in balanced_blocks(footprint, "(pad "):
            head = re.match(r'\(pad\s+"([^"]*)"\s+(\S+)\s+(\S+)', pad)
            if not head:
                continue
            pin, pad_type, shape = head.groups()
            px, py, _pad_rotation = parse_number_pair(pad, "at")
            dx, dy = transform_point(px, py, rotation)
            gx, gy = fx + dx, fy + dy
            size_match = re.search(r'\(size\s+([\d.]+)\s+([\d.]+)\)', pad)
            size = (
                (float(size_match.group(1)), float(size_match.group(2)))
                if size_match
                else (1.7, 1.7)
            )
            if int(round(rotation / 90.0)) % 2:
                size = (size[1], size[0])
            net_match = re.search(r'\(net\s+\d+\s+"([^"]*)"\)', pad)
            net = net_match.group(1) if net_match and net_match.group(1) else None
            pads[(ref, pin)] = {
                "x": gx,
                "y": gy,
                "size": size,
                "type": pad_type,
                "shape": shape,
                "net": net,
            }
            if pad_type == "np_thru_hole":
                drill_match = re.search(r'\(drill(?:\s+oval)?\s+([\d.]+)', pad)
                if drill_match and float(drill_match.group(1)) >= 2.0:
                    npth.append((gx, gy, float(drill_match.group(1))))

    edges: list[tuple[str, tuple[float, ...]]] = []
    for kind in ("gr_line", "gr_arc"):
        for block in balanced_blocks(text, f"({kind}"):
            if '(layer "Edge.Cuts")' not in block:
                continue
            if kind == "gr_line":
                sx, sy, _ = parse_number_pair(block, "start")
                ex, ey, _ = parse_number_pair(block, "end")
                edges.append(("line", (sx, sy, ex, ey)))
            else:
                sx, sy, _ = parse_number_pair(block, "start")
                mx, my, _ = parse_number_pair(block, "mid")
                ex, ey, _ = parse_number_pair(block, "end")
                edges.append(("arc", (sx, sy, mx, my, ex, ey)))
    return pads, npth, edges


def connectors() -> list[Connector]:
    out: list[Connector] = []

    def add(ref, pin, label, description, kind, net):
        out.append(Connector(ref, str(pin), label, description, kind, net))

    fpga = {
        "J21": {
            1: ("P1A1", 4, "IOB_8A"), 2: ("P1A2", 2, "IOB_6A"),
            3: ("P1A3", 47, "IOB_2A"), 4: ("P1A4", 45, "IOB_5B"),
            7: ("P1A7", 3, "IOB_9B"), 8: ("P1A8", 48, "IOB_4A"),
            9: ("P1A9", 46, "IOB_0A"), 10: ("P1A10", 44, "IOB_3B_G6"),
        },
        "J22": {
            1: ("P1B1", 43, "IOT_49A"), 2: ("P1B2", 38, "IOT_50B"),
            3: ("P1B3", 34, "IOT_44B"), 4: ("P1B4", 31, "IOT_42B"),
            7: ("P1B7", 42, "IOT_51A"), 8: ("P1B8", 36, "IOT_48B"),
            9: ("P1B9", 32, "IOT_43A"), 10: ("P1B10", 28, "IOT_41A"),
        },
        "J23": {
            1: ("P2_1", 27, "IOT_38B"), 2: ("P2_2", 25, "IOT_36B"),
            3: ("P2_3", 21, "IOB_23B"), 4: ("P2_4", 19, "IOB_29B"),
            7: ("P2_7", 26, "IOT_39A"), 8: ("P2_8", 23, "IOT_37A"),
            9: ("P2_9", 20, "IOB_25B_G3"), 10: ("P2_10", 18, "IOB_31B"),
        },
    }
    for ref, title in (("J21", "PMOD1A"), ("J22", "PMOD1B"), ("J23", "PMOD2")):
        for pin in range(1, 13):
            if pin in (5, 11):
                add(ref, pin, "GND", f"{ref} pin {pin}, {title} ground", "female", "GND")
            elif pin in (6, 12):
                add(ref, pin, "3V3", f"{ref} pin {pin}, {title} 3.3 V supply", "female", "+3V3")
            else:
                signal, package_pin, function = fpga[ref][pin]
                net = f"/{signal}x"
                add(
                    ref, pin, signal,
                    f"{ref} pin {pin}, {title} {signal}; through 33 ohms to FPGA package pin "
                    f"{package_pin} ({function})",
                    "female", net,
                )

    # The snap-off PMOD section is pin-for-pin with J23 while the panel is
    # intact.  It is deliberately represented as a separate physical header.
    for pin in range(1, 13):
        if pin in (5, 11):
            add("J24", pin, "GND", f"J24 pin {pin}, snap-off PMOD ground", "male", "GND")
        elif pin in (6, 12):
            add("J24", pin, "3V3", f"J24 pin {pin}, snap-off PMOD 3.3 V supply", "male", "+3V3")
        else:
            signal, package_pin, function = fpga["J23"][pin]
            add(
                "J24", pin, signal,
                f"J24 pin {pin}, snap-off PMOD {signal}; panel net shared with J23 pin {pin}, "
                f"then through 33 ohms to FPGA package pin {package_pin} ({function})",
                "male", f"/{signal}x",
            )

    flash = {
        1: ("FLASH_CS", "/FLASH_CS", "QSPI chip select; FPGA pin 16 IOB_35b_SPI_CSN through J18"),
        2: ("FLASH_SCK", "/iCE_SCK", "QSPI clock; FPGA pin 15 IOB_34a_SPI_SCK"),
        3: ("FLASH_IO0", "/FLASH_MOSI|IO0", "QSPI MOSI/IO0; FPGA pin 14 through J15"),
        4: ("FLASH_IO1", "/FLASH_MISO|IO1", "QSPI MISO/IO1; FPGA pin 17 through J16"),
        5: ("FLASH_IO2", "/FLASH_~{WP}|IO2", "QSPI WP/IO2; FPGA pin 12 IOB_22A"),
        6: ("FLASH_IO3", "/FLASH_~{HLD}|~{RST}|IO3", "QSPI HOLD/RESET/IO3; FPGA pin 13 IOB_24A"),
        7: ("GND", "GND", "ground"),
    }
    for pin, (label, net, detail) in flash.items():
        add("J20", pin, label, f"J20 pin {pin}, flash/debug header: {detail}", "male", net)

    j25 = {
        1: ("RGB1", "/~{LED_RGB1}", "active-low FPGA RGB1, FPGA pin 40"),
        2: ("RGB0", "/~{LED_RGB0}", "active-low FPGA RGB0, FPGA pin 39"),
        3: ("1V2", "+1V2", "1.2 V rail"),
        4: ("RGB2", "/~{LED_RGB2}", "active-low FPGA RGB2, FPGA pin 41"),
        5: ("GND", "GND", "ground"), 6: ("GND", "GND", "ground"),
        7: ("5V", "+5V", "5 V rail"), 8: ("3V3", "+3V3", "3.3 V rail"),
    }
    for pin, (label, net, detail) in j25.items():
        add("J25", pin, label, f"J25 pin {pin}, RGB/power header: {detail}", "male", net)

    for ref in ("J26", "J27"):
        add(ref, 1, "5V", f"{ref} pin 1, auxiliary 5 V", "male", "+5V")
        add(ref, 2, "GND", f"{ref} pin 2, auxiliary ground", "male", "GND")
    add("J28", 1, "CRESET", "J28 pin 1, FPGA CRESET_B (package pin 8)", "male", "/iCE_CRESET")
    add("J28", 2, "GND", "J28 pin 2, ground", "male", "GND")

    # The two ear boards are electrically independent from the main board.
    # Several optional J31/J33 holes have schematic labels but no assigned PCB
    # copper net in the exact v1.0e source; they remain exposed and unbused.
    top_ear = {
        1: ("ET_OD1_NC", None, "schematic ET_OD1; pad has no assigned PCB copper net"),
        2: ("ET_OD0", "/ET_OD0", "logic input to the BSS138 level shifter"),
        3: ("ET_1V2_NC", None, "schematic ET_1V2; pad has no assigned PCB copper net"),
        4: ("ET_OD2_NC", None, "schematic ET_OD2; pad has no assigned PCB copper net"),
        5: ("ET_GND", "/ET_GND", "WS2812 ear ground"),
        6: ("ET_GND", "/ET_GND", "WS2812 ear ground"),
        7: ("ET_5V", "/ET_5V", "WS2812 ear 5 V rail"),
        8: ("ET_3V3", "/ET_3V3", "WS2812 ear 3.3 V rail"),
    }
    for pin, (label, net, detail) in top_ear.items():
        add("J31", pin, label, f"J31 pin {pin}, optional WS2812-ear socket: {detail}", "female", net)
    for pin, (label, net, detail) in {
        1: ("ET_GND", "/ET_GND", "ground"),
        2: ("ET_O0", "/ET_O0", "5 V-side WS2812 data output after level shifting"),
        3: ("ET_5V", "/ET_5V", "5 V supply"),
    }.items():
        add("J32", pin, label, f"J32 pin {pin}, WS2812 ear: {detail}", "male", net)

    bottom_ear = {
        1: ("EB_OD1", "/EB_OD1", "SAO/I2C ear signal OD1"),
        2: ("EB_OD0", "/EB_OD0", "SAO/I2C ear signal OD0"),
        3: ("EB_1V2_NC", None, "schematic EB_1V2; pad has no assigned PCB copper net"),
        4: ("EB_OD2_NC", None, "schematic EB_OD2; pad has no assigned PCB copper net"),
        5: ("EB_GND", "/EB_GND", "SAO/I2C ear ground"),
        6: ("EB_GND", "/EB_GND", "SAO/I2C ear ground"),
        7: ("EB_5V_NC", None, "schematic EB_5V; pad has no assigned PCB copper net"),
        8: ("EB_3V3", "/EB_3V3", "SAO/I2C ear 3.3 V rail"),
    }
    for pin, (label, net, detail) in bottom_ear.items():
        add("J33", pin, label, f"J33 pin {pin}, optional SAO/I2C-ear socket: {detail}", "female", net)
    for pin, (label, net, detail) in {
        1: ("EB_3V3", "/EB_3V3", "3.3 V supply"),
        2: ("EB_OD0", "/EB_OD0", "signal OD0"),
        3: ("EB_GND", "/EB_GND", "ground"),
        4: ("EB_OD1", "/EB_OD1", "signal OD1"),
    }.items():
        add("J34", pin, label, f"J34 pin {pin}, SAO/I2C ear: {detail}", "female", net)

    for ref, label, net, detail in (
        ("P2", "5V_TEST", "+5V", "USB 5 V test/solder pad"),
        ("P3", "USB_D-", "/USB_DM", "USB D- test/solder pad"),
        ("P4", "USB_D+", "/USB_DP", "USB D+ test/solder pad"),
        ("P5", "GND_TEST", "GND", "USB ground test/solder pad"),
        ("P6", "RAM_CS/LEDG", "/~{LEDG}", "silkscreen/value RAM_CS; actual PCB net is active-low LEDG, FPGA pin 37 IOT_45A_G1"),
    ):
        add(ref, 1, label, f"{ref}: {detail}", "pad", net)
    return out


CON = connectors()
INDEX = {(connector.ref, connector.pin): index for index, connector in enumerate(CON)}


def validate_source(repo: Path, pcb: Path, pads: dict[tuple[str, str], dict[str, object]]) -> None:
    commit = subprocess.check_output(
        ["git", "-C", str(repo), "rev-parse", "HEAD"], text=True
    ).strip()
    if commit != UPSTREAM_COMMIT:
        raise SystemExit(f"expected iCEBreaker commit {UPSTREAM_COMMIT}, got {commit}")
    if sha256(pcb) != PCB_SHA256:
        raise SystemExit("the v1.0e KiCad PCB does not match the pinned upstream source")
    if not SOURCE_IMAGE.exists() or sha256(SOURCE_IMAGE) != IMAGE_SHA256:
        raise SystemExit(
            f"missing or changed source render {SOURCE_IMAGE}; expected SHA-256 {IMAGE_SHA256}"
        )
    missing = [(c.ref, c.pin) for c in CON if (c.ref, c.pin) not in pads]
    if missing:
        raise SystemExit(f"connector pads missing from upstream PCB: {missing}")
    wrong = []
    for connector in CON:
        actual = pads[(connector.ref, connector.pin)]["net"]
        if actual != connector.expected_net:
            wrong.append((connector.ref, connector.pin, connector.expected_net, actual))
    if wrong:
        raise SystemExit(f"connector net mismatch against upstream PCB: {wrong}")


def image_xy(x: float, y: float) -> tuple[float, float]:
    return PX_A * x + PX_B * y + PX_C, PY_A * x + PY_B * y + PY_C


def board_xy(x: float, y: float) -> tuple[float, float]:
    return x - MM_X0, y - MM_Y0


def breadboard_svg(pads, group_id: str) -> str:
    encoded = base64.b64encode(SOURCE_IMAGE.read_bytes()).decode("ascii")
    lines = [
        "<?xml version='1.0' encoding='UTF-8'?>",
        "<!-- iCEBreaker v1.0e orthographic top render from the exact upstream KiCad source. -->",
        f"<svg xmlns='http://www.w3.org/2000/svg' xmlns:xlink='http://www.w3.org/1999/xlink' "
        f"width='{PCB_W / 25.4:.6f}in' height='{PCB_H / 25.4:.6f}in' "
        f"viewBox='0 0 {int(IMAGE_W)} {int(IMAGE_H)}'>",
        f" <g id='{group_id}'>",
        f"  <image x='0' y='0' width='{int(IMAGE_W)}' height='{int(IMAGE_H)}' "
        f"preserveAspectRatio='none' xlink:href='data:image/png;base64,{encoded}'/>",
    ]
    if group_id == "breadboard":
        for index, connector in enumerate(CON):
            pad = pads[(connector.ref, connector.pin)]
            x, y = image_xy(float(pad["x"]), float(pad["y"]))
            if connector.kind == "pad":
                sw, sh = pad["size"]
                width, height = max(12.0, float(sw) * PX_A), max(12.0, float(sh) * PY_B)
                lines.append(
                    f"  <rect id='connector{index}pin' x='{fmt(x - width / 2)}' "
                    f"y='{fmt(y - height / 2)}' width='{fmt(width)}' height='{fmt(height)}' "
                    "fill='#ffffff' fill-opacity='0.001' stroke='none'/>")
            else:
                lines.append(
                    f"  <circle id='connector{index}pin' cx='{fmt(x)}' cy='{fmt(y)}' r='15' "
                    "fill='#ffffff' fill-opacity='0.001' stroke='none'/>")
    lines += [" </g>", "</svg>", ""]
    return "\n".join(lines)


GROUPS = [
    # ref/title, column, physical row pairs.  A None side is intentionally blank.
    ("J21", "J21 · PMOD1A", 0, [(str(n), str(n + 6)) for n in range(1, 7)]),
    ("J22", "J22 · PMOD1B", 0, [(str(n), str(n + 6)) for n in range(1, 7)]),
    ("J20", "J20 · QSPI FLASH", 0, [(str(n), None) for n in range(1, 8)]),
    ("TEST", "TEST / SOLDER PADS", 0, [(ref, None) for ref in ("P2", "P3", "P4", "P5", "P6")]),
    ("J23", "J23 · PMOD2 SOCKET", 1, [(str(n), str(n + 6)) for n in range(1, 7)]),
    ("J24", "J24 · SNAP-OFF PMOD", 1, [(str(n), str(n + 6)) for n in range(1, 7)]),
    ("J25", "J25 · RGB / POWER", 1, [("1", "2"), ("3", "4"), ("5", "6"), ("7", "8")]),
    ("J26", "J26 · 5V AUX", 1, [("1", "2")]),
    ("J27", "J27 · 5V AUX", 1, [("1", "2")]),
    ("J28", "J28 · CRESET", 1, [("1", "2")]),
    ("J31", "J31 · WS2812 EAR", 2, [("1", "2"), ("3", "4"), ("5", "6"), ("7", "8")]),
    ("J32", "J32 · WS2812", 2, [(str(n), None) for n in range(1, 4)]),
    ("J33", "J33 · SAO/I2C EAR", 2, [("1", "2"), ("3", "4"), ("5", "6"), ("7", "8")]),
    ("J34", "J34 · SAO/I2C", 2, [("1", "2"), ("3", "4")]),
]


def schematic_svg() -> str:
    box_w, lead, pitch, header_h, gap = 158.0, 11.0, 9.0, 12.0, 8.0
    col_x = [18.0, 208.0, 398.0]
    y_next = [8.0, 8.0, 8.0]
    placed = []
    for ref, title, column, rows in GROUPS:
        height = header_h + pitch * len(rows) + 4.0
        placed.append((ref, title, column, rows, y_next[column], height))
        y_next[column] += height + gap
    width, height = 574.0, max(y_next) + 1.0
    lines = [
        "<?xml version='1.0' encoding='UTF-8'?>",
        f"<svg xmlns='http://www.w3.org/2000/svg' width='{width / 100:.3f}in' "
        f"height='{height / 100:.3f}in' viewBox='0 0 {fmt(width)} {fmt(height)}'>",
        " <g id='schematic'>",
    ]

    def connector_for(ref: str, pin: str) -> tuple[int, Connector]:
        key = (ref, "1") if ref.startswith("P") and ref != "P1" else (ref, pin)
        index = INDEX[key]
        return index, CON[index]

    for ref, title, column, rows, y, box_h in placed:
        x = col_x[column]
        lines += [
            f"  <rect x='{fmt(x)}' y='{fmt(y)}' width='{fmt(box_w)}' height='{fmt(box_h)}' "
            "rx='1.5' fill='#fff' stroke='#000' stroke-width='0.8'/>",
            f"  <text x='{fmt(x + box_w / 2)}' y='{fmt(y + 7.5)}' "
            "font-family='Droid Sans, sans-serif' font-size='5.5' font-weight='bold' "
            f"text-anchor='middle'>{esc(title)}</text>",
        ]
        for row, (left_pin, right_pin) in enumerate(rows):
            cy = y + header_h + pitch * (row + 0.5)
            for side, pin in (("left", left_pin), ("right", right_pin)):
                if pin is None:
                    continue
                actual_ref = pin if ref == "TEST" else ref
                actual_pin = "1" if ref == "TEST" else pin
                index, connector = connector_for(actual_ref, actual_pin)
                if side == "left":
                    x1, x2, terminal_x = x - lead, x, x - lead
                    label_x, anchor = x + 3.0, "start"
                else:
                    x1, x2, terminal_x = x + box_w, x + box_w + lead, x + box_w + lead - 0.8
                    label_x, anchor = x + box_w - 3.0, "end"
                lines += [
                    f"  <line id='connector{index}pin' x1='{fmt(x1)}' y1='{fmt(cy)}' "
                    f"x2='{fmt(x2)}' y2='{fmt(cy)}' stroke='#000' stroke-width='0.8'/>",
                    f"  <rect id='connector{index}terminal' x='{fmt(terminal_x)}' "
                    f"y='{fmt(cy - 0.4)}' width='0.8' height='0.8' fill='none'/>",
                    f"  <text x='{fmt(label_x)}' y='{fmt(cy + 1.8)}' "
                    "font-family='Droid Sans, sans-serif' font-size='4.5' "
                    f"text-anchor='{anchor}'>{esc(connector.label)}</text>",
                ]
    lines += [" </g>", "</svg>", ""]
    return "\n".join(lines)


def circle_from_three_points(sx, sy, mx, my, ex, ey):
    determinant = 2 * (sx * (my - ey) + mx * (ey - sy) + ex * (sy - my))
    if abs(determinant) < 1e-9:
        return None
    ux = (
        (sx * sx + sy * sy) * (my - ey)
        + (mx * mx + my * my) * (ey - sy)
        + (ex * ex + ey * ey) * (sy - my)
    ) / determinant
    uy = (
        (sx * sx + sy * sy) * (ex - mx)
        + (mx * mx + my * my) * (sx - ex)
        + (ex * ex + ey * ey) * (mx - sx)
    ) / determinant
    radius = math.hypot(sx - ux, sy - uy)
    start = math.atan2(sy - uy, sx - ux)
    middle = math.atan2(my - uy, mx - ux)
    end = math.atan2(ey - uy, ex - ux)
    clockwise_end = (end - start) % (2 * math.pi)
    clockwise_middle = (middle - start) % (2 * math.pi)
    if clockwise_middle <= clockwise_end:
        sweep, delta = 1, clockwise_end
    else:
        sweep, delta = 0, (start - end) % (2 * math.pi)
    return radius, int(delta > math.pi), sweep


def pcb_svg(pads, npth, edges) -> str:
    lines = [
        "<?xml version='1.0' encoding='UTF-8'?>",
        f"<svg xmlns='http://www.w3.org/2000/svg' width='{PCB_W / 25.4:.6f}in' "
        f"height='{PCB_H / 25.4:.6f}in' viewBox='0 0 {fmt(PCB_W)} {fmt(PCB_H)}'>",
        " <g id='silkscreen' fill='none' stroke='#000000' stroke-width='0.16' "
        "stroke-linecap='round' stroke-linejoin='round'>",
    ]
    for kind, values in edges:
        if kind == "line":
            sx, sy = board_xy(values[0], values[1])
            ex, ey = board_xy(values[2], values[3])
            lines.append(f"  <path d='M {fmt(sx)} {fmt(sy)} L {fmt(ex)} {fmt(ey)}'/>")
        else:
            sx0, sy0, mx0, my0, ex0, ey0 = values
            arc = circle_from_three_points(sx0, sy0, mx0, my0, ex0, ey0)
            sx, sy = board_xy(sx0, sy0)
            ex, ey = board_xy(ex0, ey0)
            if arc is None:
                lines.append(f"  <path d='M {fmt(sx)} {fmt(sy)} L {fmt(ex)} {fmt(ey)}'/>")
            else:
                radius, large, sweep = arc
                lines.append(
                    f"  <path d='M {fmt(sx)} {fmt(sy)} A {fmt(radius)} {fmt(radius)} "
                    f"0 {large} {sweep} {fmt(ex)} {fmt(ey)}'/>")
    for x0, y0, diameter in npth:
        x, y = board_xy(x0, y0)
        lines.append(
            f"  <circle cx='{fmt(x)}' cy='{fmt(y)}' r='{fmt(diameter / 2)}' "
            "fill='#ffffff' stroke='#000000' stroke-width='0.16'/>")
    lines += [
        "  <text x='26.5' y='19.5' fill='#000' stroke='none' "
        "font-family='Droid Sans, sans-serif' font-size='2.1' text-anchor='middle'>iCEBreaker v1.0e</text>",
        " </g>",
    ]
    # Fritzing's Gerber export reads stroke and stroke-width from each element,
    # not from its group, and drills only circles: every through-hole connector
    # is a stroked circle, and pin 1 adds a plain (unrounded) square outline
    # around it, as Fritzing's own pin-header generator does.
    copper = "fill='none' stroke='#F7BD13' stroke-width='0.55'"
    for layer in ("copper0", "copper1"):
        lines.append(f" <g id='{layer}'>")
        for index, connector in enumerate(CON):
            if connector.kind == "pad" and layer == "copper0":
                continue
            pad = pads[(connector.ref, connector.pin)]
            x, y = board_xy(float(pad["x"]), float(pad["y"]))
            if connector.kind == "pad":
                sw, sh = pad["size"]
                lines.append(
                    f"  <rect id='connector{index}pad' x='{fmt(x - float(sw) / 2)}' "
                    f"y='{fmt(y - float(sh) / 2)}' width='{fmt(float(sw))}' "
                    f"height='{fmt(float(sh))}' fill='#F7BD13' stroke='none'/>")
                continue
            if connector.pin == "1":
                lines.append(
                    f"  <rect x='{fmt(x - 0.95)}' y='{fmt(y - 0.95)}' "
                    f"width='1.9' height='1.9' {copper}/>")
            lines.append(
                f"  <circle id='connector{index}pad' cx='{fmt(x)}' cy='{fmt(y)}' r='0.95' {copper}/>")
        lines.append(" </g>")
    lines += ["</svg>", ""]
    return "\n".join(lines)


BUS_PAIRS = {
    "main-gnd": [
        ("J20", "7"), ("J21", "5"), ("J21", "11"), ("J22", "5"), ("J22", "11"),
        ("J23", "5"), ("J23", "11"), ("J24", "5"), ("J24", "11"),
        ("J25", "5"), ("J25", "6"), ("J26", "2"), ("J27", "2"), ("J28", "2"),
        ("P5", "1"),
    ],
    "main-3v3": [
        ("J21", "6"), ("J21", "12"), ("J22", "6"), ("J22", "12"),
        ("J23", "6"), ("J23", "12"), ("J24", "6"), ("J24", "12"), ("J25", "8"),
    ],
    "main-5v": [("J25", "7"), ("J26", "1"), ("J27", "1"), ("P2", "1")],
    **{f"pmod2-{pin}": [("J23", str(pin)), ("J24", str(pin))] for pin in (1, 2, 3, 4, 7, 8, 9, 10)},
    "top-ear-gnd": [("J31", "5"), ("J31", "6"), ("J32", "1")],
    "top-ear-5v": [("J31", "7"), ("J32", "3")],
    "bottom-ear-od1": [("J33", "1"), ("J34", "4")],
    "bottom-ear-od0": [("J33", "2"), ("J34", "2")],
    "bottom-ear-gnd": [("J33", "5"), ("J33", "6"), ("J34", "3")],
    "bottom-ear-3v3": [("J33", "8"), ("J34", "1")],
}


def fzp() -> str:
    connector_xml = []
    for index, connector in enumerate(CON):
        if connector.kind == "pad":
            pcb = f"<p layer='copper1' svgId='connector{index}pad'/>"
        else:
            pcb = (
                f"<p layer='copper0' svgId='connector{index}pad'/>"
                f"<p layer='copper1' svgId='connector{index}pad'/>"
            )
        connector_xml.append(
            f"""  <connector id='connector{index}' name='{esc(connector.label)}' type='{connector.kind}'>
   <description>{esc(connector.description)}</description>
   <views>
    <breadboardView><p layer='breadboard' svgId='connector{index}pin'/></breadboardView>
    <schematicView><p layer='schematic' svgId='connector{index}pin' terminalId='connector{index}terminal'/></schematicView>
    <pcbView>{pcb}</pcbView>
   </views>
  </connector>"""
        )
    buses = []
    membership: dict[int, str] = {}
    for bus_id, members in BUS_PAIRS.items():
        ids = [INDEX[pair] for pair in members]
        for connector_id in ids:
            if connector_id in membership:
                raise ValueError(
                    f"connector{connector_id} is in both {membership[connector_id]} and {bus_id}"
                )
            membership[connector_id] = bus_id
        nodes = "".join(f"<nodeMember connectorId='connector{connector_id}'/>" for connector_id in ids)
        buses.append(f"  <bus id='{bus_id}'>{nodes}</bus>")
    return f"""<?xml version='1.0' encoding='UTF-8'?>
<module fritzingVersion='1.0.0' moduleId='{MODULE_ID}'>
 <version>1</version>
 <title>1BitSquared iCEBreaker v1.0e</title>
 <label>iCEBreaker</label>
 <date>2026-12-14</date>
 <author>fritzing-parts-extra, from 1BitSquared's published v1.0e KiCad design</author>
 <url>https://codeberg.org/icebreaker-fpga/icebreaker</url>
 <tags><tag>1BitSquared</tag><tag>iCEBreaker</tag><tag>FPGA</tag><tag>iCE40UP5K</tag><tag>PMOD</tag><tag>development board</tag></tags>
 <properties>
  <property name='family'>FPGA development board</property>
  <property name='variant'>v1.0e factory panel</property>
 </properties>
 <description>1BitSquared iCEBreaker v1.0e iCE40UP5K FPGA development board, including the factory snap-off PMOD and WS2812/SAO ear sections. Exposes all PMOD, flash/debug, auxiliary power, reset, RGB/power, ear and test/solder-pad contacts. J23 and J24 buses describe the electrically intact factory panel; snapping off that section severs them. The onboard Micro-USB contacts and configuration solder jumpers are visual but are not jumper-wire terminals. Geometry and nets are checked against upstream commit {UPSTREAM_COMMIT}. Source design and this derivative part: CC BY-SA 4.0.</description>
 <views>
  <iconView><layers image='icon/{STEM}_breadboard.svg'><layer layerId='icon'/></layers></iconView>
  <breadboardView><layers image='breadboard/{STEM}_breadboard.svg'><layer layerId='breadboard'/></layers></breadboardView>
  <schematicView><layers image='schematic/{STEM}_schematic.svg'><layer layerId='schematic'/></layers></schematicView>
  <pcbView><layers image='pcb/{STEM}_pcb.svg'><layer layerId='copper0'/><layer layerId='silkscreen'/><layer layerId='copper1'/></layers></pcbView>
 </views>
 <connectors>
{chr(10).join(connector_xml)}
 </connectors>
 <buses>
{chr(10).join(buses)}
 </buses>
</module>
"""


def preview() -> None:
    try:
        from PIL import Image
    except ImportError as error:
        raise SystemExit("Pillow is required to regenerate preview.png") from error
    with Image.open(SOURCE_IMAGE) as source:
        source = source.convert("RGBA")
        source.thumbnail((900, 480), Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", (source.width + 40, source.height + 40), "white")
        canvas.alpha_composite(source, (20, 20))
        canvas.save(OUT / "preview.png", optimize=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="checkout of codeberg.org/icebreaker-fpga/icebreaker")
    args = parser.parse_args()
    repo = args.source.resolve()
    pcb = repo / "hardware" / "v1.0e" / "icebreaker.kicad_pcb"
    if not pcb.is_file():
        raise SystemExit(f"not an iCEBreaker source checkout: {pcb} does not exist")
    pads, npth, edges = parse_pcb(pcb)
    validate_source(repo, pcb, pads)
    if len(edges) != 58:
        raise SystemExit(f"expected 58 v1.0e Edge.Cuts primitives, found {len(edges)}")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"part.{STEM}.fzp").write_text(fzp(), encoding="utf-8")
    (OUT / f"svg.breadboard.{STEM}_breadboard.svg").write_text(
        breadboard_svg(pads, "breadboard"), encoding="utf-8"
    )
    (OUT / f"svg.icon.{STEM}_breadboard.svg").write_text(
        breadboard_svg(pads, "icon"), encoding="utf-8"
    )
    (OUT / f"svg.schematic.{STEM}_schematic.svg").write_text(
        schematic_svg(), encoding="utf-8"
    )
    (OUT / f"svg.pcb.{STEM}_pcb.svg").write_text(
        pcb_svg(pads, npth, edges), encoding="utf-8"
    )
    preview()
    print(f"ok: {len(CON)} connectors, {len(BUS_PAIRS)} buses, {len(edges)} Edge.Cuts primitives")


if __name__ == "__main__":
    main()
