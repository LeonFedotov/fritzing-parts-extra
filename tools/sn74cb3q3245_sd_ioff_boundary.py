#!/usr/bin/env python3
"""Generate the experimental SN74CB3Q3245 SD Ioff boundary Fritzing part.

The machine-readable circuit intent is kept in
sn74cb3q3245-sd-ioff-boundary/design/reference-board.json.  This generator
deliberately uses only the Python standard library so its XML, SVG and
documentation outputs are reproducible without a CAD installation.
"""

from __future__ import annotations

import json
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape


ROOT = Path(__file__).resolve().parent.parent
PART = ROOT / "sn74cb3q3245-sd-ioff-boundary"
DESIGN = PART / "design" / "reference-board.json"
STEM = "sn74cb3q3245_sd_ioff_boundary"
FONT = "font-family='Droid Sans, Arial, sans-serif'"
MONO = "font-family='Droid Sans Mono, DejaVu Sans Mono, monospace'"


def x(value: object) -> str:
    """Escape an XML text or attribute value used inside single quotes."""
    return escape(str(value), {"'": "&apos;", '"': "&quot;"})


def n(value: float) -> str:
    """Stable compact formatting for SVG coordinates."""
    return f"{value:.3f}".rstrip("0").rstrip(".")


def load_design() -> dict:
    data = json.loads(DESIGN.read_text(encoding="utf-8"))
    if data["schema"] != "fritzing-parts-extra.reference-board/v1":
        raise ValueError("unsupported design schema")
    if data["slug"] != STEM:
        raise ValueError("design slug and generator stem differ")
    connectors = [pin for header in data["headers"] for pin in header["pins"]]
    ids = sorted(pin["connector"] for pin in connectors)
    if ids != list(range(len(connectors))):
        raise ValueError(f"connector IDs must be contiguous from zero, got {ids}")
    names = [pin["name"] for pin in connectors]
    if len(names) != len(set(names)):
        raise ValueError("connector names must be unique")
    if names != [
        "H_DAT2", "H_DAT3", "H_CMD", "H_VDD", "H_CLK", "H_GND",
        "H_DAT0", "H_DAT1", "F_DAT2", "F_DAT3", "F_CMD", "F_CLK",
        "F_DAT0", "F_DAT1", "F_HOST_ABSENT", "F_ARM", "F_PU_OFF",
        "F_3V3", "F_GND",
    ]:
        raise ValueError("the public header contract changed unexpectedly")
    if data["electrical_intent"]["galvanic_isolation"] is not False:
        raise ValueError("this common-ground design must not claim galvanic isolation")
    if data["connector_buses"] != [{
        "id": "common_ground",
        "connectors": [5, 18],
        "description": "H_GND and F_GND are the only directly bussed header pins",
    }]:
        raise ValueError("only H_GND and F_GND may be bussed in Rev 1")
    domains = {domain["name"]: domain for domain in data["power_domains"]}
    if set(domains) != {"H_VDD", "F_3V3"} or domains["H_VDD"]["bussed_to"] or domains["F_3V3"]["bussed_to"]:
        raise ValueError("H_VDD sense and F_3V3 power must remain separate domains")
    nets = {net["name"]: set(net["nodes"]) for net in data["nets"]}
    connector_nodes = {
        "H_DAT2": "J1.1", "H_DAT3": "J1.2", "H_CMD": "J1.3",
        "H_VDD": "J1.4", "H_CLK": "J1.5", "H_DAT0": "J1.7",
        "H_DAT1": "J1.8", "F_DAT2": "J2.1", "F_DAT3": "J2.2",
        "F_CMD": "J2.3", "F_CLK": "J2.4", "F_DAT0": "J2.5",
        "F_DAT1": "J2.6", "F_HOST_ABSENT": "J2.7", "F_ARM": "J2.8",
        "F_PU_OFF": "J2.9", "F_3V3": "J2.10",
    }
    for net_name, node in connector_nodes.items():
        if node not in nets.get(net_name, set()):
            raise ValueError(f"{net_name} is missing header node {node}")
    if not {"J1.6", "J2.11"} <= nets.get("GND", set()):
        raise ValueError("host and local grounds must share only the GND net")
    if any({"J1.4", "J2.10"} <= nodes for nodes in nets.values()):
        raise ValueError("H_VDD and F_3V3 must never be bussed")
    for channel in data["electrical_intent"]["channels"]:
        host_node = f"U1.{channel['u1_a_pin']}({channel['u1_a']})"
        local_node = f"U1.{channel['u1_b_pin']}({channel['u1_b']})"
        if host_node not in nets.get(channel["host"], set()):
            raise ValueError(f"missing host switch node {host_node}")
        if local_node not in nets.get(channel["local"], set()):
            raise ValueError(f"missing local switch node {local_node}")
    all_nodes = [node for net in data["nets"] for node in net["nodes"]]
    if len(all_nodes) != len(set(all_nodes)):
        raise ValueError("a circuit node appears in more than one net")
    expected_refs = {component["ref"] for component in data["components"]} | {header["ref"] for header in data["headers"]}
    bom_refs = {ref.strip() for item in data["bom"] for ref in item["refs"].split(",")}
    if bom_refs != expected_refs:
        raise ValueError(f"BOM references differ from design references: {bom_refs ^ expected_refs}")
    u1 = next(component for component in data["components"] if component["ref"] == "U1")
    expected_u1 = {
        "1": "NC", "2": "A1", "3": "A2", "4": "A3", "5": "A4",
        "6": "A5", "7": "A6", "8": "A7", "9": "A8", "10": "GND",
        "11": "B8", "12": "B7", "13": "B6", "14": "B5", "15": "B4",
        "16": "B3", "17": "B2", "18": "B1", "19": "/OE", "20": "VCC",
    }
    if u1["pinout"] != expected_u1:
        raise ValueError("U1 package pinout differs from the TI PW/TSSOP-20 pinout")
    return data


