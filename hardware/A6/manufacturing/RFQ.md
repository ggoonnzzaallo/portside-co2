# Portside A6 | Quote and engineering review only

Please quote five fully assembled CO₂ monitors and one additional rail-test board without U3. Also quote 100 fully assembled units separately. **Hold fabrication, stencil printing, assembly, purchases and substitutions until written release.**

Use Standard PCBA, top side only. Please return a marked-up panel, placement preview, mask and stencil overlays, process limits and itemized pricing. Include fixture, engineering, stencil changes, setup, component attrition, X-ray, depaneling, packing, freight and lead time. Confirm available stock, lot history and effective price of the SCD40-D-R2 C3659421 at both quantities.

## Inputs and panel

Use the single-board Gerber ZIP, BOM.csv and CPL.csv together. All dimensions are mm. The board is 32.4 × 12.8 × 0.8, four layers, ENIG, 1 oz outer and 0.5 oz inner. Please confirm finished thickness, actual copper, dielectric spacing, tenting and the available stack. Preserve exposed bottom test points including TP10/11. Please return an impedance estimate for 0.18 mm USB traces referenced to In1.

Please generate the production panel and matched placements. Panel.svg is a proposal only. The 112.8 × 96 array has 10 mm end rails, 6 mm sides, 2 mm routed lanes and outward plug pockets. Confirm support for printing and routing. Can you populate L1–L5 completely and R5 without U3 or U3 paste, with R1–R4 blank and unpasted? This is 137 placements. If selective assembly is unavailable, quote five complete units and propose a separately priced unloaded test option. Do not omit any sensors from the five.

- Check the first 1.60 mm wide retaining web at 3.10 mm from the USB edge and the second 2.00 mm web at 19.70 mm. Review both sides and orientations for cutter sweep around C1, U2, C6, D2 and U3. Confirm clamping, dust control, final edge tolerance and clearance at J1's 0.20 mm shield-copper setback. Please quote precision routing if needed. No snapping or V-cuts.
- J1 is HRO TYPE-C-31-G-03 C840338. Confirm seating, orientation, shell anchors, all pins and support fixture through reflow. The nominal overhang is 11.25 mm. The CPL already uses the body midpoint (115.55, −90.00). Do not add another X offset. Show the actual pickup and placement overlay for J1, U1, U3 and the LED cathodes.

## SCD40 process hold

- Return dimensioned U3 copper, mask and final paste data before printing. Pins 10 and 11 have 1.55 × 0.85 lands at 4.325 normal offset. Check wetting and the 0.60 diameter keep-free circle at (143.41, −92.94) in Gerber coordinates. Provide component placement X/Y and rotation limits, mask and stencil registration, stencil thickness, solder and flux spread. Confirm adequate coverage and a clear pressure relief after reflow.
- The 20 perimeter apertures are 1.25 × 0.55 rectangles at 4.10 normal offset except 10 and 11 at 4.24. The four central apertures are 1.80 squares centered at ±1.20 in each axis. Flag any automatic edits. Confirm the unloaded site has no U3 paste.
- Please reconcile the reel label, storage and floor life with Sensirion MSL 1 and your MSL 3 listing before any bake. Use centered plastic nozzle contact under 4.4 mm OD with no membrane imprint. Keep the membrane dry, clean and uncompressed.
- One IR or convection reflow. Average ramp up <3 °C/s, time above 220 °C <60 s, peak ≤245 °C for <30 s and cooling above liquidus <4 °C/s. Please confirm actual cap and pad temperature control. No wash, extra flux, vapor phase or repeat reflow.
- Confirm first-off paste inspection, X-ray coverage and criteria for opens, bridging and voids, plus membrane and plug inspection. Return first-panel inspection records before progressing beyond the approved pilot quantity.

Reference documents include [Sensirion Fig. 4 and Table 41](https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf) and [handling instructions](https://sensirion.com/media/documents/170361AA/67AB03AA/Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf). Please itemize exceptions and hold for approval.
