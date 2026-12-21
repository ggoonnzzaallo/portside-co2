# Portside A6 · five-unit engineering pilot

**Ready to request a quote. Hold production.** The first build is five bare SCD40 monitors plus a proposed sixth board with no sensor for unloaded rail tests. JLCPCB has to confirm the actual process and price. There is no released order or measured performance result in this revision.

[Supplier request](manufacturing/RFQ.md) · [Sign-off tracker](manufacturing/Signoff.csv) · [Assembly details](manufacturing/README.md) · [Test procedure](test/README.md) · [Firmware](firmware/README.md)

![KiCad view of A6 with simplified sensor and plug shapes](Board.png)

[Project](Portside-A6.kicad_pro) · [Schematic](Portside-A6.kicad_sch) · [Board](Portside-A6.kicad_pcb) · [CAM](manufacturing/A6-review-only.zip) · [BOM](BOM.csv) · [Placements](CPL.csv)

## Decision before ordering

1. Use the single-board CAM archive with BOM and CPL. The [panel](manufacturing/Panel.svg) is a proposal. Get a written, all-in quote with lead time, stock, itemized fixture, X-ray and selective assembly charges. Reject unreviewed substitutions. Confirm the [site map](manufacturing/Pilot-sites.csv) or agree a witness alternative.
2. Obtain the panel, cutter and fixture plan, actual stack and placement overlay. The [plug](https://jlcpcb.com/partdetail/Korean_HropartsElec-TYPE_C_31_G03/C840338) needs support. Confirm J1's contact and shell alignment, all LED cathodes, U1 and the sensor orientation.
3. Approve the final solder mask and [production stencil](https://jlcpcb.com/help/article/smt-stencil-data-prepared-for-smt-orders) with the actual sensor placement tolerance. Resolve MSL, cap temperature, handling, first-off inspection and X-ray acceptance. Keep the assembly on hold until the quote and returned files have owner approval. Bench tests follow receipt.

## What changed from [A5](https://github.com/ggoonnzzaallo/portside-co2/tree/8ac3e49f91748842df71902667987ea89da5f3df/hardware/A5)

| A5 concern | A6 implementation and evidence |
|---|---|
| U3 relief | Kept the outer toe, reduced land length on pins 10 and 11 from 1.65 to 1.55 mm and moved these two paste centers to 4.24 mm. Nominal mask gap is 0.341 mm. With 0.10 mm translation on each axis, 1° yaw and 0.05 mm mask shift on each axis the gap improves from 0.010 to 0.110 mm. The [tolerance calculation](manufacturing/relief.py) is a screen. Reduced pad area needs a wetting review. |
| Tab loading and silkscreen | Moved both webs and one C1 ground via. Removed test point rings and 0402 marks. The exported strokes are at least 0.15 mm. Bounding box clearance from the proposed cut webs is at least 0.56 mm for pads, tracks and vias. |
| Sleep counted as a fault | A cancelled transaction no longer consumes sensor retries. A native test with real USB and sensor code, mocked registers and simulated ticks passed 48 interruptions. Real fault latching remains active. |
| USB endpoint behavior | Stage reports separately, wait for idle and no pending completion, reset endpoints on interface selection, reject premature interface and class requests. Physical bus timing remains open. |
| Stale or missing telemetry | The live logger uses two-way synchronization and a monotonic rate estimate. Each of eight simulated clock rates retained 60/60 new samples, with and without jitter. A 120 s paced queue did not requalify. Test actual Mac latency and the new 11-field protocol together. |
| Thermal evidence | The analysis now marks direct tests inconclusive below a provisional 10 K shell rise over ambient in any repeat. The limit is a project choice for the intended 14 K load step. Absolute accuracy and recovery are separate. |
| Guard | Front opening narrowed and rear stops moved ahead of U3. Roof raised 0.6 mm. Both geometries pass a centered dry-fit screen including pitch. The fixture needs alignment within ±0.15 mm, roll within 0.5° and physical checks. No retention claim. Keep the first assemblies bare. |

The direct plug, 32.4 × 12.8 × 0.8 mm board, 16 order codes and 23 placements are retained. Estimated bare projection is 37.15 mm for 6.5 mm insertion. Verify neighboring cables, connector fit, LED visibility and strength before using it on a personal computer.

![Simulated A6 board temperature](test/Heat.png)

The [simulation](test/control.csv) at 0.125 mm grid spacing, 22 °C ambient and 26 → 40 °C plug predicts a 2.382 K load-related change in 30 s mode with the bridge, versus 3.509 K with a continuous plane. The 5 s mode reaches 32.94 °C under load. [Sensitivity](test/sensitivity.csv) · [Transient](test/cycle.csv). This is a bare-board model. It does not establish CO₂ bias. Both top-layer USB paths measure 7.1363 mm. The [impedance estimate](test/impedance.csv) is 91.0–95.3 Ω across the three sampled spacings.

## Budget and bench limits

[Five assemblies](pilot.csv) model at $193.72 or $195.93 including the unloaded board on the same panel. [100 starts](cost.csv) model at $18.97 each and $20.37 per good unit including $1 finishing and test and 98% yield. The $20 target needs an SCD40 at about $14.58 or equivalent savings. The assumed $14.9442 tier, finished yield, extra process charges, freight, duty and taxes need confirmation. These figures are estimates.

Test power and faults on a protected fixture first. Check [regulator limits](https://www.ti.com/lit/ds/symlink/tlv755p.pdf#page=4), [USB timing](https://www.alsa-project.org/files/pub/datasheets/usb/usb_20.pdf#page=187), [suspend current](https://compliance.usb.org/index.asp?UpdateFile=Electrical), LED balance, 30 mV peak-to-peak unloaded sensor rail and behavior on wake. Verify Mac and iPhone power, indicators and data access independently. No assigned production USB IDs, GNU build, real host test or sensor calibration is claimed.

## Reproduce

Run from hardware/A6 beside the A4 baseline. Use KiCad 10.0.8, with KIPY set to the interpreter providing pcbnew and KICAD_CLI if required. The [firmware guide](firmware/README.md) specifies driver revisions and compilers. Use ordinary Python 3 for the logger and NumPy, SciPy, matplotlib, Pillow, VTK, trimesh and rsvg-convert for optional simulations.

```sh
python3 manufacturing/verify.py
python3 manufacturing/relief.py
python3 manufacturing/panel.py
python3 cost.py
python3 test/replay.py
sh firmware/check.sh "$SCD" "$WCH/EVT/EXAM/SRC/Peripheral/inc"
sh firmware/target/check_link.sh
python3 guard/fit_check.py
python3 guard/fit_check.py --open
python3 guard/guard.py
python3 guard/plate.py
python3 test/impedance.py
python3 test/thermal.py
mkdir -p /tmp/portside-a6
PORTSIDE_MAPS=/tmp/portside-a6 python3 test/control.py
python3 test/heatmap.py /tmp/portside-a6 test/Heat.png
```

The verification script reruns ERC, DRC, connectivity, parity, plot, stack, placement and via checks, then compares all 12 archived manufacturing files with the fresh export. The CLI generator timestamps are excluded. Run the open-cap generator separately after saving the divided plate.
