# fritzing-parts-extra

[Fritzing](https://fritzing.org) parts for boards that no parts library has,
drawn from their makers' published design files (gerbers, DXF outlines,
dimensioned drawings, schematics, datasheets) rather than traced by eye. The
experimental boundary below is generated from its checked-in machine-readable
Rev-1 reference design. Each part has breadboard, schematic and PCB views.

| Part | Module id | |
|---|---|---|
| [RedBear BLE Nano v1.5](redbear-ble-nano-v1.5) | `RedBearBLENanoV1_5ModuleID` | <img src="redbear-ble-nano-v1.5/preview.png" width="120"> |
| [Hardkernel ODROID-SHOW2](odroid-show2) | `HardkernelOdroidShow2ModuleID` | <img src="odroid-show2/preview.png" width="240"> |
| [Open Task Light Control Board V2](otl-control-board) | `OpenTaskLightControlBoardV2Rev2ModuleID` | <img src="otl-control-board/preview.png" width="100"> |
| [ESP32 DevKit V1 — 30-pin DOIT layout](esp32-devkit-v1) | `studio_microscope_esp32_devkit_v1_30pin` | <img src="esp32-devkit-v1/preview.png" width="100"> |
| [1BitSquared iCEBreaker v1.0e](icebreaker-v1.0e) | `1BitSquaredICEBreakerV1_0eModuleID` | <img src="icebreaker-v1.0e/preview.png" width="220"> |
| [Digilent PmodOLED Rev A](pmodoled-reva) | `DigilentPmodOLEDRevA410222ModuleID` | <img src="pmodoled-reva/preview.png" width="180"> |
| [ADSM302 microSD Host Edge Adapter](microsd-edge-adapter) | `MicroSDEdgeAdapterModuleID` | <img src="microsd-edge-adapter/preview.png" width="90"> |
| [SN74CB3Q3245 six-line SD Ioff Boundary — experimental, unbuilt Rev 1](sn74cb3q3245-sd-ioff-boundary) | `SN74CB3Q3245SDIoffBoundaryExperimentalRev1ModuleID` | <img src="sn74cb3q3245-sd-ioff-boundary/preview.png" width="180"> |

## Using them

**In the Fritzing app:** download a part's `.fzpz` from the
[releases](https://github.com/LeonFedotov/fritzing-parts-extra/releases) and
open it (File › Open); Fritzing adds it to the *Mine* bin. Or build them
yourself with `scripts/pack.sh` (into `dist/`).

**With [fritzing-render](https://github.com/LeonFedotov/fritzing-render):**
this repository is its `libraries/fritzing-parts-extra` submodule, so the parts are in its CLI, MCP
server and Docker image. Elsewhere, add this folder to `FRITZING_PARTS`.

Each folder is an unpacked `.fzpz`: `part.<name>.fzp` beside its
`svg.<view>.<name>.svg` drawings, plus a README with the pinout and sources.

## How they're made

The generators in [`tools/`](tools) write each part from its sources, so a
part can be checked against them and rebuilt:

```sh
python3 -m venv .venv && .venv/bin/pip install gerbonara
.venv/bin/python tools/redbear_ble_nano_v1_5.py ~/code/nRF5x   # a redbear/nRF5x checkout
python3 tools/odroid_show2.py                                  # measurements are in the script
python3 tools/otl_control_board.py ~/code/Open-Task-Light       # an Open-Task-Light checkout
python3 tools/esp32_devkit_v1.py                                # published pinout and dimensions are in the script
python3 tools/icebreaker_v1_0e.py ~/code/icebreaker              # pinned official v1.0e checkout
python3 tools/pmodoled_reva.py                                   # published dimensions are in the script
python3 tools/microsd_edge_adapter.py ~/code/MicroSD_Sniffer     # pinned SparkFun checkout
python3 tools/sn74cb3q3245_sd_ioff_boundary.py                   # experimental Rev-1 design JSON is in the part folder
```

## Licence

[CC BY-SA 4.0](LICENSE). Product names, logos and trademarks belong to their
owners; the parts only depict the boards.
