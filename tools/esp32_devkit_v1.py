#!/usr/bin/env python3
"""Generate an original Fritzing part for a 30-pin ESP32 DevKit V1.

Pin names/order follow the common DOIT layout documented by Zephyr and the
published DOIT schematic.  The ESP-WROOM-32 proportions use Espressif's
datasheet.  All SVG paths are original and deterministic; this script neither
contains nor transforms third-party Fritzing artwork.

SPDX-License-Identifier: CC-BY-SA-4.0
"""

from pathlib import Path
from xml.sax.saxutils import escape


OUT = Path(__file__).resolve().parent.parent / "esp32-devkit-v1"
STEM = "esp32_devkit_v1"
MODULE_ID = "studio_microscope_esp32_devkit_v1_30pin"

# Connector IDs intentionally match the common 30-pin DOIT Fritzing ordering.
CONNECTORS = (
    ("3V3", "3.3-V rail, right header beside GND"),
    ("GND_3V3", "Ground, right header beside 3V3"),
    ("D15", "GPIO15; ADC2_CH3; touch 3; strapping pin"),
    ("D2", "GPIO2; ADC2_CH2; touch 2; strapping pin"),
    ("D4", "GPIO4; ADC2_CH0; touch 0; strapping pin"),
    ("RX2", "GPIO16; UART2 RX"),
    ("TX2", "GPIO17; UART2 TX"),
    ("D5", "GPIO5; VSPI CS; strapping pin"),
    ("D18", "GPIO18; VSPI clock"),
    ("D19", "GPIO19; VSPI MISO"),
    ("D21", "GPIO21; I2C SDA"),
    ("RX0", "GPIO3; UART0 RX"),
    ("TX0", "GPIO1; UART0 TX"),
    ("D22", "GPIO22; I2C SCL"),
    ("D23", "GPIO23; VSPI MOSI"),
    ("EN", "Chip enable / active-low reset"),
    ("VP", "GPIO36; ADC1_CH0; input only"),
    ("VN", "GPIO39; ADC1_CH3; input only"),
    ("D34", "GPIO34; ADC1_CH6; input only"),
    ("D35", "GPIO35; ADC1_CH7; input only"),
    ("D32", "GPIO32; ADC1_CH4; touch 9"),
    ("D33", "GPIO33; ADC1_CH5; touch 8"),
    ("D25", "GPIO25; ADC2_CH8; DAC1"),
    ("D26", "GPIO26; ADC2_CH9; DAC2"),
    ("D27", "GPIO27; ADC2_CH7; touch 7"),
    ("D14", "GPIO14; ADC2_CH6; touch 6"),
    ("D12", "GPIO12; ADC2_CH5; touch 5; strapping pin"),
    ("D13", "GPIO13; ADC2_CH4; touch 4"),
    ("GND_VIN", "Ground, left header beside VIN"),
    ("VIN", "5-V input rail; verify the individual board's USB/VIN power path"),
)

# Breadboard order with USB down and antenna up.
RIGHT = (14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0)
LEFT = tuple(range(15, 30))
FONT = "font-family='Droid Sans,DejaVu Sans,sans-serif'"
MONO = "font-family='OCRA,DejaVu Sans Mono,monospace'"


