# Portside

A tiny USB-C CO₂ monitor for laptops. Plug it into the side of a MacBook and read the room from the menu bar.

**[A0 is routed in KiCad](hardware/).** The first prototype uses a Sensirion SCD40 or SCD41 and an MCP2221A USB–I²C bridge. Check fit of the direct USB-C plug before fabrication. A vented housing and menu-bar app are planned.

[Five-board budget and compact layout](hardware/study/) · [Board and parts](hardware/README.md) · [Schematic](hardware/schematic.svg) · [A0 heat and breath assumptions](hardware/analysis.md)

![Portside simulations showing sensor temperature over time and modeled excess CO₂ by nose position](results/overview.svg)

## What to prototype first

- **Test the sampling location before ordering assembled boards.** In the model, changing the downward breath angle from 40° to 50° moves the upright result from under 1 to roughly 460 ppm above the room. An accurate sensor can still sample the wrong air.
- **Compare the original study geometries.** With a simulated 26 → 40 °C port cycle, narrowing the copper path and cutting a PCB slot reduces the sensor temperature swing by 42%. The same board runs 1.9 °C warmer at idle. The routed A0 has a shorter copper path across the slot. The [enclosed approximation](hardware/analysis.md) gives about 7 °C swing and the [bare-board copper model](hardware/study/) gives 2.3 °C. Both need measurements.
- **Keep a desk position available for comparison.** Moving 15 mm toward the hinge gave little benefit in the sweep. Test a USB hub farther to the side if direct plug-in fails.

These are uncalibrated scenarios. The heat model outputs temperature. Converting it to CO₂ error takes a reference test. The breath model estimates local enrichment above a fixed background and omits room recirculation.

## Run the study

Use Node.js 18 or newer. No packages or network access are needed.

```sh
node sim/run.js
```

Open **dist/Portside.html** in a browser. Try **Lean in**, change the down angle by 5°, then move the inlet to the desk. The same command runs numerical checks and regenerates the chart and CSV files.

[Model, sources and test plan](docs/model.md) · [Simulation code](sim/model.js) · [Raw results](results/)

### First measurements

Record the plug-shell temperature during idle, sustained load and cooldown. Measure nose height above the desk and the horizontal distance back from the laptop's front edge. Replace the assumed inputs in the simulator. For the first gas test, compare a sensor at the port with a second unit away from the user, then swap units.
