# Portside design study 01

Can a sensor at the USB-C port represent room CO₂? Two independent models help choose the first experiments. All results here are computed. No port temperatures, breath directions or gas readings have been measured.

## 1. Heat conducted from the laptop

The simulation tracks the plug end of the PCB, the sensor and its PCB island, and the enclosure. It prescribes the temperature of the USB-C connector on the host. It does not solve a laptop heat sink or predict connector temperature from CPU power.

At plug-in all three nodes start at 22 °C. The port starts at 26 °C. At minute 10 the target rises to 40 °C, then returns to 26 °C at minute 30. The port follows a first-order response with a 150 s time constant. Run time is 45 min. Local air warms by 5% of the port rise above room. These are design assumptions. Published laptop surface measurements only inform the order of magnitude.

For each node the heat balance is

```math
C_i\frac{dT_i}{dt}=P_i+\sum_jG_{ij}(T_j-T_i).
```

| Node | Heat capacity (J/K) | Internal power (mW) | Loss to local air (mW/K) |
|---|---:|---:|---:|
| Plug PCB | 0.50 | 35 | 1.5 |
| Sensor island | 0.90 | 49.5 | 3.5 |
| Housing | 0.55 | 0 | 10 |

The sensor uses the SCD40 typical 15 mA periodic-mode current at 3.3 V. The thermal panel can also compare 3.2 mA at 3.3 V in low-power periodic mode. It holds regulator and controller losses fixed for that comparison. Peak current and voltage ripple require separate electrical checks. Other power, conductance and capacity values are provisional.

The port couples to the plug PCB at 25 mW/K. The plug PCB and sensor island couple to the housing at 6 and 3 mW/K, respectively. The board bridge is 4 mm long with 35 µm copper, 1 mm FR-4 and an extra 0.6 mW/K parallel path. Sum the copper widths across all layers. These equivalent cross sections describe test geometries and do not establish routability or strength.

| Bridge | Total copper width | FR-4 width | Combined conductance |
|---|---:|---:|---:|
| Full copper | 16 mm | 12 mm | 56.1 mW/K |
| Slotted | 0.8 mm | 2 mm | 3.48 mW/K |

The model uses $G=\sum kA/L + G_{bypass}$ with nominal conductivities of 390 W/(m·K) for copper and 0.30 W/(m·K) for laminate. A slot also reduces the ability to dump sensor heat back into a cold laptop.

| Model result | Full copper | Slotted |
|---|---:|---:|
| Sensor at 10 min | 27.7 °C | 29.6 °C |
| Sensor at 30 min | 37.3 °C | 35.2 °C |
| Change, 10 to 30 min | 9.6 °C | 5.6 °C |
| Rise at 30 min from device power alone | 2.9 °C | 6.1 °C |
| Rise at 30 min from host alone, including warm air | 12.3 °C | 7.1 °C |

The last two rows isolate the sources by setting either the port to room temperature or device power to zero. They sum to the 30-minute temperature rise above room, up to rounding.

**Sensitivity.** The [243 paired runs](../results/heat_sweep.csv) cross plug conductance (8, 25, 80 mW/K), air loss multiplier (0.7, 1, 1.4), local warming fraction (0, 0.05, 0.15), bypass (0.2, 0.6, 2 mW/K) and bridge length (3, 4, 5 mm). The slotted layout reduces the modeled swing by 19–61%, median 38%. These are parameter choices, with no probability assigned. [Default temperature history](../results/transient.csv)

**Unknown gas error.** Sensirion recommends thermal separation even if temperature and humidity are unused. The temperature-offset register adjusts those two outputs and does not calibrate CO₂. Neither the CO₂ accuracy specification nor the sensor temperature swing provides a ppm-per-degree slope. Temperature effects and direct breath enrichment cannot be added together without calibration.

## 2. Direct exhaled CO₂ at the inlet

The 13-inch M2 MacBook Air measures 304.1 × 215 mm in plan. Use the front-edge midpoint as the origin, positive x to the right, positive y toward the hinge, z up from the desk. The assumed inlet is at (−170, 165, 8) mm, about 18 mm beyond the left edge. Verify the exact USB-C position and inlet height on hardware. A single reflecting plane at z = 6 mm approximates the desk and laptop surface.

