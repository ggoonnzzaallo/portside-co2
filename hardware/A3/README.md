# Portside A3 · Shorter USB-C CO₂ prototype

**Engineering study. Hold fabrication.** A3 removes two drill overlaps found in [A2](../A2/README.md), keeps the same 23 top-side placements and moves the SCD40 1.35 mm toward the host. No supplier review, firmware flash or measurements on real hardware yet.

[KiCad 10](Portside-A3.kicad_pro) · [Schematic](Portside-A3.kicad_sch) · [Board](Portside-A3.kicad_pcb) · [BOM](BOM.csv) · [Draft CPL](CPL.csv) · [Firmware](firmware/portside.h) · [Heat comparison](test/control.csv)

![A3 with approximate plug and sensor envelopes](Board.png)

## Size and cost

| Nominal dimension | A2 | A3 |
|---|---:|---:|
| PCB | 34.1 × 12.8 × 0.8 mm | 32.4 × 12.8 × 0.8 mm |
| Bare reach from computer | 38.85 mm | 37.15 mm |
| Reach with guard | 39.95 mm | 38.25 mm |
| At 100, budget per assembled board | $18.81 | $18.81 |

A3 rotates R5–7, moves the LED row, brings the sensor-side routing in and trims the far edge. Area falls by 5%. The 11.25 mm overhang and 6.5 mm insertion are estimates. The [dry-fit guard](guard/guard.py) measures 34.6 × 15 × 11.1 mm with the halves together. Both halves generated as closed meshes. Check the light baffle, venting, adhesive compatibility, retention, side loads, neighbor cables and case opening on actual devices. A bare board leaves the membrane and live pads exposed.

The [budget](cost.csv) scales the area-dependent portion of A2's estimate. JLCPCB still needs to quote the real panel, fixture, material availability and assembly attrition. At 98% yield, $1 for the guard, programming and test would bring a good unit to roughly $20.21 before shipping, duties, tax or retail packaging. Shrinking just the board saves about half a cent. A [3 mm QFN controller](https://jlcpcb.com/partdetail/WCH_Jiangsu_Qin_Heng-CH32X035F8U6/C42442062) could save more length but requires new routing, pin mapping, assembly checks and a quote.

## Heat

A 2.62 mm gap interrupts the inner ground pour. A 0.55 mm ground trace bridges it near the slow I²C lines. FR-4 remains intact to resist bending. USB data stays on the host side over ground. U4 isolates sensor power from the MCU and LEDs. The 30 s measurement mode cuts the SCD40's typical 3.3 V current from 15 to 3.2 mA. It still needs peak current capacity.

| 0.125 mm grid, LED at 2.5 mA | Idle sensor | Loaded sensor | Change |
|---|---:|---:|---:|
| A2, 30 s | 25.33 °C | 27.84 °C | 2.51 °C |
| A3, 30 s, continuous ground | 26.28 °C | 29.90 °C | 3.62 °C |
| A3, 30 s, bridge | 25.34 °C | 27.80 °C | 2.46 °C |
| A3, 5 s, bridge | 30.59 °C | 33.06 °C | 2.46 °C |

The [counterfactual](test/control.py) replaces the two copper zones with one, refills it with KiCad, checks errors and solves the same loads. This preserves via clearances. The bridge reduces the modeled change by 32% relative to the continuous plane. The A2 to A3 difference is below useful model resolution. A 0.5 mA LED instead of 2.5 mA saves another estimated 0.27 °C. Verify brightness and current before deciding.

These bare-board results assume 22 °C room air, 26 to 40 °C connector shell, 10 mA MCU, local air warming of 5% of the connector rise, 25 mW/K connector coupling and an effective surface coefficient of 11 W/m²K. See [sensitivity](test/sensitivity.csv) and [transient](test/cycle.csv). The simple plane row in sensitivity.csv fills the gap numerically. Use control.csv for the KiCad-refilled comparison. No case flow, user breath plume or ppm-vs-temperature curve is modeled. Do not convert these results into a CO₂ correction. The sensor temperature-offset register affects reported T/RH, not CO₂.

From this directory, run `python3 test/thermal.py`, `mkdir -p /tmp/portside-a3-fields`, `PORTSIDE_MAPS=/tmp/portside-a3-fields python3 test/control.py` and `python3 test/heatmap.py /tmp/portside-a3-fields /tmp/a3.png`. Requires kicad-cli, rsvg-convert, NumPy, SciPy, Pillow and Matplotlib. Set KICAD_CLI if necessary.

## Assembly review

