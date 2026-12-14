# ESP32 DevKit V1 — 30-pin DOIT layout

An original, functional Fritzing vector for the common 30-pin ESP32 DevKit V1
layout. Module id: `studio_microscope_esp32_devkit_v1_30pin`.

![The part](preview.png)

The USB connector is at the bottom and the module antenna at the top. The two
physical ground pins have distinct names so sketches can select them without
ambiguity: `GND_3V3` is beside `3V3`, and `GND_VIN` is beside `VIN`. They
share a `gnd` bus, as on the board, so wiring either one grounds both.

## Connector IDs

| IDs | Left header, top to bottom | IDs | Right header, top to bottom |
|---|---|---|---|
| 15–29 | EN, VP, VN, D34, D35, D32, D33, D25, D26, D27, D14, D12, D13, GND_VIN, VIN | 14–0 | D23, D22, TX0, RX0, D21, D19, D18, D5, TX2, RX2, D4, D2, D15, GND_3V3, 3V3 |

The PCB view is a diagrammatic carrier-board footprint for the two 15-pin,
2.54-mm headers, whose rows are 25.4 mm (1.0 in) apart. DevKit clone
dimensions, USB connector shapes, regulators, and USB/VIN power paths vary;
verify the actual board before fabrication or back-powering it.

## Rebuilding

```sh
python3 tools/esp32_devkit_v1.py
scripts/pack.sh
```

The generator writes all four Fritzing views from deterministic primitives.

## Sources and license

- [Zephyr's DOIT ESP32 DevKit V1 board documentation and pin map](https://docs.zephyrproject.org/latest/boards/others/doit_esp32_devkit_v1/doc/index.html)
- [DOIT schematic referenced by Zephyr](https://embedded-systems-design.github.io/overview-of-the-esp32-devkit-doit-v1/SchematicsforESP32.pdf)
- [Espressif ESP-WROOM-32 module dimensions and ESP32 pin functions](https://www.espressif.com/sites/default/files/documentation/esp32-wroom-32_datasheet_en.pdf)

The SVG artwork and generator are original and do not copy or trace a
third-party Fritzing part. They are licensed under the repository's
[CC BY-SA 4.0](../LICENSE) license. Product names and trademarks belong to
their owners.
