---
title: ESP32 Dosing Controller
summary: >-
  Mixing controller that doses two liquids and tops up with water to an exact volume,
  measured by three flow sensors on an ESP32.
year: 2025
category: Firmware
role: Firmware
icon: drop
order: 3
tags: [ESP32, C++, Flow sensing, Interrupts]
specs:
  MCU: ESP32
  Sensors: 3 × pulse-output flow meters (liquid 1, liquid 2, water)
  Resolution: ≈ 49,162 pulses per litre (0.02 ml per pulse)
  Recipe: 50 ml + 75 ml, topped up with water to 250 ml
  Valid flow window: 40–327 Hz pulse frequency
  User interface: Start, reset and sensor-select buttons with status LEDs
---

## Overview

A dosing controller that prepares a mixture from two liquids and water. Each line has its own
flow meter; the ESP32 counts pulses from all three and stops each stage at the target volume,
so the final mixture always reaches exactly 250 ml.

## What I built

- **Reusable `FlowSensor` class**: rising-edge interrupts count pulses, and volume and flow
  frequency are recalculated once per second.
- **Noise rejection**: pulse periods outside the sensor's valid 40–327 Hz window
  (3.06–25 ms) are rejected, and the flow state is reported as no flow, low or normal.
- **Operator interface**: select, start and reset buttons with status LEDs; a 3-second hold
  on reset clears the batch.
