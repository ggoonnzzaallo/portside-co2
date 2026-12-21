# A6 assembly review

**Hold the order.** Request a written DFM response and a placement preview before authorizing the first five assemblies. The [single-board CAM export](A6-review-only.zip), [single-board placement file](../CPL.csv) and [BOM](../BOM.csv) are for quoting and review. Keep the same coordinates across all three. The contractor should generate the production panel and transformed placements as a matched set. Recheck all changes against the source files.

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

The [panel generator](panel.py) checks placement transforms and tip clearance. The [overlay coordinates](Overlay-only.csv) use a top-left origin with Y down for reviewing the drawing only. They cannot be submitted as a CPL. The proposal measures 112.8 × 96 mm. Top and bottom rails are 10 mm, sides and spine 6 mm. The three Ø1 copper marks have Ø2 mask openings and Ø3 clear zones. Each center is 5 mm from the nearest outside edge. Both the outer edge and the nearest inner channel clear the reserved circle by 3.50 mm, exceeding the [3.35 mm requirement](https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order). Four tooling holes are Ø2 mm. Outward plugs have 13 mm pockets and 1.75 mm nominal tip clearance. The right column is rotated 180°.

[Suggested pilot](Pilot-sites.csv) uses L1–L5 complete and R5 populated without U3 for unloaded rail measurements, 137 placements total. The remaining sites are blank. A single board BOM cannot encode selective panel population. Have the vendor confirm the pattern and suppress U3 paste at the test site. If unsupported, ask for a separate test assembly or equivalent fixture and a revised price. Require five fully populated assemblies. Confirm billable panels and attrition.

