# AirDive
![AirDrive Rover](image.png)

## The Real Build
![Build1](<WhatsApp Image 2026-12-28 at 8.38.49 PM.jpeg>) ![Build2](<WhatsApp Image 2026-12-28 at 8.38.48 PM (1).jpeg>) ![Build3](<WhatsApp Image 2026-12-28 at 8.38.48 PM.jpeg>)

**A Raspberry Pi 4B-powered, camera-assisted, gesture-controlled four-wheel rover.**

AirDrive is my upgradation of the AURA Gesture Robo idea. I wanted to move beyond a conventional  joystick-controlled rover and explore a more natural way of giving movement commands using hand gestures. For this version, the design is centered around Raspi 4B and Pi Camera Model Rev1.3 connected through the CSI ribbon interface. The Pi is intended to handle the camera input, gesture-processing logic and motor-controlled signals from onboard brain.

## Why AirDrive?
The original AURA used a split arrangement of microntrollers, cameras and controller. AirDrive upgrades to a centralised architecture. Keeping control logic, hardware and software all in one place. 
Aim is simple: **use a camera to interpret hand gesture of user and analyze it to translate them into controlled movement of a four-wheeled rover.**

## Features
- **Camera-based input:** A Pi camera provides the visual input for gesture-controlled system.
- **Onbaord processing:** A Raspi 4B is central computing and control unit. 
- **Four-Wheel Drive:** Four high toruq DC motors in parallel paired for one particular side (right side and left side)

## Intended Workflow
1. The Raspi Camera captures the scene in real-time and sends frames to the Pi 4B through the CSI interface.
2. The vision software processes the camera frames and identifies the user's hand gestures.
3. The control logic maps the recognised gestures to movement commands (forward, bakcward, left, right)
4. Raspi outputs the PWM/direction signals to the BTS7960 motor drivers. 
5. Each driver controls one side of the rover.

