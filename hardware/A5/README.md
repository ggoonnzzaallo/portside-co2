# Portside A5

**Ready for a supplier quote and process review. Hold assembly pending sign-off.** This is the response to the three reviews of [A4 at bcdbda0](https://github.com/ggoonnzzaallo/portside-co2/tree/bcdbda0ae04bbe336c0bc3cc03efb81c32022a37/hardware/A4). No unit has been powered or calibrated.

[KiCad project](Portside-A5.kicad_pro) · [Schematic](Portside-A5.kicad_sch) · [Layout](Portside-A5.kicad_pcb) · [BOM](BOM.csv) · [CPL](CPL.csv) · [Assembly notes](manufacturing/README.md) · [Draft RFQ](manufacturing/RFQ.md) · [Bench tests](test/README.md)

![A5 rendered from KiCad. Sensor and plug use simplified envelopes](Board.png)

SCD40 CO₂ monitor with a CH32X033F8P6, direct USB-C plug and three LEDs. PCB size stays at 32.4 × 12.8 × 0.8 mm. Approximate reach from the host is 37.15 mm bare and 38.45 mm centered in the guard, assuming 11.25 mm plug overhang and 6.5 mm insertion. Confirm against a real host and adjacent cable.

## What changed

| A4 finding | A5 implementation | Evidence still needed |
|---|---|---|
| Sensor bus could drive high | [SCL and SDA](firmware/target/bus.h) now switch between output-low and floating input. Power cancellation releases both. | Scope ACK, forced low, rail rise and shutdown. |
| Panel marks near cut edge | 10 mm end rails. Reserved zones clear outside edge and inside channel by 3.50 mm. | Approve actual panel, plug fixture, final pickup preview, routing and selective assembly. |
| Sensor relief at risk | Trimmed copper and mask on pins 10 and 11 only. Clearance to Ø0.60 relief is 245 µm, up from 12 µm. Paste clears by 337 µm. | Get vendor mask/stencil overlay, wetting assessment, first-off inspection and X-ray. |
| Stale USB measurement | Latest report replaces an unread one. Sequence and time validation flag pauses and data loss. The 725 → 1700 → timeout regression passes. | Test real host backpressure, sleep and timestamp alignment. |
| Thermal stack mismatch | KiCad, job and heat model share a nominal 35/15.2/15.2/35 µm copper stack with explicit dielectric spacing and ENIG finish. | Replace estimates with the as-built stack and recheck. |
| Guard could pinch PCB | 1.35 mm vertical pocket. 0.15 mm minimum planned thickness clearance and 0.30 mm total planar clearance in each axis. | Measure the fit print, seams and shift. No retention rating. |
| No local probe opening | TP10 at the pin 19 feed and TP11 ground are accessible from the back at 2.05 mm spacing. | Verify loaded and unloaded supply waveforms separately. |

## What to send for a quote

The [single-board Gerbers and drill](manufacturing/A5-review-only.zip), BOM and CPL belong together. Ask the assembler to generate matched panel data. [Panel.svg](manufacturing/Panel.svg) and [site map](manufacturing/Pilot-sites.csv) describe the preferred process. The placement overlay is for review only. Get written confirmation of U3 aperture geometry and handling before authorizing the stencil.

![A5 proposed array with end rails and connector pockets](manufacturing/Panel.svg)

## Heat and USB

![Estimated A5 board temperature for the same connector and load](test/Heat.png)

| Bare board, 30 s mode | Sensor at idle | Sensor under load | Rise |
|---|---:|---:|---:|
| A5 with 0.55 mm ground bridge | 25.28 °C | 27.65 °C | 2.37 °C |
| Refilled continuous plane | 26.23 °C | 29.72 °C | 3.49 °C |

The bridge reduces modeled load-related warming by 32%. In 5 s mode A5 reaches 32.94 °C under the same assumptions. The 0.125 mm model uses 22 °C ambient, a 26 → 40 °C plug, 10 mA logic, 2.5 mA LED, local warming at 5% of plug rise, 25 mW/K contact and 11 W/m²K effective cooling. These are predicted temperatures. Use the [reference procedure](test/README.md) for CO₂ error and the effect of breathing. [Comparison](test/control.csv) · [Sensitivity](test/sensitivity.csv) · [Transient](test/cycle.csv).

Both 7.1363 mm USB routes stay on the top face. The [2-D field calculation](test/impedance.py) estimates 91.0–95.3 Ω differential for 0.18 mm traces at three sampled spacings over nominal In1 ground. Refining the mesh from 5 to 2.5 µm changes results by less than 0.25 Ω. This is a cross-section estimate. Pads, flares, ESD, nearby copper, connector and actual etch require supplier and bench validation. [Results](test/impedance.csv).

## Cost and tests

The [five-unit estimate](pilot.csv) is $193.72 for five assemblies, or about $195.93 with a sixth assembly that omits U3, assuming one panel and no surcharge for partial population. [At 100](cost.csv), $18.97 per start becomes $20.37 per good unit with a $1 guard, flashing and test allowance and 98% yield. The $20 goal requires about $14.58 per sensor or an equivalent saving. The $14.9442 input remains unquoted. Freight, duties, taxes and retail packaging are additional.

[Host and cross-link instructions](firmware/README.md) cover the simulated sensor, USB registers and production GPIO code. The original indicator sweep covered 65,536 inputs. New tests cover 229 cancellation positions, missing conversions, halt handling, CDC state, stalled reads, timer wrap, duplicate samples and trace validity. Both 5 s and 30 s builds linked for RV32IMAC with test IDs. Use allocated USB IDs for hardware. Mac and iPhone operation, USB compliance and absolute accuracy remain unverified.

### Reproduce

Start in hardware/A5 with the A4 sibling present. KiCad 10.0.8 returned zero ERC, DRC, connectivity or parity issues. The exported aperture checks compare both mask and copper, stencil, test pads, board metadata, 38 drills and all 23 installed placements. Minimum nominal drill-to-opening distance is 0.15 mm.

```sh
# KIPY must import pcbnew. Set KICAD_CLI if needed.
sh test/check_board.sh
python3 manufacturing/panel.py
python3 cost.py
python3 test/replay.py
# With NumPy, SciPy, Pillow, matplotlib, VTK, trimesh and rsvg-convert
python3 test/impedance.py
python3 guard/fit_check.py
python3 guard/fit_check.py --open
python3 guard/guard.py
python3 guard/plate.py
python3 test/thermal.py
mkdir -p /tmp/portside-a5
PORTSIDE_MAPS=/tmp/portside-a5 python3 test/control.py
python3 test/heatmap.py /tmp/portside-a5 test/Heat.png
```

Run the plate script after the divided cap is generated. Use the open version for a thermal control. The [fit geometry](guard/guard.py) generates a 35.0 × 15.4 × 11.7 mm loose two-piece guard. The conservative sensor envelope clears by 0.09 mm at the side posts. Measure real parts and keep the guard off for first electrical tests.