def connectors(data: dict) -> list[dict]:
    return sorted(
        (pin | {"header": header["ref"], "header_pin": pin["pin"], "side": header["side"]}
         for header in data["headers"] for pin in header["pins"]),
        key=lambda pin: pin["connector"],
    )


def svg_header(width_mm: float, height_mm: float) -> str:
    return (
        "<?xml version='1.0' encoding='UTF-8'?>\n"
        f"<svg xmlns='http://www.w3.org/2000/svg' width='{width_mm / 25.4:.5f}in' "
        f"height='{height_mm / 25.4:.5f}in' viewBox='0 0 {n(width_mm)} {n(height_mm)}'>"
    )


def header_body(header: dict) -> str:
    pins = header["pins"]
    x0 = pins[0]["x_mm"] - 1.27
    y0 = min(pin["y_mm"] for pin in pins) - 1.27
    height = max(pin["y_mm"] for pin in pins) - min(pin["y_mm"] for pin in pins) + 2.54
    return (
        f"<rect x='{n(x0)}' y='{n(y0)}' width='2.54' height='{n(height)}' rx='0.28' "
        "fill='#202323' stroke='#111' stroke-width='0.12'/>"
    )


def smd_body(component: dict) -> list[str]:
    ref = component["ref"]
    cx, cy = component["x_mm"], component["y_mm"]
    value = component["value"]
    out: list[str] = []
    if ref == "U1":
        w, h = 4.4, 6.5
        bx, by = cx - w / 2, cy - h / 2
        for i in range(10):
            py = by + 0.325 + i * 0.65
            out.append(f"<rect x='{n(bx - 0.7)}' y='{n(py - 0.11)}' width='0.7' height='0.22' fill='#c7c9c7'/>")
            out.append(f"<rect x='{n(bx + w)}' y='{n(py - 0.11)}' width='0.7' height='0.22' fill='#c7c9c7'/>")
        out.append(f"<rect x='{n(bx)}' y='{n(by)}' width='{n(w)}' height='{n(h)}' rx='0.25' fill='#242526' stroke='#111' stroke-width='0.1'/>")
        out.append(f"<circle cx='{n(bx + 0.65)}' cy='{n(by + 0.65)}' r='0.26' fill='#777'/>")
        out.append(f"<text x='{n(cx)}' y='{n(cy - 0.2)}' {MONO} font-size='0.72' fill='#e6e6e6' text-anchor='middle'>U1</text>")
        out.append(f"<text x='{n(cx)}' y='{n(cy + 0.78)}' {MONO} font-size='0.52' fill='#aaa' text-anchor='middle'>CB3Q3245</text>")
    elif ref.startswith("Q"):
        w, h = 3.0, 1.45
        out.append(f"<rect x='{n(cx - w / 2)}' y='{n(cy - h / 2)}' width='{n(w)}' height='{n(h)}' rx='0.2' fill='#292a2b' stroke='#111' stroke-width='0.08'/>")
        for px in (cx - 1.0, cx, cx + 1.0):
            out.append(f"<rect x='{n(px - 0.18)}' y='{n(cy + h / 2)}' width='0.36' height='0.55' fill='#bbb'/>")
        out.append(f"<text x='{n(cx)}' y='{n(cy + 0.25)}' {MONO} font-size='0.65' fill='#ddd' text-anchor='middle'>{ref}</text>")
    else:
        vertical = component.get("rotation_deg", 0) % 180 == 90
        w, h = ((0.9, 1.8) if vertical else (1.8, 0.9))
        body = "#6e4934" if ref.startswith("C") else "#34312f"
        out.append(f"<rect x='{n(cx - w / 2)}' y='{n(cy - h / 2)}' width='{n(w)}' height='{n(h)}' rx='0.12' fill='#d0cec6'/>")
        inset_x, inset_y = (0.0, 0.28) if vertical else (0.28, 0.0)
        out.append(f"<rect x='{n(cx - w / 2 + inset_x)}' y='{n(cy - h / 2 + inset_y)}' width='{n(w - 2 * inset_x)}' height='{n(h - 2 * inset_y)}' fill='{body}'/>")
        out.append(f"<text x='{n(cx)}' y='{n(cy - h / 2 - 0.35)}' {MONO} font-size='0.55' fill='#f2f2ec' text-anchor='middle'>{x(ref)}</text>")
    return out


