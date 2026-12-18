---
title: Handheld Air Quality Meter
summary: >-
  Battery-powered handheld meter for poultry farms: ammonia, CO₂, temperature, humidity and a
  16 × 12 thermal image, with an e-paper display and Bluetooth LE. Version 4 of the air quality
  monitor.
year: 2026
category: Hardware design
role: Schematic, PCB layout, enclosure integration
status: Layout complete
icon: air
order: 1
tags: [KiCad, STM32U0, Bluetooth LE, Low power, E-paper, Analog front end, FreeCAD]
cover: aq4-pcba-in-enclosure.webp
specs:
  MCU: STM32U083CCT6, data logging to internal flash
  Gas sensing: Amphenol SGX PS1-NH3-100 cell (0–100 ppm) · LMP91000 · ADS1115
  Environment: Sensirion SCD43 (CO₂) · SHT45 (temperature, humidity)
  Thermal imaging: Melexis MLX90641, 16 × 12 pixels, 110° field of view
  Wireless: Microchip RN4871 Bluetooth LE module
  Display & input: Waveshare 3.97" e-paper, 800 × 480 · 8-key membrane keypad
  Power: 4 × AAA (alkaline or NiMH) · TPS7A2533 LDO, 2 µA quiescent · 3 × TPS22917 load switches
  Fan: Pelonis AGB208 micro blower
  Enclosure: BOPLA BS 801 F-7024, board 66.5 × 116 mm
  PCB: 2 layers, 211 vias, DRC clean
  Tools: KiCad 10, FreeCAD, SolidCraft
gallery:
  - file: aq4-pcba-in-enclosure.webp
    caption: >-
      PCBA screwed into the lid of the BOPLA BS 801 enclosure. The MLX90641 thermal camera sits
      on its carrier plate at the end wall; the micro blower next to it blows out through the
      side-wall slots.
  - file: aq4-enclosure-open.webp
    caption: >-
      Enclosure open: the base with the battery compartment (left) and the lid with the board
      (right)
  - file: aq4-enclosure-closed.webp
    caption: >-
      Enclosure closed, with the lid and base shown 80 % transparent. Seen from the battery side,
      which the board's components face.
---

## Overview

A handheld meter for checking the air in poultry houses. It measures ammonia (NH₃), CO₂,
temperature and relative humidity and takes a 16 × 12 thermal image, then shows the results on
an e-paper display and sends them over Bluetooth LE. It is version 4 of the
[Air Quality Monitor](/projects/air-quality-monitor/): the cable-powered RS-485 node became a
portable device that runs on four AAA cells. I designed the schematic and the two-layer PCB in
KiCad and fitted the board into a BOPLA BS 801 handheld enclosure in FreeCAD and SolidCraft.

## Design highlights

- **Measure on demand, sleep otherwise**: a reading is taken only when requested from the
  keypad, so the device spends almost all its time asleep. The 3.3 V rail therefore comes from a
  TPS7A2533 LDO with 2 µA quiescent current, and three TPS22917 load switches cut power to the
  CO₂ and thermal sensors, the display and the fan between readings. Estimated sleep current is
  about 18 µA, roughly a year on AAA cells at ten readings a day (estimates, not yet measured).
- **Gas measurement chain**: the PS1-NH3-100 electrochemical cell is biased by an LMP91000
  potentiostat and digitised by an ADS1115 16-bit ADC. Their filtered analog rail stays on so the
  cell bias is never interrupted, and the cell sits in Mill-Max sockets because it must not be
  soldered.
- **Two I²C buses**: the always-on SHT45 and NH₃ front end share one bus at 100 kHz (the
  LMP91000 limit); the switched SCD43 and MLX90641 use the second at up to 400 kHz.
- **Display and keypad on flex cables**: the raw 3.97" e-paper panel connects through a 24-pin
  FPC, with the panel's high-voltage boost circuit on this board instead of a separate driver
  board. Each of the 8 membrane keys has its own interrupt line, so any key can wake the MCU
  from Stop mode.
- **Designed around the enclosure**: the board outline and mounting holes come from the BOPLA
  STEP model. The board is screwed to the lid, both flex cables pass through one slot, and
  interference checks in FreeCAD show no overlap with the lid or base. The thermal camera looks
  out through a conical window modelled in the lid's end wall, and the micro blower blows
  through slots modelled in the side wall.

## Status

Schematic and layout are complete: ERC reports no errors, and DRC reports no errors and no
unconnected items after routing (211 vias, ground pour on both layers). The JLCPCB fabrication
package (Gerbers, BOM, pick-and-place) is generated. Next steps are confirming part
availability, then building and testing the first boards. The images come from the design
files; no hardware has been built yet.