- Approve the [Standard panel limits](https://jlcpcb.com/capabilities/pcb-assembly-capabilities), fixture, aperture support and tooling before assembly. Confirm the long pockets, local support and flatness of the 0.8 mm panel with the assembler.
- Retain boards with solid 1.60 and 2.00 mm wide webs spanning 2 mm channels, centered at 3.10 and 19.70 mm from the plug edge. Clamp the laminate on both sides of each cut and support the connector. Route off with dust extraction and membrane shielding. Verify cutter sweep and edge finish. Avoid hand snapping, bending U3 or using V-scores. The shield land sits exactly at the [0.20 mm routed edge limit](https://jlcpcb.com/capabilities/pcb-capabilities).
- Confirm 4 layers, 0.8 mm finished FR-4, ENIG, 0.15 mm track clearance, 0.54/0.25 mm through vias, mask registration and tenting. Specify actual copper and prepreg, then check differential impedance and thermal sensitivity. USB stays over host ground. Confirm LED cathodes, U1 pin 1 and all rotations in the actual supplier library.
- Inspect first-off J1 solder joints, lift and skew. Gauge neighboring cables, insertion depth and bending response on a sacrificial receptacle. Set allowable insertion loads with the connector supplier. No mechanical load rating has been established.

The first web moves off the center of U2 and the second away from C6. The C1 ground via moved 0.03 mm toward the sensor and 0.21 mm inboard. The nominal bounding-box screen for pads, routed tracks and vias clears the proposed webs by at least 0.56 mm. This excludes plane pours, component bodies, bit radius, tool runout and board motion. Confirm a machined, supported cut with the [supplier](https://jlcpcb.com/blog/pcb-panelization). The closest C6 pad now has 0.725 mm nominal distance to the nearest web, although it remains only 0.35 mm from the already-routed board edge. Review narrow edge margins along the whole profile, including U2/U4. Ask for ±0.10 mm finished-edge routing if the panel supports it. No tab or contour is pre-approved.

## Requested stack and test access

Use the A6 job as the nominal target. Outside to center in µm, allow 10 mask, 35 outer copper, 99.4 prepreg and 15.2 inner copper, mirrored about an effective 480.8 µm core to total 800 µm. The dielectric values are planning inputs for a 3313-style build. The core balances the nominal finished thickness. Request the actual available stack for 0.8 mm, 1 oz external and 0.5 oz internal. Do not quote a special core without review. The [supplier calculator guide](https://jlcpcb.com/help/article/user-guide-to-the-jlcpcb-impedance-calculator) and [reference cross-section](https://getsideband.com/tools/stackups) inform the estimates. If dimensions change, update KiCad, thermal spacing and impedance before release.

TP10 and TP11 are Ø1 mm exposed bottom test pads, with no paste. In the top-view Gerber coordinate system, VSENS near pin 19 is (150.80, −89.15), GND is (150.80, −87.10). Check from the underside before building a fixture. Keep both test pads accessible during bring-up. Neither is a source input.

## SCD40

The [custom stencil](../Portside.pretty/SCD40_A6.kicad_mod) shortens the inward end of lands 10 and 11 by 0.35 mm relative to A4. The outer toes stay fixed. Their copper and matching mask measure 1.55 × 0.85 mm, radius 0.2125 mm. The other 19 lands are unchanged. Confirm solderable area and wetting with the assembler. Check [Sensirion Fig. 4 and Table 41](https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf#page=24) on the **final** vendor stencil and overlay. U3 center is (146.35, −90.00), placement angle 270°. Verify pin 1 physically, isolated DNC pins, and the orientation of the PCB-facing opening.

| As drawn | Vendor response required |
|---|---|
| Twenty 1.25 × 0.55 mm rectangular apertures at a 4.10 mm normal offset except 4.24 mm for pins 10 and 11 | Approve the selected offset, stencil thickness, transfer, fillets and paste spread. No second automatic aperture shrink without review. |
| Four 1.80 mm center squares at ±1.20 mm on each axis | 56.25% area coverage of 4.8 mm EP. X-ray for voids, bridges and opens. Agree on acceptance limits before printing. |
| The Ø0.60 exclusion between 10 and 11 is at (143.41, −92.94) mm. Gap to paste 0.39487 mm and to mask opening 0.34088 mm | The mask gap remains 0.22116 mm with independent ±0.10 mm X and Y translation. The [stress case](relief.py) adds ±1° yaw, ±0.075 mm mask and stencil registration per axis and 0.050 mm radial spread. Remaining mask and paste clearances are 0.084 and 0.099 mm. Confirm the actual component tolerances, printing and flux migration. These are assumed bounds. Keep solder and flux out of the actual relief hole after alignment tolerances and reflow. Inspect a first article. |
| R3/C4 copper gaps 1.02/1.03 mm | Confirm part bodies, nozzle and rework access against the actual LGA. The [spacing table](https://jlcpcb.com/help/article/minimum-spacing-for-smd-components) alone cannot qualify it. |

Follow [handling instructions §2](https://sensirion.com/media/documents/170361AA/67AB03AA/Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf). The [stock listing](https://jlcpcb.com/partdetail/Sensirion-SCD40_DR2/C3659421) labels the part MSL 3. Resolve the conflict with the manufacturer's MSL 1 rating, reel history and any proposed drying cycle **before baking**. Use a plastic nozzle centered on the membrane, OD under 4.4 mm and light touchdown typically below 5 N. Protect the membrane from marks, dust, liquids, adhesive and vapors. One qualified IR or convection reflow only. At the part require average ramp-up <3 °C/s, time above 220 °C <60 s, peak ≤245 °C for <30 s, cooling above liquidus <4 °C/s. Check cap and pads. No board wash or vapor cleaning. Document any proposed rework before starting.

## Stencil handoff

[JLCPCB generates its own stencil data](https://jlcpcb.com/help/article/smt-stencil-data-prepared-for-smt-orders). Put the aperture table in the order remarks. Request their actual paste and mask overlay, qualified reflow profile at the package, first-off paste inspection and X-ray. The accompanying ZIP contains one board only. See [draft supplier request](RFQ.md).

## Quote request

Request itemized prices for 5 populated samples plus the U3-omitted site and 100 assembled units with the approved panel, fixtures, setup, stencil changes, X-ray, sensor attrition and shipping itemized separately. Confirm the actual 100-piece tier for C3659421, stock and lot traceability. No supplier approval, quote or order is recorded here.
