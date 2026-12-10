<p align="center" width="100%">
  <img alt="Logo" width="33%" src="Logos/LOGO.svg">
</p>

<h1 align="center">${PROJECT_NAME} – ${BOARD_NAME}</h1>

<p align="center">
  PCB that measures the current and the voltage on the 3 phases of a BLDC drone motor (INA241A4 + AD7606C-18)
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
  <br><sub>Video at full resolution, 60 fps: <a href="Images/OPEN_PHASE.mp4">Images/OPEN_PHASE.mp4</a> (KiCad raytracing, <code>kicad-cli pcb render</code>)</sub>
</p>

***

## OVERVIEW

**${PROJECT_NAME}** is an open-hardware measurement board. It is a part of **OPEN THRUST LAB**. OPEN THRUST LAB is a community project that makes open-source test benches for the characterization of drone motors.

The board is installed between the ESC and a 3-phase BLDC motor (two Amass **MR60PW** connectors). It is also installed between the battery and the ESC (two Amass **XT60PW** connectors). On each motor phase (U, V, W) and on the battery line (B), the board measures:

- The **current**, with a 1 mΩ four-terminal shunt (Isabellenhütte PBV-R001) and a **TI INA241A4** current-sense amplifier. The gain of the amplifier is 100 V/V. The amplifier has enhanced PWM rejection. It measures in the two directions around a 2.5 V reference.
- The **voltage**, with a 40.2 kΩ / 10 kΩ divider.

An **Analog Devices AD7606C-18** (8 channels, 18 bits, 1 MSPS) samples the eight signals **at the same time**. Thus, the samples of Vu/Vv/Vw, Iu/Iv/Iw and of the battery voltage and current Vb/Ib are aligned in time. From these samples, you can calculate the power, the efficiency and the operation of the ESC.

The board needs only a **3.3 V** supply. An LT8362 boost converter (2 MHz) makes 6 V. Two LT3045-1 ultralow-noise LDOs make the analog rails. An LTC6655 precision reference supplies the SET pin of each LDO. Thus, each LDO is a low-noise buffer for its reference. The two analog rails are:

- **+5VA**: the supply of the ADC and of the amplifiers.
- **+2.5VA**: the reference of the ADC and the zero-current level of the amplifiers.

> [!NOTE]
> The first name of this project was **PhaseSense-8586**, from the parts of the first design (INA240 + ADS8586S). The schematic now uses the **INA241A4** and the **AD7606C-18**. All the data in this README comes from the current netlist.

***

## STATUS

This revision has **no ERC or DRC errors**. But **we did not order this revision**. Each installed part has a manufacturer part number, but there is no firmware. The table that follows gives the contents of the repository at this time.

| Area | State |
| --- | --- |
| Analog front-end (shunts, INA241A4, dividers, input filters) | Drawn and routed |
| AD7606C-18 supply, reference and analog inputs | Drawn and routed |
| AD7606C-18 digital interface (CONVST, BUSY, CS, SCLK, SDI, DOUTA–D, RESET, FRSTDATA) | Drawn and routed, to the host connector J4. Software mode (OS0–2 high), serial interface (PAR/SER SEL high), external reference (REF SELECT low) |
| +3.3V input | J4 pin 1, from the host |
| Fan output | J6, JST PH 2-pin. IC11 (TPS7A2550, linear regulator) makes 5 V from +6V. The output is always on. It is for a 5 V fan of 0.1 A maximum. Drawn and routed |
| Power supply (LT8362, LTC6655, LT3045-1) | Drawn and routed. At power-up, D6 (PMEG2020EH, from +3.3V to +5VA) keeps AVCC a maximum of 0.3 V below VDRIVE |
| BOM | Each installed part has a manufacturer and a part number (`Manufacturer_Name`, `Manufacturer_Part_Number`). Capacitors: Murata or Samsung MLCC, and Yageo for the 620 pF of C25 / C29 / C33. The filters use C0G. The 5–6 V rails use X7R or X5R, rated 16 V or more. Resistors: Yageo RC 1 % thick film (the tolerance of simulation 08) and Bourns CAT16 arrays. LEDs: Würth 150060RS75000. J4: Würth 61301621021. J6: JST B2B-PH-K-S(LF)(SN). IC11: TI TPS7A2550DRVR |
| ERC / DRC | ERC: 0. DRC: 0 errors and 8 warnings. The warnings are 4 copper slivers on In2 and 4 footprints edited on the board (IC1, J3, J4, J5). Schematic parity: 0. The CI uses the `PRELIMINARY` variant, which has no ERC/DRC gate |

