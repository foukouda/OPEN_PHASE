<p align="center" width="100%">
  <img alt="Logo" width="33%" src="Logos/LOGO.svg">
</p>

<h1 align="center">${PROJECT_NAME} – ${BOARD_NAME}</h1>

<p align="center">
  3-phase inline current and voltage sensing PCB for BLDC drone motors (INA241A4 + AD7606C-18)
</p>

<p align="center">
  Sub-project of <a href="https://opentruslab.vercel.app/">OPEN THRUST LAB</a>
</p>

<p align="center" width="100%">
  <a href="https://github.com/foukouda/OPEN_PHASE/actions/workflows/ci.yaml">
    <img alt="CI" src="https://github.com/foukouda/OPEN_PHASE/actions/workflows/ci.yaml/badge.svg?branch=dev">
  </a>
  <a href="LICENSE">
    <img alt="License: CERN-OHL-P v2" src="https://img.shields.io/badge/License-CERN--OHL--P%20v2-blue">
  </a>
  <img alt="KiCad 10" src="https://img.shields.io/badge/KiCad-10-brightgreen">
  <img alt="Status" src="https://img.shields.io/badge/Status-Work%20in%20progress-orange">
</p>

<p align="center">
  <img alt="3D Top Angled" src="${png_3d_viewer_angled_top_outpath}" width="45%">
&nbsp; &nbsp; &nbsp; &nbsp;
  <img alt="3D Bottom Angled" src="${png_3d_viewer_angled_bottom_outpath}" width="45%">
</p>

<p align="center">
  <img alt="OPEN_PHASE 3D animation" src="Images/OPEN_PHASE-spin.webp" width="50%">
  <br><sub>Full-resolution video, 60 fps: <a href="Images/OPEN_PHASE.mp4">Images/OPEN_PHASE.mp4</a> (KiCad raytracing, <code>kicad-cli pcb render</code>)</sub>
</p>

***

## OVERVIEW

**${PROJECT_NAME}** is an open-hardware measurement board developed as part of **OPEN THRUST LAB**, a community-driven project building open-source test benches for drone motor characterization.

The board is inserted between the ESC and a 3-phase BLDC motor (two Amass **MR60PW** connectors) and between the battery and the ESC (two Amass **XT60PW** connectors). On each motor phase (U, V, W) and on the battery line (B) it measures:

- the **current**, with a 1 mΩ four-terminal shunt (Isabellenhütte PBV-R001) and a **TI INA241A4** current-sense amplifier (100 V/V, enhanced PWM rejection, bidirectional around a 2.5 V reference);
- the **voltage**, with a 40.2 kΩ / 10 kΩ divider.

The eight signals are sampled **simultaneously** by an **Analog Devices AD7606C-18** (8 channels, 18 bits, 1 MSPS), so that power, efficiency and ESC behaviour can be computed from time-aligned Vu/Vv/Vw, Iu/Iv/Iw and the battery voltage and current Vb/Ib.

The board only needs **3.3 V**. An LT8362 boost converter (2 MHz) makes 6 V, and two LT3045-1 ultralow-noise LDOs make the analog rails. Each LDO has its SET pin driven by an LTC6655 precision reference, so the LDO works as a low-noise buffer for the reference: **+5VA** (ADC and amplifier supply) and **+2.5VA** (ADC reference and amplifier zero-current level).

> This project was first published as **PhaseSense-8586**, after the first version of the design (INA240 + ADS8586S). The schematic now uses the **INA241A4** and the **AD7606C-18**; everything in this README is taken from the current netlist.

***

## STATUS

This revision has **no ERC / DRC error left**, but it is **not ordered yet**: every fitted part has a manufacturer part number, but there is no firmware. What is in the repository today:

| Area | State |
| --- | --- |
| Analog front-end (shunts, INA241A4, dividers, input filters) | Drawn and routed |
| AD7606C-18 supply, reference and analog inputs | Drawn and routed |
| AD7606C-18 digital interface (CONVST, BUSY, CS, SCLK, SDI, DOUTA–D, RESET, FRSTDATA) | Drawn: software mode (OS0–2 high), serial (PAR/SER SEL high), external reference (REF SELECT low), to the host connector J4. Drawn and routed |
| +3.3V input | J4 pin 1, from the host, through the ferrite bead FB1, with the ESD diode D10 |
| J4 ESD protection | D7, D8, D9 (TPD4E05U06), one channel on each signal. RN2 = 220 Ω to slow the DOUTA–D edges |
| Fan output | J6, JST PH 2-pin: 5 V from IC11 (TPS7A2550, linear regulator) on +6V, always on, for a 5 V fan of 0.1 A or less. Drawn and routed |
| Power supply (LT8362, LTC6655, LT3045-1) | Drawn and routed. D6 (PMEG2020EH, +3.3V to +5VA) keeps AVCC within 0.3 V of VDRIVE at power-up |
| BOM | Manufacturer and part number on every fitted part (`Manufacturer_Name`, `Manufacturer_Part_Number`). Passives: Murata / Samsung MLCC, Yageo for the 620 pF of C25 / C29 / C33 (C0G for the filters, X7R / X5R rated 16 V or more on the 5–6 V rails), Yageo RC 1 % thick film (the tolerance of simulation 08), Bourns CAT16 arrays. LEDs Würth 150060RS75000, J4 Würth 61301621021, J6 JST B2B-PH-K-S(LF)(SN), IC11 TI TPS7A2550DRVR |
| ERC / DRC | ERC 0; DRC 0 errors, 0 warnings; schematic parity 0. CI runs the `PRELIMINARY` variant (no ERC/DRC gate) |