def breadboard(data: dict, layer_id: str) -> str:
    board = data["board"]
    width, height = board["width_mm"], board["height_mm"]
    status = data["status"]
    parts = [
        svg_header(width, height),
        f"<g id='{layer_id}'>",
        f"<rect x='0.15' y='0.15' width='{n(width - 0.3)}' height='{n(height - 0.3)}' rx='{n(board['corner_radius_mm'])}' fill='#176b58' stroke='#0c493c' stroke-width='0.3'/>",
        f"<path d='M1.5,4.4 H{n(width - 1.5)}' stroke='#d8e2d5' stroke-width='0.16' opacity='0.8'/>",
        f"<text x='{n(width / 2)}' y='2.45' {MONO} font-size='1.4' font-weight='bold' fill='#f5f4dc' text-anchor='middle'>SD Ioff BOUNDARY · REV 1 · 6-LINE</text>",
        f"<text x='{n(width / 2)}' y='{n(height - 1.0)}' {MONO} font-size='1.0' font-weight='bold' fill='#ffcf5b' text-anchor='middle'>{x(status)}</text>",
    ]
    for header in data["headers"]:
        parts.append(header_body(header))
        tx = 6.0 if header["side"] == "left" else width - 6.0
        anchor = "start" if header["side"] == "left" else "end"
        parts.append(f"<text x='{n(tx)}' y='6.1' {MONO} font-size='0.95' fill='#f5f4dc' text-anchor='{anchor}'>{x(header['ref'])} {x(header['name'])}</text>")
    for component in data["components"]:
        parts.extend(smd_body(component))
    parts.append(f"<text x='{n(width / 2)}' y='{n(height - 3.1)}' {MONO} font-size='0.8' fill='#ffdf80' text-anchor='middle'>DEFAULT-OFF /OE · H/F SUPERVISORS · DAT3 ACMD42 CONTROL</text>")
    for pin in connectors(data):
        cid, px, py = pin["connector"], pin["x_mm"], pin["y_mm"]
        parts.append(f"<circle id='connector{cid}pin' cx='{n(px)}' cy='{n(py)}' r='0.88' fill='#d6b34e' stroke='#8f6c18' stroke-width='0.12'/>")
        parts.append(f"<circle cx='{n(px)}' cy='{n(py)}' r='0.43' fill='#777' stroke='#333' stroke-width='0.08'/>")
        if pin["side"] == "left":
            parts.append(f"<text x='{n(px + 1.5)}' y='{n(py + 0.31)}' {MONO} font-size='0.68' fill='#f4f4e8'>{x(pin['name'])}</text>")
        else:
            parts.append(f"<text x='{n(px - 1.5)}' y='{n(py + 0.31)}' {MONO} font-size='0.68' fill='#f4f4e8' text-anchor='end'>{x(pin['name'])}</text>")
    parts.extend(["</g>", "</svg>", ""])
    return "\n".join(parts)