Default nose position is (0, −200, 470) mm upright or (0, −90, 320) mm leaning in. A four-second breathing cycle contains a 2.4 s half-sine exhalation of 0.66 L at 32 °C. The two 1.18 cm² outlets are centered 18 mm apart, aimed 45° below horizontal and spread ±25° in plan. Angles are fixed in desk coordinates. Direct exhalate is assumed to contain 40,000 ppm against 700 ppm room air. A 1% contribution of exhaled air in the sample therefore adds 393 ppm. This mixing calculation is independent of the trajectory model.

### Approximation

[model.js](../sim/model.js) integrates a buoyant jet for each of 24 exhalation phases and both nostrils. Each phase is treated as a steady jet weighted by its share of the exhaled volume. This simplifies the flow considerably. It cannot reproduce individual puffs, inhalation or turbulent intermittency.

Let $Q$ be volume flux, $\mathbf M$ kinematic momentum flux, $\mathbf U$ the draft, $b$ an equivalent jet radius and $\alpha=0.065$ the entrainment coefficient. For outlet area $A$, each phase starts at speed $Q_0/A$. Along each path,

```math
\mathbf u=\mathbf M/Q,\quad b=\sqrt{Q/(\pi |\mathbf u|)},\quad
dt=ds/|\mathbf u|,\quad dQ=2\pi b\alpha|\mathbf u-\mathbf U|ds.
```

```math
d\mathbf M=\mathbf U\,dQ+\hat{\mathbf z}\,g'Q_0dt,\qquad
g'=g(T_{exh}-T_{room})/T_{room,K}.
```

The buoyancy approximation includes temperature alone. Steps are at most 3 mm or 0.8 radii, whichever is smaller. Paths terminate at about 1.8 m of travel, 12 s, or 0.4 m above the source. The plane removes downward momentum on contact. A reflected image approximates zero normal tracer flux. It cannot resolve how long the jet stays attached to a surface.

For each segment, distribute the time-averaged source rate $R$ times the local residence time $dt$ as a normalized 3D Gaussian centered at the segment midpoint. Its assumed standard deviation is $0.55b$. Sum the volume fractions and multiply by the difference between exhaled and ambient CO₂. In the formula below the image terms are implicit.

```math
\Delta C(\mathbf x)=(C_{exh}-C_{room})\sum_i R_i\,dt_i\,
\frac{\exp[-|\mathbf x-\mathbf x_i|^2/(2\sigma_i^2)]}{(2\pi)^{3/2}\sigma_i^3}.
```

For an abrupt step in the **mean** local concentration, the excess indicated after time $t$ is $\Delta C(1-e^{-t/60})$ with time in seconds. This uses the typical SCD40 response in periodic mode. It neglects transport delay and enclosure exchange. The 30-second low-power option only changes the heat panel. Sustained enrichment survives smoothing.

| [Example](../results/postures.csv) | Nose to inlet | Sustained extra | Extra after 3 min | Total after 3 min |
|---|---:|---:|---:|---:|
| Upright | 61 cm | +38 ppm | +36 ppm | 736 ppm |
| Leaning in | 44 cm | +913 ppm | +867 ppm | 1,567 ppm |

**Do not treat those examples as expected personal readings.** At the upright position, changing the downward angle from 40° to 45° to 50° gives about 1, 38 and 463 ppm of local excess. Removing the plane in a sensitivity check lowers the 45° leaning case from 913 to 481 ppm. The [angle sweep](../results/angles.csv) shows how much this boundary assumption matters.

### Placement sweep

Each posture gets 405 combinations of volume (0.50, 0.66, 0.85 L), downward angle (35–55° in 5° increments), head turn (−15°, 0°, +15°), cross-draft (−5, 0, +5 cm/s) and entrainment coefficient (0.05, 0.065, 0.08). Count cases with sustained extra CO₂ above 50 ppm. This is a design threshold for added bias, independent of intrinsic sensor accuracy. Cases have equal weight by construction. Counts are neither probabilities nor typical-use forecasts.

| Inlet | Upright / 405 | Leaning / 405 | Combined / 810 |
|---|---:|---:|---:|
| Left port | 104 | 207 | 311 |
| 15 mm toward hinge | 107 | 219 | 326 |
| Desk, 55 cm left of centerline | 27 | 8 | 35 |

The desk case changes only x, moving 38 cm farther left than the direct plug. It does not model a new thermal path. [All combinations](../results/breath_sweep.csv)