Refer to [DESIGN REVIEW](#design-review) for the items that we found during the documentation and the simulation of the design.

***

## SPECIFICATIONS

### Electrical specifications

| Parameter | Value |
| --- | --- |
| Input voltage | 3.3 V (the input range of the LT8362 starts at 2.8 V) |
| Boost output — LT8362 | 5.98 V, 2 MHz (RT = 20 kΩ), FBX divider R5/R6 = 1 MΩ / 365 kΩ |
| Analog supply +5VA | 5.000 V. An LTC6655-5 (IC7) supplies the SET pin of an LT3045-1 (IC8) through R8 = 1 kΩ |
| Reference rail +2.5VA | 2.500 V. An LTC6655-2.5 (IC3) supplies the SET pin of an LT3045-1 (IC9) through R11 = 1 kΩ |
| Digital supply (AD7606C VDRIVE) | 3.3 V, from the host |
| ADC | AD7606C-18: 8 channels with simultaneous sampling, 18 bits, 1 MSPS. External reference on REFIN/REFOUT |
| Current sensing | 4 × PBV-R001 1 mΩ shunt + INA241A4 (100 V/V): **100 mV/A**, zero current = 2.5 V. This is version A4 of the silkscreen table, for small motors (1205.5 on 1S). Version A2 (20 mV/A) is for large motors |
| Current range | The output swing of the amplifier gives a range of approximately ±23 A (18 A peak in the version table). Connectors: 35 A continuous on the phases (MR60PW), 30 A on the battery line (XT60PW) |
| Voltage sensing | 4 × divider 40.2 kΩ / 10 kΩ: 0.1992 V/V without a load, **0.1977 V/V** with the input impedance of the AD7606C |
| Voltage range | 50 V on a ±10 V ADC range (25.2 V for a 6S pack gives 4.98 V) |
| Current channel bandwidth | Phases: 28.1 kHz (phase U: R15 = 33 Ω, R16 = 9.1 kΩ, C25 = 620 pF). Battery line: 17.5 kHz (C42 = 1 nF) |
| Voltage channel bandwidth | 48.5 kHz (phase U: divider + Re1 = 1 kΩ, R19 = 9.1 kΩ, C31 = 180 pF) |
| Phase connectors | 2 × Amass MR60PW (J1 = IN-U/V/W from the ESC, J2 = OUT-U/V/W to the motor), 35 A |
| Battery connectors | 2 × Amass XT60PW (J3 = IN-B from the battery, J5 = OUT-B to the ESC), 30 A |
| Fan connector | J6, JST PH 2.0 mm vertical (B2B-PH-K-S): pin 1 = +5 V, pin 2 = GND. For a 5 V fan with 2 wires, 0.1 A maximum. Refer to the caution below this table |

> [!CAUTION]
> Before you connect a fan to J6, examine the wire sequence of the fan cable. Pin 1 is on the same side as the FAN 5V label. An incorrect wire sequence can cause damage to the fan.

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

The four channels have the same parts. The only difference is the capacitor of the current filter: 620 pF on the phases and 1 nF on the battery line. The four channels use the same sequence of reference designators:

- Rn = 33 Ω and Rn+1 = 9.1 kΩ: current filter.
- Rn+2 / Rn+3: divider.
- Rn+4 = 9.1 kΩ: voltage filter.
- n = 15 (U), 20 (V), 25 (W), 30 (B).

Re1 … Re4 are the 1 kΩ series resistors of the voltage filters.

**Current sign.** The IN+ pin of each INA241 is on the output side of the shunt (J2 for the phases, J5 for the battery). Thus, a current **from J1 to J2**, or from J3 to J5, **decreases** the output voltage: `V = 2.5 V − 100 mV/A × I(J1→J2)`. The board measures the voltage on the same side of the shunt, the output side.

### Power budget

Power chain: **+3.3 V (host) → LT8362 → +6 V → LTC6655 + LT3045-1 → +5VA / +2.5VA**.

Fan: **+6 V → IC11 TPS7A2550 → 5 V on J6**.

| Load | Rail | Typical current |
| --- | --- | --- |
| AD7606C-18 AVCC (datasheet: 8.5 mA at 10 kSPS, 45 mA at 1 MSPS) | +5VA | 8.5 – 45 mA |
| 4 × INA241A4 (2.5 mA each) | +5VA | 10 mA |
| 2 × LTC6655 (5 mA each) and 2 × LT3045-1 | +6V | ≈ 13 mA |
| **Total on +6V** (simulated, 1 MSPS) | **+6V** | **68 mA** |
| AD7606C-18 VDRIVE | +3.3V | < 2 mA |
| **Board total** (simulated, 1 MSPS) | **+3.3V** | **≈ 133 mA (0.44 W)** |
| Fan on J6 (5 V from IC11, a linear regulator: IC11 dissipates 0.1 W) | +6V | 0.1 A max |
| **Board total with a 0.1 A fan** (estimate with a boost efficiency of 85 %, not simulated) | **+3.3V** | **≈ 0.35 A (1.15 W)** |

### Physical specifications

| Parameter | Value |
| --- | --- |
| Project name | ${PROJECT_NAME} |
| Board name | ${BOARD_NAME} |
| Parent project | OPEN THRUST LAB |
| CAD tool | KiCad 10 |
| Automation tools | KiBot + GitHub Actions |
| Hardware license | CERN-OHL-P v2 |
| Dimensions | ${bb_w_mm} × ${bb_h_mm} mm |
| Stackup | 4 layers, 1.66 mm, 70 µm outer copper, ENIG |
| Mounting holes | 4 × M3, connected to GND |

***

## SCHEMATIC ARCHITECTURE

The schematic has five functional hierarchical sheets below `Project Architecture`. It also has documentation sheets: Block Diagram, Power - Sequencing and Revision History.

| Sheet (file) | Description |
| --- | --- |
| `AD7606C-18_ADC` (`AD7606C-18 - ADC.kicad_sch`) | AD7606C-18 (IC1). AVCC = +5VA (C20, C35, C38). VDRIVE = +3.3V (C21). REFIN/REFOUT = +2.5VA (C41). REFCAPA and REFCAPB connect together to C39 (10 µF). The REGCAP pins connect to C36 / C37 (1 µF each). The eight pairs of analog inputs come from the INA241 sheet through global labels. |
| `INA241_Phase_Sense` (`INA241 - Phase Sensing.kicad_sch`) | Four channels with the same circuit: phases U, V, W and the battery line B. The shunts R1 / R4 / R7 / R9 have a Kelvin connection to IC2 / IC4 / IC6 / IC10 (INA241A4, VS = +5VA, REF1 = REF2 = +2.5VA). Output filter: 33 Ω + 620 pF (1 nF on the battery line). Voltage divider: 40.2 kΩ / 10 kΩ. Voltage filter: 1 kΩ + 180 pF. Each negative ADC input has a 9.1 kΩ return resistor. |
| `Connectors` (`Connectors.kicad_sch`) | J1 and J2, Amass MR60PW: pins 1–3 = phases, mounting pins 4–5 = GND. J3 (XT60PW-F) and J5 (XT60PW-M): pin 2 = battery line, through the shunt R9. Pin 1 = not connected. Mounting pins = GND. J4, 2 × 8 pin header, 2.54 mm (horizontal, for Dupont wires), to the host: pin 1 = +3.3V, pins 2, 4, 8, 10 = GND, CONVST (3), BUSY (5), RESET (6), CS (7), SCLK (9), SDI (11), FRSTDATA (12), DOUTA–D (13–16). J6, JST PH 2-pin vertical, for a 5 V fan: pin 1 = +5V_FAN from IC11, pin 2 = GND. IC11: TPS7A2550, 5.0 V, on +6V. EN is connected to IN. PG is not used. |
| `Holes, Fiducials` (`Holes - Fiducials.kicad_sch`) | Four M3 mounting holes H1–H4, connected to GND. |
| `Power_Supply` (`Power Supply - Analog Rails.kicad_sch`) | LT8362 boost (IC5, L1 = 2.2 µH, D2 = PMEG2020EH, 2 MHz, pulse-skipping mode, soft-start C24 = 10 nF). References LTC6655-5 (IC7) and LTC6655-2.5 (IC3). Each reference supplies the SET pin of an LT3045-1 (IC8 / IC9) through 1 kΩ, with 10 µF on SET. PGFB is connected to IN: no Power-Good and no fast start-up. ILIM is connected to GND. VIOC is open. |

***

## DESIGN REVIEW

This section gives the items that we found when we compared the documentation with the netlist and the datasheets. It also gives the items that we found in the simulations. If an item does not have the mark **Fixed**, we did not change the schematic for it. We must make a design decision for each of these items.

> **Corrections on the +2.5VA rail.** We corrected two items on this rail.
>
> **IC3** was an LTC6655**LN**-2.5 with the wiring of the standard part: pin 6 connected to pin 7. On the LN version, pin 6 is NR (noise reduction, with a decoupling capacitor to ground), not VOUT_S. IC3 is now a standard **LTC6655-2.5** on the same footprint. For this part, the wiring is correct. The LTspice model of the LN part does not include the NR pin. Thus, the simulation could not show the effect of the old connection.
>
> **R12**, on the SET pin of IC9, was 49.9 kΩ. The LT3045-1 supplies 100 µA from SET. Thus, R12 gave 4.99 V on the SET pin, against the 2.5 V of the reference. As a result, +2.5VA became stable at 2.549 V. This value is out of the 2.495 – 2.505 V reference window of the AD7606C. R12 is now 24.9 kΩ (100 µA × 24.9 kΩ = 2.49 V), and +2.5VA becomes stable at 2.4996 V.

| # | Finding | Evidence | Action |
| --- | --- | --- | --- |
| 1 | **The AD7606C-18 has no digital interface. The board has no +3.3V input.** CONVST, BUSY, CS, RD/SCLK, DOUTA–D, FRSTDATA, RESET, OS0–2, RANGE, PAR/SER SEL, STBY, WR and REF SELECT are open. | Netlist: 32 `unconnected-(IC1-…)` nets. J1 / J2 and J3 / J5 connect only to the phases, the battery line and GND. | **Fixed**: we added the host connector J4. We connected the mode pins to fixed levels: software mode, serial interface, REF SELECT low. |
| 2 | **Two pins of the AD7606C-18 are open, but the datasheet tells you to connect them**: AGND pin 26 and REFGND pin 46 (*"All six of the AGND pins must connect to the AGND plane"*). | Netlist: `unconnected-(IC1-AGND_2-Pad26)`, `…REFGND_2-Pad46`. | **Fixed**: the two pins are on GND. |
| 3 | **Pin 4 (NC) of the INA241A2 is open** on IC2, IC4, IC6 and IC10. The pin table of the datasheet gives: *"NC — Reserved. Connect to ground."* | Netlist: `unconnected-(IC2-NC-Pad4)` and the same for IC4, IC6, IC10. | **Fixed**: pin 4 is connected to GND on the four INA241 (schematic and PCB). |
| 4 | **The gain of the INA241A2 is 20 V/V.** The schematic note gave the gains of the INA240 (A2 = 50 V/V). With 1 mΩ, the scale is 20 mV/A. Thus, 35 A uses only ±0.7 V of the available ±2.5 V. | TI datasheet SBOSA30D: A1 = 10, A2 = 20, A3 = 50, A4 = 100, A5 = 200 V/V. We corrected the note in the schematic. | **Changed**: the board has the INA241A4 (100 V/V, ±23 A) for small motors. The silkscreen table gives the other versions. |
| 5 | **Current channels: the 9.1 kΩ return resistor causes a 15 mV offset.** Each AD7606C input is 1.2 MΩ to an internal 2 V node. On the voltage channels, the two inputs have a source resistance of approximately 9 kΩ. Thus, the two bias drops cancel (−0.15 mV). On the current channels, the positive input has 33 Ω and the negative input has 9.1 kΩ. Thus, V− is at +15 mV. | Simulation 06: 2.4849 V at zero current, not 2.5000 V. With the INA241A4, this gives +0.15 A (+0.75 A with the A2). | The offset is constant. Remove it with a zero-current calibration. Do not decrease R16 / R21 / R26 / R31 before you calculate the filter again. The capacitor is differential. Thus, these resistors set the corner frequency (28.1 kHz on the phases, 17.5 kHz on the battery line). |
| 6 | **Voltage channels: −0.75 % gain error.** The cause is the 9 kΩ source impedance into the 1.2 MΩ input (−0.9 % at the 1 MΩ minimum). | Simulation 05: 0.1977 V/V, not 0.1992 V/V. | Calibrate the channels, or use the gain register of each AD7606C channel (software mode, 9 kΩ). |
| 7 | **The PCB is not complete.** IC5, L1 and the passive parts of the boost are outside the board outline. C16 has no schematic symbol. C14 / C15 / C39 use a 4-pin capacitor symbol on a 2-pad footprint. | DRC: 37 unconnected items, 20 schematic parity warnings. | **Fixed**: we placed and routed the boost stage. C14 / C15 / C39 now use a 4-pad 0805 footprint (pads 3 / 4 on top of pads 2 / 1). |
| 8 | **We cannot know the delay between the current and voltage measurements before the first board is available.** The phase current channels have a 28.1 kHz filter (17.5 kHz before, with 1 nF). The voltage channels have a 48.5 kHz filter. The inductance of the shunt has an effect opposite to the filter of the current channel. The datasheet of the shunt gives less than 10 nH. openEMS finds 2.3 – 2.7 nH on the routed copper. With 620 pF, the two delays are equal for 2.5 nH. With PWM, a phase difference between the two measurements at the switching frequency changes reactive power into measured power. | Simulation 07 (1205.5-class motor on 1S, 3.5 kHz electrical). Error of the phase power after DC calibration: −9.4 % with 0 nH, **−2.4 % with 2.5 nH** (approximately −12 % with 1 nF), +4.7 % with 5 nH, +18.7 % with 10 nH. With a time shift of the current, calibrated at the electrical frequency: −3.9 … −2.3 %. | **Changed: C25 / C29 / C33 from 1 nF to 620 pF.** On the first board, measure the delay of each phase. Then, correct the remaining delay in the firmware, or adjust the capacitors (approximately 110 pF per µs). |
| 9 | **At power-up, VDRIVE of the AD7606C-18 is more than AVCC + 0.3 V.** VDRIVE = +3.3V comes from the host and is available immediately. AVCC = +5VA (boost, then LTC6655 + LT3045-1) becomes more than 3.0 V only after approximately 10 ms. | Datasheet Rev. B, Table 6: *"VDRIVE to AGND −0.3 V to AVCC + 0.3 V"*. | **Fixed**: D6, a PMEG2020EH low-Vf Schottky diode, from +3.3V (anode) to +5VA (cathode). D6 is below IC1, on the bottom side. During operation, D6 is reverse-biased. |

***

## SIMULATION (LTspice)

We simulated the power chain and the two measurement channels with **LTspice 26**. The files are in [`Simulation/LTspice/`](Simulation/LTspice). Each component value comes from the KiCad netlist and keeps its reference designator. Thus, you can compare each simulation schematic with its KiCad sheet.

| File | Analysis | Function |
| --- | --- | --- |
| `01_Power_Chain_Startup.asc` | `.tran` 12 ms, switching | +3.3V → LT8362 → +6V → LT3045-1: soft-start, inrush current and inductor current (board as built) |
| `02_Analog_Rails_Startup.asc` | `.tran` 150 ms | Settling time and accuracy of +5VA and +2.5VA |
| `03_Boost_Ripple.asc` | `.tran` 6 ms, switching | Steady-state ripple of the LT8362 on +6V, with the simulated load of the two rails |
| `04_Analog_Rails_PSRR.asc` | `.ac` 10 Hz – 10 MHz | Rejection from +6V to +5VA and +2.5VA (reference + LDO, board capacitors) |
| `05_Measurement_Channels_AC.asc` | `.ac` 10 Hz – 10 MHz | Gain and bandwidth of the current and voltage channels, at the ADC pins |
| `06_Measurement_Channels_Step.asc` | `.tran` 600 µs | DC transfer, offsets and settling time for a 25.2 V step and an 18 A step |
| `07_Measurement_Quality_Waveforms.asc` | `.tran` 8 ms, 4 runs | ESC PWM voltage and motor current through the two channels of phase U. Battery voltage and current through the battery channels. Comparison of the measured values with the true values, for a shunt inductance of 0, 2.5, 5 and 10 nH |
| `08_Measurement_Quality_Tolerances.asc` | `.dc`, 1000 runs | Monte Carlo analysis of the tolerances: spread of the offset and of the gain before calibration |

**Models**

- **LT8362, LT3045-1, LTC6655-5, LTC6655-2.5**: official Analog Devices models. These models come with LTspice.
- **INA241A4**: TI does not supply an LTspice model. Thus, we wrote a **behavioral model** for this project from the datasheet (SBOSA30D): `INA241A4_behav.sub` / `.asy`. The model includes the gain of 100 V/V around (REF1 + REF2) / 2, the 1.1 MHz bandwidth, the 8 V/µs slew rate, the output swing, the 2.5 mA supply current and the 35 µA input bias. Gain and input offset are parameters. They have their nominal values in all simulations, but not in simulation 08. The model does not include noise, CMRR or the 1 µs output hold of the enhanced PWM rejection.
- **AD7606C-18**: only the loads. AVCC and VDRIVE are current sources (45 mA and 1.8 mA, the values at 1 MSPS). Each analog input is 1.2 MΩ to an internal 2 V node, plus 5 pF. These values come from the datasheet (*"Analog Input Current = (VIN − 2)/RIN"*).
- **D2**: the LTspice model PMEG2020AEA simulates the PMEG2020EH. The two diodes are in the same family (Nexperia MEGA Schottky, 20 V / 2 A).
- **L1**: 2.2 µH, 22 mΩ (Würth WE-MAPI 4030, 74438357022).
- The ceramic capacitors have their nominal value (no DC-bias derating).

**Results**

| Quantity | Simulated | Notes |
| --- | --- | --- |
| +6V output (LT8362) | 5.96 V | 1.6 V × (1 + 1 MΩ / 365 kΩ) = 5.98 V |
| +6V at 90 % | 0.88 ms | 5.9 V after 1.0 ms, 6.04 V overshoot |
| Inrush in L1 / D2 when you apply +3.3V | 3.0 A peak | The 31 µF on +6V charge to VIN through L1 and D2. The value changes with the rise time of the host rail (estimate: 100 µs) |
| Peak inductor current during soft-start / steady state | 0.99 A / 0.30 A | The inductance of L1 (WE-MAPI 4030) decreases by 10 % at 4.6 A. Switch current limit of the LT8362: 2 A minimum, 3.1 A maximum |
| +6V ripple, 20 MHz bandwidth | 0.81 mV pp | Discontinuous conduction, 68 mA load |
| Current from +3.3V | 133 mA | AD7606C at 1 MSPS |
| +5VA | 4.9998 V | Reference: 5.0000 V. 100 µA × R14 = 4.99 V, thus almost no current in R8 |
| +5VA in 1 % / 0.1 % | 48 ms / 71 ms | τ = (R8 ∥ R14) × C13 = 9.8 ms. With PGFB = IN, the LT3045-1 has no fast start-up |
| +2.5VA | 2.4996 V | Reference: 2.5000 V. 100 µA × R12 = 2.49 V, thus almost no current in R11. The value is in the 2.495 – 2.505 V window of the AD7606C |
| PSRR +6V → +5VA | 85 dB at 1 kHz, 77 dB at 2 MHz | Ideal layout |
| PSRR +6V → +2.5VA | 85 dB at 1 kHz, 94 dB at 2 MHz | Ideal layout |
| Remaining boost ripple on +5VA / +2.5VA | 0.11 µV pp / 0.02 µV pp | +6V ripple × PSRR at 2 MHz |
| Current channel gain | 100.0 mV/A | 1 mΩ × 100 V/V |
| Current channel −3 dB (phases, 620 pF) | 28.1 kHz | −2.4 dB at 24 kHz, −42 dB at 2 MHz |
| Current channel at 0 A / 18 A (J1→J2) | 2.4849 V / 0.6849 V | 15 mV offset, caused by the ADC input bias in R16 |
| Current channel 1 % settling time (phases) | 26 µs | |
| Voltage channel gain | 0.1977 V/V | 25.2 V gives 4.982 V |
| Voltage channel −3 dB | 48.5 kHz | −0.95 dB at 24 kHz, −32 dB at 2 MHz |
| Voltage channel 1 % settling time | 15 µs | |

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

**To run the simulations again** (Windows, LTspice installed in the default location):

```bash
cd Simulation/LTspice
python run_simulations.py            # runs LTspice in batch mode, redraws Images/Simulation/*.png, results.md and measurement_quality.md
python run_simulations.py --no-run   # only redraw from the existing .raw files
python generate_asc.py               # rebuilds the .asc files (overwrites hand edits)
```

You can also open an `.asc` file in LTspice and click *Run*. Simulation 01 switches at 2 MHz for 12 ms. It runs for approximately 7 minutes. Simulation 03 runs for approximately 2 minutes.

> [!NOTE]
> The simulations show that the design intent is correct (regulation, power sequence, filters). They do not replace measurements on a bench. Layout parasitics, the DC-bias derating of the capacitors and the real PWM edges on the phases will change the values. We simulated the steady-state ripple on the boost only, because the encrypted models of the LDO and of the reference cannot start from a preset operating point. Thus, we calculated the remaining ripple on the analog rails from the simulated PSRR.

***

## MEASUREMENT QUALITY (predicted)

Simulations 07 and 08 give an estimate of the measurement quality before the first board is available. `run_simulations.py` does these steps:

1. It compares the measured values with the simulated true values.
2. It adds the datasheet data for the parts that are not in the simulation.
3. It writes the full report to [`Simulation/LTspice/measurement_quality.md`](Simulation/LTspice/measurement_quality.md).

**Difference between the measured value and the true value** (one measurement of a stable value)

| True value | No calibration | Zero measured before the run | Zero and gain calibrated |
| --- | --- | --- | --- |
| 2 A | measured: 2.08 … 2.23 A | ±0.01 A (±0.5 %) | ±0.003 A (±0.16 %) |
| 5 A | measured: 5.08 … 5.23 A | ±0.03 A (±0.5 %) | ±0.008 A (±0.17 %) |
| 10 A | measured: 10.06 … 10.24 A | ±0.05 A (±0.5 %) | ±0.018 A (±0.18 %) |
| 18 A | measured: 18.03 … 18.28 A | ±0.09 A (±0.5 %) | ±0.036 A (±0.20 %) |
| 12 V | measured: 11.76 … 12.07 V | same as without calibration | ±0.04 V (±0.33 %) |
| 25.2 V | measured: 24.71 … 25.33 V | same as without calibration | ±0.08 V (±0.33 %) |
| 50 V | measured: 49.05 … 50.27 V | same as without calibration | ±0.17 V (±0.33 %) |

- **No calibration**: the firmware uses the schematic values. The measured current is approximately 0.15 A too high (15 mV offset of the current channel, [DESIGN REVIEW](#design-review) 5). The measured voltage is approximately 0.7 % too low. The interval contains 95 % of the boards.
- **Zero measured before the run**: the firmware subtracts the value measured at 0 A. The remaining error on the current is the ±0.5 % tolerance of the shunt.
- **Zero and gain calibrated**: you calibrate the gain one time with a known current and a known voltage. The remaining error is the drift at 20 K from the calibration temperature. This drift includes the self-heating of the shunt (sum of the datasheet maximum values).
- **Noise of one sample**: 5.5 mA rms and 0.85 mV rms (1 LSB = 0.8 mA and 0.39 mV). The average of many samples decreases this noise.

**With PWM** (simulation 07: a 1205.5-class motor on 1S, which is the application of the INA241A4 version. 4.2 V battery, 48 kHz PWM, motor phase of 5 µH / 20 mΩ, 12 A peak at 3.5 kHz, 7.2 W in the phase. The motor and ESC values are estimates. The project does not specify a motor.)

| Question | Prediction | Comment |
| --- | --- | --- |
| RMS current | −2.2 … +0.4 % | The filter removes a part of the PWM ripple. 23 … 72 % of the ripple stays in the measurement |
| Mean phase voltage | +0.1 % after calibration | The filters change the shape of the PWM edges. Thus, the RMS value is 16 % too low. Use the mean value or the fundamental |
| Phase power after DC calibration | **−2.4 % at 2.5 nH** (openEMS: 2.3 – 2.7 nH). −9.4 … +18.7 % from 0 to 10 nH | Changes with the inductance of the shunt (datasheet: less than 10 nH). Refer to [DESIGN REVIEW](#design-review) 8 |
| Phase power after calibration of the delay between the channels | −3.9 … −2.3 % (−2.3 % at 2.5 nH) | Time shift of the current, measured at the electrical frequency |
| Sampling rate | ≥ 100 kSPS | At less than 100 kSPS, the PWM aliases into the power: a maximum of 25 % in a 1 ms window |
| Power from the battery | Error less than 0.8 % after DC calibration | The battery voltage and current are almost stable. Thus, the delay between the two channels has no effect, at 10 kSPS and more |

The phase power changes with the delay between the two channels. At 3.5 kHz, a delay gives a phase angle that is 3.5 times larger than at 1 kHz. Also, the voltage of a small, fast motor leads its current by approximately 48°. Thus, the same delay error causes a much larger power error. C25 / C29 / C33 = 620 pF align the two channels for a 2.5 nH shunt. We cannot know the true inductance before the first board is available.

In this simulation, the error stays between −3.9 and −2.3 % if you do these two steps ([issue #11](https://github.com/foukouda/OPEN_PHASE/issues/11)):

1. Measure the delay of each phase on the first board.
2. Correct the remaining delay in the firmware.

**Shunt R1 / R4 / R7 / R9** (PBV-R001-F1-0.5, Isabellenhütte datasheet):

- Tolerance: ±0.5 %.
- Temperature coefficient: less than 75 ppm/K.
- Thermal resistance: less than 15 K/W (1.2 W and +18 K at 35 A, for a maximum of 3 W).
- Inductance: less than 10 nH.
- Thermal EMF: less than 2 µV/K (2 mA of offset for each kelvin of difference between the two sense terminals).

The other resistors have no part number in the schematic. For these resistors, we used 1 % and 100 ppm/K as estimates.

**Method**

- **07, dynamic accuracy.** The simulated phase voltage and motor current are the true values. The script calculates the measured values from the voltages on the AD7606C pins, with the same method as a firmware. Four runs: shunt without inductance, with 2.5 nH (openEMS on the routed copper: 2.3 – 2.7 nH), with 5 nH, with 10 nH.
- **08, static accuracy.** Monte Carlo analysis on 1000 boards with these tolerances: shunt 0.5 %, resistors 1 %, INA241A4 gain ±0.015 % and offset ±10 µV, AD7606C input resistance 1.0 – 1.4 MΩ. The simulation calculates +2.5VA from the LTC6655B tolerance, the SET network and the LT3045-1 offset. Result: 2.4949 … 2.5046 V on the 1000 boards. 0.1 % of the boards are out of the 2.495 – 2.505 V reference window of the AD7606C.
- **ADC.** The simulation does not include the AD7606C-18. The script applies the datasheet values to the simulated pin voltages: ±10 V range, 25 kHz input filter (low bandwidth mode), SNR 92.5 dB, full-scale error ±120 LSB, zero error ±80 LSB.

<p align="center">
  <img alt="Measurement quality: readings against the truth" src="Images/Simulation/sim07_measurement_quality.png" width="90%">
</p>
<p align="center">
  <img alt="Spread of the readings before calibration" src="Images/Simulation/sim08_tolerances.png" width="90%">
</p>

> [!NOTE]
> These simulations do not include:
>
> - The common-mode rejection of the INA241A4 and its 1 µs output hold at each PWM edge (behavioral model).
> - The layout.
> - The other two phases. The waveform is a single-phase equivalent.
>
> The PWM values are applicable only to this test waveform.

For a different motor or a different PWM frequency, change the `.param` line of simulation 07.

***

## STARTUP SEQUENCE

The table gives the sequence after you apply 3.3 V. The values come from the [LTspice simulations](#simulation-ltspice).

| Stage | Duration | Indicator |
| --- | --- | --- |
| The output capacitors charge to VIN through L1 / D2 | < 0.2 ms | +6V ≈ 3 V |
| LT8362 soft-start (C24 = 10 nF) | +6V at 90 % after 0.9 ms, 5.9 V after 1.0 ms | +6V = 5.96 V |
| The LTC6655 references charge their 10 µF and the SET capacitors | 93 % after 3 ms | REF5 → 5 V |
| The LT3045-1 outputs go to the voltage of the SET pins (τ = 9.8 ms) | 1 % after 48 ms, 0.1 % after 71 ms | +5VA, +2.5VA |
| **Minimum delay before the first conversion** | **≥ 100 ms** | Rails stable |

The board does not use the Power-Good outputs of the LT3045-1 (PGFB is connected to IN). Thus, there is no hardware "rails ready" signal.

Before the first conversion, wait for the minimum delay in the table.

***

## HOW TO USE

### Prerequisites

- **KiCad 10**. The files are in the KiCad 10 format. KiCad 9 and earlier versions cannot open them.
- No other library is necessary. All the symbols, footprints and 3D models are in `lib/`. The project refers to them with relative paths (`KIPRJMOD`, project-local `sym-lib-table` / `fp-lib-table`).
- **KiBot**, to make the outputs automatically. We recommend **Docker** for local CI runs.

### Generate outputs locally

```bash
./kibot_launch.sh               # default configuration
./kibot_launch.sh -v CHECKED    # specific variant
```

| Variant | Outputs | ERC/DRC | Typical use |
| --- | --- | --- | --- |
| `DRAFT` | Schematic only | — | Initial design work |
| `PRELIMINARY` | Schematic + PCB | — | Layout iterations (the CI uses this variant now) |
| `CHECKED` | Full | ✓ mandatory | Design review |
| `RELEASED` | Full | ✓ mandatory | Releases with a version tag |

***

## REPOSITORY CONTENT

| Content | Description |
| --- | --- |
| Schematic sources | KiCad hierarchical schematic, 10 sheets |
| PCB layout | KiCad 4-layer PCB |
| Libraries | `lib/`: all the symbols, footprints and 3D models of the board |
| Manufacturing, validation, 3D exports | The CI (KiBot) makes these files |
| Documentation sheets | Block diagram, architecture, power sequence, revision history |
| CI resources | GitHub Actions workflow, KiBot YAML configuration |
| Simulation | LTspice simulations of the power chain and of the measurement channels, predicted measurement quality |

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

The hardware workflow of this project is reproducible. It uses **KiCad 10**, **KiBot** and **GitHub Actions**.

The CI pipeline (`.github/workflows/ci.yaml`) runs KiBot after each push to `dev` or `main`. Then, the CI commits the outputs to the repository ("Update Outputs" commits).

> [!CAUTION]
> After the CI runs, do a `git pull` before you edit the project again. If you do not, the files that the CI made again (`.kicad_pro`, BoM, netlist, README…) will cause merge conflicts.

> [!CAUTION]
> Do not edit `README.md`. Edit the template `kibot_resources/templates/readme.txt`. KiBot makes `README.md` from this template, and the next CI run will overwrite the changes in `README.md`.

**Branches:** `dev` is the development branch. `main` receives merges from `dev` only. The release tags are on `main`.

**Project metadata** (project name, board name, company, designer, logo, repository URL) has only one location: the `definitions:` section of `kibot_yaml/kibot_main.yaml`. KiBot copies these values to the title blocks, the documents and this README.

**Procedure to release a new hardware revision:**

1. On `dev`, fill the `[Unreleased]` section of [CHANGELOG.md](CHANGELOG.md).
2. When the ERC and the DRC show no errors, set `kibot_variant` to `CHECKED` in `ci.yaml`.
3. Merge `dev` into `main`: `git checkout main && git pull && git merge dev && git push`
4. Add a tag with a plain semantic version, **without a `v` prefix**: `git tag 1.0.0 && git push origin 1.0.0`
5. Merge `main` into `dev`: `git checkout dev && git merge main`

***

## CHANGELOG

Refer to [CHANGELOG.md](CHANGELOG.md) (Keep a Changelog format, semantic versioning).

***

## LICENSE

The hardware design files in this repository have the **CERN Open Hardware Licence Version 2 – Permissive (CERN-OHL-P v2)**. Refer to [LICENSE](LICENSE) for the full text of the license.

Copyright 2026 Dimitry Siebert, OPEN THRUST LAB. Source location: <https://github.com/foukouda/OPEN_PHASE>.

With CERN-OHL-P v2:
- You can use, study, modify and manufacture this design freely.
- A derivative work does **not** have to stay open source.
- A modified file must have a notice that tells that the file was modified. The notice gives the date and a short description of the changes.
- You must keep the original copyright and license notices.
- The design is supplied "as is", with no warranty (section 5 of the license).

The KiBot configuration and the CI workflow come from the KDT_Hierarchical_KiBot template by Nguyen Vincent (MIT license).

> For more information on the CERN-OHL licenses: [cern-ohl.web.cern.ch](https://cern-ohl.web.cern.ch/)