def schematic(data: dict) -> str:
    con = connectors(data)
    left = [pin for pin in con if pin["side"] == "left"]
    right = [pin for pin in con if pin["side"] == "right"]
    width, height = 280.0, 210.0
    box_x, box_y, box_w, box_h = 24.0, 10.0, 232.0, 190.0
    left_y = [34 + i * 21 for i in range(len(left))]
    right_y = [24 + i * 16 for i in range(len(right))]
    parts = [
        "<?xml version='1.0' encoding='UTF-8'?>",
        "<svg xmlns='http://www.w3.org/2000/svg' width='2.8in' height='2.1in' viewBox='0 0 280 210'>",
        "<g id='schematic'>",
        f"<rect x='{box_x}' y='{box_y}' width='{box_w}' height='{box_h}' rx='3' fill='#fff' stroke='#000' stroke-width='1.2'/>",
        "<text x='140' y='23' font-family='Droid Sans' font-size='8' font-weight='bold' text-anchor='middle'>SD Ioff Boundary · Rev 1</text>",
        "<text x='140' y='34' font-family='Droid Sans' font-size='6.4' text-anchor='middle'>SN74CB3Q3245 · CLK/CMD/DAT0..3 · /OE defaults HIGH</text>",
        "<text x='140' y='78' font-family='Droid Sans' font-size='6.2' text-anchor='middle'>H_PG AND F_PG AND FPGA_ARM</text>",
        "<text x='140' y='88' font-family='Droid Sans' font-size='6.2' text-anchor='middle'>host-referenced DAT3 47k · optical ACMD42 off</text>",
        "<text x='140' y='118' font-family='Droid Sans' font-size='6.2' text-anchor='middle'>F_HOST_ABSENT is active HIGH</text>",
        "<text x='140' y='190' font-family='Droid Sans' font-size='6.2' font-weight='bold' fill='#b42318' text-anchor='middle'>EXPERIMENTAL / UNBUILT / NOT FABRICATION READY</text>",
    ]
    for pin, py in zip(left, left_y):
        cid = pin["connector"]
        parts.append(f"<line id='connector{cid}pin' x1='0' y1='{py}' x2='{box_x}' y2='{py}' stroke='#000' stroke-width='1.2'/>")
        parts.append(f"<rect id='connector{cid}terminal' x='0' y='{py - 0.5}' width='1' height='1' fill='none'/>")
        parts.append(f"<text x='{box_x + 3}' y='{py + 2.5}' font-family='Droid Sans' font-size='7' text-anchor='start'>{x(pin['name'])}</text>")
    for pin, py in zip(right, right_y):
        cid = pin["connector"]
        parts.append(f"<line id='connector{cid}pin' x1='{box_x + box_w}' y1='{py}' x2='{width}' y2='{py}' stroke='#000' stroke-width='1.2'/>")
        parts.append(f"<rect id='connector{cid}terminal' x='{width - 1}' y='{py - 0.5}' width='1' height='1' fill='none'/>")
        parts.append(f"<text x='{box_x + box_w - 3}' y='{py + 2.5}' font-family='Droid Sans' font-size='7' text-anchor='end'>{x(pin['name'])}</text>")
    parts.extend(["</g>", "</svg>", ""])
    return "\n".join(parts)