**Limits.** This is a reduced-order screening model. The laptop step, screen, hands, body plume, laptop-driven convection, indoor ventilation patterns, humidity effects, recirculation and speech are unresolved. The two mouth cases are illustrative single jets with a 2.5 cm² outlet at 34 °C. Near-zero modeled excess means the direct plume misses the port. The room can still accumulate CO₂. Values above 2,000 ppm total fall outside the SCD40 specified accuracy interval.

## 3. Checks and first experiment

Run `node sim/run.js` to reproduce the tables, dashboard and CSVs. The command checks energy balance, a zero-power equilibrium, thermal superposition, time-step refinement, breath-source normalization, left/right symmetry, zero tracer, and convergence of the example cases. The thermal step is 0.5 s. Doubling the breath resolution to 48 phases with 1.5 mm steps changes the upright and leaning examples to +37 and +904 ppm. The colored map uses a coarser 12-phase, 6 mm grid for speed. The dot readout and sweeps use 24 phases. Numerical consistency does not establish physical accuracy.

As a rough trajectory check, a 1 L free jet with reduced gravity 0.415 m/s² gives a flux-weighted mean of individual maximum drops of 0.40 m. The Flow paper below reports a comparable scale for a mean trajectory. The statistics differ. In particular, the paper's 0.66 L mean jet turned upward before reaching a table 32 cm below the nose, while some fast phases here touch the plane. Treat near-table concentrations with caution.

1. **Before designing a PCB**, tape a fine thermocouple to the outside of a plugged-in USB-C shell. Log ambient, shell and local air at idle, under sustained load and during cooldown. Include charging and both ports. Measure actual nose-to-desk and front-edge distances.
2. **Separate placement from heating.** Co-locate two CO₂ meters in well-mixed air to establish offset and noise. Position a remote-wired sensor at the intended port inlet without thermal contact. Place the reference at head height outside the exhalation path, over 50 cm away from people. Hold workload constant. Alternate empty-chair, upright, leaning and talking blocks of at least five minutes. Log at five-second intervals. Repeat with instruments swapped and compare the final two minutes of each block after subtracting the co-location offset.
3. **Isolate thermal bias.** Repeat the 45-minute load cycle with no person nearby, both PCB layouts and a stable, independently monitored CO₂ concentration. Log plug and island temperature, supply voltage, pressure, sensor CO₂ and reference CO₂. Compare changes in sensor-minus-reference versus idle, including transient peaks. Repeat cycles, swap units and quantify repeatability. Check power integrity and humidity before attributing residuals to heat.
4. **Decision.** A provisional target is under 50 ppm additional sustained bias from each mechanism. At 700 ppm the SCD40 accuracy specification alone is ±85 ppm under its stated conditions. Use paired differences and repeats, or a better reference if uncertainty masks the effect. If normal use repeatedly fails, test the same unit on a USB hub farther to the side before changing the PCB.

## Sources

- [Apple, MacBook Air (M2, 2022) technical specifications](https://support.apple.com/en-us/111867) for overall dimensions.
- [Notebookcheck, MacBook Air M2 temperature measurements](https://www.notebookcheck.net/Apple-MacBook-Air-M2-Entry-Review-A-very-good-but-too-expensive-daily-MacBook.636637.0.html) for surface-temperature context. USB-C boundary conditions remain assumptions.
- [Sensirion, SCD4x datasheet v1.7](https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf) tables 1 and 4, sections 3.6–3.7 for response, accuracy, electrical operation and offsets.
- [Sensirion, SCD4x design-in guide](https://sensirion.com/media/documents/0D0C9129/623B1183/Sensirion_CO2_Sensors_SCD4x_design-in_guide.pdf) sections 1.1–1.3 for airflow, slots and thermal isolation.
- [How a table modulates the risk of airborne transmission between facing individuals, Flow](https://www.cambridge.org/core/journals/flow/article/how-a-table-modulates-the-risk-of-airborne-transmission-between-facing-individuals/CDE77686D4184E9FCF9156E65896FF2F) sections 2–3 for nasal geometry, temperature, volume, cycle duration and table interaction. The present solver and its CO₂ estimates are independent of that study.
- [Human exhalation characterization with the aid of schlieren imaging technique](https://pmc.ncbi.nlm.nih.gov/articles/PMC7111220/) for measured variation in exhalation direction.
- [UK HSE, using CO₂ monitors](https://www.hse.gov.uk/ventilation/using-co2-monitors.htm) for reference positioning.
