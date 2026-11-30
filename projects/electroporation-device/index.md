---
title: Electroporation Device
summary: >-
  My graduation project: a gene-transfer device that delivers short high-voltage pulses to
  cells, with selectable voltage levels and adjustable pulse count and width.
year: 2020
category: Graduation project
role: Hardware design & firmware
icon: chip
order: 4
tags: [STM32F4, C, StdPeriph, Power electronics, MOSFET]
specs:
  MCU: STM32F4 (ARM Cortex-M4)
  Firmware: C, STM32 Standard Peripheral Library
  Output: MOSFET-switched, three selectable voltage levels
  Pulse control: Adjustable pulse count and pulse width
  User interface: Front-panel buttons
links:
  - label: Source code on GitHub
    url: https://github.com/4workspace/Electroporation_device_design-Updated-
---

## Overview

Electroporation (electropermeabilisation) applies a very short, low-current, high-voltage
pulse to cells. The pulse temporarily makes the cell membrane more permeable, so that DNA
material can enter the cell. I designed this device end to end as my Electrical & Electronics
Engineering graduation project at Erciyes University.

## What I built

- **Output stage**: MOSFET switching that delivers one of three voltage levels to the output.
- **Pulse generation**: firmware on an STM32F4 that sets the pulse width through the timer
  duty cycle and repeats the pulse a configurable number of times.
- **Controls**: front-panel buttons to choose the voltage level, pulse count and pulse
  width.
