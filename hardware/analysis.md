# A0 sensitivity check

[Review the assembly estimate, shorter layout and bare-board thermal model](study/README.md)

Run `node hardware/sensitivity.js` from the repository root. This calculation reuses the [screening model](../docs/model.md) and separates the impacts of air composition, warm air and heat conducted through the plug. None of the temperatures or concentrations below are personal measurements.

## Why the top view appeared to line up

The [Flow simulation, section 3](https://www.cambridge.org/core/journals/flow/article/how-a-table-modulates-the-risk-of-airborne-transmission-between-facing-individuals/CDE77686D4184E9FCF9156E65896FF2F) imposed two directions, 45° down and 25° relative to the symmetry plane. Its figure 1 shows side and front views. The original Portside solver interpreted these as depression below horizontal and ±25° yaw in plan. **That mapping was an assumption.** Airflow directions measured from two projections do not directly give a universal yaw in plan. Head tilt, nostril geometry and drafts matter.

With the original upright coordinates, the bearing from nose center to inlet is atan(170/365) = 24.97°. From the left nostril, 9 mm off center, it is 23.80°. The peak-phase centerline passes about 9 mm outboard and 136 mm **above** that inlet at its fore-aft position. Looking straight down hides the largest miss.

| Interpretation, original inlet | Yaw | Down | Upright excess | Leaning excess |
|---|---:|---:|---:|---:|
| Original inputs | 25° | 45° | 38 ppm | 913 ppm |
| 25° literal angle to vertical plane at 45° depression | 36.70° | 45° | 6 ppm | 1,324 ppm |
| 25° from vertical in front view and 45° in side view | 25° | 42.19° | 5 ppm | 326 ppm |

For a true angle to the plane, sin(angle) = cos(depression) × sin(yaw). For the two projected angles, take lateral, forward and downward components proportional to tan(25°), 1 and 1. These are alternative readings of the geometry. The data do not identify which direction applies to an individual.

For A0, try x = −179 mm from center, using 152 mm half-width, about 3 mm exposed plug and 24 mm to U3. Inlet height stays at 8 mm for comparison, pending enclosure measurements. At a fixed 45° depression the estimated sustained excess is extremely sensitive to yaw.

| Outward yaw | Original upright | Original leaning | A0 upright | A0 leaning |
|---:|---:|---:|---:|---:|
| 15° | 16 | 61 | 13 | 37 |
| 20° | 32 | 308 | 32 | 220 |
| 25° | 38 | 913 | 42 | 767 |
| 30° | 25 | 1,559 | 31 | 1,545 |
| 35° | 9 | 1,519 | 13 | 1,769 |

All figures are ppm above 700 ppm. These are model sensitivities without probabilities. In the Flow study the mean 0.66 L jet rose before reaching a table 32 cm below the nose. Our simplified treatment of fast phases and surface reflection can exaggerate the leaning results. The model omits the laptop's convective plume.

## How much heat is in that air?

Use 32 °C nasal exhalation and 22 °C room air. The Flow paper used 32 °C and 25 °C. A [human experiment](https://pmc.ncbi.nlm.nih.gov/articles/pmid/18952009/) measured 30.6 ± 1.0 °C at the nostril exit during slow exhalation in a 22 °C room. At 0.66 L per breath and 15 breaths/min the sensible heat rate relative to the room is about 2 W, using 1.2 kg/m³ and 1,005 J/(kg·K). This omits latent heat in water vapor.

Assume the same mixing fraction for sensible heat and CO₂ with no heat exchange. A 1% fraction of exhaled air at 40,000 ppm adds **393 ppm and 0.10 °C**. Under the original assumptions +38 ppm and +913 ppm correspond to +0.010 and +0.232 °C of local air warming. The sensor package has its own thermal response. Using temperature as a breath detector would be unreliable.

## How much heat gets through USB-C?

Whole-machine power cannot give the plug temperature. Use a 22 °C room, a prescribed 26 → 40 °C plug-shell cycle and 25 mW/K contact conductance. The model also warms local ambient air by 5% of shell rise. Retain the [original model's](../docs/model.md) heat capacities and housing losses until measured.

For A0, budget 10 mA for the bridge, approximating the [MCP2221A's 3.0 V typical value](https://www.microchip.com/content/dam/mchp/documents/APID/ProductDocuments/DataSheets/MCP2221A-Data-Sheet-DS20005565D.pdf) at 3.3 V. Use [SCD40 typical currents](https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf) of 15 and 3.2 mA. Dissipate the 5 V to 3.3 V conversion loss on the plug end. Ignore quiescent and pull-up currents.

Use 0.32 mm total outer copper at 35 µm, 1.14 mm total inner copper at 18 µm, and 2.8 mm of 0.8 mm laminate at the slot. The 1.89 mm between inner plane edges is a proxy for the conductive length. An equivalent parallel conductance of 7.50 mW/K includes 0.60 mW/K bypass. Varying effective length from the 1.2 mm slot width to 4 mm gives 5.7–7.8 °C of sensor swing. Real heat spreads in three dimensions.

| At the 1.89 mm proxy length | 5 s sampling | 30 s sampling |
|---|---:|---:|
| USB power used by board | 125 mW | 66 mW |
| Sensor temperature at 10 min | 29.7 °C | 26.0 °C |
| Sensor temperature at 30 min | 36.7 °C | 33.0 °C |
| Heat entering PCB from plug at 10 min | −58 mW | −25 mW |
| Heat entering PCB from plug at 30 min | +21 mW | +55 mW |
| 30 min rise from warm host including local air | 9.0 °C | 9.0 °C |
| 30 min rise from board power alone | 5.7 °C | 2.0 °C |

At idle the laptop can cool the powered board. At load it can heat it. Lowering board power lowers absolute temperature. In this linear model it hardly changes the swing from the host.

**Next measurement.** Tape a fine thermocouple to the outside of the inserted shell. Log room, shell and sensor temperatures while alternating load and cooldown with an empty chair. Repeat with a person and unchanged workload. Track sensor-minus-reference CO₂ in both tests after co-location and a position swap. Sensor temperature alone cannot establish CO₂ drift in ppm.