## BoM
| Component | Qty | Unit Cost | Type | Link |
| :--- | :--- | :--- | :--- | :--- |
| Raspberry Pi 4 Model B | 1 | $87.6 | Computing | https://rees52.com/products/raspberry-pi-4-model-b-1gb-2gb-4gb-8gb-lpddr4-sdram-raspberry-pi-4b?variant=51377968742567 |
| Raspberry Pi Camera Module Rev 1.3 | 1 | $3.44 | Computing | https://robu.in/product/raspberry-pi-camera-module/ |
| microSD card (16 GB) | 1 | $16.14 | Computing | https://www.zepto.com/pn/hikvision-extreme-16-gb-microsdxc-memory-card-class-10-v30-20-mbs-read-8-mbs-write-speed/pvid/0a4c9349-7a09-4f33-b323-0dd8d22d1764?srsltid=AY6E962VWI_AFeqHE6hSYLvYhj9fPKqDtv1eyDO0MeYlpFpiJwCPkNhEdWE |
| BTS7960 | 2 | $3.49 | Motor Control | https://rees52.com/products/bts7960-43a-h-bridge-motor-driver-module-high-power-pwm-dc-motor?variant=43607733502119&country=IN&currency=INR&utm_medium=product_sync&utm_source=google&utm_content=sag_organic&utm_campaign=sag_organic&srsltid=AY6E961SB4E53SFuhyQnKVJPu-2tw1M9_9Q4hNXpAF9YmSkhqYSoLmWoRj0 |
| 12 V Geared Motors | 4 | $3.77 | Motor | https://rees52.com/products/johnson-geared-motor-500-rpm-12v-dc-gear-for-robotics-rs1646?variant=43607325999271&country=IN&currency=INR&utm_medium=product_sync&utm_source=google&utm_content=sag_organic&utm_campaign=sag_organic&srsltid=AY6E963NXGGaVWQdHd8X44f_2B2btV6eIku93oZqVWIt4WXEdr8ZSgbVwtk |
| Robot Wheels | 4 | $1.24 | Rover Movement | https://rees52.com/products/7-4-wheel-robot-wheels-for-6-mm-shaft-geared-dc-motor-wr004?variant=43606344138919&country=IN&currency=INR&utm_medium=product_sync&utm_source=google&utm_content=sag_organic&utm_campaign=sag_organic&srsltid=AY6E9601VRHHk2PM5_w485eef5gTmBv_VigFynUgF2Pl5rJTYn_-CU7V4xE |
| MDF Board | 1 | $2.02 | Chassis | https://amzn.in/d/07QWz7Tu |
| Pro-Range INR 18650 11.1V 2000mAh 3S1P Li-Ion Battery | 1 | $12.91 | Power | https://robu.in/product/11-1v-2000mah-3c-3s1p-li-ion-battery-pack/ |
| Battery Charger 3S Li-ion 12.6V 5A | 1 | $1.60 | Power | https://rees52.com/products/3s-10a-11-1v-12v-12-6v-lithium-battery-charger-protection-board-module-for-18650-li-ion-lipo-battery-cells-bms-3-7v-rs2531?variant=43607645094055&country=IN&currency=INR&utm_medium=product_sync&utm_source=google&utm_content=sag_organic&utm_campaign=sag_organic&srsltid=AY6E962W_TU1dS15sBZadZBTMBrGA_21RLWLiVrVyAPiOyQlW8P9MlRHIj8 |
| Male to Male Jumper Wires | 1 | $0.53 | Cabling | https://robu.in/product-category/dupont-cable/ |
| Male to Female Jumper Wires | 4 | $0.55 | Cabling | https://robu.in/?s=R160077&post_type=product |
| 22AWG High Quality Ultra Flexible Silicone Wire - Black| 1 | $0.22 | Cabling | https://robu.in/product-category/18-to-22-awg/ |
| 22AWG Single Core Teflon Wire - Red | 1 | $0.28 | Cabling | https://robu.in/product-category/18-to-22-awg/ |
| Female to Female Jumper Wires | 1 | $0.71 | Cabling | https://robu.in/product-category/dupont-cable/ |
| Nylon Cable Zip Ties | 1 | $1.07 | Consumables | https://robu.in/product-category/cable-ties/ |
| Heat Shrink Sleeve | 1 | $0.84 | Consumables | https://robu.in/?s=R150615&post_type=product |
| GL-12 840 Points Solderless Breadboard | 1 | $0.74 | Prototyping | https://robu.in/product/breadboard-840-tie-points-solderless-diy-project-circuit-test-breadboard/ |
| Screwdriver Set | 1 | $8.61 | Tools | https://robu.in/product/ntl-screwdriver-set-52-in-1-screwdriver-set-with-42-bits-multi-function-magnetic-repair-computer-tool-kit-for-rapair-jewelry-eyeglass-pc-laptops-smartphone-watches-red-b084f9z8s2-jm-8100/ |
| Soldron 50W 230V Soldering Iron | 1 | $7.42 | Tools | https://robu.in/product/soldron-high-quality-230v-50w-soldering-iron/?gad_source=4&gad_campaignid=20387462343&gbraid=0AAAAADvLFWfycZVXad5uEIKALT2dFp2Gt&gclid=EAIaIQobChMIpqSo4570mAMVY6xmAh3B6C-CEAQYASABEgIfIvD_BwE |
| HTC DM-830L Digital Pocket Multimeter | 1 | $7.53 | Tools | https://robu.in/product/htc-instrument-mas-830l-digital-pocket-multimeter/ |
| Hot Melt Glue Gun | 1 | $3.04 | Tools | https://robu.in/product/standard-temperature-corded-glue-gun/ |
| Miscellaneous | - | $7 | Screws, Nuts, Bolts, etc. | - |


Total (approximately): $191


## 3D Model
https://cad.onshape.com/documents/308b4ad05a2a34d94b80f084/w/18ca252651c780593847a847/e/4787cf262be8ac8579df146d?renderMode=0&uiState=6b3110cf81b43645519b85f3

## Demo Video Link
https://youtu.be/lFJG5im25yc

## Wiring Diagram
![Schematic](SCH_Schematic1_1-P1_2026-12-08.png)

### NOTE
I already had my rover base/chassis made for my earlier projects so haven't rebuilt it. It took me approximately 2 hours to build it. If it additionally counts, here is the lapse link to it: 
https://lapse.hackclub.com/timelapse/9JgSH-cXbRNi

Additionally I also had my Raspberry Pi flashed and had installed all the related dependencies and python libraries earlier only which costed me approx 1.3 hours. Related lapse link to it is here: https://lapse.hackclub.com/timelapse/aGtrj36hDN06

Total additional time: 3.3 hours (approximately)

If these counts, I request you to consider these since it took significant time in the process!!

### AI Usuage Declaration
No AI was used in building this whole project, aside from a single AI-generated image used for the YouTube video thumbnail.
