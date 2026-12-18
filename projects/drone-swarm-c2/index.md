---
title: Drone Swarm Command & Control
summary: >-
  Vehicle-agnostic command-and-control software for drone fleets, developed against a Blender
  simulation first: swarm formations, optimal target assignment and pursuit, with a physical
  drone backend planned next.
year: 2026
category: Robotics software
role: Architecture, control software, simulation, operator UI
status: Simulation
icon: network
order: 0.5
tags: [Python, Blender 5.2, PySide6, Hexagonal architecture, Hungarian algorithm, Swarm control]
cover: 02-v-formation.webp                     # card on the home page and link previews
hero: 01-swarm-formation-and-intercept.mp4     # top of this page: autoplays muted, looped
specs:
  Fleet: 10 friendly + 10 enemy drones in the video; fleet size set from config or live from the UI
  Simulation: Blender 5.2 adapter, kinematic flight with speed, acceleration, braking, yaw-rate and tilt limits
  Commands: Takeoff, land, move-to, follow-path, velocity, heading, orbit, track-target, hold, stop
  Swarm: Circle, line, grid, pyramid, V and sphere patterns with Hungarian slot assignment
  Targeting: Optimal friendly-to-enemy assignment, per-tick pursuit with target-velocity feedforward
  Safety: Flight volume with safety hold, time-limited control leases with fencing tokens
  Operator UI: PySide6 console with tactical map, staged assignments and mission log
  Video run: 37 s of simulation at 2× speed, 10 of 10 targets intercepted
gallery:
  - file: 01-swarm-formation-and-intercept.mp4
    caption: >-
      Takeoff, circle and V formations, optimal target assignment, pursuit and intercept, then
      regroup. A scripted run of the project's own control code in Blender, played at 2× speed
  - file: 02-v-formation.webp
    caption: Friendly drones in V formation, pointing toward the enemy group
  - file: 03-pursuit.webp
    caption: Pursuit after the optimal target assignment, each friendly drone on its own target
  - file: 04-regroup.webp
    caption: Friendly drones regrouping into a circle over the landed targets
---

## Overview

Command-and-control software for a fleet of drones. The core plans and coordinates the fleet
without knowing whether a vehicle is simulated or physical, or which flight controller,
protocol or radio link it uses. The software is developed and tested in a Blender simulation
first; the same core is meant to drive physical drones later, through a driver contract behind
the same interfaces.

## Highlights

- **Drone-agnostic core**: commands, acknowledgements, results and telemetry are plain Python
  types behind vehicle command and telemetry ports. The Blender adapter implements those ports;
  the core never imports Blender, so it is tested in plain Python with an in-memory gateway.
- **Kinematic flight model**: move-to, path following, velocity and heading commands, takeoff,
  landing and continuous orbit, all within speed, acceleration, braking and yaw-rate limits.
  The model tilts with acceleration and braking within pitch and roll limits, and its twin
  tilted rotors spin in opposite directions.
- **Swarm formations**: pattern generators place points for circle, line, grid, pyramid, V and
  sphere formations, and the Hungarian algorithm assigns drones to points so the total distance
  flown is as small as possible.
- **Target assignment and pursuit**: friendly drones are paired with enemy drones by optimal
  assignment over all pairs. Pursuit re-solves the target's position and velocity on every
  tick, limits the closing speed to what can still be braked in the remaining distance and
  feeds the target's velocity forward, so a drone does not fall behind a moving target.
- **Command safety**: control is granted per vehicle as a time-limited lease with a fencing
  token, an accepted command is not treated as complete until later telemetry confirms it,
  and any drone that reaches the edge of the flight volume stops in a safety hold.
- **Operator console**: a PySide6 desktop UI starts Blender as a child process and talks to it
  over a local bridge: tactical map, fleet and telemetry panels, staged assignments with
  auto-assign, formation commands and a mission log.

## About the video

The video is a scripted run of the project's own code in Blender 5.2. The script sends the same
commands as the operator console: takeoff, circle and V formations, automatic target
assignment and target tracking. The enemy drones use the console's random flight mode. The
simulation has no weapons model, so when an interceptor comes within 1 m of its target, the
script commands the target to land and the interceptor to hold position. Start positions and
speed limits (4.5 m/s friendly, 2.5 m/s enemy) were set through the configuration for this run.
The overlay (team markers, assignment lines and phase labels) is drawn from the simulation's
state log.

## Status

The simulation, swarm formations, target assignment and the operator console work today. Next
steps are the physical backend and drone driver contract, a first driver validated on the
bench, and then two physical drone prototypes running the same command-and-control core.
