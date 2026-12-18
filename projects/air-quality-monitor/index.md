---
title: Air Quality Monitor
summary: >-
  ESP32-C3 sensor board that measures ammonia, CO₂, temperature and humidity and reports
  over RS-485, laid out single-sided so the whole board is assembled by the fab.
year: 2026
category: Hardware design
role: Schematic, PCB layout, DFM
status: Prototype
icon: air
order: 1
tags: [KiCad, ESP32-C3, RS-485, I²C, Analog front end, PCBA]
cover: aq-iso.webp
specs:
  MCU: ESP32-C3 module
  Gas sensing: SGX-4NH3 electrochemical cell · LMP91000 · ADS1115
  Environment: Sensirion SCD43 (CO₂) · SHT45 (temperature, humidity)
  Interface: RS-485 (SN65HVD75), jumper-selectable 120 Ω termination
  Power: 5 V cable input with protection · TPS63060 buck-boost · separate analog rail
  Fan: switched by a TPS22917 load switch
  Assembly: Single-sided, fully machine-assembled
  Tools: KiCad 10
gallery:
  - file: aq-iso.webp
    caption: 3D render of the assembled board
  - file: aq-top.webp
    caption: Top view. Every component sits on one side for automated assembly.
  - file: aq-angle.webp
    caption: SGX-4NH3 gas cell, SCD43 CO₂ sensor and ESP32-C3 module
  - file: aq-v1-board-in-base.webp
    caption: The board in the base of the BOPLA BL 855530 L enclosure, lid removed
  - file: aq-v1-enclosure-open.webp
    caption: "Enclosure open: the base with the board (left) and the lid turned over (right)"
  - file: aq-v1-enclosure-closed.webp
    caption: >-
      Enclosure closed, with the lid shown 80 % transparent. The tallest parts, the pin
      headers, clear the inside of the lid by about 8 mm.
---

## Overview

A networked sensor node that measures ammonia (NH₃), CO₂, temperature and relative humidity
and reports the readings over an RS-485 bus. I designed the schematic and the PCB in KiCad
with manufacturing in mind from the start: the board is laid out single-sided so the whole
assembly can be done by the fab, with no hand soldering.

## Design highlights

- **Gas measurement chain**: the electrochemical NH₃ cell is biased and read by an LMP91000
  potentiostat, digitised by an ADS1115 16-bit ADC and powered from its own low-noise
  3.3 V analog rail.
- **Shared sensor bus**: the SCD43 CO₂ sensor, SHT45 and the analog front end share one I²C
  bus running at 100 kHz.
- **Power**: a TPS63060 buck-boost converter keeps 3.3 V stable from the 5 V cable supply,
  behind input protection on the power / RS-485 connector.
- **Field interface**: an SN65HVD75 RS-485 transceiver with jumper-selectable 120 Ω
  termination, plus a fan output switched by a TPS22917 load switch.
- **Made for production**: all parts are on the top side for fully automated PCBA, the gas
  cell sits in fab-soldered sockets so it can be fitted after assembly, and every rail and bus
  has a test point. A UART header with EN/BOOT handles programming and service tests.

## Status

The design passes ERC and DRC with no errors or unconnected items. Functional hardware
testing is the next step.