| Item | Result and release action |
|---|---|
| Layout and schematic | KiCad 10 reported zero DRC, ERC, connectivity or parity issues with the saved rules. Gerber, drill, placement and paste exports succeeded. BOM and CPL agree on the 23 placements and 16 part IDs. |
| Drill openings | In A2 one ground drill falls in J1's shield land and SWDIO clips U1 pin 8. A3 reuses a different ground via and moves the programming via. All 38 drills clear pad openings by at least 0.15 mm in the [bounding-box screen](test/pads.py). Run with KiCad's Python. This design target assumes nominal 1:1 mask. Verify registration and tenting. |
| Fabrication | Four layers, 0.8 mm FR-4, ENIG, 0.15 mm clearance, 0.54/0.25 mm through vias. J1 shield copper sits exactly at the 0.20 mm [routed-edge minimum](https://jlcpcb.com/capabilities/pcb-capabilities). Keep V-scoring away from this edge. Confirm actual stack, differential geometry, mask, edge control and board flex. |
| Panel and plug | [SCD40](https://jlcpcb.com/partdetail/Sensirion-SCD40_DR2/C3659421) and [HRO plug](https://jlcpcb.com/partdetail/Korean_HropartsElec-TYPE_C_31_G03/C840338) require Standard assembly. J1 requires a fixture. Get a [panel](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) and [rails with fiducials](https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order) approved. Allow for overhang and routing tool access. J1's CPL datum is the PCB edge. Confirm vacuum pickup, contact order, overhang, polarity, rotations and fixture support with the assembler. |
| SCD40 | Review [Fig. 4 and Table 41](https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf) against final paste, mask and the thermal relief hole keep-free area. The KiCad stock footprint uses four 1.93 mm paste windows on the center pad. Confirm printing and voiding by X-ray. Require [one qualified reflow, no wash](https://sensirion.com/media/documents/170361AA/67AB03AA/Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf), at most 245 °C anywhere in the part. Protect the membrane. |
| Bring-up | Confirm 3.3 V unloaded ripple ≤30 mV p-p and scope both sensor supply pads under 205 mA peaks. Test USB inrush, both orientations, ESD, SWD access, rail discharge, suspend and repeated wake. Check sensor serial, self-test, signal and LED colors per unit. |

## Firmware and hosts

[Host tests](firmware/portside_test.c) run against the [Sensirion C driver](https://github.com/Sensirion/embedded-i2c-scd4x/tree/b52cebe1bb1b7050feaac75d7cd33e56c6a8a4e9) with simulated I²C. Run `sh firmware/check.sh /path/to/embedded-i2c-scd4x` with that checkout. Tests cover initialization, pressure, a CRC fault, bus errors, sample age, range flags, suspend and two-reading LED thresholds. The driver and target-specific HAL must be provided separately.

Use PA10/PA11 at 100 kHz. Leave U4 off until authorized USB power is available. On a fresh sensor power cycle call portside_begin after the rail is valid. Provide meters above sea level or current local absolute pressure in Pa. Poll once per second, call portside_tick regularly and report only fresh readings. The in_spec flag checks the 400–2,000 ppm interval only. On suspend clear the LEDs, release the I²C pins without pull-ups and shut off the sensor rail. Resume with a fresh power cycle. Handle stuck-bus timeouts outside the USB event loop.

Portable mode disables automatic self-calibration in RAM on each start. Factory defaults expect runs of at least four hours and over three minutes near 400 ppm once per accumulated week. With ASC disabled, plan reference checks and recalibrate only against a trusted known concentration. Wait at least five days after assembly before forced recalibration. Follow datasheet §3.8.1 at the actual operating voltage and sampling interval. Confirm the 30 s mode separately against the 5 s datasheet conditions.

Mac target is USB CDC with ppm and sample age. The USB stack, descriptors, VID/PID, GPIO, HAL and host integration are open. A USB-C iPhone might run the onboard indicator without an app if the host configures the accessory. Test unlocked attach, current approval, lock, wake and unplug. [USBDriverKit](https://developer.apple.com/documentation/usbdriverkit) lists macOS and M-series iPadOS. No generic iPhone serial app path has been demonstrated. For live iPhone readings evaluate [BLE](https://developer.apple.com/documentation/corebluetooth) and budget for a new radio, antenna keepout and RF testing.

Validate with an independent meter in well-mixed air. Repeat idle, load and recovery three times without a seated user, then with one. Compare with and without the guard and with a short extension cable to isolate laptop heat. Log pressure, connector temperature, reference ppm, sensor ppm and age. Target ≤50 ppm additional load-related bias, separately from absolute accuracy.