def pcb(data: dict) -> str:
    board = data["board"]
    width, height = board["width_mm"], board["height_mm"]
    parts = [
        svg_header(width, height),
        "<g id='silkscreen'>",
        f"<rect x='0.15' y='0.15' width='{n(width - 0.3)}' height='{n(height - 0.3)}' rx='{n(board['corner_radius_mm'])}' fill='none' stroke='#000' stroke-width='0.3'/>",
        f"<text x='{n(width / 2)}' y='3.0' {MONO} font-size='1.2' text-anchor='middle'>SD Ioff BOUNDARY · REV 1 · CONCEPT ONLY</text>",
        "<text x='3.81' y='7.3' font-family='Droid Sans Mono' font-size='0.85' text-anchor='middle'>J1</text>",
        f"<text x='{n(width - 3.81)}' y='6.1' font-family='Droid Sans Mono' font-size='0.85' text-anchor='middle'>J2</text>",
        f"<text x='{n(width / 2)}' y='{n(height / 2 + 0.3)}' font-family='Droid Sans Mono' font-size='1.2' text-anchor='middle'>U1</text>",
        "</g>",
    ]
    # Fritzing drills only circles, so every header connector is a circle;
    # pin 1 adds a square outline around it, as Fritzing's own headers do.
    copper = "fill='none' stroke='#f7bd13' stroke-width='0.5'"
    for layer in ("copper0", "copper1"):
        parts.append(f"<g id='{layer}'>")
        for pin in connectors(data):
            cid, px, py = pin["connector"], pin["x_mm"], pin["y_mm"]
            if pin["header_pin"] == 1:
                parts.append(f"<rect x='{n(px - 0.8)}' y='{n(py - 0.8)}' width='1.6' height='1.6' {copper}/>")
            parts.append(f"<circle id='connector{cid}pad' cx='{n(px)}' cy='{n(py)}' r='0.8' {copper}/>")
        parts.append("</g>")
    parts.extend(["</svg>", ""])
    return "\n".join(parts)


