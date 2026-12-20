# Portside

A tiny USB-C CO₂ monitor for laptops. Plug it into the side of a MacBook and read the room from the menu bar.

**Status — pre-hardware.** The working design uses a Sensirion SCD40, a USB microcontroller and a vented housing. The laptop supplies power and handles the display. The first question is whether the air at the USB-C port represents the room.

![Portside simulations showing sensor temperature over time and modeled excess CO₂ by nose position](results/overview.svg)

## What to prototype first

- **Test the sampling location before laying out the PCB.** In the model, changing the downward breath angle from 40° to 50° moves the upright result from under 1 to roughly 460 ppm above the room. An accurate sensor can still sample the wrong air.
- **Compare two boards.** With a simulated 26 → 40 °C port cycle, narrowing the copper path and cutting a PCB slot reduces the sensor temperature swing by 42%. The same board runs 1.9 °C warmer at idle. Keep the regulator and controller near the plug and the sensor near the outer vent.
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
