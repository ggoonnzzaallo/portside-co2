# Portside A0

[Review the assembly estimate, shorter layout and bare-board thermal model](study/README.md)

**Routed prototype. Hold fabrication for connector fit.** Open [Portside-A0.kicad_pro](Portside-A0.kicad_pro) with KiCad 10. Install the stock footprints and 3D models, and keep this directory together. For [Backplane](https://github.com/BackplaneWorks/Backplane), add this directory as an existing KiCad project. This revision was verified in KiCad 10.0.8.

![A0 board with the plug on the left and the sensor to the right of the slot](Portside-A0.png)

The plug and sensor in the render are approximate envelopes. Use the manufacturers' drawings for fit. The sensor needs free airflow over the top membrane. Mount it facing up. With the plug flipped, the sensor may hit the desk.

[View the schematic](schematic.svg) · [Editable schematic](Portside-A0.kicad_sch) · [Routed board](Portside-A0.kicad_pcb) · [Draft BOM](BOM.csv) · [Draft placements](CPL.csv) · [Heat and breathing](analysis.md)

## What to build

Use two SCD40 boards to compare port air against a reference away from the user. Swap their locations after establishing the offset side by side. Try the SCD41 on the same layout if measurements above 2,000 ppm or single shots matter. A more accurate sensor will still measure any exhaled air at the inlet.

| One part at U3 | Specified range | Stated accuracy at 1,000 ppm | Implication |
|---|---:|---:|---|
| [SCD40-D-R2](https://jlcpcb.com/partdetail/Sensirion-SCD40_DR2/C3659421) | 400–2,000 ppm | ±100 ppm | Default assembly, C3659421 |
| [SCD41-D-R2](https://jlcpcb.com/partdetail/Sensirion-SCD41_DR2/C3659294) | 400–5,000 ppm | ±75 ppm | Same footprint, C3659294, single shots |
| SCD43-D-R2 | 400–5,000 ppm | ±60 ppm | Same family, confirm sourcing and assembly before substituting |
| [STCC4-D-R3](https://jlcpcb.com/partdetail/Sensirion-STCC4_DR3/C49191471) | 400–5,000 ppm | ±200 ppm | Smaller thermal-conductivity sensor. Requires a new layout and temperature/humidity compensation, e.g. SHT4x |

Values use each datasheet's test conditions. Check calibration exposure and warm-up for intermittent laptop use. The STCC4 can need an hour after a long idle. See [SCD4x tables 1, 4 and 6](https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf) and [STCC4 sections 1–2](https://sensirion.com/media/documents/6AED4B15/69295E41/CD_DS_STCC4_D1.pdf).

### Circuit

- J1 is a captive USB-C plug. A5 has one 5.1 kΩ pull-down, B5 is open and A6/A7 carry USB 2.0. The remaining high-speed and sideband pins are unused. D1 protects the data lines. D+ and D− run on the top layer with no vias.
- U2 regulates VBUS to 3.3 V. U1 is a [Microchip MCP2221A](https://www.microchip.com/content/dam/mchp/documents/APID/ProductDocuments/DataSheets/MCP2221A-Data-Sheet-DS20005565D.pdf) USB–I²C bridge with VDD and VUSB tied to 3.3 V per figure 1-5. This avoids developing device firmware. The host still needs to send sensor commands over HID, honor conversion delays and verify CRCs. Start with 100 kHz I²C at address 0x62.
- The sensor center is 24 mm from the PCB shoulder. A 1.2 × 11.2 mm through-slot leaves two 1.4 mm webs. Power and I²C cross opposite webs. The two ground pours on In1.Cu connect via narrow tracks. See the [thermal calculation](analysis.md).
- Front probes TP1, TP2 and TP3 carry ground, VBUS and 3.3 V. Back probes TP4 and TP5 carry SCL and SDA.

### JLCPCB review

Nominal 31.56 × 14 mm including the 0.96 mm tongue. The rectangular body is 30.6 × 14 mm. Target four-layer 0.80 mm FR-4, nominal 1 oz outer / 0.5 oz inner copper, ENIG. Design rules use 0.15 mm track and clearance minima, 0.20 mm copper to routed edge, 0.54/0.25 mm through vias. Confirm the stack and USB pair geometry before fab.

1. **Check the plug on bare boards first.** Buy J1 separately, Molex 1054440001. The [sales drawing](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/105/105444/1054440001_sd.pdf) calls for 0.80 ±0.03 mm. [JLCPCB's standard tolerance](https://jlcpcb.com/capabilities/Capab) is ±0.10 mm. Ask about control of finished thickness at the tongue, the 0.30 mm internal corner radii, profile accuracy and panel tabs. Measure samples and check seated depth, contact overlap on both faces, shield soldering, plug strain, the neighboring port and desk clearance. If the fit cannot be controlled, change J1 and its footprint before an assembly run.
2. **Review the custom lands.** On 0.50 mm pitch, the plug lands are 0.35 mm wide for a 0.15 mm gap. A1, A12, B1 and B12 step down to 0.25 mm near the routed shoulders. The footprint departs from the nominal manufacturer pattern. Inspect the solder joints on a test piece. J1 has no paste apertures. Hand-solder it after top-side assembly.
3. **Check all 13 placements.** The draft [BOM](BOM.csv) and [CPL](CPL.csv) cover top-side SMT only. Both SCD40 and SCD41 listings specify Standard assembly with X-ray. Check stock, minimum buys, pin 1, especially U3's membrane notch, stencil, vendor rotations and panelization. The CPL uses KiCad absolute millimeters with the same origin as an absolute Gerber export. Keep U3 to one reflow cycle, keep its cover dry, and avoid board washing.
4. **Power test.** Check for shorts, then use a current-limited fixture. Scope the rail at U3 through a reading. Sensirion lists 205 mA maximum peak at 3.3 V and 30 mV peak-to-peak maximum ripple on the unloaded supply. Check effective output capacitance and loaded droop. Verify current descriptors, suspend, resume and both plug orientations with clearance. U3 has no separate power gate. Test the Mac host application and compare both sampling intervals before committing to an enclosure.

### Checks

KiCad 10.0.8 returned zero ERC and DRC errors or warnings, zero unconnected pads and zero schematic parity issues under the project rules. A test Gerber and drill export succeeded. The top paste designators matched the CPL and all populated BOM references. Assembly orientation and physical performance still need verification.

```sh
cd hardware
kicad-cli sch erc --exit-code-violations -o /tmp/portside-erc.rpt Portside-A0.kicad_sch
kicad-cli pcb drc --refill-zones --schematic-parity --exit-code-violations -o /tmp/portside-drc.rpt Portside-A0.kicad_pcb
node sensitivity.js
```

The project-local plug footprint derives from KiCad's Connector_USB USB_C_Plug_Molex_105444. Changes include the land widths, relieved outer grounds, hand-solder paste layers and simplified model. This footprint retains the [KiCad libraries license and exception](https://www.kicad.org/libraries/license/) under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The project includes custom schematic symbols and two illustrative VRML models.
