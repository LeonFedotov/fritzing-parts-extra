#!/usr/bin/env python3
"""Generate an original Fritzing part for the Digilent PmodOLED Rev A.

Electrical data comes from Digilent's PmodOLED Rev A reference manual and
schematic. Board and connector geometry comes from Digilent's published STEP
model. All SVG paths below are original and deterministic; this script does
not contain or transform Digilent's photographs or published Fritzing art.

SPDX-License-Identifier: CC-BY-SA-4.0
"""

from pathlib import Path
from xml.sax.saxutils import escape


OUT = Path(__file__).resolve().parent.parent / "pmodoled-reva"
STEM = "pmodoled_reva"

# Official CAD: 1.800 x 0.800 inch PCB. The right-angle header extends
# 6.2102 mm beyond the left PCB edge in top projection.
BOARD_W = 45.72
BOARD_H = 20.32
HEADER_OVERHANG = 6.2102
ASSEMBLY_W = BOARD_W + HEADER_OVERHANG
PITCH = 2.54
DRILL_DIAMETER = 1.067
PCB_PIN_X = (3.81, 6.35)
PCB_PIN_Y = tuple(3.81 + PITCH * index for index in range(6))

# connector index, signal name, description
CONNECTORS = (
    (0, "CS#", "J1 pin 1, SPI chip select, active low; 10 kOhm pull-up and 100 Ohm series resistor"),
    (1, "SDIN", "J1 pin 2, SPI serial data input from host (MOSI); 100 Ohm series resistor"),
    (2, "NC", "J1 pin 3, unused and not connected on the module"),
    (3, "SCLK", "J1 pin 4, SPI clock, 10 MHz maximum; 100 Ohm series resistor"),
    (4, "GND", "J1 pin 5, power-supply ground"),
    (5, "VCC", "J1 pin 6, 3.3 V Pmod supply"),
    (6, "D/C#", "J1 pin 7, data/command select: high for display data, low for commands; 100 Ohm series resistor"),
    (7, "RES#", "J1 pin 8, SSD1306 reset, active low; minimum 3 us pulse; 100 Ohm series resistor"),
    (8, "VBATC", "J1 pin 9, OLED panel-supply control, active low; 10 kOhm pull-up"),
    (9, "VDDC", "J1 pin 10, OLED logic-supply control, active low; 10 kOhm pull-up"),
    (10, "GND", "J1 pin 11, power-supply ground"),
    (11, "VCC", "J1 pin 12, 3.3 V Pmod supply"),
)

FONT = "font-family='Droid Sans,DejaVu Sans,sans-serif'"
MONO = "font-family='OCRA,DejaVu Sans Mono,monospace'"


def fmt(value: float) -> str:
    """Stable compact decimal formatting for generated geometry."""
    return f"{value:.4f}".rstrip("0").rstrip(".")


def connector_position(index: int) -> tuple[float, float]:
    """Return the official PCB drill center for connector index 0..11."""
    column = 0 if index < 6 else 1
    row = index if index < 6 else index - 6
    return PCB_PIN_X[column], PCB_PIN_Y[row]


def board_path(x_offset: float = 0.0) -> str:
    """PCB perimeter; the STEP model is a rectangular 1.8 x 0.8 inch board."""
    return (
        f"M{fmt(x_offset)},0 H{fmt(x_offset + BOARD_W)} "
        f"V{fmt(BOARD_H)} H{fmt(x_offset)} Z"
    )