def breadboard(group_id: str = "breadboard") -> str:
    pins: list[str] = []
    labels: list[str] = []
    for row, index in enumerate(LEFT):
        y = 24 + row * 10
        pins.append(
            f"<circle id='connector{index}pin' cx='5' cy='{y}' r='3.2' "
            "fill='#d2aa43' stroke='#74591c' stroke-width='1'/>"
            f"<circle cx='5' cy='{y}' r='1.25' fill='#303438'/>"
        )
        labels.append(
            f"<text x='10' y='{y + 1.5}' fill='#edf2f4' {FONT} "
            f"font-size='3.7'>{escape(CONNECTORS[index][0])}</text>"
        )
    for row, index in enumerate(RIGHT):
        y = 24 + row * 10
        pins.append(
            f"<circle id='connector{index}pin' cx='105' cy='{y}' r='3.2' "
            "fill='#d2aa43' stroke='#74591c' stroke-width='1'/>"
            f"<circle cx='105' cy='{y}' r='1.25' fill='#303438'/>"
        )
        labels.append(
            f"<text x='100' y='{y + 1.5}' fill='#edf2f4' {FONT} "
            f"font-size='3.7' text-anchor='end'>{escape(CONNECTORS[index][0])}</text>"
        )

    module_pads = "".join(
        f"<rect x='{27 + i * 4.05:.2f}' y='92' width='2.2' height='5'/>"
        for i in range(14)
    )
    return f"""<?xml version='1.0' encoding='UTF-8'?>
<!-- Original functional artwork generated from published pinout and dimensions. -->
<svg xmlns='http://www.w3.org/2000/svg' width='1.1in' height='2.08in' viewBox='0 0 110 208'>
 <g id='{group_id}'>
  <rect x='4' y='2' width='102' height='202' rx='4' fill='#303438' stroke='#171a1d' stroke-width='2'/>
  <rect x='25' y='7' width='60' height='87' rx='2' fill='#9aa0a4' stroke='#d7dcdf' stroke-width='1.2'/>
  <rect x='28' y='10' width='54' height='24' fill='#202428'/>
  <path d='M32 30v-5h6v-6h7v6h7v-6h7v6h7v-6h7v11' fill='none' stroke='#d7dcdf' stroke-width='2'/>
  <rect x='29' y='37' width='52' height='53' rx='1.5' fill='#b9bec1' stroke='#737a7f'/>
  <text x='55' y='59' fill='#363b3e' {FONT} font-size='5' text-anchor='middle'>ESP-WROOM-32</text>
  <text x='55' y='67' fill='#4b5155' {FONT} font-size='3.4' text-anchor='middle'>2.4 GHz Wi-Fi + BLE</text>
  <g fill='#7c858a'>{module_pads}</g>
  <rect x='37' y='111' width='36' height='11' rx='1.5' fill='#202428' stroke='#0e1113'/>
  <text x='55' y='118' fill='#d9dee1' {FONT} font-size='3.5' text-anchor='middle'>USB-UART</text>
  <rect x='47' y='132' width='16' height='16' rx='1.5' fill='#171a1d'/>
  <circle cx='55' cy='140' r='2' fill='#42494d'/>
  <text x='55' y='158' fill='#cfd5d8' {FONT} font-size='4.2' text-anchor='middle'>ESP32 DevKit V1</text>
  <text x='55' y='164' fill='#98a2a8' {FONT} font-size='3.2' text-anchor='middle'>30-pin DOIT layout</text>
  <rect x='14' y='174' width='15' height='10' rx='1.5' fill='#24292c' stroke='#737b80'/>
  <rect x='81' y='174' width='15' height='10' rx='1.5' fill='#24292c' stroke='#737b80'/>
  <circle cx='21.5' cy='179' r='2.5' fill='#c7cbcd'/><circle cx='88.5' cy='179' r='2.5' fill='#c7cbcd'/>
  <text x='21.5' y='171' fill='#dce1e3' {FONT} font-size='3' text-anchor='middle'>EN</text>
  <text x='88.5' y='171' fill='#dce1e3' {FONT} font-size='3' text-anchor='middle'>BOOT</text>
  <rect x='39' y='183' width='32' height='25' rx='2' fill='#aeb4b7' stroke='#e2e5e7' stroke-width='1.2'/>
  <rect x='43' y='187' width='24' height='18' rx='1' fill='#555d62'/>
  <rect x='46' y='190' width='4' height='10' fill='#1b1e20'/><rect x='60' y='190' width='4' height='10' fill='#1b1e20'/>
  {''.join(pins)}
  {''.join(labels)}
 </g>
</svg>
"""


def schematic() -> str:
    lines = [
        "<?xml version='1.0' encoding='UTF-8'?>",
        "<svg xmlns='http://www.w3.org/2000/svg' width='2.1in' height='1.7in' viewBox='0 0 210 170'>",
        "<g id='schematic'>",
        "<rect x='20' y='5' width='170' height='160' fill='#fff' stroke='#303030' stroke-width='1'/>",
        f"<text x='105' y='76' {FONT} font-size='10' fill='#222' text-anchor='middle'>ESP32 DevKit V1</text>",
        f"<text x='105' y='89' {MONO} font-size='6' fill='#555' text-anchor='middle'>30-pin DOIT layout</text>",
    ]
    for row, index in enumerate(LEFT):
        y = 12 + row * 10
        name = escape(CONNECTORS[index][0])
        lines.extend((
            f"<line id='connector{index}pin' x1='0' y1='{y}' x2='20' y2='{y}' stroke='#555'/>",
            f"<rect id='connector{index}terminal' x='0' y='{y - 0.5}' width='1' height='1' fill='none'/>",
            f"<text x='24' y='{y + 2}' {MONO} font-size='5.5' fill='#222'>{name}</text>",
        ))
    for row, index in enumerate(RIGHT):
        y = 12 + row * 10
        name = escape(CONNECTORS[index][0])
        lines.extend((
            f"<line id='connector{index}pin' x1='190' y1='{y}' x2='210' y2='{y}' stroke='#555'/>",
            f"<rect id='connector{index}terminal' x='209' y='{y - 0.5}' width='1' height='1' fill='none'/>",
            f"<text x='186' y='{y + 2}' {MONO} font-size='5.5' fill='#222' text-anchor='end'>{name}</text>",
        ))
    lines.extend(("</g>", "</svg>", ""))
    return "\n".join(lines)