See [DESIGN REVIEW](#design-review) for the points found while documenting and simulating the design.

***

## SPECIFICATIONS

### Electrical specifications

| Parameter | Value |
| --- | --- |
| Input voltage | 3.3 V (LT8362 input range starts at 2.8 V) |
| Boost output — LT8362 | 5.98 V, 2 MHz (RT = 20 kΩ), FBX divider R5/R6 = 1 MΩ / 365 kΩ |
| Analog supply +5VA | 5.000 V — LTC6655-5 (IC7) driving the SET pin of an LT3045-1 (IC8) through R8 = 1 kΩ |
| Reference rail +2.5VA | 2.500 V — LTC6655-2.5 (IC3) driving the SET pin of an LT3045-1 (IC9) through R11 = 1 kΩ |
| Digital supply (AD7606C VDRIVE) | 3.3 V, from the host |
| ADC | AD7606C-18, 8-channel simultaneous sampling, 18 bits, 1 MSPS, external reference on REFIN/REFOUT |
| Current sensing | 4 × PBV-R001 1 mΩ shunt + INA241A4 (100 V/V): **100 mV/A**, zero current = 2.5 V. Version A4 of the silkscreen table, for small motors (1205.5 on 1S); A2 (20 mV/A) for large motors |
| Current range | The amplifier output swing allows about ±23 A (18 A peak in the version table). Connectors: 35 A continuous on the phases (MR60PW), 30 A on the battery line (XT60PW) |
| Voltage sensing | 4 × divider 40.2 kΩ / 10 kΩ: 0.1992 V/V unloaded, **0.1977 V/V** with the AD7606C input impedance |
| Voltage range | 50 V on a ±10 V ADC range (25.2 V for a 6S pack gives 4.98 V) |
| Current channel bandwidth | Phases: 28.1 kHz (phase U: R15 = 33 Ω, R16 = 9.1 kΩ, C25 = 620 pF). Battery line: 17.5 kHz (C42 = 1 nF) |
| Voltage channel bandwidth | 48.5 kHz (phase U: divider + Re1 = 1 kΩ, R19 = 9.1 kΩ, C31 = 180 pF) |
| Phase connectors | 2 × Amass MR60PW (J1 = IN-U/V/W from the ESC, J2 = OUT-U/V/W to the motor), 35 A |
| Battery connectors | 2 × Amass XT60PW (J3 = IN-B from the battery, J5 = OUT-B to the ESC), 30 A |
| Fan connector | J6, JST PH 2.0 mm vertical (B2B-PH-K-S): pin 1 = +5 V, pin 2 = GND. 5 V fan, 2 wires, 0.1 A max. Check the wire order of the fan cable: pin 1 is on the side of the FAN 5V label |

### ADC channel assignment

| AD7606C input | Signal | Source |
| --- | --- | --- |
| V1 | Battery voltage | OUT-B, R32 / R33, Re4, C40, R34 |
| V2 | Battery current | R9 shunt, IC10, R30, C42, R31 |
| V3 | Phase W voltage | OUT-W, R27 / R28, Re3, C34, R29 |
| V4 | Phase W current | R7 shunt, IC6, R25, C33, R26 |
| V5 | Phase V voltage | OUT-V, R22 / R23, Re2, C32, R24 |
| V6 | Phase V current | R4 shunt, IC4, R20, C29, R21 |
| V7 | Phase U voltage | OUT-U, R17 / R18, Re1, C31, R19 |
| V8 | Phase U current | R1 shunt, IC2, R15, C25, R16 |

The four channels have the same parts, except the current filter capacitor (620 pF on the phases, 1 nF on the battery line), and are numbered alike: Rn = 33 Ω and Rn+1 = 9.1 kΩ (current filter), Rn+2 / Rn+3 = divider, Rn+4 = 9.1 kΩ (voltage filter), with n = 15 (U), 20 (V), 25 (W), 30 (B). Re1 … Re4 are the 1 kΩ series resistors of the voltage filters.

Current sign: IN+ of each INA241 is on the output side of the shunt (J2 for the phases, J5 for the battery), so a current flowing **from J1 to J2**, or from J3 to J5, **lowers** the output: `V = 2.5 V − 100 mV/A × I(J1→J2)`. The voltage is measured on the same output side of the shunt.

### Power budget

Power chain: **+3.3 V (host) → LT8362 → +6 V → LTC6655 + LT3045-1 → +5VA / +2.5VA**; fan: **+6 V → IC11 TPS7A2550 → 5 V on J6**

| Load | Rail | Typical current |
| --- | --- | --- |
| AD7606C-18 AVCC (datasheet: 8.5 mA at 10 kSPS, 45 mA at 1 MSPS) | +5VA | 8.5 – 45 mA |
| 4 × INA241A4 (2.5 mA each) | +5VA | 10 mA |
| 2 × LTC6655 (5 mA each) and 2 × LT3045-1 | +6V | ≈ 13 mA |
| **Total on +6V** (simulated, 1 MSPS) | **+6V** | **68 mA** |
| AD7606C-18 VDRIVE | +3.3V | < 2 mA |
| **Board total** (simulated, 1 MSPS) | **+3.3V** | **≈ 133 mA (0.44 W)** |
| Fan on J6 (5 V from IC11, linear: 0.1 W lost in IC11) | +6V | 0.1 A max |
| **Board total with a 0.1 A fan** (boost efficiency 85 % assumed, not simulated) | **+3.3V** | **≈ 0.35 A (1.15 W)** |

### Physical specifications

| Parameter | Value |
| --- | --- |
| Project name | ${PROJECT_NAME} |
| Board name | ${BOARD_NAME} |
| Parent project | OPEN THRUST LAB |
| CAD tool | KiCad 10 |
| Automation tooling | KiBot + GitHub Actions |
| Hardware licence | CERN-OHL-P v2 |
| Dimensions | ${bb_w_mm} × ${bb_h_mm} mm |
| Stackup | 4 layers, 1.66 mm, 70 µm outer copper, ENIG |
| Mounting holes | 4 × M3, connected to GND |

***

## SCHEMATIC ARCHITECTURE

Five functional hierarchical sheets (under `Project Architecture`), plus the documentation sheets (Block Diagram, Power - Sequencing, Revision History):

| Sheet (file) | Description |
| --- | --- |
| `AD7606C-18_ADC` (`AD7606C-18 - ADC.kicad_sch`) | AD7606C-18 (IC1). AVCC = +5VA (C20, C35, C38), VDRIVE = +3.3V (C21), REFIN/REFOUT = +2.5VA (C41), REFCAPA/REFCAPB joined on C39 (10 µF), REGCAP pins on C36 / C37 (1 µF each). The eight analog input pairs come from the INA241 sheet through global labels. |
| `INA241_Phase_Sense` (`INA241 - Phase Sensing.kicad_sch`) | Four channels on the same circuit: phases U, V, W and the battery line B. Shunt R1 / R4 / R7 / R9 with Kelvin connection to IC2 / IC4 / IC6 / IC10 (INA241A4, VS = +5VA, REF1 = REF2 = +2.5VA), output filter 33 Ω + 620 pF (1 nF on the battery line). Voltage divider 40.2 kΩ / 10 kΩ, 1 kΩ + 180 pF. 9.1 kΩ return resistor on every negative ADC input. |
| `Connectors` (`Connectors.kicad_sch`) | J1 and J2, Amass MR60PW: pins 1–3 = phases, mounting pins 4–5 = GND. J3 (XT60PW-F) and J5 (XT60PW-M): pin 2 = battery line, through the shunt R9; pin 1 = battery return (GND1), tied to GND at NT1 only; mounting pins = GND. J4, 2 × 8 pin header 2.54 mm (horizontal, for Dupont wires) to the host: pin 1 = +3.3V, pins 2, 4, 8, 10 = GND, then CONVST (3), BUSY (5), RESET (6), CS (7), SCLK (9), SDI (11), FRSTDATA (12), DOUTA–D (13–16). J6, JST PH 2-pin vertical: pin 1 = +5V_FAN from IC11 (TPS7A2550, 5.0 V, on +6V, EN tied to IN, PG not used), pin 2 = GND, for a 5 V fan. |
| `Holes, Fiducials` (`Holes - Fiducials.kicad_sch`) | Four M3 mounting holes H1–H4 connected to GND. |
| `Power_Supply` (`Power Supply - Analog Rails.kicad_sch`) | LT8362 boost (IC5, L1 = 2.2 µH, D2 = PMEG2020EH, 2 MHz, pulse-skipping, soft-start C24 = 10 nF). LTC6655-5 (IC7) and LTC6655-2.5 (IC3) references, each driving the SET pin of an LT3045-1 (IC8 / IC9) through 1 kΩ with 10 µF on SET. PGFB tied to IN (no Power-Good, no fast start-up), ILIM to GND, VIOC open. |

***

## DESIGN REVIEW

Points found while checking the documentation against the netlist and the datasheets, and while simulating the design. Unless marked **Fixed**, none of them has been changed in the schematic: they are design decisions to take.

> Two findings on the +2.5VA rail have been fixed.
>
> **IC3** was an LTC6655**LN**-2.5 wired like the standard part, with pin 6 tied to pin 7. On the LN version pin 6 is NR (noise reduction, to be decoupled to ground), not VOUT_S. IC3 is now a standard **LTC6655-2.5** on the same footprint, for which this wiring is correct. The LTspice model of the LN part does not model the NR pin, so it could not show what the old connection did.
>
> **R12**, on the SET pin of IC9, was 49.9 kΩ. The LT3045-1 sources 100 µA from SET, so the pin wanted 4.99 V against the 2.5 V reference and +2.5VA settled at 2.549 V, outside the 2.495 – 2.505 V reference window of the AD7606C. R12 is now 24.9 kΩ (100 µA × 24.9 kΩ = 2.49 V): +2.5VA settles at 2.4996 V.

| # | Finding | Evidence | Suggested action |
| --- | --- | --- | --- |
| 1 | **The AD7606C-18 has no digital interface and the board has no +3.3V input.** CONVST, BUSY, CS, RD/SCLK, DOUTA–D, FRSTDATA, RESET, OS0–2, RANGE, PAR/SER SEL, STBY, WR and REF SELECT are open. | Netlist: 32 `unconnected-(IC1-…)` nets; J1 / J2 and J3 / J5 only carry the phases, the battery line and GND. | **Fixed**: host connector J4 added, mode pins strapped (software mode, serial, REF SELECT low). |
| 2 | **AD7606C-18 pins left open that the datasheet asks to connect**: AGND pin 26 and REFGND pin 46 (*"All six of the AGND pins must connect to the AGND plane"*). | Netlist: `unconnected-(IC1-AGND_2-Pad26)`, `…REFGND_2-Pad46`. | **Fixed**: both on GND. |
| 3 | **INA241A2 pin 4 (NC) is open** on IC2, IC4, IC6 and IC10. The datasheet pin table says: *"NC — Reserved. Connect to ground."* | Netlist: `unconnected-(IC2-NC-Pad4)` and the same for IC4, IC6, IC10. | **Fixed**: pin 4 tied to GND on the four INA241 (schematic and PCB). |
| 4 | **The INA241A2 gain is 20 V/V.** The schematic note listed the INA240 gains (A2 = 50 V/V). With 1 mΩ the scale is 20 mV/A: 35 A only uses ±0.7 V of the ±2.5 V available. | TI datasheet SBOSA30D: A1 = 10, A2 = 20, A3 = 50, A4 = 100, A5 = 200 V/V. The note is corrected in the schematic. | **Changed**: INA241A4 (100 V/V, ±23 A) fitted for small motors; the silkscreen table lists the other versions. |
| 5 | **Current channels: the 9.1 kΩ return resistor creates a 15 mV offset.** The AD7606C inputs are 1.2 MΩ to an internal 2 V node. On the voltage channels both inputs see about 9 kΩ, so the two bias drops cancel (−0.15 mV). On the current channels the positive input sees 33 Ω and the negative one 9.1 kΩ: V− sits at +15 mV. | Simulation 06: 2.4849 V at zero current instead of 2.5000 V, which reads as +0.15 A with the INA241A4 (+0.75 A with the A2). | Constant offset: remove it with a zero-current calibration. Do not shrink R16 / R21 / R26 / R31 without recomputing the filter: the capacitor is differential, so they set the corner (28.1 kHz on the phases, 17.5 kHz on the battery line). |
| 6 | **Voltage channels: −0.75 % gain error** from the 9 kΩ source impedance into the 1.2 MΩ input (−0.9 % at the 1 MΩ minimum). | Simulation 05: 0.1977 V/V instead of 0.1992 V/V. | Calibrate, or use the AD7606C per-channel gain register (software mode, 9 kΩ). |
| 7 | **PCB not finished**: IC5, L1 and the boost passives are outside the board outline, C16 has no schematic symbol, C14 / C15 / C39 use a 4-pin capacitor symbol on a 2-pad footprint. | DRC: 37 unconnected items, 20 schematic parity warnings. | **Fixed**: boost stage placed and routed; C14 / C15 / C39 on a 4-pad 0805 footprint (pads 3 / 4 stacked on 2 / 1). |
| 8 | **The delay between the current and voltage readings is not known before a board exists.** The phase current channels have a 28.1 kHz filter (17.5 kHz before, with 1 nF) and the voltage channels a 48.5 kHz one, and the inductance of the shunt acts against the filter of the current channel. Its datasheet says below 10 nH; openEMS finds 2.3 – 2.7 nH on the routed copper. With 620 pF the two delays are equal for 2.5 nH. Under PWM, a phase difference between the two readings at the switching frequency turns reactive power into measured power. | Simulation 07 (1205.5-class motor on 1S, 3.5 kHz electrical), phase power after DC calibration: −9.4 % with 0 nH, **−2.4 % with 2.5 nH** (about −12 % with 1 nF), +4.7 % with 5 nH, +18.7 % with 10 nH. With a time shift of the current calibrated at the electrical frequency: −3.9 … −2.3 %. | **C25 / C29 / C33 changed from 1 nF to 620 pF.** Still to do: measure the delay of each phase on the first board, then correct what is left in the firmware (or adjust the capacitors, about 110 pF per µs). |
| 9 | **AD7606C-18 VDRIVE is above AVCC + 0.3 V at power-up.** VDRIVE = +3.3V comes from the host and is there at once, while AVCC = +5VA (boost, then LTC6655 + LT3045-1) only passes 3.0 V after about 10 ms. | Datasheet Rev. B, Table 6: *"VDRIVE to AGND −0.3 V to AVCC + 0.3 V"*. | **Fixed**: D6, PMEG2020EH low-Vf Schottky from +3.3V (anode) to +5VA (cathode), under IC1 on the bottom side; reverse-biased in operation. |

***

## SIMULATION (LTspice)

The power chain and the two measurement channels are simulated with **LTspice 26** in [`Simulation/LTspice/`](Simulation/LTspice). Every component value comes from the KiCad netlist and keeps its reference designator, so the simulation schematics can be read side by side with the KiCad sheets.

| File | Analysis | What it checks |
| --- | --- | --- |
| `01_Power_Chain_Startup.asc` | `.tran` 12 ms, switching | +3.3V → LT8362 → +6V → LT3045-1 soft-start, inrush and inductor current (board as built) |
| `02_Analog_Rails_Startup.asc` | `.tran` 150 ms | Settling and accuracy of +5VA and +2.5VA |
| `03_Boost_Ripple.asc` | `.tran` 6 ms, switching | LT8362 steady-state ripple on +6V with the simulated load of both rails |
| `04_Analog_Rails_PSRR.asc` | `.ac` 10 Hz – 10 MHz | Rejection from +6V to +5VA and +2.5VA (reference + LDO, board capacitors) |
| `05_Measurement_Channels_AC.asc` | `.ac` 10 Hz – 10 MHz | Gain and bandwidth of the current and voltage channels, down to the ADC pins |
| `06_Measurement_Channels_Step.asc` | `.tran` 600 µs | DC transfer, offsets and settling for a 25.2 V and an 18 A step |
| `07_Measurement_Quality_Waveforms.asc` | `.tran` 8 ms, 4 runs | ESC PWM voltage and motor current through both channels of phase U, battery voltage and current through the battery channels: readings against the truth, for a shunt inductance of 0, 2.5, 5 and 10 nH |
| `08_Measurement_Quality_Tolerances.asc` | `.dc`, 1000 runs | Monte Carlo on the tolerances: spread of offset and gain before calibration |

**Models**

- **LT8362, LT3045-1, LTC6655-5, LTC6655-2.5**: official Analog Devices models shipped with LTspice.
- **INA241A4**: TI does not provide an LTspice model, so `INA241A4_behav.sub` / `.asy` is a **behavioral model** written for this project from the datasheet (SBOSA30D): gain 100 V/V around (REF1 + REF2) / 2, 1.1 MHz bandwidth, 8 V/µs slew rate, output swing, 2.5 mA supply current, 35 µA input bias. Gain and input offset are parameters, nominal except in simulation 08. It does not model noise, CMRR or the 1 µs output hold of the enhanced PWM rejection.
- **AD7606C-18**: loads only. AVCC and VDRIVE are current sources (45 mA and 1.8 mA, the 1 MSPS figures). Each analog input is 1.2 MΩ to an internal 2 V node plus 5 pF, from the datasheet (*"Analog Input Current = (VIN − 2)/RIN"*).
- **D2**: PMEG2020EH modelled with the LTspice PMEG2020AEA (same 20 V / 2 A Nexperia MEGA Schottky family). **L1**: 2.2 µH, 22 mΩ (Würth WE-MAPI 4030, 74438357022).
- Ceramic capacitors use their nominal value (no DC-bias derating).

**Results**

| Quantity | Simulated | Notes |
| --- | --- | --- |
| +6V output (LT8362) | 5.96 V | 1.6 V × (1 + 1 MΩ / 365 kΩ) = 5.98 V |
| +6V reaches 90 % | 0.88 ms | 5.9 V after 1.0 ms, 6.04 V overshoot |
| Inrush in L1 / D2 when +3.3V is applied | 3.0 A peak | the 31 µF on +6V charge to VIN through L1 and D2; depends on the rise time of the host rail (100 µs assumed) |
| Peak inductor current during soft-start / steady state | 0.99 A / 0.30 A | L1 (WE-MAPI 4030) loses 10 % at 4.6 A, LT8362 switch limit 2 A min / 3.1 A max |
| +6V ripple, 20 MHz bandwidth | 0.81 mV pp | discontinuous conduction, 68 mA load |
| Current drawn from +3.3V | 133 mA | AD7606C at 1 MSPS |
| +5VA | 4.9998 V | reference 5.0000 V; 100 µA × R14 = 4.99 V, almost no current in R8 |
| +5VA within 1 % / 0.1 % | 48 ms / 71 ms | τ = (R8 ∥ R14) × C13 = 9.8 ms; PGFB = IN disables the LT3045-1 fast start-up |
| +2.5VA | 2.4996 V | reference 2.5000 V; 100 µA × R12 = 2.49 V, almost no current in R11; inside the 2.495 – 2.505 V window of the AD7606C |
| PSRR +6V → +5VA | 85 dB at 1 kHz, 77 dB at 2 MHz | ideal layout |
| PSRR +6V → +2.5VA | 85 dB at 1 kHz, 94 dB at 2 MHz | ideal layout |
| Boost ripple left on +5VA / +2.5VA | 0.11 µV pp / 0.02 µV pp | +6V ripple × PSRR at 2 MHz |
| Current channel gain | 100.0 mV/A | 1 mΩ × 100 V/V |
| Current channel −3 dB (phases, 620 pF) | 28.1 kHz | −2.4 dB at 24 kHz, −42 dB at 2 MHz |
| Current channel at 0 A / 18 A (J1→J2) | 2.4849 V / 0.6849 V | 15 mV offset from the ADC input bias in R16 |
| Current channel 1 % settling (phases) | 26 µs | |
| Voltage channel gain | 0.1977 V/V | 25.2 V reads 4.982 V |
| Voltage channel −3 dB | 48.5 kHz | −0.95 dB at 24 kHz, −32 dB at 2 MHz |
| Voltage channel 1 % settling | 15 µs | |

<p align="center">
  <img alt="Power chain start-up" src="Images/Simulation/sim01_power_startup.png" width="80%">
</p>
<p align="center">
  <img alt="Analog rails start-up and +2.5VA accuracy" src="Images/Simulation/sim02_analog_rails.png" width="90%">
</p>
<p align="center">
  <img alt="Boost ripple" src="Images/Simulation/sim03_ripple.png" width="80%">
</p>
<p align="center">
  <img alt="PSRR of the analog rails" src="Images/Simulation/sim04_psrr.png" width="80%">
</p>
<p align="center">
  <img alt="Measurement channels frequency response" src="Images/Simulation/sim05_channels_ac.png" width="80%">
</p>
<p align="center">
  <img alt="Measurement channels step response" src="Images/Simulation/sim06_channels_step.png" width="90%">
</p>

**Re-run the simulations** (Windows, LTspice installed in the default location):

```bash
cd Simulation/LTspice
python run_simulations.py            # runs LTspice in batch mode, redraws Images/Simulation/*.png, results.md and measurement_quality.md
python run_simulations.py --no-run   # only redraw from the existing .raw files
python generate_asc.py               # rebuilds the .asc files (overwrites hand edits)
```

Or open any `.asc` in LTspice and press *Run*. Simulation 01 switches at 2 MHz for 12 ms and takes about 7 minutes; 03 takes about 2 minutes.

> The simulations validate the design intent (regulation, sequencing, filtering). They do not replace bench measurements: layout parasitics, capacitor DC-bias derating and the real PWM edges on the phases will change the figures. The steady-state ripple is simulated on the boost alone because the encrypted LDO and reference models cannot be started from a preset operating point; what is left on the analog rails is computed from the simulated PSRR.

***

## MEASUREMENT QUALITY (predicted)

Simulations 07 and 08 estimate how good the measurements will be before a board is built. `run_simulations.py` compares the readings with the simulated truth, adds what the datasheets say about the parts that are not simulated, and writes the full report to [`Simulation/LTspice/measurement_quality.md`](Simulation/LTspice/measurement_quality.md).

**How far a reading is from the truth** (one reading of a steady value)

| True value | No calibration | Zero taken before the run | Zero and gain calibrated |
| --- | --- | --- | --- |
| 2 A | reads 2.08 … 2.23 A | ±0.01 A (±0.5 %) | ±0.003 A (±0.16 %) |
| 5 A | reads 5.08 … 5.23 A | ±0.03 A (±0.5 %) | ±0.008 A (±0.17 %) |
| 10 A | reads 10.06 … 10.24 A | ±0.05 A (±0.5 %) | ±0.018 A (±0.18 %) |
| 18 A | reads 18.03 … 18.28 A | ±0.09 A (±0.5 %) | ±0.036 A (±0.20 %) |
| 12 V | reads 11.76 … 12.07 V | as without calibration | ±0.04 V (±0.33 %) |
| 25.2 V | reads 24.71 … 25.33 V | as without calibration | ±0.08 V (±0.33 %) |
| 50 V | reads 49.05 … 50.27 V | as without calibration | ±0.17 V (±0.33 %) |

- **No calibration**: the firmware uses the schematic values. The current reads about 0.15 A too high (15 mV offset of the current channel, [DESIGN REVIEW](#design-review) 5) and the voltage about 0.7 % too low. The interval holds 95 % of the boards.
- **Zero taken before the run**: the reading at 0 A is subtracted. What is left on the current is the ±0.5 % tolerance of the shunt.
- **Zero and gain calibrated**: the gain has been calibrated once against a known current and voltage. What is left is the drift 20 K away from that calibration, shunt self-heating included (datasheet maxima added together).
- **Noise of one sample**: 5.5 mA rms and 0.85 mV rms (1 LSB = 0.8 mA and 0.39 mV). It averages out.

**Under PWM** (simulation 07: a 1205.5-class motor on 1S, the use of the INA241A4 version. 4.2 V battery, 48 kHz PWM, motor phase of 5 µH / 20 mΩ, 12 A peak at 3.5 kHz, 7.2 W in the phase. The motor and ESC values are assumed: no motor is specified in the project)

| Question | Prediction | Comment |
| --- | --- | --- |
| RMS current | −2.2 … +0.4 % | Part of the PWM ripple is filtered: 23 … 72 % of it is left in the reading |
| Mean phase voltage | +0.1 % after calibration | The RMS reads 16 % low because the filters round the PWM edges: use the mean or the fundamental |
| Phase power after DC calibration | **−2.4 % at 2.5 nH** (openEMS: 2.3 – 2.7 nH); −9.4 … +18.7 % from 0 to 10 nH | Depends on the inductance of the shunt (datasheet: below 10 nH), see [DESIGN REVIEW](#design-review) 8 |
| Phase power once the delay between the channels is calibrated | −3.9 … −2.3 % (−2.3 % at 2.5 nH) | Time shift of the current measured at the electrical frequency |
| Sampling rate | ≥ 100 kSPS | Below, the PWM aliases into the power: up to 25 % over a 1 ms window |
| Power from the battery | within 0.8 % after DC calibration | Battery voltage and current are almost steady: the delay between the two channels does not matter, from 10 kSPS |

The phase power depends on the delay between the two channels. At 3.5 kHz a given delay is a 3.5 times larger phase angle than at 1 kHz, and the voltage of a small, fast motor leads its current by about 48°: the same delay error moves much more power. C25 / C29 / C33 = 620 pF align the two channels for a 2.5 nH shunt. The true inductance is not known before a board exists: measuring the delay of each phase on the first board and correcting what is left in the firmware ([issue #11](https://github.com/foukouda/OPEN_PHASE/issues/11)) keeps the error between −3.9 and −2.3 % in this simulation.

**Shunt R1 / R4 / R7 / R9** (PBV-R001-F1-0.5, Isabellenhütte datasheet): tolerance ±0.5 %, temperature coefficient below 75 ppm/K, thermal resistance below 15 K/W (1.2 W and +18 K at 35 A, for 3 W allowed), inductance below 10 nH, thermal EMF below 2 µV/K (2 mA of offset per kelvin of difference between the two sense terminals). The other resistors have no part number in the schematic: 1 % and 100 ppm/K are assumed for them.

**Method**

- **07, dynamic accuracy.** The simulated phase voltage and motor current are the truth. The readings are rebuilt from the AD7606C pin voltages as a firmware would do it. Four runs: shunt without inductance, with 2.5 nH (openEMS on the routed copper: 2.3 – 2.7 nH), with 5 nH, with 10 nH.
- **08, static accuracy.** Monte Carlo on 1000 boards: shunt 0.5 %, resistors 1 %, INA241A4 gain ±0.015 % and offset ±10 µV, AD7606C input resistance 1.0 – 1.4 MΩ, +2.5VA built from the LTC6655B tolerance, the SET network and the LT3045-1 offset (2.4949 … 2.5046 V over the 1000 boards, 0.1 % of them outside the 2.495 – 2.505 V reference window of the AD7606C).
- **ADC.** The AD7606C-18 is not simulated. Its datasheet figures are applied to the simulated pin voltages: ±10 V range, 25 kHz input filter (low bandwidth mode), SNR 92.5 dB, full-scale error ±120 LSB, zero error ±80 LSB.

<p align="center">
  <img alt="Measurement quality: readings against the truth" src="Images/Simulation/sim07_measurement_quality.png" width="90%">
</p>
<p align="center">
  <img alt="Spread of the readings before calibration" src="Images/Simulation/sim08_tolerances.png" width="90%">
</p>

> Not covered: the common-mode rejection of the INA241A4 and its 1 µs output hold at each PWM edge (behavioural model), the layout, and the other two phases (the waveform is a single-phase equivalent). The PWM figures are for this test waveform; change the `.param` line of simulation 07 for another motor or another PWM frequency.

***

## PERFORMANCE (V1.0)

Calculated on the routed board. No board has been built yet: bench and laboratory tests must confirm these values.

| Subject | Result |
| --- | --- |
| Phase current, zero and gain calibrated, 20 K change | ±0.04 A at 18 A |
| Noise of one sample, current channel | 5.5 mA rms |
| Voltage channel, calibrated, 20 K change | ±0.33 % |
| Hottest point, three phases and battery line together, 18 A rms | 53 °C (25 °C air, connector contacts at their maximum) |
| Same, 25 A rms | 75 °C |
| Same, 35 A rms | 114 °C. The shunts are above their 107 °C limit: do not use 35 A in all lines continuously without airflow |
| Battery line alone, 35 A | 67 °C |
| 4 kV contact discharge on a J4 signal, current into the pin | 0.13 A (14.8 A without D7–D9) |
| +3.3V plugged in through a 0.2 m cable | 4.7 A peak (14.4 A without FB1) |
| Radiated emission of the boost converter, class B at 10 m | +27 dB margin |
| Radiated emission of the J4 cable, 0.2 m | +6 dB at SCLK 2 MHz, 0 dB at 4 MHz, −4 dB at 10 MHz |
| Maximum SCLK, data read on the falling edge | 14.4 MHz with a 0.1 m cable, 13.7 MHz with 0.2 m, 11.8 MHz with 0.5 m |
| Start-up with FB1 and a 0.2 m cable | +6 V at 90 % after 0.91 ms, +3.3V stays above 3.19 V, 2.3 A peak from the host |

- Radiated values are ±10 dB. They are not a conformity test.
- The connectors set the continuous current: XT60PW 30 A, MR60PW 35 A. The 37 A and 92 A of the version table are peak measurement ranges, not continuous currents.
- Keep the J4 cable at 20 cm or less, and SCLK as slow as the sample rate permits: 10 MHz maximum (≈ 235 kSPS), 4 MHz recommended (≈ 100 kSPS).
- Field coupling on the board (openEMS) into the phase U and battery inputs, from the boost converter, the phase U PWM and SCLK at 4 MHz: 1.7 µV rms at most, or 7 µV rms per input at most from L1 if all its energy leaked. One LSB is 76 µV on the ±10 V range. Phases V and W, cables and the J4 side of SCLK are not in this model: see `Simulation/openEMS/field_coupling.md`.

### Why GND and GND1 touch at one point only

NT1 connects the battery return (GND1) to the measurement ground (GND). Calculated at 35 A on the battery line (`Simulation/Thermal/ground_tie.py`):

| | One point (NT1) | Grounds fully joined |
| --- | --- | --- |
| Battery current in the measurement ground | 0 A | 14.6 A (42 %) |
| Error on the current channels | 0 mA | 13 to 14 mA, and it follows the battery current |
| Resistance of the battery return | 0.39 mΩ | 0.25 mΩ |

NT1 is a 0.5 mm track. It is not a power connection: the battery return must go through J3 and J5 only.

***

## STARTUP SEQUENCE

After 3.3 V is applied (values from the [LTspice simulations](#simulation-ltspice)):

| Stage | Duration | Indicator |
| --- | --- | --- |
| Output capacitors charge to VIN through L1 / D2 | < 0.2 ms | +6V ≈ 3 V |
| LT8362 soft-start (C24 = 10 nF) | +6V at 90 % after 0.9 ms, 5.9 V after 1.0 ms | +6V = 5.96 V |
| LTC6655 references charge their 10 µF and the SET capacitors | 93 % after 3 ms | REF5 → 5 V |
| LT3045-1 outputs follow the SET pins (τ = 9.8 ms) | 1 % after 48 ms, 0.1 % after 71 ms | +5VA, +2.5VA |
| **Minimum delay before the first conversion** | **≥ 100 ms** | rails settled |

> The LT3045-1 Power-Good outputs are not used (PGFB tied to IN), so there is no hardware "rails ready" signal: use the delay.

***

## HOW TO USE

### Prerequisites

- **KiCad 10** (files are saved in KiCad 10 format and cannot be opened with KiCad 9 or earlier)
- Nothing else: every symbol, footprint and 3D model is in `lib/` and referenced relative to the project (`KIPRJMOD`, project-local `sym-lib-table` / `fp-lib-table`)
- **KiBot** for automated output generation, **Docker** recommended for local CI runs

### Generate outputs locally

```bash
./kibot_launch.sh               # default configuration
./kibot_launch.sh -v CHECKED    # specific variant
```

| Variant | Outputs | ERC/DRC | Typical use |
| --- | --- | --- | --- |
| `DRAFT` | Schematic only | — | Early design work |
| `PRELIMINARY` | Schematic + PCB | — | Layout iterations (current CI setting) |
| `CHECKED` | Full | ✓ enforced | Design review |
| `RELEASED` | Full | ✓ enforced | Tagged version releases |

***

## REPOSITORY CONTENT

| Content | Description |
| --- | --- |
| Schematic sources | KiCad hierarchical schematic, 10 sheets |
| PCB layout | KiCad 4-layer PCB |
| Libraries | `lib/` — every symbol, footprint and 3D model used on the board |
| Manufacturing, validation, 3D exports | Generated by the CI (KiBot) |
| Documentation sheets | Block diagram, architecture, power sequencing, revision history |
| CI resources | GitHub Actions workflow, KiBot YAML configuration |
| Simulation | LTspice simulations of the power chain and the measurement channels, predicted measurement quality |

***

## DIRECTORY STRUCTURE

    .
    ├─ Computations       # Design notes and calculations
    ├─ HTML               # Generated HTML pages
    ├─ Images             # Pictures, renders
    │  └─ Simulation      # Figures drawn by Simulation/LTspice/run_simulations.py
    │
    ├─ kibot_resources    # External resources used by KiBot
    │  ├─ colors          # Color themes for KiCad outputs
    │  ├─ fonts           # Fonts used in generated documents
    │  ├─ scripts         # Helper scripts used with KiBot
    │  └─ templates       # Templates for KiBot reports (this README: readme.txt)
    │
    ├─ kibot_yaml         # KiBot YAML configuration files
    ├─ KiRI               # KiRI PCB diff viewer files
    │
    ├─ lib                # Project libraries (self-contained)
    │  ├─ lib_sym         # OPEN_PHASE.kicad_sym — every symbol used
    │  ├─ lib_fp          # OPEN_PHASE.pretty — every footprint used
    │  └─ 3d_models       # STEP models referenced by the footprints
    │
    ├─ Logos              # Project logos
    │
    ├─ Manufacturing
    │  ├─ Assembly        # BoM, position files, assembly notes
    │  └─ Fabrication     # Gerbers, drill tables, fabrication notes
    │
    ├─ Report             # ERC / DRC reports
    ├─ Schematic          # Exported schematic PDFs
    ├─ Simulation
    │  └─ LTspice         # LTspice schematics, INA241A4 behavioral model, run/plot scripts
    ├─ Templates          # Drawing sheets and title block templates
    └─ Testing
       └─ Testpoints      # Test point tables

***

## DEVELOPMENT WORKFLOW

This project uses a reproducible hardware workflow based on **KiCad 10**, **KiBot** and **GitHub Actions**.

The CI pipeline (`.github/workflows/ci.yaml`) runs KiBot on every push to `dev` or `main` and commits the generated outputs back ("Update Outputs" commits). **Always `git pull` after the CI has run, before editing the project again**, otherwise the regenerated files (`.kicad_pro`, BoM, netlist, README…) will conflict.

> ℹ️ `README.md` is **generated** by KiBot from `kibot_resources/templates/readme.txt`. Edit the template, not `README.md`, or your changes will be overwritten by the next CI run.

**Branch convention:** `dev` is the development branch; `main` only receives merges from `dev` and carries the release tags.

**Project metadata** (project name, board name, company, designer, logo, repository URL) is defined once in `kibot_yaml/kibot_main.yaml` (`definitions:` section) and propagated to title blocks, documents and this README.

**Release a new hardware revision:**

1. On `dev`, fill the `[Unreleased]` section of [CHANGELOG.md](CHANGELOG.md).
2. Switch `kibot_variant` to `CHECKED` in `ci.yaml` once ERC and DRC are clean.
3. Merge `dev` into `main`: `git checkout main && git pull && git merge dev && git push`
4. Tag with a plain semantic version (**no `v` prefix**): `git tag 1.0.0 && git push origin 1.0.0`
5. Re-sync `dev`: `git checkout dev && git merge main`

***

## CHANGELOG

See [CHANGELOG.md](CHANGELOG.md) (Keep a Changelog format, semantic versioning).

***

## LICENSE

The hardware design files in this repository are released under the **CERN Open Hardware Licence Version 2 – Permissive (CERN-OHL-P v2)**. See [LICENSE](LICENSE) for the full licence text.

Copyright 2026 Dimitry Siebert, OPEN THRUST LAB. Source location: <https://github.com/foukouda/OPEN_PHASE>.

Under CERN-OHL-P v2:
- You may use, study, modify and manufacture this design freely
- Derivative works do **not** need to remain open source
- Modified files must carry a notice stating that they were modified, with the date and a short description of the changes
- The original copyright and licence notices must be preserved
- The design is provided "as is", without any warranty (section 5 of the licence)

The KiBot configuration and CI workflow come from the KDT_Hierarchical_KiBot template by Nguyen Vincent (MIT licence).

> For more on CERN-OHL licences: [cern-ohl.web.cern.ch](https://cern-ohl.web.cern.ch/)