def breadboard(group_id: str = "breadboard") -> str:
    board_x = HEADER_OVERHANG
    display_x = board_x + 11.22
    display_y = 4.0
    display_w = 31.4216
    display_h = 11.5
    active_x = board_x + 15.22
    active_y = 7.0
    active_w = 22.0
    active_h = 5.5

    lines = [
        "<?xml version='1.0' encoding='UTF-8'?>",
        "<!-- Original artwork generated from published dimensions and pinout; no vendor artwork copied. -->",
        (
            f"<svg xmlns='http://www.w3.org/2000/svg' width='{ASSEMBLY_W / 25.4:.6f}in' "
            f"height='{BOARD_H / 25.4:.6f}in' viewBox='0 0 {fmt(ASSEMBLY_W)} {fmt(BOARD_H)}'>"
        ),
        f"<g id='{group_id}'>",
        f"<path d='{board_path(board_x)}' fill='#0878b9' stroke='#07557f' stroke-width='0.22'/>",
        # In top view this is deliberately diagrammatic: the real two mating
        # rows sit at different heights on a right-angle header.
        "<rect x='0.1' y='2.45' width='12.7' height='15.42' rx='0.35' fill='#25282b' stroke='#111315' stroke-width='0.15'/>",
        "<rect x='6.05' y='2.65' width='6.55' height='15.02' fill='#151719' opacity='0.72'/>",
        f"<text x='{fmt(board_x + 25.5)}' y='2.35' {FONT} font-size='1.55' fill='#f4f8fb' text-anchor='middle'>PmodOLED Rev A</text>",
        f"<text x='{fmt(board_x + 25.5)}' y='18.9' {MONO} font-size='1.05' fill='#eaf3f8' text-anchor='middle'>PB 200-222 | 410-222</text>",
        # OLED glass position follows the official CAD. The pixel pattern is
        # restrained original art rather than copied product artwork.
        f"<rect x='{fmt(display_x)}' y='{fmt(display_y)}' width='{fmt(display_w)}' height='{fmt(display_h)}' rx='0.45' fill='#d8dde0' stroke='#879099' stroke-width='0.18'/>",
        f"<rect x='{fmt(display_x + 0.75)}' y='{fmt(display_y + 0.7)}' width='{fmt(display_w - 1.5)}' height='{fmt(display_h - 1.4)}' rx='0.25' fill='#111820' stroke='#394b58' stroke-width='0.12'/>",
        f"<rect x='{fmt(active_x)}' y='{fmt(active_y)}' width='{fmt(active_w)}' height='{fmt(active_h)}' fill='#06131b' stroke='#5aa7c1' stroke-width='0.12'/>",
        f"<text x='{fmt(active_x + active_w / 2)}' y='{fmt(active_y + 3.35)}' {MONO} font-size='1.5' fill='#8bdcff' text-anchor='middle'>128 x 32</text>",
        # Generic passives establish orientation without reproducing vendor
        # silkscreen or a photograph.
        "<rect x='13.4' y='4.35' width='2.1' height='2.25' rx='0.18' fill='#25282b' stroke='#111' stroke-width='0.1'/>",
        "<rect x='13.4' y='8.1' width='2.1' height='2.25' rx='0.18' fill='#25282b' stroke='#111' stroke-width='0.1'/>",
        "<rect x='13.4' y='11.85' width='2.1' height='2.25' rx='0.18' fill='#25282b' stroke='#111' stroke-width='0.1'/>",
        "<g fill='#d8c8a2'>",
        "<rect x='14.0' y='15.55' width='1.5' height='0.65'/>",
        "<rect x='16.0' y='15.55' width='1.5' height='0.65'/>",
        "<rect x='14.0' y='16.65' width='1.5' height='0.65'/>",
        "</g>",
    ]

    # Exposed connector face: pins 1..6 outer column and 7..12 inner column,
    # both top to bottom, preserving the verified electrical mapping.
    face_x = (1.27, 3.81)
    for index, _name, _description in CONNECTORS:
        column = 0 if index < 6 else 1
        row = index if index < 6 else index - 6
        x = face_x[column]
        y = PCB_PIN_Y[row]
        lines.append(
            f"<circle id='connector{index}pin' cx='{fmt(x)}' cy='{fmt(y)}' r='0.74' "
            "fill='#d5ad4c' stroke='#8a6b25' stroke-width='0.12'/>"
        )
        lines.append(
            f"<rect x='{fmt(x - 0.27)}' y='{fmt(y - 0.27)}' width='0.54' height='0.54' fill='#84898d'/>"
        )
        lines.append(
            f"<text x='{fmt(x)}' y='{fmt(y + 0.24)}' {MONO} font-size='0.58' fill='#121416' "
            f"text-anchor='middle'>{index + 1}</text>"
        )

    lines.extend(("</g>", "</svg>", ""))
    return "\n".join(lines)