def pcb() -> str:
    # Diagrammatic carrier-board footprint: two 15-pin, 2.54-mm headers whose
    # rows are 25.4 mm (1.0 in) apart, centred on the 27.94-mm board.
    pads: list[str] = []
    for row, index in enumerate(LEFT):
        y = 6.096 + row * 2.54
        pads.append(
            f"<circle id='connector{index}pad' cx='1.270' cy='{y:.3f}' r='1.016' "
            "fill='none' stroke='#f7bd13' stroke-width='0.508'/>"
        )
    for row, index in enumerate(RIGHT):
        y = 6.096 + row * 2.54
        pads.append(
            f"<circle id='connector{index}pad' cx='26.670' cy='{y:.3f}' r='1.016' "
            "fill='none' stroke='#f7bd13' stroke-width='0.508'/>"
        )
    return f"""<?xml version='1.0' encoding='UTF-8'?>
<svg xmlns='http://www.w3.org/2000/svg' width='1.1in' height='2.08in' viewBox='0 0 27.94 52.832'>
 <g id='silkscreen' fill='none' stroke='#fff' stroke-width='0.254'>
  <rect x='0.127' y='0.127' width='27.686' height='52.578' rx='1'/>
  <path d='M10.16 50.8h7.62'/>
 </g>
 <g id='copper1'>{''.join(pads)}</g>
 <g id='copper0'>{''.join(pads)}</g>
</svg>
"""


def fzp() -> str:
    connectors: list[str] = []
    for index, (name, description) in enumerate(CONNECTORS):
        connectors.append(f"""  <connector id='connector{index}' name='{escape(name)}' type='male'>
   <description>{escape(description)}</description>
   <views>
    <breadboardView><p layer='breadboard' svgId='connector{index}pin'/></breadboardView>
    <schematicView><p layer='schematic' svgId='connector{index}pin' terminalId='connector{index}terminal'/></schematicView>
    <pcbView><p layer='copper0' svgId='connector{index}pad'/><p layer='copper1' svgId='connector{index}pad'/></pcbView>
   </views>
  </connector>""")
    return f"""<?xml version='1.0' encoding='UTF-8'?>
<module fritzingVersion='1.0.4' moduleId='{MODULE_ID}'>
 <version>1</version><date>2026-12-14</date>
 <author>fritzing-parts-extra contributors</author>
 <title>ESP32 DevKit V1 (30-pin DOIT layout)</title><label>ESP32 DevKit V1</label>
 <url>https://docs.zephyrproject.org/latest/boards/others/doit_esp32_devkit_v1/doc/index.html</url>
 <description>Original CC BY-SA 4.0 functional vector for the common 30-pin DOIT ESP32 DevKit V1 layout. Pin names follow published documentation; component placement is illustrative.</description>
 <tags><tag>ESP32</tag><tag>DevKit</tag><tag>DOIT</tag><tag>Wi-Fi</tag><tag>Bluetooth</tag></tags>
 <properties><property name='family'>ESP32 development board</property><property name='variant'>30-pin DOIT layout</property><property name='license'>CC BY-SA 4.0</property></properties>
 <views>
  <iconView><layers image='icon/{STEM}_breadboard.svg'><layer layerId='icon'/></layers></iconView>
  <breadboardView><layers image='breadboard/{STEM}_breadboard.svg'><layer layerId='breadboard'/></layers></breadboardView>
  <schematicView><layers image='schematic/{STEM}_schematic.svg'><layer layerId='schematic'/></layers></schematicView>
  <pcbView><layers image='pcb/{STEM}_pcb.svg'><layer layerId='copper0'/><layer layerId='silkscreen'/><layer layerId='copper1'/></layers></pcbView>
 </views>
 <connectors>
{chr(10).join(connectors)}
 </connectors>
 <buses>
  <bus id='gnd'><nodeMember connectorId='connector1'/><nodeMember connectorId='connector28'/></bus>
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
