# Portside A6 • Shared production panel

**USD 19.67 per passing unit at 100 starts, pending engineering review.** The Dec 20, 2026 JLCPCB calculator priced ten identical panels at $1,820.92 before two extra charges. Adding $1.65 for the special stencil and $4.96 for depaneling gives $1,827.53. Adding $1 of test and finishing for each start and dividing by 98 expected passing units gives $19.6687. No sensor discount, coupon or rush delivery is included.

The cap is **$1,860 for all factory costs** at these assumptions. The $32.47 margin covers the **whole run**. This is manufacturing cost before freight, duty, taxes, tooling outside the estimate, development and selling costs. The $1 allowance and 98% yield still need bench evidence. At 97 passing units the cost is $19.87 each. At 96 it is $20.08. The factory has not accepted the panel, special handling, tool paths or final cost.

[Supplier package for quoting only](panel/Portside-A6-10up-RFQ.zip) · [Engineering requirements](panel/README.txt) · [Price inputs](quotes.csv) · [Layout checks](screen.log) · [Pilot sign-off](../manufacturing/Signoff.csv)

![Top copper and routing on the shared panel](panel/top.png)

## What changed

| Factory calculation | Starts | Factory total with extra options | Assembled | With test and yield |
|---|---:|---:|---:|---:|
| Automatic rails | 100 | $1,933.74 | $19.34 | $20.75 |
| Automatic rails | 200 | $3,763.92 | $18.82 | $20.22 |
| Ten identical 2 × 5 panels | 100 | $1,827.53 | $18.28 | **$19.67** |

The two 100-unit quotes have identical quantities and prices for all 16 order codes, including 100 C840338 plugs at $54.88 and 100 C3659421 sensors at $1,494.64. Both include X-ray at $50 and the same $18.68 assembly charge. The portal initially excluded J1. Always check the actual quantities and selected rows before trusting the total.

| Cost for 100 | Automatic | Shared | Savings |
|---|---:|---:|---:|
| Four-layer PCB | $110.05 | $58.55 | $51.50 |
| Assembly fixture | $41.35 | $16.54 | $24.81 |
| Depaneling | $34.74 | $4.96 | $29.78 |
| Packaging | $0.65 | $0.53 | $0.12 |
| **Total change** | | | **$106.21** |

- Confirm all four tab connections on **each board** will be routed flush with support. At the higher cutting charge of $34.74 the model reaches $19.97. If the jig also returns to $41.35 it reaches $20.23. Get the exceptions in writing. Confirm no omitted process costs.
- JLCPCB Sales received a request for $13.50 per SCD40 or equivalent assembly savings. That would bring the shared panel to $18.19 per good unit. Pricing is pending. The attached panel is a separate option for the original A6 inquiry. No order is authorized.
- The original premium five-board quote was $244.51. Repricing bare fabrication in the correct tier reduced that line from $63.50 to $26.25. Holding the other items unchanged gives a **projected** $207.26 ($41.45 each) before freight. This leaves out a sixth witness and engineering extras. The five-board build remains a separate pilot.
- The original planning model in ../cost.csv predates these quotes. For the options measured here, use quotes.csv. Costs without a returned supplier sign-off remain provisional.

## Design checks

A6 remains four-layer ENIG, 0.8 mm thick, with 38 through vias at 0.25 mm drill / 0.54 mm diameter per device. The first estimate used a premium small-pad tier. [JLCPCB's capabilities](https://jlcpcb.com/capabilities/pcb-capabilities) identify the extra cost for 0.25 mm holes with diameters below 0.45 mm. The calculator's standard option is labeled 0.3 mm. The actual drills are declared explicitly in the supplier request. Obtain written confirmation.

- Increasing all drills to 0.30 mm passed KiCad DRC but reduced four drill-to-mask-opening gaps below the project's 0.15 mm threshold, down to 0.125 mm. No expected benefit in the same price tier.
- Moving inner copper onto the bottom layer created a crossing, dangling track and two unconnected pads. A two-layer stack using the same USB geometry also raised the cross-section estimate from 91–95 Ω to 147–208 Ω, assuming a continuous return plane. These are quasi-static estimates. A new two-layer layout would need rerouting and fresh signal and thermal checks. The selected array preserves the A6 thermal bridge and routing after separation.
- Every site has separate nets. The generated KiCad board passed DRC with no unconnected pads. All 230 placements match KiCad exports. The checker compares all 1,100 paste flashes to the transformed single-board CAM including 240 sensor apertures. It checks 380 plated drills, four non-plated holes and 1.75 mm plug tip spacing from the rail. This does not establish real assembly tolerances or library rotation. Check the sensor pressure relief, plug, LEDs and IC orientations in both columns. Retain the original prototype and validation gates.

## Reproduce

From this folder, use KiCad 10.0.8. Set KIPY to a Python providing pcbnew and KICAD_CLI to kicad-cli. The screen also requires NumPy and SciPy in the ordinary Python environment.

```sh
python3 price.py
python3 price.py --yield-rate 0.97 --extra 10
python3 price.py --sensor 13.50
python3 screen.py ..
"$KIPY" panelize.py .. /tmp/portside-a6-10up-check
```

The panel generator writes into the requested output directory. Use a fresh directory and keep the reviewed quote archive intact. The placement input is the full 230-row file paired with its panel BOM. Use [Complete File](https://jlcpcb.com/help/article/common-bom-and-cpl-matching-issues-and-explanations) on the website. Select customer panel, one design, two columns, five rows, ten panels for both PCB and Standard PCBA, customer-supplied rails, top only, standard time, full file review, supplied paste, supported depaneling. The 10-up panel has all sensors fitted. Do not use it for the mixed pilot.