def schematic() -> str:
    # Signal pins are grouped at left; controls and duplicated supplies are at
    # right. Labels always include their physical J1 pin number.
    left = (0, 1, 2, 3, 6, 7)
    right = (8, 9, 4, 10, 5, 11)
    lines = [
        "<?xml version='1.0' encoding='UTF-8'?>",
        "<svg xmlns='http://www.w3.org/2000/svg' width='1.4in' height='0.8in' viewBox='0 0 140 80'>",
        "<g id='schematic'>",
        "<rect x='10' y='5' width='120' height='70' fill='#fff' stroke='#303030' stroke-width='1'/>",
        f"<text x='70' y='30' {FONT} font-size='8' fill='#222' text-anchor='middle'>PmodOLED</text>",
        f"<text x='70' y='41' {FONT} font-size='6.5' fill='#444' text-anchor='middle'>Rev A</text>",
        f"<text x='70' y='52' {MONO} font-size='5.5' fill='#555' text-anchor='middle'>128 x 32 | SSD1306</text>",
        f"<text x='70' y='62' {FONT} font-size='4.5' fill='#777' text-anchor='middle'>SPI, write only</text>",
    ]
    names = {index: name for index, name, _description in CONNECTORS}

    for row, index in enumerate(left):
        y = 15 + row * 10
        label = escape(f"{index + 1}  {names[index]}")
        lines.extend(
            (
                f"<line id='connector{index}pin' x1='0' y1='{y}' x2='10' y2='{y}' stroke='#555' stroke-width='1'/>",
                f"<rect id='connector{index}terminal' x='0' y='{y - 0.5}' width='1' height='1' fill='none'/>",
                f"<text x='13' y='{y + 2}' {FONT} font-size='5.5' fill='#222'>{label}</text>",
            )
        )

    for row, index in enumerate(right):
        y = 15 + row * 10
        label = escape(f"{names[index]}  {index + 1}")
        lines.extend(
            (
                f"<line id='connector{index}pin' x1='130' y1='{y}' x2='140' y2='{y}' stroke='#555' stroke-width='1'/>",
                f"<rect id='connector{index}terminal' x='139' y='{y - 0.5}' width='1' height='1' fill='none'/>",
                f"<text x='127' y='{y + 2}' {FONT} font-size='5.5' fill='#222' text-anchor='end'>{label}</text>",
            )
        )

    lines.extend(("</g>", "</svg>", ""))
    return "\n".join(lines)


