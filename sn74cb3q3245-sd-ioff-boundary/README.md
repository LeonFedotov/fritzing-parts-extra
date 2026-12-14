# SN74CB3Q3245 SD Ioff Boundary — Experimental Rev 1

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

### J1 — HOST / microSD (1x8 2.54 mm through-hole)

| Pin | Fritzing ID | Signal | Definition |
|---|---|---|---|
| 1 | `connector0` | `H_DAT2` | microSD pin 1 DAT2; U1 A5-B5 |
| 2 | `connector1` | `H_DAT3` | microSD pin 2 DAT3; U1 A6-B6 and host-referenced startup pull-up |
| 3 | `connector2` | `H_CMD` | microSD pin 3 CMD; U1 A2-B2 |
| 4 | `connector3` | `H_VDD` | microSD pin 4; host sense/reference only, never local power |
| 5 | `connector4` | `H_CLK` | microSD pin 5 CLK; U1 A1-B1 |
| 6 | `connector5` | `H_GND` | microSD pin 6 common signal ground |
| 7 | `connector6` | `H_DAT0` | microSD pin 7 DAT0; U1 A3-B3 |
| 8 | `connector7` | `H_DAT1` | microSD pin 8 DAT1; U1 A4-B4 |

### J2 — FPGA / local (1x11 2.54 mm through-hole)

| Pin | Fritzing ID | Signal | Definition |
|---|---|---|---|
| 1 | `connector8` | `F_DAT2` | FPGA SD data lane 2; U1 B5-A5 |
| 2 | `connector9` | `F_DAT3` | FPGA SD data lane 3; U1 B6-A6 |
| 3 | `connector10` | `F_CMD` | FPGA native-SD command; U1 B2-A2 |
| 4 | `connector11` | `F_CLK` | FPGA SD clock input; U1 B1-A1 |
| 5 | `connector12` | `F_DAT0` | FPGA SD data lane 0; U1 B3-A3 |
| 6 | `connector13` | `F_DAT1` | FPGA SD data lane 1; U1 B4-A4 |
| 7 | `connector14` | `F_HOST_ABSENT` | Active-high supervised host-absent output to FPGA |
| 8 | `connector15` | `F_ARM` | Default-low FPGA connection request through commissioning link |
| 9 | `connector16` | `F_PU_OFF` | Active-high optically isolated DAT3 pull-up disconnect request |
| 10 | `connector17` | `F_3V3` | Local regulated 3.3 V; never connect to H_VDD |
| 11 | `connector18` | `F_GND` | Local/common signal ground |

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

| Qty | References | Value | Package | Status |
|---|---|---|---|---|
| 1 | U1 | SN74CB3Q3245PWR | TSSOP-20 (PW) | proposed; six channels used; verify Ioff lot/source |
| 2 | U2,U3 | TLV840CADL28DBVR | SOT-23-5 (DBV) | active/production; measure both rails >=3.10 V before freezing threshold |
| 1 | U4 | VO617A-4X007T | SMD-4 | proposed; qualify CTR and LED current |
| 1 | U5 | TPD6E05U06RVZR | USON-14 (RVZ) | proposed; verify capacitance/layout |
| 5 | Q1,Q2,Q3,Q4,Q6 | BSS138 | SOT-23 | proposed; verify selected-vendor pinout |
| 1 | Q5 | BSS84 | SOT-23 | proposed; verify selected-vendor pinout |
| 1 | R1 | 47 kOhm 1% | 0603 | mandatory U1 /OE default-off pull-up |
| 2 | R2,R3 | 1 MOhm 1% | 0603 | supervisor/gate pulldowns |
| 2 | R4,R5 | 47 kOhm 1% | 0603 | same-domain supervisor output pull-ups |
| 2 | R6,R12 | 100 kOhm 1% | 0603 | default-low FPGA control pulldowns |
| 1 | R7 | 10 kOhm 1% | 0603 | FPGA_ARM current limit |
| 2 | R8,R9 | 47 kOhm 1% | 0603 | HOST_ABSENT local pull-up and DAT3 host pull-up |
| 1 | R10 | 100 kOhm 1% | 0603 | DAT3 pull-up connected by default |
| 1 | R11 | 240 Ohm 1% | 0603 | recalculate against measured rail, worst-case Vf and CTR |
| 3 | C1,C3,C4 | 100 nF X7R | 0603 | local and supervisor bypass |
| 1 | C2 | 1 uF X7R | 0603 | local bulk bypass |
| 1 | JP1 | 2-pin shunt, default open | 2.54 mm THT | mandatory commissioning break |
| 1 | SW1 | normally-open KILL | THT switch | mandatory reachable hardware kill |
| 1 | J1 | 1x8 2.54 mm pin header | through-hole | conceptual module header |
| 1 | J2 | 1x11 2.54 mm pin header | through-hole | conceptual module header |

## Limitations and bring-up gates

- EXPERIMENTAL / UNBUILT: no PCB, Gerbers, assembly, leakage measurement, logic-analyzer capture, or microscope interoperability test exists.
- The Fritzing PCB view shows header geometry only and is explicitly not a routed or fabrication-ready board.
- This common-ground module is not galvanic isolation, not a safety barrier, and not a voltage-level translator.
- The intended host and FPGA I/O levels are nominally 3.3 V; measure both rails before selecting supervisors or applying power.
- TLV840CADL28DBVR requires both steady rails to remain above 3.10 V with margin; otherwise reselect and review rather than bypassing supervision.
- The 240-Ohm optocoupler LED resistor is provisional until worst-case LED Vf, CTR, maximum current and dissipation are qualified.
- The FPGA must asynchronously mask every CMD/DAT output and reset protocol state on F_HOST_ABSENT, fault, reset or disarm; hardware /OE gating remains independent.
- All six signals, four asymmetric power states, slow ramps, stopped-clock loss, DAT3 pull-up control and 24-MHz signal integrity require sacrificial-host bench validation before a microscope.
- Mechanical socket card detect is separate from DAT3 and must be actuated by the physical card-shaped plug.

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