def fzp(data: dict) -> str:
    con_xml = []
    for pin in connectors(data):
        cid = pin["connector"]
        con_xml.append(
            f"  <connector id='connector{cid}' name='{x(pin['name'])}' type='male'>\n"
            f"   <description>{x(pin['header'])} pin {pin['header_pin']}: {x(pin['description'])}</description>\n"
            "   <views>\n"
            f"    <breadboardView><p layer='breadboard' svgId='connector{cid}pin'/></breadboardView>\n"
            f"    <schematicView><p layer='schematic' svgId='connector{cid}pin' terminalId='connector{cid}terminal'/></schematicView>\n"
            f"    <pcbView><p layer='copper0' svgId='connector{cid}pad'/><p layer='copper1' svgId='connector{cid}pad'/></pcbView>\n"
            "   </views>\n"
            "  </connector>"
        )
    description = (
        "EXPERIMENTAL / UNBUILT / NOT FABRICATION READY Rev-1 module concept. "
        "CLK, CMD and DAT0..3 cross six SN74CB3Q3245 Ioff channels. /OE defaults "
        "high and three hardware gates require supervised host power, supervised "
        "local power and FPGA_ARM. A host-referenced 47-kOhm DAT3 startup pull-up "
        "is optically disconnected by qualified F_PU_OFF after ACMD42. H_GND and "
        "F_GND are common; this is not galvanic isolation or a level translator."
    )
    bus_xml = []
    for bus in data["connector_buses"]:
        members = "".join(f"<nodeMember connectorId='connector{cid}'/>" for cid in bus["connectors"])
        bus_xml.append(f"  <bus id='{x(bus['id'])}'>{members}</bus>")
    return f"""<?xml version='1.0' encoding='UTF-8'?>
<module fritzingVersion='1.0.0' moduleId='{x(data['module_id'])}'>
 <version>1</version>
 <title>{x(data['title'])}</title>
 <label>{x(data['label'])}</label>
 <date>{x(data['date'])}</date>
 <author>{x(data['author'])}</author>
 <url>{x(data['source_url'])}</url>
 <tags><tag>SN74CB3Q3245</tag><tag>SD</tag><tag>four-bit</tag><tag>Ioff</tag><tag>bus switch</tag><tag>FPGA</tag><tag>experimental</tag></tags>
 <properties>
  <property name='family'>SD Ioff boundary module</property>
  <property name='variant'>Experimental Rev 1</property>
  <property name='status'>{x(data['status'])}</property>
  <property name='license'>{x(data['license'])}</property>
 </properties>
 <description>{x(description)}</description>
 <views>
  <iconView><layers image='icon/{STEM}_breadboard.svg'><layer layerId='icon'/></layers></iconView>
  <breadboardView><layers image='breadboard/{STEM}_breadboard.svg'><layer layerId='breadboard'/></layers></breadboardView>
  <schematicView><layers image='schematic/{STEM}_schematic.svg'><layer layerId='schematic'/></layers></schematicView>
  <pcbView><layers image='pcb/{STEM}_pcb.svg'><layer layerId='copper0'/><layer layerId='silkscreen'/><layer layerId='copper1'/></layers></pcbView>
 </views>
 <connectors>
{chr(10).join(con_xml)}
 </connectors>
 <buses>
{chr(10).join(bus_xml)}
 </buses>
</module>
"""


def markdown_table(rows: list[list[object]], headers: list[str]) -> str:
    def clean(cell: object) -> str:
        return str(cell).replace("|", "\\|").replace("\n", " ")
    rendered = ["| " + " | ".join(clean(cell) for cell in headers) + " |"]
    rendered.append("|" + "|".join("---" for _ in headers) + "|")
    rendered.extend("| " + " | ".join(clean(cell) for cell in row) + " |" for row in rows)
    return "\n".join(rendered)


