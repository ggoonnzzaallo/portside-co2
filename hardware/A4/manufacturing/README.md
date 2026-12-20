# A4 assembly review

**Hold the order.** Request a written DFM response and a placement preview before authorizing the first five assemblies. The [single-board CAM export](A4-review-only.zip), [single-board placement file](../CPL.csv) and [BOM](../BOM.csv) are for quoting and review. Keep the same coordinates across all three. The contractor should generate the production panel and transformed placements as a matched set. Recheck all changes against the source files.

## J1 placement

Use the [HRO drawing](https://item.szlcsc.com/896392.html) for [C840338](https://jlcpcb.com/partdetail/Korean_HropartsElec-TYPE_C_31_G03/C840338). The [placement reference](https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly) now sits at the nominal housing midpoint. This is a calculated reference. Check the supplier pickup point and library offset separately. Do **not** apply another 4.45 mm correction to the coordinates. Reject an overlay that misses the following contacts. Coordinates are top view in original Gerber/CPL mm with Y up.

| Feature | X | Y |
|---|---:|---:|
| Plug tip | 108.75 | −90 |
| Nominal 13.6 mm body center | 115.55 | −90 |
| PCB edge | 120 | −90 |
| A1 / A12 | 121.70 | −92.75 / −87.25 |
| A5 CC, A6 D+, A7 D− | 121.70 | −88.75, −88.25, −87.75 |
| Large shell lands | 121.25 | −94.70 / −85.30 |

Confirm physical seating against a 0.8 mm board, all shield anchors, pin order and fit in both plug orientations. J1 rotation is 0° in the single-board file. A fixture must support the 11.25 mm overhang through placement and reflow. Check the profile, stencil and host bezel with a loose connector first. KiCad’s plug and sensor models are keep-out envelopes.

## Standard assembly panel

![Proposed 10-up fixture layout](Panel.svg)

The [panel generator](panel.py) checks placement transforms and tip clearance. The [overlay coordinates](Overlay-only.csv) use a top-left origin with Y down for reviewing the drawing only. They cannot be submitted as a CPL. Rails and center spine are 6 mm wide. The three 1 mm fiducials have 3 mm clear zones and the four proposed tooling holes are Ø2 mm. Outward plugs have 13 mm open pockets, leaving 1.75 mm nominal to the rail. The right column is rotated 180°. Request five populated left sites with the other five unpopulated, or a vendor-approved five-site layout. Confirm how many panels and spare starts will be billed.

- Approve the [Standard panel limits](https://jlcpcb.com/capabilities/pcb-assembly-capabilities), fixture, aperture support and tooling before assembly. Confirm the long pockets, local support and flatness of the 0.8 mm panel with the assembler.
- Retain boards with 2 × 2 mm solid webs on the long edges at 6 and 18 mm from the plug edge. Clamp the laminate on both sides of each cut and support the connector. Route off with dust extraction and membrane shielding. Verify cutter sweep and edge finish. Avoid hand snapping, bending U3 or using V-scores. The shield land sits exactly at the [0.20 mm routed edge limit](https://jlcpcb.com/capabilities/pcb-capabilities).
- Confirm 4 layers, 0.8 mm finished FR-4, ENIG, 0.15 mm track clearance, 0.54/0.25 mm through vias, mask registration and tenting. Specify actual copper and prepreg, then check differential impedance and thermal sensitivity. USB stays over host ground. Confirm LED cathodes, U1 pin 1 and all rotations in the actual supplier library.
- Inspect first-off J1 solder joints, lift and skew. Gauge neighboring cables, insertion depth and bending response on a sacrificial receptacle. Set allowable insertion loads with the connector supplier. No mechanical load rating has been established.

## SCD40

The [custom stencil](../Portside.pretty/SCD40_A4.kicad_mod) keeps all 21 copper lands. Check [Sensirion Fig. 4 and Table 41](https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf#page=24) on the **final** vendor stencil and overlay. U3 center is (146.35, −90.00), placement angle 270°. Verify pin 1 physically, isolated DNC pins, and the orientation of the PCB-facing opening.

| As drawn | Vendor response required |
|---|---|
| Twenty 1.25 × 0.55 mm rectangular apertures at 4.10 mm radius along each row normal | Approve the selected offset, stencil thickness, transfer, fillets and paste spread. No second automatic aperture shrink without review. |
| Four 1.80 mm center squares at ±1.20 mm on each axis | 56.25% area coverage of 4.8 mm EP. X-ray for voids, bridges and opens. Agree on acceptance limits before printing. |
| 0.25987 mm minimum nominal paste clearance to Ø0.60 exclusion at (±2.94, ±2.94) relative to U3 | Check all four symmetric candidate sites to cover orientation. Keep solder and flux out of the actual relief hole after alignment tolerances and reflow. Inspect a first article. |
| R3/C4 copper gaps 1.02/1.03 mm | Confirm part bodies, nozzle and rework access against the actual LGA. The [spacing table](https://jlcpcb.com/help/article/minimum-spacing-for-smd-components) alone cannot qualify it. |

Follow [handling instructions §2](https://sensirion.com/media/documents/170361AA/67AB03AA/Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf). The [stock listing](https://jlcpcb.com/partdetail/Sensirion-SCD40_DR2/C3659421) labels the part MSL 3. Resolve the conflict with the manufacturer's MSL 1 rating, reel history and any proposed drying cycle **before baking**. Use a plastic nozzle centered on the membrane, OD under 4.4 mm and light touchdown typically below 5 N. Protect the membrane from marks, dust, liquids, adhesive and vapors. One qualified reflow only, 245 °C peak maximum at the part. No board wash or vapor cleaning. Document any proposed rework before starting.

## Quote request

Request itemized prices for 5 populated samples and 100 assembled units with the approved panel, fixtures, setup, stencil changes, X-ray, sensor attrition and shipping itemized separately. Confirm the actual 100-piece tier for C3659421, stock and lot traceability. No supplier approval, quote or order is recorded here.
