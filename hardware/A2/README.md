# Portside A2 · Straight USB-C CO₂ monitor

A centered 15 mm housing makes either USB-C port a candidate with the light facing up. The price is 15.2 mm more reach than [A1](../A1/README.md). **Routed prototype, pending physical fit and electrical validation.** No order placed.

[KiCad 10](Portside-A2.kicad_pro) · [Schematic](Portside-A2.kicad_sch) · [PCB](Portside-A2.kicad_pcb) · [BOM](BOM.csv) · [Draft placement](CPL.csv) · [Budget](cost.csv)

![KiCad render of the straight board. J1 and U3 use provisional envelope models.](Board.png)

## Can a second cable fit?

The [M2 Air side image](https://cdsassets.apple.com/live/SZLF0YNV/images/sp/111867_sp869-portimage-2.png) gives roughly 32 pixels of pitch across a 454 pixel view. Scaling to [215 mm depth](https://support.apple.com/en-us/111867) suggests about 15 mm. This is an illustration, so measure the laptop before committing to tooling. Use the [USB-IF plug overmold dimension](https://www.usb.org/sites/default/files/USB%20Type-C_Compliance%20Document_rev_2_0.pdf#page=52) of 12.35 mm as a reference cable width. Hubs and adapters vary.

| Housing | Extent toward neighbor | Nominal gap to 12.35 mm cable | Reach from Mac |
|---|---:|---:|---:|
| A1, sensor toward cable | 22.4 mm | Blocked | 24.75 mm |
| A1, sensor away | 8.4 mm | 0.43 mm | 24.75 mm |
| A2, either side | 7.5 mm | 1.33 mm | 39.95 mm |

[Fit sweep](test/clearance.csv) · [Calculator](test/clearance.py). Gap equals center spacing minus housing extent minus half the adjacent plug width. A 14 mm shell leaves 0.5 mm and a 16 mm shell interferes by 0.5 mm. Values exclude molding, plug play and assembly tolerances. Verify MagSafe, both USB-C positions, desk clearance and real cable boots together.

The 34.1 × 12.8 × 0.8 mm board has R1 corners. The case measures 36.3 × 15 × 11.1 mm. Nominal reach is 34.1 + 1.1 + 11.25 mm of plug overhang − 6.5 mm of insertion. The same transverse force at the center of the far end gives about 61% more bending moment at the laptop edge. Test side loads on a spare receptacle. Unplug before moving the laptop.

Run `python3 guard/guard.py` with NumPy, VTK and trimesh to make a face-down cap and a base. This fit sample has 15 vent slots, a shaded sensor and a 2.3 × 5.9 mm light opening. Cover the opening with a thin frosted patch for optical trials. Check the baffle, membrane headroom, visibility from the seated position, retention and connector clearance. There is no latch, optical insert or structural strain relief yet. Keep the light up. The inverted case may hit the desk.

## One window, three emitters

| CO₂ on rising readings | Cue | Channel | MCU pin | Series resistor |
|---|---|---|---|---|
| Below 800 ppm | Green, OK | [D4](https://jlcpcb.com/partdetail/C12624) | PA3, 17 | R7, 330 Ω |
| 800–1,499 ppm | Yellow, attention | [D3](https://jlcpcb.com/partdetail/Hubei_KENTOElec-KT0603Y/C2287) | PA4, 19 | R6, 1 kΩ |
| 1,500 ppm and up | Red, ventilate | [D2](https://jlcpcb.com/partdetail/Hubei_KENTOElec-KT0603R/C2286) | PA5, 20 | R5, 1 kΩ |

These are adjustable ventilation cues based on [UK classroom guidance](https://schools.oxfordshire.gov.uk/sites/default/files/2023-09/CO2_monitors_in_education_and_childcare_settings.pdf#page=8). They only describe CO₂ near the laptop. Exhaled air can bias this location. Compare with a representative room reading per [HSE placement guidance](https://www.hse.gov.uk/ventilation/using-co2-monitors.htm).

[Indicator logic](firmware/indicator.h) uses two fresh readings per threshold and a 50 ppm recovery margin. At 30 s sampling expect about 30–60 s to respond to a sustained step, plus sensor lag. Set the three GPIOA outputs low before enabling push-pull output. Drive only the returned active-high bit, masking writes to LED_MASK. Provide fresh conversions only, mark CRC and sensor faults invalid, and call indicator_tick regularly even during bus stalls. Call indicator_reset and clear the LEDs on suspend. Startup, failed readings, values below 400 ppm and data at least 65 s old give darkness. Flag readings above 2,000 ppm separately over USB because they exceed the SCD40 specified accuracy range. High valid readings still give red.

Run `cc -std=c11 -Wall -Wextra -Werror firmware/indicator_test.c -o /tmp/portside-a2-test && /tmp/portside-a2-test`. The host test covers every 16-bit input at steady state, transients, stale data, errors and clock wrap. USB, GPIO and sensor drivers remain to be integrated. Verify polarity, output levels, channel brightness and the assumed 2.5 mA active-channel budget on hardware.

## Cost and heat

At 100 starts the [cost model](cost.py) estimates **$18.81 per assembled board**, up $0.16 from A1. Five are $38.59 each. The model reuses A1's catalog pricing, scales the variable PCB cost and budgets 16 feeders, $0.09 for three LEDs and $0.16 for all passives. Requote with the actual panel, parts and assembly review. With 98% yield, $0.79 per start remains within $20 for the case, diffuser, flashing and test. Spending $1 would give $20.22 per good unit before freight, tax, duties and retail packaging.

[Solver](test/thermal.py) · [Sensitivity](test/sensitivity.csv) · [Load cycle](test/cycle.csv). Use Python with NumPy, SciPy, Pillow, rsvg-convert and KiCad CLI on PATH or set KICAD_CLI. The bare-board model samples four actual copper plots and 39 vias. The inner ground pours have a 1.88 mm gap with a 0.55 mm bridge. With 22 °C air, a 26 → 40 °C connector and a steady 2.5 mA channel, the 30 s mode predicts 25.39 → 28.02 °C at the sensor. The LED, resistor and extra regulator load account for 0.35 °C in this model. No enclosure airflow or measured CO₂ temperature coefficient is included. Check LED off and each color in the same stable air before inferring ppm drift.

## Release checks

KiCad reported zero DRC, ERC, schematic parity and unconnected-pad issues under the configured rules. Check [A1's electrical and validation plan](../A1/README.md#verification-before-a-run) as well. Confirm the HRO footprint, insertion depth and pickup offset, D2–D4 and U3 rotation, four-layer 0.8 mm ENIG stack, USB impedance and assembly fixture with JLCPCB. Verify USB configuration before enabling the dedicated sensor rail, sensor pulse droop, suspend current and restart behavior. Compare with a reference instrument during laptop load changes, with and without the cover, then repeat with a seated user.