def readme(data: dict) -> str:
    header_sections = []
    for header in data["headers"]:
        rows = [
            [pin["pin"], f"`connector{pin['connector']}`", f"`{pin['name']}`", pin["description"]]
            for pin in header["pins"]
        ]
        header_sections.append(
            f"### {header['ref']} — {header['name']} ({header['format']})\n\n"
            + markdown_table(rows, ["Pin", "Fritzing ID", "Signal", "Definition"])
        )
    bom_rows = [[item["qty"], item["refs"], item["value"], item["package"], item["status"]] for item in data["bom"]]
    limitations = "\n".join(f"- {item}" for item in data["limitations"])
    return f"""# SN74CB3Q3245 SD Ioff Boundary — Experimental Rev 1

> **EXPERIMENTAL / UNBUILT.** This is a proposed reference-board Fritzing
> part and machine-readable circuit intent. It has not been fabricated or
> tested. It is **not galvanic isolation**, **not a safety barrier**, and **not
> a voltage-level translator**.

![Conceptual breadboard view](preview.png)

This proposed 70 × 44 mm module places a TI SN74CB3Q3245PWR partial-power-down
(`Ioff`) bus switch between all six native-SD signals and a local FPGA.
`CLK`, `CMD`, and `DAT0..3` cross the switch. Both sides share ground; this is
a 3.3-V four-bit experimental boundary, not galvanic isolation.

The artwork is a module-level Fritzing representation, not fabrication-ready
PCB data. The exact circuit, component placement, net list, BOM and package
pinout are recorded in [`design/reference-board.json`](design/reference-board.json)
and consumed by the deterministic generator.

## Electrical intent

```text
 H_CLK/CMD/DAT0..3 ── U1 six Ioff channels ── F_CLK/CMD/DAT0..3

 U1_nOE ── 47k ── F_3V3                 (default OFF)
 U1_nOE ── Q1(H_PG) ── Q2(F_PG) ── Q3(FPGA_ARM) ── GND

 H_VDD ── U2 supervisor ── H_PG
 F_3V3 ── U3 supervisor ── F_PG
 H_VDD ── Q5 ── 47k ── H_DAT3           (connected at startup)
 F_PU_OFF ── Q6/U4 optocoupler ── Q5 gate

 H_GND ═════════════════════════════════ F_GND  (common ground)
```

- `R1` pulls `U1_nOE` to local `F_3V3`, so U1 defaults **disabled**.
- U1 connects only when `H_PG`, `F_PG`, and `FPGA_ARM` are all high.
- `F_HOST_ABSENT` is active high and must asynchronously mask/reset FPGA I/O.
- The 47-kOhm DAT3 startup pull-up is referenced only to `H_VDD`; qualified
  `F_PU_OFF` optically disconnects it after ACMD42.
- `H_VDD` is a sense/reference rail. It never powers `F_3V3`.
- U1's documented `Ioff` behavior is the reason for this part choice when the
  local supply is off. It does not remove the shared-ground connection.

## Power/state truth table

| `H_VDD` | `F_3V3` | `FPGA_ARM` | U1 path | DAT3 startup pull-up |
|---|---|---|---|---|
| off | off | X | disconnected | unpowered |
| good | off | X | disconnected by Ioff | connected to host rail |
| off | good | X | disconnected by Q1 | no source |
| good | good | 0 | `/OE` high, disconnected | connected |
| good | good | 1 | six channels connected | connected until ACMD42 |

All transitions, thresholds, leakage, pull-up behavior, and 24-MHz signal
integrity remain to be verified on hardware.

## Header contract

{(chr(10) * 2).join(header_sections)}

`H_GND` and `F_GND` are the only Fritzing bus and are directly connected.
There is deliberately no bus between `H_VDD` and `F_3V3`.

## U1 channels and package pins

| Path | Host pin | U1 A pin | U1 B pin | FPGA pin |
|---|---|---|---|---|
| clock | `H_CLK` | A1, package pin 2 | B1, package pin 18 | `F_CLK` |
| command | `H_CMD` | A2, package pin 3 | B2, package pin 17 | `F_CMD` |
| data 0 | `H_DAT0` | A3, package pin 4 | B3, package pin 16 | `F_DAT0` |
| data 1 | `H_DAT1` | A4, package pin 5 | B4, package pin 15 | `F_DAT1` |
| data 2 | `H_DAT2` | A5, package pin 6 | B5, package pin 14 | `F_DAT2` |
| data 3 | `H_DAT3` | A6, package pin 7 | B6, package pin 13 | `F_DAT3` |

U1 pin 19 is active-low `/OE`, pin 20 is `VCC`, and pin 10 is `GND`.
Channels 7–8 and package pin 1 (`NC`) are intentionally unconnected.

## Provisional BOM

{markdown_table(bom_rows, ['Qty', 'References', 'Value', 'Package', 'Status'])}

## Limitations and bring-up gates

{limitations}

Before connecting a microscope, validate a real reviewed PCB first with
current-limited supplies and a replaceable SD host. Check at minimum: no
back-power current, `F_HOST_ABSENT` polarity, `/OE` default-off behavior, all
four power-order cases, DAT3/ACMD42 control, signal levels, ringing, lane skew,
and timing at 400 kHz, 12 MHz, and 24 MHz.

## Sources and regeneration

- TI, [SN74CB3Q3245 8-Bit FET Bus Switch With 2.5-V/3.3-V Low-Voltage Bus
  Switch](https://www.ti.com/lit/ds/symlink/sn74cb3q3245.pdf), including the
  PW/TSSOP-20 pinout and specified partial-power-down `Ioff` behavior.
- TI, [TLV840 voltage supervisor](https://www.ti.com/lit/ds/symlink/tlv840.pdf),
  including the active/production `TLV840CADL28DBVR` orderable variant.
- Vishay, [VO617A optocoupler](https://www.vishay.com/docs/83430/vo617a.pdf),
  whose CTR and LED current remain a hardware qualification item.
- [`design/reference-board.json`](design/reference-board.json) is the honest
  machine-readable design source for this unbuilt concept; it is not a
  substitute for a reviewed KiCad project or manufacturing files.
- Run `python3 tools/sn74cb3q3245_sd_ioff_boundary.py` from the repository root.
  The script uses only the Python standard library and regenerates the FZP,
  all four SVG views and this README deterministically.
- `preview.png` is a 900-pixel raster of the generated breadboard SVG:
  `inkscape --export-background=white --export-width=900
  --export-filename=sn74cb3q3245-sd-ioff-boundary/preview.png
  sn74cb3q3245-sd-ioff-boundary/svg.breadboard.sn74cb3q3245_sd_ioff_boundary_breadboard.svg`.

The part, artwork, design source and generator are licensed under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), matching the
repository license.
"""


