# Portside A4

**Ready for supplier review. Hold assembly.** This revision implements the three [A3](../A3) reviews in hardware, guard geometry, firmware and bench tests. The supplier and first-article checks remain open. No board has been powered.

[KiCad](Portside-A4.kicad_pro) · [Schematic](Portside-A4.kicad_sch) · [PCB](Portside-A4.kicad_pcb) · [BOM](BOM.csv) · [Placement](CPL.csv) · [Factory review](manufacturing/README.md) · [Firmware](firmware/README.md) · [Bench plan](test/README.md)

![A4 board rendered in KiCad with envelope models for HRO and SCD40](Board.png)

SCD40 and CH32X033F8P6, direct USB-C plug, green/yellow/red LEDs. The board remains 32.4 × 12.8 × 0.8 mm. Estimated reach from the host is 37.15 mm bare or 38.25 mm guarded, assuming 11.25 mm plug overhang and 6.5 mm insertion. The fit model is 34.6 × 15 × 11.1 mm assembled. Plug depth, the host case and cable clearance still need samples.

## Review disposition

| Finding | A4 result | Remaining evidence |
|---|---|---|
| J1 placement datum | Nominal body center at X 115.55 replaces the edge at X 120. Verified all 16 lands unchanged. | Confirm machine pickup offset and actual supplier overlay. |
| Sensor stencil and spacing | 24 exported apertures. Minimum relief clearance 0.012 → 0.260 mm. Center coverage 56.25%. R3/C4 copper gaps 1.02/1.03 mm. All 21 U3 copper lands unchanged. | Stencil print, flux exclusion, nozzle, moisture history and X-ray. |
| Panel and cantilever | [Ten-site fixture proposal](manufacturing/Panel.svg) with 1.75 mm nominal tip clearance and a five-unit pilot option. | Standard panel, routing, fixture, depanel and handling approval. |
| Ribs could touch U3 | Relocated onto side margins. [Divided cap](guard/guard.py) has 0.17 mm minimum clearance in the stated tolerance model. Two closed solids. | Print, measure and confirm no pressure on a displaced assembly. |
| Power, USB and sensor control | 250 mA request, configuration-gated rail, open-drain I²C, USB CDC telemetry, suspend and reset handling. | Assigned USB IDs, bench startup, inrush, ripple, current, wake and ESD. Mac and USB-C iPhone support remain unverified. |
| Alternating startup and stale readings | 799/801 resolves yellow on sample two. 700 twice then alternating 1600/799 turns yellow on the second spike. Missing conversions signal an error with two retries and a latch. | Real breath events and response latency. |
| Heat transfer and drift | Kept ground bridge and added a vented divider with an open control. Added paired reference analysis. | Run the [measurement matrix](test/README.md) with actual users and an empty chair. |

## Thermal screen

![Refilled continuous versus bridged copper, loaded port](test/Heat.png)

In the [KiCad-refilled comparison](test/control.csv), the 0.125 mm grid predicts 25.329 → 27.795 °C at the sensor in 30 s mode, versus 26.273 → 29.896 °C with continuous inner ground. The bridge reduces the modeled change from 3.623 to 2.466 °C, about 32%. With 5 s sampling the bridged board reaches 33.042 °C. Retain the 0.55 mm bridge across the 2.62 mm plane gap and the intact FR-4.

Assumptions include 22 °C room air, 26 → 40 °C connector, 10 mA logic, 2.5 mA LED, 5% local air warming, 25 mW/K contact and 11 W/m²K effective surface cooling. See [sensitivity](test/sensitivity.csv) and [transient](test/cycle.csv). This model covers the bare board. There is no measured conversion from sensor heating to ppm. The temperature-offset setting affects reported temperature and humidity. It cannot remove CO₂ from exhaled air.

## Cost in USD

| [Panel-area estimate](cost.csv) | 5 | 100 |
|---|---:|---:|
| PCBA per start | $38.73 | $18.94 |
| PCBA run | $193.64 | $1,894.48 |
| Good unit with $1 guard, flashing and test at 98% yield | $40.54 | $20.35 |

[Model](cost.py) uses A3 allowances and scales only the area-dependent laminate term to complete 112.8 × 88 mm panels. It assumes one half-populated panel for five. The assumed $14.9442 SCD40 price at 100 is unconfirmed. The break-even price is $14.5994 or below for a $20 good unit with these assumptions. At $15.82 per sensor the result rises to $21.25. Excludes shipping, duties, tax and retail packaging. Obtain an itemized quote before ordering.

## Reproduce

Run in hardware/A4 with the sibling A3 directory present. KiCad 10.0.8 returned zero ERC, DRC, connectivity and schematic-parity issues with the project rules. Both USB tracks are 7.1363 mm with no vias. All 38 drills clear openings by at least 0.15 mm. The native positions, 23 BOM instances, 16 part IDs, copper and exported stencil passed the cross-checks.

```sh
# KIPY must provide KiCad pcbnew. Set KICAD_CLI if required.
sh test/check_board.sh
python3 manufacturing/panel.py
python3 cost.py
python3 guard/fit_check.py
python3 test/replay.py
# Thermal model uses NumPy, SciPy, Pillow, rsvg-convert and matplotlib.
python3 test/thermal.py
mkdir -p /tmp/portside-maps
PORTSIDE_MAPS=/tmp/portside-maps python3 test/control.py
python3 test/heatmap.py /tmp/portside-maps test/Heat.png
```

The [host suite](firmware/check.sh) passed all 65,536 indicator inputs, driver fault injection, timer wrap, power retries and USB control transactions on mock registers. [Cross-link check](firmware/target/check_link.sh) produced RV32IMAC ELFs for both sampling modes using Clang and LLD with test IDs. Each used 4,820 bytes of loadable data and 244 bytes of static RAM before stack. The linker ignored unsupported disabled experimental CPU features from the compiler. Neither image was flashed. See [firmware setup](firmware/README.md) for dependency versions.
