<div align="center">

# AI-Enabled Smart Vehicle Safety System

Driver authentication and safety monitoring using AI, IoT and embedded systems.

**Computer Engineering | Academic Year 2026-2027**

![Department](https://img.shields.io/badge/Department-Computer%20Engineering-0b1220?style=flat-square)
![Academic Year](https://img.shields.io/badge/Academic%20Year-2026--2027-16294a?style=flat-square)
![Domain](https://img.shields.io/badge/Domain-AI%20%7C%20IoT%20%7C%20Embedded%20Systems-0369a1?style=flat-square)
![Status](https://img.shields.io/badge/Status-Academic%20Prototype-475569?style=flat-square)

</div>

---

## Table of Contents

1. [Problem Statement](#problem-statement)
2. [Objectives](#objectives)
3. [Key Features](#key-features)
4. [System Layered Architecture](#system-layered-architecture)
5. [System Workflow](#system-workflow)
6. [Safety Response Matrix](#safety-response-matrix)
7. [Hardware Components](#hardware-components)
8. [Software and Technologies](#software-and-technologies)
9. [AI Drowsiness Detection](#ai-drowsiness-detection)
10. [Prototype Gallery](#prototype-gallery)
11. [Implementation Status](#implementation-status)
12. [Limitations and Safety Notice](#limitations-and-safety-notice)
13. [Future Scope](#future-scope)
14. [Project Team](#project-team)

---

## Problem Statement

The AI-Enabled Smart Vehicle Safety System is an integrated safety framework that combines Artificial Intelligence (AI), the Internet of Things (IoT) and embedded systems to monitor driver and vehicle conditions in real time.

The system detects driver drowsiness using facial and eye-movement analysis, measures alcohol levels using an alcohol sensor, and authenticates the driver using RFID technology. When unsafe alcohol levels are detected, the system throttles vehicle speed and generates timely alerts. Sensor and vehicle data are processed and transmitted to a cloud platform, where a web dashboard enables real-time monitoring, notifications and remote administrative control during critical situations.

The system therefore aims to provide proactive safety measures that reduce accident risk, rather than relying only on passive protection.

## Objectives

- Authenticate the driver using an RFID card before the vehicle is made available.
- Detect driver drowsiness through facial and eye-state analysis.
- Monitor alcohol presence and compare readings against configured thresholds.
- Monitor driver heartbeat and vehicle conditions such as gas, obstacles, speed and front/rear view.
- Generate graded alerts and safety actions according to a severity rating.
- Upload data and alerts to a cloud platform for live dashboard monitoring.
- Allow an administrator to be notified and to take control in critical situations.

## Key Features

| Feature | Description |
|---|---|
| RFID authentication | Verifies the presented card against an authorized list; the door stays locked and the administrator is notified on failure. |
| Drowsiness detection | Camera input is analysed by an AI model to classify eye state and track how long the eyes remain closed. |
| Alcohol sensing | Alcohol sensor output is evaluated against threshold, moderate and very-high levels. |
| Heartbeat monitoring | An abnormal heartbeat raises an alert and notifies the administrator. |
| Vehicle monitoring | Gas, obstacle, speed and front/rear view inputs are monitored continuously. |
| Severity-based response | An AI risk analysis stage rates severity and selects an alert, speed limit or administrator control. |
| Cloud dashboard | Live status, alerts and notifications are presented on a web dashboard. |

## System Layered Architecture

The system is organised into six layers. Sensor data moves upward from the perception layer to the dashboard, and administrator commands move back down to the embedded controller.

<div align="center">
<img src="assets/architecture_layers.svg" alt="System layered architecture" width="100%">
</div>

| Layer | Responsibility |
|---|---|
| 01 Perception and Input | RFID reader, camera, MQ-3 alcohol sensor, heartbeat sensor, gas, obstacle and speed inputs. |
| 02 Embedded Control | Arduino UNO and NodeMCU boards that read inputs, apply safety logic and drive outputs. |
| 03 Decision and AI | MobileNetV2-based eye-state classification, threshold evaluation and severity rating. |
| 04 Action | Buzzer alert, speed limiting through the L298N motor driver, servo-based lock and unlock. |
| 05 Communication and Cloud | Wi-Fi link, backend service and data storage for telemetry, alerts and notifications. |
| 06 Presentation | Web dashboard for live status, alerts and remote administrative control. |

## System Workflow

### Project flowchart

<div align="center">
<img src="assets/system_workflow_flowchart.png" alt="System workflow flowchart" width="70%">
</div>

### Editable workflow (Mermaid)

```mermaid
flowchart TD
    A([Start]) --> B[Driver scans RFID card]
    B --> C{RFID authorized?}
    C -- No --> D[Door stays locked<br/>Administrator notified]
    D --> B
    C -- Yes --> E[Door unlocks; system activation<br/>Sensors, cameras, controller, L298N, actuators, buzzer]
    E --> F[Continuous monitoring<br/>Driver: alcohol, drowsiness, heartbeat<br/>Vehicle: gas, obstacles, speed, front/rear view]
    F --> G[AI risk analysis and decision<br/>Severity rating]
    G --> H{Alcohol detected?}
    G --> I{Eyes closed 2-3 s?}
    G --> J{Abnormal heartbeat?}
    H -- Yes --> K[Alcohol response<br/>Above threshold: admin notified<br/>Moderate: speed limited<br/>Very high: admin control]
    I -- Yes --> L[Drowsiness response<br/>2-3 s: buzzer sounds<br/>Eyes reopen: continue normally<br/>Eyes stay closed: admin control]
    J -- Yes --> M[Heartbeat response<br/>Alert raised; administrator notified]
    H -- No --> N[Apply safety action<br/>Alert, limit speed, admin control]
    I -- No --> N
    J -- No --> N
    K --> N
    L --> N
    M --> N
    N --> O[Upload data and alerts to cloud<br/>Dashboard shows live status]
    O --> P{Trip continues?}
    P -- Yes --> F
    P -- No --> Q([End])
```

## Safety Response Matrix

| Condition | Trigger | System response |
|---|---|---|
| Alcohol | Above threshold | Administrator notified |
| Alcohol | Moderate level | Vehicle speed limited |
| Alcohol | Very high level | Administrator control |
| Drowsiness | Eyes closed for 2 to 3 seconds | Buzzer sounds |
| Drowsiness | Eyes reopen | Continue normally |
| Drowsiness | Eyes stay closed | Administrator control |
| Heartbeat | Abnormal reading | Alert raised and administrator notified |
| Authentication | RFID card not authorized | Door stays locked and administrator notified |

Safety actions are applied in escalating order: alert, then speed limit, then administrator control.

## Hardware Components

| Component | Role in the prototype |
|---|---|
| Arduino UNO | Reads inputs and controls connected hardware. |
| NodeMCU (ESP8266) | Wi-Fi connectivity for IoT communication. |
| MFRC522 RFID reader and card | Driver authentication. |
| L298N motor driver module | Drives the DC motor and limits vehicle speed. |
| Servo motor | Door lock and unlock mechanism. |
| MQ-3 alcohol sensor | Alcohol presence sensing. |
| Camera | Driver image capture for drowsiness analysis. |
| Heartbeat sensor | Driver heartbeat monitoring. |
| Buzzer | Audible driver alert. |
| Breadboard, wiring, switches and battery | Prototyping, power distribution and manual power control. |

> Confirm exact module model numbers and the controller board (ESP8266 or ESP32) against the final circuit diagram and bill of materials before submission. The flowchart refers to an ESP32, whereas the photographed prototype shows a NodeMCU board.

## Software and Technologies

| Area | Technology |
|---|---|
| Programming | Python, Embedded C / Arduino C++ |
| Deep learning | TensorFlow, Keras, MobileNetV2-based CNN |
| Computer vision | OpenCV |
| Embedded development | Arduino IDE |
| IoT communication | Wi-Fi, REST API or WebSocket (as implemented) |
| Frontend | Web dashboard (React.js and Tailwind CSS, if used in this repository) |
| Backend / cloud | To be specified by the team |

## AI Drowsiness Detection

The drowsiness module classifies the driver's eye state into two classes, Open Eyes and Closed Eyes. Temporal logic then measures how long the eyes remain closed; a closure of 2 to 3 seconds triggers the buzzer, and continued closure escalates to administrator control.

| Parameter | Detail |
|---|---|
| Model family | MobileNetV2-based CNN |
| Classes | Open Eyes, Closed Eyes |
| Framework | TensorFlow / Keras |
| Dataset | To be specified (name, source and licence) |
| Input image size | To be specified |
| Validation accuracy | 97.26% (previously measured; re-verify against the final model) |
| Test metrics | To be added: accuracy, precision, recall, F1-score, confusion matrix |

Validation accuracy must not be reported as test accuracy. Document the train, validation and test split alongside the final results.

## Prototype Gallery

<div align="center">
<img src="assets/prototype_showcase.gif" alt="Animated prototype photograph slideshow" width="90%">
</div>

## Implementation Status

Update this table to reflect the current build before final submission. Status values: Implemented, Under development, Planned.

| Module | Status |
|---|---|
| RFID authentication | To be confirmed |
| Servo-based door lock | To be confirmed |
| Motor driver speed control | To be confirmed |
| Drowsiness detection model | To be confirmed |
| Alcohol sensing and thresholds | To be confirmed |
| Heartbeat monitoring | To be confirmed |
| Cloud upload and web dashboard | To be confirmed |
| Administrator notification and remote control | To be confirmed |

## Limitations and Safety Notice

- Sensor readings depend on calibration, placement, environment and hardware quality.
- Camera-based detection is affected by lighting, face position, eyewear and camera placement.
- Network loss can interrupt cloud updates; local safety logic must not depend solely on cloud connectivity.
- Speed-limiting and actuator functions must be tested only in a controlled prototype environment.
- Remote administrative control of a moving vehicle carries significant safety risk and requires professional validation before any real-world use.
- This project is an educational prototype and is not a certified automotive safety device. It must not be installed on, or used to control, a vehicle on public roads without professional engineering validation and applicable certification.

## Future Scope

- Improve drowsiness detection robustness across lighting and driver conditions.
- Add sensor calibration and fault detection.
- Extend dashboard analytics, event history and notification channels.
- Add secure device authentication and encrypted communication.
- Perform systematic latency, reliability and hardware-in-the-loop testing.
- Evaluate integration with automotive-grade hardware.

## Project Team

| Name | PRN | Role |
|---|---|---|
| Sumit Dhavale | UCS23M1124 | Team Lead |
| Siddhi Thorat | UCS23F1126 | Team Member |
| Saishri Sonawane | UCS23F1123 | Team Member |
| Vaibhav Khandhekar | 0124UCSM2007 | Team Member |

**Project Guide:** A B Mokal
**Department:** Computer Engineering
**Academic Year:** 2026-2027

---

<div align="center">
<sub>Final Year Computer Engineering Project | AI, IoT and Embedded Systems for Driver Safety</sub>
</div>
