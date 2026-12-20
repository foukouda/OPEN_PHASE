# Field coupling into the ADC inputs (openEMS, V1.0)

Run with `sim_champ.py` of the kicad-kibot skill and the `champ` part of `Simulation/simulation.json`: 0.2 mm mesh, 4 copper layers.

Voltage added at the IC1 inputs, µV rms, all harmonics up to 250 MHz:

| Source | Current U | Battery current | Voltage U |
| --- | --- | --- | --- |
| Boost switch node, 2 MHz | 0.004 | 0.002 | 0.03 |
| Boost output loop, 2 MHz (upper bound, under the numerical noise) | 0.15 | 0.26 | 0.18 |
| Phase U PWM, 12.6 V, 48 kHz, 50 ns edges | 0.07 | 0.006 | 1.5 |
| SCLK, 4 MHz, 3 ns edges | 0.005 | 0.002 | 0.013 |
| **Sum** | **0.23** | **0.27** | **1.7** |
| L1 leakage (upper bound: all its energy leaks), not in the sum | 2.6 | 6.9 | 3.2 |

One LSB of the AD7606C-18 is 76 µV on the ±10 V range.

## Limits

- Sources are added as if they were in phase: the sum is a maximum.
- SCLK is modelled from RN1 to IC1, including its track on L6 under the inputs. The J4 side (ADC_SCLK) is not.
- Phases V and W were not run, neither as sources nor as inputs.
- Not in the model: cables, connector and IC bodies, decoupling resonances, coupling through the supplies.
- A calculation, not a measurement.