def pcb() -> str:
    lines = [
        "<?xml version='1.0' encoding='UTF-8'?>",
        "<!-- Module geometry: exact PCB envelope and 2x6 drill grid from official STEP CAD. -->",
        (
            f"<svg xmlns='http://www.w3.org/2000/svg' width='{BOARD_W / 25.4:.6f}in' "
            f"height='{BOARD_H / 25.4:.6f}in' viewBox='0 0 {fmt(BOARD_W)} {fmt(BOARD_H)}'>"
        ),
        "<g id='silkscreen'>",
        f"<path d='{board_path()}' fill='none' stroke='#000' stroke-width='0.2'/>",
        "<rect x='0.65' y='2.55' width='7.05' height='15.22' fill='none' stroke='#000' stroke-width='0.16'/>",
        "<path d='M2.1,2.15 L3.81,0.55 L5.52,2.15 Z' fill='#000'/>",
        f"<text x='24.8' y='9.7' {FONT} font-size='1.7' fill='#000' text-anchor='middle'>PmodOLED Rev A</text>",
        f"<text x='24.8' y='12.2' {MONO} font-size='1.2' fill='#000' text-anchor='middle'>MODULE GEOMETRY</text>",
        "</g>",
        # A nested group exposes one unique pad ID on both copper layers.
        "<g id='copper1'><g id='copper0'>",
    ]

    # 0.042 inch drill from CAD and a 2.033 mm nominal land diameter.
    hole_radius = DRILL_DIAMETER / 2
    outer_radius = 1.0165
    center_radius = (hole_radius + outer_radius) / 2
    stroke_width = outer_radius - hole_radius
    for index, _name, _description in CONNECTORS:
        x, y = connector_position(index)
        lines.append(
            f"<circle id='connector{index}pad' cx='{fmt(x)}' cy='{fmt(y)}' r='{fmt(center_radius)}' "
            f"fill='none' stroke='#f7bd13' stroke-width='{fmt(stroke_width)}'/>"
        )

    lines.extend(("</g></g>", "</svg>", ""))
    return "\n".join(lines)


def fzp() -> str:
    connector_xml = []
    for index, name, description in CONNECTORS:
        connector_xml.append(
            f"""  <connector id='connector{index}' name='{escape(name)}' type='male'>
   <description>{escape(description)}</description>
   <views>
    <breadboardView><p layer='breadboard' svgId='connector{index}pin'/></breadboardView>
    <schematicView><p layer='schematic' svgId='connector{index}pin' terminalId='connector{index}terminal'/></schematicView>
    <pcbView><p layer='copper0' svgId='connector{index}pad'/><p layer='copper1' svgId='connector{index}pad'/></pcbView>
   </views>
  </connector>"""
        )

    return f"""<?xml version='1.0' encoding='UTF-8'?>
<module fritzingVersion='1.0.0' moduleId='DigilentPmodOLEDRevA410222ModuleID'>
 <version>1</version>
 <title>Digilent PmodOLED Rev A (410-222)</title>
 <label>DISP</label>
 <date>2026-12-14</date>
 <author>fritzing-parts-extra contributors; original artwork from Digilent published specifications</author>
 <tags><tag>Digilent</tag><tag>Pmod</tag><tag>PmodOLED</tag><tag>OLED</tag><tag>SSD1306</tag><tag>SPI</tag><tag>128x32</tag></tags>
 <properties>
  <property name='family'>Pmod display</property>
  <property name='variant'>Rev A</property>
  <property name='part number'>410-222 / PB 200-222</property>
 </properties>
 <description>Digilent PmodOLED Rev A: a 128x32 monochrome OLED module with an SSD1306-compatible controller, write-only SPI up to 10 MHz, and a 12-pin right-angle Pmod connector. Pins 9 and 10 are active-low panel- and logic-supply controls. The PCB is 45.72 x 20.32 mm. Original SVG artwork generated from Digilent's published manual, schematic, and STEP geometry.</description>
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
  <bus id='gnd'><nodeMember connectorId='connector4'/><nodeMember connectorId='connector10'/></bus>
  <bus id='vcc'><nodeMember connectorId='connector5'/><nodeMember connectorId='connector11'/></bus>
 </buses>
</module>
"""


def write_text(name: str, content: str) -> None:
    (OUT / name).write_text(content, encoding="utf-8", newline="\n")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    write_text(f"part.{STEM}.fzp", fzp())
    write_text(f"svg.breadboard.{STEM}_breadboard.svg", breadboard())
    write_text(f"svg.icon.{STEM}_breadboard.svg", breadboard("icon"))
    write_text(f"svg.schematic.{STEM}_schematic.svg", schematic())
    write_text(f"svg.pcb.{STEM}_pcb.svg", pcb())
    print(f"generated {len(CONNECTORS)} connectors in {OUT}")


if __name__ == "__main__":
    main()
