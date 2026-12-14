# ADSM302 microSD Host Edge Adapter

A project-specific, eight-contact microSD male card edge whose connector names
match the Rev1 microscope-side (`H_*`) boundary contract. Module id
`MicroSDEdgeAdapterModuleID`.

![The part](preview.png)

The breadboard and icon views show the **contact side**, with the contact edge
at the top and the side notch at the left. Contacts run left-to-right as pins
`1` through `8`. The source outline is exactly 11 × 15 mm.

## Pins

All eight Fritzing connectors are `male`. There is only one supply contact and
one ground contact, so no electrical bus is needed inside the part.

| microSD pin | Fritzing connector | Name | Native-SD role | Rev1 connection |
|---:|---|---|---|---|
| 1 | `connector0` | `H_DAT2` | native-SD data lane 2 | boundary `H_DAT2` |
| 2 | `connector1` | `H_DAT3` | native-SD data lane 3 | boundary `H_DAT3`; not mechanical card detect |
| 3 | `connector2` | `H_CMD` | native-SD command | boundary `H_CMD` |
| 4 | `connector3` | `H_VDD` | host SD supply | **sense/reference only**; never local power |
| 5 | `connector4` | `H_CLK` | host-driven clock | boundary `H_CLK` |
| 6 | `connector5` | `H_GND` | signal ground | boundary `H_GND` |
| 7 | `connector6` | `H_DAT0` | native-SD data lane 0 | boundary `H_DAT0` |
| 8 | `connector7` | `H_DAT1` | native-SD data lane 1 | boundary `H_DAT1` |

The part is only a passive edge geometry; it does not add Ioff isolation,
level shifting, series resistance, pull-ups, ESD protection or regulation.
The `H_VDD` name documents the microscope's rail; it does not authorize using
that rail to power the FPGA or ESP32. Powered use requires the separate Rev1
six-line boundary and its completed bench-acceptance gates.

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
- PCB: source-exact bottom-side (`copper0`) contact pads and outline reference,
  drawn like every Fritzing PCB view from the top, looking through the board.
  That is the contact-side drawing flipped top to bottom: the contact edge is
  at the bottom, the notch stays at the left, and pins still run 1 to 8 left
  to right.

The clipped/notched outline is a silkscreen reference. Placing this part does
not cut the host PCB into a microSD-card shape; create that board contour
separately. Card-edge fabrication also depends on board thickness, bevel,
plating and mechanical tolerances, which must be confirmed before ordering.
A card-shaped PCB must also actuate any mechanical card-detect switch in the
socket; that switch is separate from the electrical `H_DAT3` contact.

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
