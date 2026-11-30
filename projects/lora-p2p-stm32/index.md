---
title: LoRa P2P Link for STM32
summary: >-
  AT-command driver that turns a RAK3172 / RAK3272S module into a point-to-point LoRa link
  for STM32, with a Python tool for the PC side of the link.
year: 2026
category: Firmware
role: Firmware & test tooling
icon: radio
order: 2
tags: [STM32F407, C, STM32 HAL, LoRa, UART, Python]
specs:
  MCU: STM32F407VG (ARM Cortex-M4)
  Radio: RAK3272S / RAK3172 with RUI3 AT firmware
  Link: UART, interrupt-driven, line-based parsing
  Mode: LoRa point-to-point (P2P)
  Debug: printf over SWO / ITM
  PC tool: Python + pyserial over a USB-TTL adapter
---

## Overview

A firmware library for STM32 that drives a RAK3272S (RAK3172) LoRa module through its AT
command set. The firmware puts the module into P2P mode, applies the RF settings, listens for
incoming packets and periodically sends test messages. A second module on a USB-TTL adapter
and a Python script complete the link on the PC side.

## What I built

- **AT-command library** on top of STM32 HAL, following the RUI3 command format.
- **Interrupt-driven UART** reception with line-based response and event parsing, so the
  application never blocks waiting for the radio.
- **P2P configuration**: the module is switched to P2P mode and the RF settings are applied
  at start-up.
- **Continuous RX** start/stop, plus hex payload transmit and receive.
- **PC test tool** in Python (pyserial) that talks to a second RAK module for end-to-end tests.
- **SWO/ITM debug output** for tracing without using a UART.
