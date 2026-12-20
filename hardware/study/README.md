# Portside • Five-board decision

The first test I'd run uses a matched pair of SCD41 boards on a narrow copper connection, with uninterrupted laminate and a vented guard. Try the second unit away from the user. Switch positions and repeat. The A0 CAD remains unchanged. The HRO connector needs a new footprint and routing before ordering.

![Plan view comparing the routed stick and an offset placement concept](Portside-fit.png)

## Can the assembler fit the plug?

The [HRO TYPE-C-31-G-03, C840338](https://jlcpcb.com/partdetail/Korean_HropartsElec-TYPE_C_31_G03/C840338) is a horizontal 12-contact male plug. JLC lists Standard SMT assembly, high difficulty, fixture required. Its 2017-12-26 drawing, linked under Documents on the part page, shows 0.50 mm pitch, a 13.60 mm body, a single top-side land pattern with shield pads, and connections for A5 CC and A6/A7 USB data. This avoids the two-sided Molex straddle fit. It changes the pad order, anchors and overhang. Check the exact pin map, board-edge setback and shell support with JLC before committing. The catalog listing alone does not confirm acceptance of this board.

### How much for five?

These are estimates in USD from JLCPCB's public US parts library and fee schedule on 2026-12-20. Assume one five-piece order of a single variant. The anonymous [PCB calculator](https://cart.jlcpcb.com/quote) returned $18.80 for five 32 × 14 mm, 0.8 mm, four-layer ENIG boards using an advertised offer. That is a proxy for the existing size. The assembly calculator requires final Gerbers, so the rest is built up from the [published assembly charges](https://jlcpcb.com/help/article/pcb-assembly-price) and displayed part prices. No board files were submitted for a quote.

| U3 | Available order quantity observed | Each sensor | Five assembled | Per board | Error at 1,000 ppm | Specified range |
|---|---:|---:|---:|---:|---:|---|
| [SCD40-D-R2](https://jlcpcb.com/partdetail/Sensirion-SCD40_DR2/C3659421) | 1,442 | $15.82 | $197 | $39.36 | ±100 ppm | 400–2,000 ppm |
| [SCD41-D-R1](https://jlcpcb.com/partdetail/Sensirion-SCD41_DR1/C3659362) | 40 | $21.09 | $223 | $44.64 | ±75 ppm | 400–5,000 ppm |
| [SCD41-D-R2](https://jlcpcb.com/partdetail/Sensirion-SCD41_DR2/C3659294) | Pre-order only | $19.34 | $214 if restocked | $42.89 | ±75 ppm | 400–5,000 ppm |

R1 and R2 refer to reel sizes for the same SCD41. See the [Sensirion datasheet](https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf), tables 1 and 4 and ordering information. The quoted accuracy conditions include periodic operation at 25 °C and 3.3 V. At 1,500 ppm, SCD40 specifies ±125 ppm and SCD41 ±95 ppm. Both report typical ±10 ppm repeatability and 60 s response time. SCD41 adds single-shot mode. The 30-second mode is available on both. Sampling air enriched with breath can easily outweigh the sensor choice.

[Itemized estimate](budget.csv) · [Recalculate](budget.py)

- Common cost is about $118 for five before U3. The estimate includes $16.42 for two rigid fixtures, $8.20 for five X-ray inspections, ten feeders, one stencil, one setup and approximately 80 joints per board. The plug itself costs about $0.925 each. One-time fees matter more than board dimensions at this quantity.
- Assumes a top-only assembly, the existing [USB bridge](https://jlcpcb.com/partdetail/MicrochipTech-MCP2221A_IST/C130462) and [ESD array](https://jlcpcb.com/partdetail/Stmicroelectronics-USBLC62SC6/C7519), and a $0.10 passive allowance per board. The original AP2112K C51118 showed zero stock. The estimate substitutes [TLV75533PDBVR C404027](https://jlcpcb.com/partdetail/TexasInstruments-TLV75533PDBVR/C404027). Its [DBV pinout](https://www.ti.com/lit/ds/symlink/tlv755p.pdf) matches and the 500 mA rating exceeds the SCD4x maximum specified 205 mA peak plus the bridge. Check effective capacitance at bias, current transients and rail ripple before release.
- Budget excludes freight, duties, tax, housing, extra components for attrition, potential panel or special-process charges and discounts beyond the PCB calculator offer. A board-only freight quote would not represent a populated batch.

## Size and load paths

The concept uses the forward USB-C port on the left of the laptop with U3 toward the user. The nominal projection is 16.5 + 11.25 − 6.5 = 21.25 mm versus approximately 30.6 + 9.4 − 6.5 = 33.5 mm on A0. Insertion depth and connector seating are assumptions. This mainly changes the shape. It uses 26.75 mm along the laptop instead of 14 mm and roughly the same laminate area.

[Placement rectangles](placement.csv) were taken from the KiCad courtyards of the repositioned parts. Coordinates use x outward from the connector edge, y negative toward the user, viewed with the plug pointing left. The figure is rotated 180° to show the left port. [verify.py](verify.py) checks the 13 top components and five test pads against each other, the rectangular envelope and an assumed 2.45 × 12 mm on-board reserve for J1. Still open are exact lands, routing, mask, plane continuity, edge margins, enclosure, desk clearance with both insertion orientations and access for a second cable.

A0's slot leaves 2.8 mm total width of 0.8 mm material. With a vertical force at the far end and the board treated as a cantilever, nominal stress at the neck is 6FL/(bt²). For L = 13.85 mm this is about 46 MPa per newton. At the same section without the slot, b = 14 mm gives about 9 MPa per newton. This fivefold change is a section comparison only. It excludes notches, solder fatigue, local ply strain and connector failure. No tested force rating follows from it.

The new layout moves the worst far corner to a radius of about 29 mm from the port center, versus about 34 mm. A vertical bump there still twists the plug. For a prototype, test in a sacrificial receptacle and watch for electrical dropouts and cracking during stepped loading and repeated insertion. Keep an exposed board on an ESD-controlled bench. For daily use, provide a grip at the connector, cover the powered pads and add a raised rim with an opaque, open-sided guard over U3. Keep contact forces and coating off the membrane. Remove before carrying the laptop. See [handling instructions](https://sensirion.com/media/documents/170361AA/67AB03AA/Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf) and the [design-in guide](https://sensirion.com/resource/user_guide/scd4x/design-in).

## Bare-board thermals

![A0 temperature fields, simulated duty cycle and slot comparison](Portside-heat.png)

The maps use the routed A0 copper. The new offset layout will need its own model after routing. Room temperature is set to 22 °C, shell temperature to 26 °C at idle and 40 °C under load. A0 package temperature changes by 2.3 °C at equilibrium. Reducing sampling from every 5 to every 30 seconds lowers modeled absolute temperature by about 5 °C. It barely changes the response to host heating because the model is linear.

| A0 experiment | 5 s, idle | 5 s, load | Swing |
|---|---:|---:|---:|
| Routed slot | 30.0 °C | 32.3 °C | 2.30 °C |
| Retain FR-4 and the same narrow copper | 29.9 °C | 32.5 °C | 2.53 °C |
| Retain FR-4 and extend the ground plane | 30.2 °C | 33.9 °C | 3.67 °C |

The [earlier 7 °C swing](../analysis.md) used an assumed enclosure and two isothermal PCB regions. This bare-board model accounts for spreading from the connector through the routed copper and exchange with room air. Treat the difference as model uncertainty. Neither result is measured. A cover will change cooling, and the A0 model cannot predict heating by a new plug or the air near the laptop edge.

[Temperature history](cycle.csv) · [One-variable sweeps](sensitivity.csv) · [Solver](thermal.py)

- Four finite-volume sheets use rasterized KiCad copper coverage, a rounded board outline, the actual slot and 33 through-via locations. Conductivity is assumed to be 390 W/(m·K) in copper and 0.30 in FR-4. Copper thicknesses are 35/18/18/35 µm and via walls are 20 µm. The FR-4 balance is split evenly across dielectric gaps. The generic KiCad job stack instead uses 35 µm inner copper, which gives 3.23 °C swing. Confirm the actual fab stack.
- Heat transfer to the shell is 25 mW/K distributed over J1 lands. Local air rise is 5% of shell rise over room. Both PCB faces and the three package surfaces use an effective 11 W/(m²·K) for convection plus radiation. Sweeping that coefficient alone from 7 to 17 yields 3.36 to 1.59 °C swing. Package contacts and thermal capacities are assumed. No airflow solver, condensation, breath jet, component-level die model or enclosure is included.
- U1 dissipates 33 mW, U2 42.5 or 22.44 mW, and U3 49.5 or 10.56 mW. The Mac shell follows a 150 s time constant between targets. Average electrical power excludes brief current pulses. The solver uses backward Euler for the transient and a separate equilibrium solve. A grid change from 0.20 to 0.125 mm changed nominal swing by 0.06 °C. Reducing the time step from 15 to 5 s changed sampled temperatures by at most 0.15 °C. Heat balance is asserted. These checks address numerics, not physical calibration.

### Measure the CO₂ error

There is no defensible universal ppm/°C multiplier here. Sensirion's temperature-offset register affects reported temperature and humidity only. For a proposed 50 ppm thermal bias allowance, a 2.30 °C swing would exhaust the allowance at 21.7 ppm/K. This is a limit to test, not a predicted sensor characteristic. Transients can be nonlinear.

1. Co-locate a test unit and reference, then thermally isolate the reference while keeping them in the same well-mixed air. Keep the chair empty, maintain stable pressure and humidity, and hold sampling mode and calibration settings fixed. Log package temperature independently with a fine probe kept clear of the membrane, plus shell, room, local air, voltage and both CO₂ readings.
2. Use 15 minutes idle, 20 minutes loaded, 15 minutes idle. Repeat at least three times and exchange instruments. Save the final three minutes of each plateau after confirming stability. Also inspect the full raw time series for spikes and lag.
3. Run `python3 paired.py plateaus.csv`. Required columns are `cycle,stage,seconds,package_C,ambient_C,dut_ppm,reference_ppm`. Use stages `before`, `hot` and `after`. The script subtracts the reference and interpolates between idle baselines at the hot window's time. Check both change in bias and failure to return to baseline. The slope describes the whole assembly under this load protocol. It is unsuitable as a firmware correction without separate validation.

## PM2.5

Neither CO₂ sensor measures particles. The [Bosch BMV080](https://www.bosch-sensortec.com/en/products/environmental-sensors/particulate-matter-sensor/bmv080) is an interesting separate prototype. Its fanless 4.4 × 3 × 3 mm optical head has a 20 mm assembly length including flex. Budget a clear sampling region, protective optical cover, thermal path and a processor supported by the [Bosch driver](https://www.bosch-sensortec.com/en/software-tools/software/previous-sdk-bmv-080-versions). Test in the actual laptop orientation before combining it with the thermally isolated CO₂ island.

## Reproduce

Use KiCad 10 with `kicad-cli` on PATH or set KICAD_CLI to the executable. Install `rsvg-convert` from librsvg and use a Python environment with NumPy, SciPy, Pillow and Matplotlib. The solver is specific to the A0 geometry. Update the dimensions, via and package definitions for a new PCB.

```sh
cd hardware/study
python3 budget.py
python3 verify.py
python3 thermal.py --plot
```
