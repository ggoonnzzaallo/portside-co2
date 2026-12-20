# Portside A1 · USB-C CO₂ monitor

**Routed engineering prototype. Hold fabrication.** A1 keeps the SCD40 and replaces the USB bridge with a programmable MCU. Firmware, enclosure retention, supplier placement approval and hardware validation are open. [A0](../README.md) stays intact.

[KiCad 10 project](Portside-A1.kicad_pro) · [Schematic](Portside-A1.kicad_sch) · [PCB](Portside-A1.kicad_pcb) · [BOM](BOM.csv) · [Draft CPL](CPL.csv) · [Cost](cost.csv)

## The design

- A solid 18.6 × 28 × 0.8 mm PCB runs along the laptop edge. Four layers, top-only SMT, ENIG, R1.3 corners, 0.15 mm track and space minimum, 0.54/0.25 mm vias. A narrow copper connection thermally separates the sensor while the laminate stays intact. Verify the fabricator's stack and differential geometry. The two local 3D models are envelopes.
- [Sensirion SCD40](https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf) is specified from 400 to 2,000 ppm. Accuracy at 1,000 ppm is ±100 ppm under datasheet conditions. Flag readings beyond the specified range. The device near a hot laptop or a person's breath needs separate validation.
- [HRO C840338](https://jlcpcb.com/partdetail/Korean_HropartsElec-TYPE_C_31_G03/C840338) has a single row on top. With tip to the left the lands in decreasing KiCad Y are A1, A2, A3, A4, B12, B11, B10, B9, A5, A6, A7, A12 per the 2017-12-26 drawing. Four shield pads to ground, one 5.1 kΩ Rd on A5. A6/A7 run through the [USBLC6-2SC6](https://www.st.com/resource/en/datasheet/usblc6-2.pdf) to PC17/PC16 with no vias.
- [CH32X033F8P6](https://jlcpcb.com/partdetail/WCH_Jiangsu_Qin_Heng-CH32X033F8P6/C19268290), [pinout](https://ch32-riscv-ug.github.io/CH32X035/datasheet_en/CH32X035DS0.PDF#page=16). Reserve PC18 and PC19 for programming, leave PA7/PB0 as inputs and check the PC17 boot strap. Use the internal USB pull-up after boot. Choose USB class and a valid VID/PID before release.
- Two [TLV75533](https://www.ti.com/lit/ds/symlink/tlv755p.pdf) regulators share VBUS and GND. U2 runs the logic. U4 powers both sensor supply pins and the I²C pull-ups. PA9 controls U4 with a 10 kΩ pull-down for default off.
- Boot logic first. Enable the sensor only after USB configuration for sufficient current including the 205 mA peak plus logic. Respect the SCD40 power-up delay. Use PA10/PA11 at 100 kHz, address 0x62, check CRC and report sample age. Default to 30 s measurements. Test 5 s mode as well. Release both lines with no internal pull-ups before turning U4 off on suspend. Wait for fresh data on resume. Review automatic calibration against actual clean-air exposure.

## Cost target

US dollars, JLCPCB public catalog and [fees](https://jlcpcb.com/help/article/pcb-assembly-price) on 2026-12-20. Run `python3 cost.py`. The budget scales the variable portion of a 32 × 14 mm PCB calculator result to A1, assumes 11 feeders, uses a passive allowance and includes the conservative bulk SMT floor at 100. Requote with the final panel, stock, attrition and fixtures. No quote or order was submitted.

| Qty | Assembled board | Run total | Room below $20 each |
|---:|---:|---:|---:|
| 5 | $36.95 | $184.74 | −$16.95 |
| 20 | $23.88 | $477.51 | −$3.88 |
| 50 | $20.17 | $1,008.31 | −$0.17 |
| 100 | $18.66 | $1,865.66 | $1.34 |

At 100 the [sensor](https://jlcpcb.com/partdetail/Sensirion-SCD40_DR2/C3659421) alone costs $14.94. At 98% yield the guard, programming and test allowance per start is $20 × 0.98 − $18.6566 = $0.9434. Spending $1 instead gives $20.06 per good unit. Freight, duties, tax, packaging and development are additional.

## Mechanical sample

The two-piece guard is a dry-fit model with a 21.4 × 30.8 × 11.1 mm envelope, solid roof, 16 side vents and nominal 1.25 mm headroom over the sensor before solder and tolerances. The parts have no latch. Keep temporary tape outside and away from vents. Do not rely on the shell for strain relief. Check retention, air exchange and [light shielding](https://sensirion.com/resource/user_guide/scd4x/design-in) on physical samples.

With 11.25 mm assumed tip overhang and 6.5 mm insertion, projected length is 18.6 + 1.4 + 11.25 − 6.5 = 24.75 mm cased, 23.35 mm bare. The guard runs 8.4 mm on one side of the connector center and 22.4 mm toward the sensor. Choose the port with space on the sensor side. Keep the sensor up. A flipped unit may hit the desk.

## Verification before a run

1. Check the actual plug against copper, 0.20 mm setback, mating depth, contact continuity, case and adjacent cable. JLC lists Standard assembly with fixture. The CPL uses the board-edge datum at J1. Confirm pickup offset, panel, orientation and anchors with the assembler. Check pin one of U3, X-ray the joints and follow [handling guidance](https://sensirion.com/media/documents/170361AA/67AB03AA/Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf) with one reflow and no board wash. Test load, rocking and repeated insertions on a spare receptacle.
2. Use a current-limited fixture. Verify USB inrush, regulator effective capacitance, loaded pulse droop, unloaded ripple below 30 mV peak-to-peak and off-state leakage. Test USB enumeration in both orientations, suspend and wake. TP1–9 on the back give GND, VBUS, logic 3V3, SWDIO, SWCLK, reset, VSENS, SCL and SDA. Require firmware readback, sensor ID, self-test, fresh CRC-valid samples and controlled shutdown on every unit.
3. Compare co-located instruments. In stable, mixed air with an empty chair, cycle the Mac from idle to load and back three times with a reference away from the port. Swap positions and repeat with and without the guard. Use the final three minutes of each plateau with [paired.py](../study/paired.py). Target ≤50 ppm additional bias attributable to laptop load. Check recovery separately, then try a seated user to isolate breath contamination.

## Thermal screening

[Solver](test/thermal.py) · [Sensitivity sweeps](test/sensitivity.csv) · [Transient](test/cycle.csv)

Run `python3 test/thermal.py` with NumPy, SciPy, Pillow, rsvg-convert and kicad-cli on PATH or set KICAD_CLI. The four copper sheets follow the routed traces and 39 via locations. A 0.55 mm ground link crosses a 2.5 mm gap between pours. The sensor, MCU and two regulators have separate thermal nodes. The model assumes 35/18/18/35 µm copper, 22 °C room, 26 → 40 °C shell, 25 mW/K plug coupling, local air warming at 5% of shell rise and 11 W/m²K effective surface loss. MCU load is assumed at 10 mA and the sensor averages 15 or 3.2 mA.

| Bare board | Idle | Loaded | Package change |
|---|---:|---:|---:|
| Routed, 30 s | 24.6 °C | 27.1 °C | 2.50 °C |
| Routed, 5 s | 28.9 °C | 31.4 °C | 2.50 °C |
| Full ground plane, 30 s | 25.5 °C | 30.0 °C | 4.54 °C |

Varying cooling from 7 to 17 W/m²K shifts the predicted swing from 3.62 to 1.73 °C. A 0.125 mm grid gives 2.45 °C. These are assumed boundary conditions. The enclosure and room airflow require physical testing. Package temperatures alone cannot establish drift in ppm.

KiCad 10.0.8 reported zero ERC and DRC violations, unconnected pads or schematic parity issues. Test Gerber and drill exports succeeded. All 17 top-side placements agree with the paste export and BOM. No manufacturing package is released.

```sh
kicad-cli sch erc --exit-code-violations -o /tmp/a1-erc.txt Portside-A1.kicad_sch
kicad-cli pcb drc --refill-zones --schematic-parity --exit-code-violations -o /tmp/a1-drc.txt Portside-A1.kicad_pcb
```
