# Open Task Light Control Board V2

The [Open Task Light](https://github.com/stevenbennett/Open-Task-Light)'s
Control Board (V2 REV2, by Steven Bennett), 48 × 115 mm. Module id
`OpenTaskLightControlBoardV2Rev2ModuleID`.

![The part](preview.png)

It takes 24 V in and has a RECOM R-78K5.0 5 V buck, a RECOM RCD-24-0.70/VREF
700 mA LED driver with analogue dimming, a TS12A4515 switch that keeps the
LED off until the controller takes over, a TMP75 temperature sensor and a
VEML7700 light sensor on I2C, and three capacitive-touch spring contacts on
the underside. An Adafruit QT Py ESP32-S2 plugs into the two 7-way sockets,
with its USB end toward the stem.

## Pins

The connectors are the socket contacts and the two Micro-Lock connectors.
Each socket contact is named for what the board does with it, so another
controller can be wired in the QT Py's place.

| Connector | Name | QT Py pin | What it is |
|---|---|---|---|
| `connector0` | `A0` | A0 | not connected on the board |
| `connector1` | `DIMMER` | A1 | through Schottky D3 to the driver's analogue dimming pin: 0.13 V full on, 2.6 V full off. Needs a DAC (or filtered PWM) |
| `connector2` | `PWRBTN` | A2 | capacitive touch, the POWER spring contact |
| `connector3` | `BTN-` | A3 | capacitive touch, the BTN- spring contact |
| `connector4` | `SDA` | SDA | I2C data, 5.6k pull-up to 3V3 |
| `connector5` | `SCL` | SCL | I2C clock, 5.6k pull-up to 3V3 |
| `connector6` | `BTN+` | TX | capacitive touch, the BTN+ spring contact |
| `connector7` | `5V` | 5V | the board's 5 V through Schottky D1 (about 4.6 V), powers the controller |
| `connector8` | `GND` | GND | ground |
| `connector9` | `3V3` | 3V | the controller's 3.3 V output powers the sensors and pull-ups |
| `connector10` | `MO` | MO | not connected on the board |
| `connector11` | `MI` | MI | not connected on the board |
| `connector12` | `SCK` | SCK | not connected on the board |
| `connector13` | `TOGGLE` | RX | switch input: low (5.6k pull-down, at boot) holds dimming at 5 V, LED off; high hands dimming to `DIMMER` |
| `connector14` | `24V` | | 24 V in (Micro-Lock Plus, right angle), through the PTC fuse |
| `connector15` | `GND` | | 24 V ground |
| `connector16` | `LED+` | | LED anode (Micro-Lock Plus, vertical) |
| `connector17` | `LED-` | | LED cathode |

The two `GND` connectors are bussed.

## Sources

[`tools/otl_control_board.py`](../tools/otl_control_board.py) reads the
board's Eagle source, `Open Task Light/Electronics/Control Board/Source/Control Board.brd`:
the outline, top copper (pads, traces, vias), the top silkscreen and the
pad positions. It also checks every connector against the board's nets.
Component bodies are drawn at their datasheet sizes. The board design is
MIT licensed, © 2022 Steven Bennett.