def write_outputs(data: dict) -> list[Path]:
    PART.mkdir(parents=True, exist_ok=True)
    outputs = {
        PART / f"part.{STEM}.fzp": fzp(data),
        PART / f"svg.breadboard.{STEM}_breadboard.svg": breadboard(data, "breadboard"),
        PART / f"svg.icon.{STEM}_breadboard.svg": breadboard(data, "icon"),
        PART / f"svg.schematic.{STEM}_schematic.svg": schematic(data),
        PART / f"svg.pcb.{STEM}_pcb.svg": pcb(data),
        PART / "README.md": readme(data),
    }
    for path, content in outputs.items():
        path.write_text(content, encoding="utf-8", newline="\n")
    return list(outputs.keys())


def validate_outputs(data: dict, paths: list[Path]) -> None:
    xml_paths = [path for path in paths if path.suffix in {".fzp", ".svg"}]
    for path in xml_paths:
        ET.parse(path)
    fzp_root = ET.parse(PART / f"part.{STEM}.fzp").getroot()
    expected = {f"connector{pin['connector']}" for pin in connectors(data)}
    actual = {node.attrib["id"] for node in fzp_root.findall("./connectors/connector")}
    if actual != expected:
        raise ValueError(f"FZP connector mismatch: expected {expected}, got {actual}")
    view_paths = {
        "breadboard": PART / f"svg.breadboard.{STEM}_breadboard.svg",
        "icon": PART / f"svg.icon.{STEM}_breadboard.svg",
        "schematic": PART / f"svg.schematic.{STEM}_schematic.svg",
        "pcb": PART / f"svg.pcb.{STEM}_pcb.svg",
    }
    for layer, path in view_paths.items():
        root = ET.parse(path).getroot()
        ids = {node.attrib["id"] for node in root.iter() if "id" in node.attrib}
        if layer in {"breadboard", "icon"}:
            missing = {f"connector{i}pin" for i in range(len(expected))} - ids
        elif layer == "schematic":
            missing = ({f"connector{i}pin" for i in range(len(expected))}
                       | {f"connector{i}terminal" for i in range(len(expected))}) - ids
        else:
            missing = {f"connector{i}pad" for i in range(len(expected))} - ids
        if missing:
            raise ValueError(f"{layer} view missing IDs: {sorted(missing)}")
    preview = PART / "preview.png"
    if preview.exists() and not preview.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("preview.png is not a PNG")


def main() -> None:
    data = load_design()
    paths = write_outputs(data)
    validate_outputs(data, paths)
    print(f"ok: generated {len(paths)} files, {len(connectors(data))} connectors")


if __name__ == "__main__":
    main()
