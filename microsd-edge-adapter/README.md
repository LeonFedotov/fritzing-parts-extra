# microSD Card Edge Adapter

A general-purpose, eight-contact microSD male card edge. Module id
`MicroSDEdgeAdapterModuleID`.

![The part](preview.png)

The breadboard and icon views show the **contact side**, with the contact edge
at the top and the side notch at the left. Contacts run left-to-right as pins
`1` through `8`. The source outline is exactly 11 × 15 mm.

## Pins

All eight Fritzing connectors are `male`. There is only one supply contact and
one ground contact, so no electrical bus is needed inside the part.

| microSD pin | Fritzing connector | Name | SD mode | SPI mode |
|---:|---|---|---|---|
| 1 | `connector0` | `DAT2` | data 2 | unused |
| 2 | `connector1` | `DAT3/CD` | data 3 / card detect | CS |
| 3 | `connector2` | `CMD` | command | MOSI / DI |
| 4 | `connector3` | `VDD` | supply, normally 2.7–3.6 V | supply, normally 2.7–3.6 V |
| 5 | `connector4` | `CLK` | clock | SCLK |
| 6 | `connector5` | `VSS` | ground | ground |
| 7 | `connector6` | `DAT0` | data 0 | MISO / DO |
| 8 | `connector7` | `DAT1` | data 1 | unused |

The part is only a passive edge geometry; it does not add level shifting,
series resistance, pull-ups, ESD protection or power regulation. Ordinary
microSD cards are not 5 V logic devices.

## Source-exact geometry

The contacts are 0.85 mm wide. Pins 4 (`VDD`) and 6 (`VSS`) are 3.75 mm long
and begin closer to the contact edge; the other six contacts are 3.25 mm long.

| Pin | Contact centre from upper-left bounding box, mm | Size, mm |
|---:|---:|---:|
| 1 | 2.30, 2.30 | 0.85 × 3.25 |
| 2 | 3.40, 2.30 | 0.85 × 3.25 |
| 3 | 4.50, 2.30 | 0.85 × 3.25 |
| 4 | 5.60, 2.10 | 0.85 × 3.75 |
| 5 | 6.70, 2.30 | 0.85 × 3.25 |
| 6 | 7.80, 2.10 | 0.85 × 3.75 |
| 7 | 8.90, 2.30 | 0.85 × 3.25 |
| 8 | 10.00, 2.30 | 0.85 × 3.25 |

## Views and fabrication note

- Breadboard and icon: illustrated contact side with numbered gold fingers.
- Schematic: pins 1–8 in physical order.
- PCB: source-exact bottom-side (`copper0`) contact pads and outline reference.

The clipped/notched outline is a silkscreen reference. Placing this part does
not cut the host PCB into a microSD-card shape; create that board contour
separately. Card-edge fabrication also depends on board thickness, bevel,
plating and mechanical tolerances, which must be confirmed before ordering.
A card-shaped PCB must also actuate any mechanical card-detect switch in the
socket; that switch is separate from the electrical `DAT3/CD` contact.

## Rebuilding from the source

[`tools/microsd_edge_adapter.py`](../tools/microsd_edge_adapter.py) reads the
male `MICRO-SDCARD` package and device mapping from SparkFun's Eagle files. It
verifies the pinned board SHA-256, 11 × 15 mm outline, bottom-layer contacts,
pin mapping, left-to-right order, and the longer VDD/VSS contacts before
writing the FZP and four SVG views.

```sh
git clone https://github.com/sparkfun/MicroSD_Sniffer.git
git -C MicroSD_Sniffer checkout cb837970e6bd69acb9d3e0466fef1f0d04ab7078
python3 tools/microsd_edge_adapter.py MicroSD_Sniffer
```

## Source and license

Geometry and electrical names are adapted from SparkFun Electronics'
[microSD Sniffer at commit
`cb837970e6bd69acb9d3e0466fef1f0d04ab7078`](https://github.com/sparkfun/MicroSD_Sniffer/tree/cb837970e6bd69acb9d3e0466fef1f0d04ab7078),
whose hardware is licensed under
[Creative Commons Attribution-ShareAlike 4.0
International](https://creativecommons.org/licenses/by-sa/4.0/). This adapted
part is distributed under the repository's same CC BY-SA 4.0 license.
