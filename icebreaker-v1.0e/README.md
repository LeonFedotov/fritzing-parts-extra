# 1BitSquared iCEBreaker v1.0e

The [1BitSquared iCEBreaker](https://codeberg.org/icebreaker-fpga/icebreaker)
v1.0e factory panel: the iCE40UP5K development board, its snap-off PMOD
section, and the two independent WS2812 and SAO/I²C "ear" boards. Module id
`1BitSquaredICEBreakerV1_0eModuleID`.

![The Fritzing part](preview.png)

The part has 97 wireable terminals. It includes every through-hole
header/socket contact and the five accessible test/solder pads. The onboard
Micro-USB connector remains visible but its tiny SMD contacts are not Fritzing
jumper-wire terminals; the configuration solder jumpers are also intentionally
not exposed.

## FPGA and main-board connectors

All PMOD signal paths pass through 33 Ω arrays before the FPGA.

| Connector | Pin | Name / FPGA package pin |
|---|---:|---|
| J21 PMOD1A | 1, 2, 3, 4 | `P1A1` / 4 `IOB_8A`; `P1A2` / 2 `IOB_6A`; `P1A3` / 47 `IOB_2A`; `P1A4` / 45 `IOB_5B` |
| | 5, 6 | GND, 3V3 |
| | 7, 8, 9, 10 | `P1A7` / 3 `IOB_9B`; `P1A8` / 48 `IOB_4A`; `P1A9` / 46 `IOB_0A`; `P1A10` / 44 `IOB_3B_G6` |
| | 11, 12 | GND, 3V3 |
| J22 PMOD1B | 1, 2, 3, 4 | `P1B1` / 43 `IOT_49A`; `P1B2` / 38 `IOT_50B`; `P1B3` / 34 `IOT_44B`; `P1B4` / 31 `IOT_42B` |
| | 5, 6 | GND, 3V3 |
| | 7, 8, 9, 10 | `P1B7` / 42 `IOT_51A`; `P1B8` / 36 `IOT_48B`; `P1B9` / 32 `IOT_43A`; `P1B10` / 28 `IOT_41A` |
| | 11, 12 | GND, 3V3 |
| J23 PMOD2 | 1, 2, 3, 4 | `P2_1` / 27 `IOT_38B`; `P2_2` / 25 `IOT_36B`; `P2_3` / 21 `IOB_23B`; `P2_4` / 19 `IOB_29B` |
| | 5, 6 | GND, 3V3 |
| | 7, 8, 9, 10 | `P2_7` / 26 `IOT_39A`; `P2_8` / 23 `IOT_37A`; `P2_9` / 20 `IOB_25B_G3`; `P2_10` / 18 `IOB_31B` |
| | 11, 12 | GND, 3V3 |
| J24 snap-off PMOD | 1–12 | Pin-for-pin counterparts of J23 while the factory panel is intact |

J23 and J24 are bussed in the Fritzing part because that is the connectivity
of the unbroken factory panel. **Snapping off the PMOD section physically
severs every J23↔J24 connection.** Model a detached section as separate wiring,
not as this single panel part.

| Connector | Pinout |
|---|---|
| J20 QSPI/flash debug | 1 `FLASH_CS`; 2 `FLASH_SCK`; 3 `FLASH_IO0`; 4 `FLASH_IO1`; 5 `FLASH_IO2`; 6 `FLASH_IO3`; 7 GND |
| J25 RGB/power | 1 `RGB1`; 2 `RGB0`; 3 1V2; 4 `RGB2`; 5/6 GND; 7 5V; 8 3V3 |
| J26 5V AUX | 1 5V; 2 GND |
| J27 5V AUX | 1 5V; 2 GND |
| J28 CRESET | 1 `CRESET`; 2 GND |

## Independent ear boards

The two ears have their own local rails. They are not connected to the main
board's 5V, 3V3, or GND buses.

| Connector | Pinout |
|---|---|
| J31 optional WS2812-ear socket | 1 `ET_OD1_NC`; 2 `ET_OD0`; 3 `ET_1V2_NC`; 4 `ET_OD2_NC`; 5/6 `ET_GND`; 7 `ET_5V`; 8 `ET_3V3` |
| J32 WS2812 | 1 `ET_GND`; 2 `ET_O0`; 3 `ET_5V` |
| J33 optional SAO/I²C-ear socket | 1 `EB_OD1`; 2 `EB_OD0`; 3 `EB_1V2_NC`; 4 `EB_OD2_NC`; 5/6 `EB_GND`; 7 `EB_5V_NC`; 8 `EB_3V3` |
| J34 SAO/I²C | 1 `EB_3V3`; 2 `EB_OD0`; 3 `EB_GND`; 4 `EB_OD1` |

The `_NC` names are intentional. Those optional header holes have labels in
the schematic, but no assigned copper net on the exact v1.0e PCB. Also,
J31.2 `ET_OD0` and J32.2 `ET_O0` are opposite sides of a BSS138 level shifter,
so they are not bussed.

## Test and solder pads

| Pad | Net | Note |
|---|---|---|
| P2 | 5V | USB 5 V |
| P3 | `USB_D-` | USB D− |
| P4 | `USB_D+` | USB D+ |
| P5 | GND | USB ground |
| P6 | `RAM_CS/LEDG` | Silkscreen/value says `RAM_CS`; the actual PCB net is active-low `LEDG`, directly connected to FPGA pin 37 `IOT_45A_G1` |

The Micro-USB shield is a distinct `/shield` net in the source, not a hidden
ground connection.

## Buses

The FZP has explicit buses for the main-board GND, 3V3, and 5V rails; the eight
PMOD2 signal pairs between J23 and J24; the WS2812 ear's GND and 5V rails; and
the SAO/I²C ear's OD0, OD1, GND, and 3V3 nets. No connector belongs to more than
one bus, and no ear rail is merged with a main-board rail.

## Sources and rebuild

[`tools/icebreaker_v1_0e.py`](../tools/icebreaker_v1_0e.py) reads pad centres,
pad nets, drilled holes, and every Edge.Cuts primitive from the official KiCad
board and refuses to run unless both the Git commit and PCB hash match:

```sh
git clone https://codeberg.org/icebreaker-fpga/icebreaker.git
git -C icebreaker checkout 7ac3d6c14d49333f3d588c4c2785ff4d2ee8614a
python3 tools/icebreaker_v1_0e.py ./icebreaker
```

`source.icebreaker_v1_0e_top.png` is the pinned orthographic KiCad top render
used by the breadboard and icon views (SHA-256
`e46336116e766a67ad0086041ee589056f95834dff34cc9dc013a45185187065`).
The schematic pin mapping was cross-checked against the v1.0e schematic and
generated netlist. The upstream PCB title block still says `V1.0d`; the
directory, schematic, schematic PDF, and board silkscreen identify v1.0e.

The upstream hardware is © 2019 Piotr Esden-Tempski / 1BitSquared and is
licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
This derived Fritzing artwork and metadata use the repository's same CC BY-SA
4.0 licence. Product names, logos, and trademarks remain their owners'.
