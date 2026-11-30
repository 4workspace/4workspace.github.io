---
title: Self-Balancing Robot with Camera Gimbal
summary: >-
  Balance control for a two-wheeled robot, built up from first principles in Python, ROS 2 and
  Gazebo, then carried over to a LimX TRON1 that keeps a 3-axis camera gimbal on target while it
  balances.
year: 2026
category: Robotics & control
role: Modelling, control, estimation, simulation
status: Simulation
icon: chip
order: 0
tags: [ROS 2 Jazzy, Gazebo Harmonic, LQR, EKF, Python, C++]
cover: 01-hero.webp              # card on the home page and link previews
hero: 06-balance-and-tracking.mp4 # top of this page: autoplays muted, looped
specs:
  Robots: Propeller-assisted two-wheeled robot · LimX TRON1 (wheel-legged, legs locked)
  Control: PID, cascaded PID, LQR / LQI, two-input LQR, predictive stabilisation with thrust allocation
  Estimation: Complementary filter, Kalman filter, EKF with disturbance-force estimate
  Actuators: BLDC motor, ESC and propeller models, DShot
  Payload: 3-axis gimbal + camera, 2.4 kg, 1920 × 1080 @ 30 Hz camera
  Stack: ROS 2 Jazzy · Gazebo Harmonic · ros2_control, in a distrobox container
  Video run: No fall, peak lean 12.5°, peak wheel torque 20 N·m
gallery:
  - file: 06-balance-and-tracking.mp4
    speed: 1.5
    caption: >-
      Balancing under LQR + EKF while the gimbal turns to three targets, then recovering
      from a 150 N push at 20 s (played at 1.5× speed)
  - file: 01-hero.webp
    caption: LimX TRON1 with the camera gimbal mounted on its top plate
  - file: 02-gimbal-closeup.webp
    caption: Gimbal and camera payload, aimed toward the viewer
  - file: 03-gimbal-forward.webp
    caption: The same payload aimed at a target ahead of the robot
  - file: 04-wheel-leg.webp
    caption: Wheel-legs, locked for the two-wheeled balance model
  - file: 05-profile.webp
    caption: Side profile at the balance angle
links:
  - label: Source code on GitHub
    url: https://github.com/4workspace/self-balance-robot
---

## Overview

The project develops balance control for a two-wheeled inverted pendulum one step at a time:
a symbolic model, Python simulation, PID and LQR, a Gazebo model, ROS 2 integration, sensor
fusion, actuator models and finally predictive stabilisation with auxiliary propellers that
take over when wheel torque alone is not enough.

The same approach is then carried over to the LimX TRON1 wheel-legged robot with its legs
locked, which carries a 3-axis camera gimbal on its top plate. The robot has to stay upright
while the gimbal swings a 2.4 kg payload around to keep the camera on a target. The long-term
goal is to port the algorithms to embedded C/C++.

## Highlights

- **Model first**: symbolic equations of motion are linearised into the controller model, and
  Gazebo is cross-checked against Python with an uncontrolled drop test before any controller
  runs.
- **LQR + EKF on realistic sensors**: noisy IMU and 4096-CPR encoder signals feed an EKF that
  also estimates the disturbance force. The LQR weights are chosen with a sweep and checked
  against sensor delay and wheel slip.
- **Gimbal from a written spec**: the gimbal and camera model, including link masses, inertias
  computed from formulas and joint limits, is generated from a technical specification and
  checked with acceptance tests.
- **Point tracking**: a tracker computes the gimbal command from the robot's odometry on every
  cycle, so the camera stays on target while the base moves. Six points can be saved and
  recalled through ROS 2 services.
- **Stress tests**: batch runs with a 5° initial lean and 50–350 N pushes, using the same
  controller and estimator in Python and Gazebo.

## About the media

All media come from Gazebo Harmonic. The video is a full closed-loop run: LQR + EKF on noisy
sensors, the gimbal tracking three targets, then a 150 N, 0.1 s push. The stills are rendered
with the robot held at its balance angle on the simulator's test fixture.
