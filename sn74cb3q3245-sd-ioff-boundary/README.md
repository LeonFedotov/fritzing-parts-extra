# SN74CB3Q3245 SD Ioff Boundary — Experimental Rev 0

> **EXPERIMENTAL / UNBUILT.** This is a proposed reference-board Fritzing
> part and machine-readable circuit intent. It has not been fabricated or
> tested. It is **not galvanic isolation**, **not a safety barrier**, and **not
> a voltage-level translator**.

![Conceptual breadboard view](preview.png)

This proposed 45 × 30 mm module places a TI SN74CB3Q3245PW partial-power-down
(`Ioff`) bus switch between three microscope/SD-host lines and a local FPGA.
Only `CLK`, `CMD`, and `DAT0` cross the switch. The intended use is a
3.3 V, SPI/one-bit experimental SD boundary; both sides share ground.

The artwork is a module-level Fritzing representation, not fabrication-ready
PCB data. The exact circuit, component placement, net list, BOM and package
pinout are recorded in [`design/reference-board.json`](design/reference-board.json)
and consumed by the deterministic generator.

## Electrical intent

```text
 H_CLK  ───────── A1  U1  B1 ───────── F_CLK
 H_CMD  ───────── A2      B2 ───────── F_CMD
 H_DAT0 ───────── A3      B3 ───────── F_DAT0
                         /OE
                          │ OE_N (R1 pulls HIGH = switch OFF)
 H_VDD ──> Q1 pull-down ──┘
                          └──> Q2 inverter ──> F_SENSE (active HIGH)

 H_GND ═════════════════════════════════ F_GND  (common ground)
 F_3V3 ──> U1 VCC, R1/R3 pull-ups and decoupling
```

- `R1` pulls `OE_N` to local `F_3V3`, so U1 defaults **disabled**.
- When nominal 3.3 V `H_VDD` is present, Q1 pulls `OE_N` low and enables U1.
- Q2 inverts `OE_N`; `F_SENSE` is therefore **active high** and matches the
  main diagram's P1B1 sense polarity.
- `H_VDD` is a high-impedance sense input. It does not power `F_3V3`.
- U1's documented `Ioff` behavior is the reason for this part choice when the
  local supply is off. It does not remove the shared-ground connection.

## Power/state truth table

| `F_3V3` | `H_VDD` | U1 path | `F_SENSE` |
|---|---|---|---|
| off | off | unpowered / Ioff condition | unpowered; do not interpret |
| off | present | unpowered / Ioff condition | unpowered; do not interpret |
| on | off | `/OE` pulled high, disconnected | low |
| on | present | Q1 pulls `/OE` low, connected | high |

Transitions and MOSFET thresholds remain to be verified on hardware.

## Header contract

### J1 — HOST (1x5 2.54 mm through-hole)

| Pin | Fritzing ID | Signal | Definition |
|---|---|---|---|
| 1 | `connector0` | `H_CLK` | Host SD clock; switched through U1 A1-B1 to F_CLK |
| 2 | `connector1` | `H_CMD` | Host SD command; bidirectional, switched through U1 A2-B2 to F_CMD |
| 3 | `connector2` | `H_DAT0` | Host SD data bit 0; bidirectional, switched through U1 A3-B3 to F_DAT0 |
| 4 | `connector3` | `H_VDD` | Host card-supply sense only (nominal 3.3 V); drives Q1 gate and is not a local power input |
| 5 | `connector4` | `H_GND` | Host ground; directly common with F_GND |

### J2 — FPGA (1x6 2.54 mm through-hole)

| Pin | Fritzing ID | Signal | Definition |
|---|---|---|---|
| 1 | `connector5` | `F_CLK` | Local/FPGA SD clock; switched through U1 B1-A1 to H_CLK |
| 2 | `connector6` | `F_CMD` | Local/FPGA SD command; bidirectional, switched through U1 B2-A2 to H_CMD |
| 3 | `connector7` | `F_DAT0` | Local/FPGA SD data bit 0; bidirectional, switched through U1 B3-A3 to H_DAT0 |
| 4 | `connector8` | `F_SENSE` | Active-high, local-3.3-V logic indication that H_VDD is present; intended for the diagram's P1B1 input |
| 5 | `connector9` | `F_3V3` | Local regulated 3.3 V input for U1 and the sense circuitry; never connect directly to H_VDD |
| 6 | `connector10` | `F_GND` | Local ground; directly common with H_GND |

`H_GND` and `F_GND` are the only Fritzing bus and are directly connected.
There is deliberately no bus between `H_VDD` and `F_3V3`.

## U1 channels and package pins

| Path | Host pin | U1 A pin | U1 B pin | FPGA pin |
|---|---|---|---|---|
| clock | `H_CLK` | A1, package pin 2 | B1, package pin 18 | `F_CLK` |
| command | `H_CMD` | A2, package pin 3 | B2, package pin 17 | `F_CMD` |
| data 0 | `H_DAT0` | A3, package pin 4 | B3, package pin 16 | `F_DAT0` |

U1 pin 19 is active-low `/OE`, pin 20 is `VCC`, and pin 10 is `GND`.
Channels 4–8 and package pin 1 (`NC`) are intentionally unconnected.

## Provisional BOM

| Qty | References | Value | Package | Status |
|---|---|---|---|---|
| 1 | U1 | SN74CB3Q3245PW | TSSOP-20 (PW) | provisional |
| 2 | Q1,Q2 | 2N7002 | SOT-23 | provisional; verify VGS threshold across temperature |
| 1 | R1 | 100 kOhm | 0603 | provisional |
| 1 | R2 | 470 kOhm | 0603 | provisional |
| 1 | R3 | 47 kOhm | 0603 | provisional |
| 1 | C1 | 100 nF X7R | 0603 | required at U1 VCC/GND |
| 1 | C2 | 1 uF X7R | 0603 | provisional |
| 1 | J1 | 1x5 2.54 mm pin header | through-hole | provisional |
| 1 | J2 | 1x6 2.54 mm pin header | through-hole | provisional |

## Limitations and bring-up gates

- EXPERIMENTAL / UNBUILT: no PCB assembled, no logic-analyzer capture, and no microscope interoperability test exists yet.
- This board shares ground. It is not galvanic isolation, not a safety barrier, and not a voltage-level translator.
- The intended host and FPGA I/O level is nominally 3.3 V. A 5 V host can damage the FPGA even though U1 itself can switch higher voltages in some supply conditions.
- The 2N7002 host-present threshold, power-up/down timing, and F_SENSE polarity/timing must be measured on hardware over temperature and supply tolerance.
- No ESD/TVS devices, source termination, series damping, or SD pull-ups are included. Add them only after measuring the real interconnect, FPGA I/O bank, and host requirements.
- Only CLK, CMD, and DAT0 are switched. This is an SPI/1-bit research boundary, not a complete 4-bit SD interface.
- The Fritzing breadboard artwork and 45 x 30 mm placement are conceptual. This source is machine-readable circuit intent, not fabrication-ready PCB/Gerber data.

Before connecting a microscope, validate the board first with current-limited
supplies and a replaceable SD host. Check at minimum: no back-power current,
`F_SENSE` polarity, `/OE` default-off behavior, all four power-order cases,
signal levels, ringing and timing at the intended clock rate.

## Sources and regeneration

- TI, [SN74CB3Q3245 8-Bit FET Bus Switch With 2.5-V/3.3-V Low-Voltage Bus
  Switch](https://www.ti.com/lit/ds/symlink/sn74cb3q3245.pdf), including the
  PW/TSSOP-20 pinout and specified partial-power-down `Ioff` behavior.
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
