# Schildi_v2.0
![Projektübersicht](finish.jpg)

This Python project is a newer android-robotic-pet from one of my earlier Projects called "Schildi_v1.0". 

The android robot utilizes a hybrid learning and reasoning system, consisting of a classic AI LLM (Large Language Model) combined with an advanced AGI (Artificial General Intelligence) component.

The Base is a "Hiwonder SpiderPi Standard", equipped with clever sensors, it continuously scans its surroundings, processes data in real-time, and reacts completely autonomously with appropriate actions.

Short-term memory / Environmental map (local & deterministic): The android robot tracks ambient light (last_sun_direction_deg), temperature and atmospheric pressure (via BMP280), physical disturbances such as shaking or tilting (via MPU6050), and battery status (via INA226).

Long-term habits / Weighted learning (lightweight AI layer): A compact model—such as a contextual bandit, a Q-table with a limited state space, or a simple JSON-based memory—learns which actions yield positive outcomes in specific states. For example: "If there is strong light from the left (240°/270°) and the battery is full, look around or turn toward the light"; "If shaken, crouch down or remain alert"; "If the battery is low, stay still."

This "consciousness" is implemented within the `behavior.py` module and addresses three key areas:

1. State condensation: Defining states (e.g., light sector, motion/rest status, battery health, "mood")—kept sufficiently simple to ensure the robot can effectively learn without being overwhelmed by irrelevant noise.

2. Deriving rewards from sensor data:
- Curiosity reward: Triggered when a new light angle or a change in the environment is detected.
- Comfort reward: Granted when the robot is in a stable position (no falls or violent shaking) and the battery level is within a safe range.
- Cost/Penalty: excessive movement when the battery is low, or getting stuck in a repetitive loop.

3. Persistence (memory.json): After a few days, you will notice differences in the intelligence of the android robot.

Safety guardrails (prioritized over AI logic): Battery warnings, servo movement limits, cooldown periods, and "halt" commands always take precedence.

![Projektübersicht](image2.jpg)

----------------------------------------------------------

# Topside

Here are the following Components for the Topside:

- 3x LDR Photo Sensor
- 1x HW-SR06 Ultrasonic Distance Sensor
- 1x 9g Servo
- 1x 1W left/right Speaker
    
----------------------------------------------------------
# Middleside

![Projektübersicht](image14.jpg)

Here are the following Components for the Middleside:

- 1x 10000mAh 11.1V 3S1P 35C/70C Lipo Battery
- 1x 1W Speaker Connectors
- 3x SDA / SCL / GND / VCC Connectors
- 9g Servo Connector

  
----------------------------------------------------------

# Bottomside

![Projektübersicht](image13.jpg)

Here are the following Components for the Upperside:

- 1x Raspberry Pi 5 4GB
- 1x Raspberry Pi 5 Expansion Board Model B
- 1x USB Soundmodul
- 1x USB HBVCAM-V2101 HD Wide Angle Camera
- 1x USB Free Cable
- 1x I2C Gravity HUB v1.0
- 1x PCF8591 AD/DA Konverter Modul
- 1x BME280   Temperatur, Luftdruck, Luftfeuchtigkeit
- 1x GY-521 3-Achsen Gyroskop Sensor Beschleunigungssensor

And the Wireing-Diagram for the Bottomside:

![Projektübersicht](image7.jpg)

----------------------------------------------------------

# Underside

![Projektübersicht](image12.jpeg)

Here are the following Components for the Underside:

- 1x Main Switch
- 1x F20AL230V Fuse
- 1x INA226 Spannungs Strom Modul
- 1x 3S Active Balancer
- 1x Ideal Diode Modul, 50A Solar Rückstromschutz MOSFET 9-70V
- 1x XL4015 CC/CV Charging Modul
- 1x Spannungswarner / MCU
- 1x Free Positiv Cable
- 1x Free Negative Cable
  
And the Wireing-Diagram for the Underside:

![Projektübersicht](image11.jpg)

----------------------------------------------------------

# Frontside

![Projektübersicht](image4.jpg)

Here are the following Components for the Frontside:

- 1x HBVCAM-V2101 HD Wide Angle Camera 
- 2x AZDelivery 0,96 Zoll OLED Display I2C - SSD1306 Modul
- 1x Servo Port


----------------------------------------------------------

# Ultrasonic-Sonar-Modul
Here is a look at the HW-SR06 Ultrasonic-Sonar-Modul, who is under the front turtle shell:

![Projektübersicht](image8.jpg)

That Ultrasonic-Sonar-Modul can swing in a range of motion with +55° and -55° Degree

![Projektübersicht](image10.jpeg)

It is also still possible to Visualize of the Sonar:

![Projektübersicht](image9.jpg)


----------------------------------------------------------

# Solar-Track-Modul
![Projektübersicht](pcf8591sensor.jpg)
Mounted on the turtle shell are three LDR light sensors, arranged in a triangle. 
These sensors are connected to a PCF8591 AD/DA converter module to measure light intensity. Based on these three values, 
the precise direction and intensity of the sunlight are determined.

- PCF8591 AD/DA Konverter Modul  
- 3x LDR Photo Sensor
- 3x 10K Resistor

----------------------------------------------------------
# Power Consumption

A Power consumption chart for the individual components:

- 1x Raspberry 5 8GB 											+ 2.000 mAh
- 1x Raspberry Pi Expansion Board Model B 						+ 20 mAh
- 1x USB Soundmodul Waveshare 									+ 60 mAh
- 2x 8Ω 5W Speaker												+ 1.300 mAh
- 1x INA226 Voltage-to-Current Module							+ 1 mAh
- 1x USB HBVCAM-V2101 HD Wide Angle Camera						+ 150 mAh
- 1x PCF8591 AD/DA Konverter Modul  							+ 5 mAh
- 1x BME280 Temperature, air pressure, humidity Modul			+ 1 mAh
- 1x GY-521 3-axis gyroscope sensor, accelerometer Modul		+ 6 mAh
- 2x OLED-Display 1,3 Zoll, 128 x 64 Pixel, SPI - SH1106 Modul	+ 50 mAh
- 1x HW-SR06 Ultrasonic-Sonar-Modul								+ 15 mAh
																= 3.608 mAh

- 16x LX-224HV High Power Servos								+ 35.200 mAh (2.200 mAh [full Movement] x 16 Servos)
  																= 38.808mAh

approx. 2 hours 10 minutes (130 minutes) with full Movements,
or up to 6h with moderate/no Movements.
  
----------------------------------------------------------

# Weight 

- 1x 10000mAh 11.1V 3S1P 35C/70C Lipo Battery						660g
- 1x Raspberry 5 8GB 											     50g
- 1x Raspberry Pi Expansion Board Model B 						     30g
- 1x USB Soundmodul Waveshare 									     14g
- 2x 8Ω 5W Speaker												     35g
- 1x INA226 Voltage-to-Current Module							      7g
- 1x USB HBVCAM-V2101 HD Wide Angle Camera						     19g
- 1x PCF8591 AD/DA Konverter Modul  							      3g
- 1x BME280 Temperature, air pressure, humidity Modul			      2g
- 1x GY-521 3-axis gyroscope sensor, accelerometer Modul			  3g
- 2x OLED-Display 1,3 Zoll, 128 x 64 Pixel, SPI - SH1106 Modul	     24g
- 1x HW-SR06 Ultrasonic-Sonar-Modul								     10g
- 1x 3S Active Balancer												 70g
- 1x Ideal Diode Modul, 50A Solar Rückstromschutz MOSFET 9-70V		 39g
- 1x XL4015 CC/CV Charging Modul									 50g
- 1x Spannungswarner / MCU											  9g
- 3x LDR Photo Sensor												  3g
- 1x JZK-Wippschalter / Mainswitch									 17g
- 1x F20AL230V Inline-Fuseholder with 20A Fuse						  9g
- 1x I2C Gravity HUB v1.0											 17g
- 2x 9MG Servos  													 18g
- 16x LX-224HV High Power Servos (62g/each)							992g

		                                                        = 2.081g
- Cables, Frames and each other stuff								969g

Total:															= 3.050g

# Lift-Power

- LX-224HV High Power Servos with a 13,5cm Lever arm	   max:   1,48KG
- LX-224HV High Power Servos with a 6cm Lever arm		   max:	  3,33KG


----------------------------------------------------------

# Project Informations

The following are individual descriptions of the various components::

Raspberry Pi 5 4GB

![Projektübersicht](Raspberry-Pi-5-Specification.jpg)

Ports:
- 1x 40-Pin GPIO-Leiste
- 2x Micro-HDMI
- 1× USB-C (Stromversorgung)
- 2× USB 3.0 (blau)
- 2× USB 2.0
	- HD Wide Angle Camera HBVCAM-V2101 V11
- 1x Gigabit Ethernet (RJ45)
- 1x Fan Connector
- 1x PCIe Connector
- 1x ON/OFF Button
- 1x RTC Connector
- 1x UART Connector
- 2x MIPI DSI/CSI Connector
- 1x PoE+ HAT Connector
- 1x microSD-Karten-Slot


----------------------------------------------------------

Raspberry Pi 5 Expansion Board Model B

![Projektübersicht](Expansion_Board_Model_B.png)

Internal:
- Cortex-M3 32-bit high-performance Arm chip
- 3-axis accelerator/ 3-axis gyroscope


Ports:

- 1x Fan Port
- 4x lane IIC Port
	- INA226 Spannungs Strom Modul über IIC-Leistungsüberwachung
	- Yahboom AI Voice Interaction Module
	- PCF8591 AD/DA Konverter Modul
		- 2x LED 
		- 1x Photoresistor LDR
		- 1x Thermistor: Zur Temperaturmessung.
 		- 1x Digital- und -Digital/Analog-Umsetzer mit vier Analogeingängen

- 2x lane GPIO Port
- 6x lane BUS Servo Port
- 2x lane PWM Servo Port
- 1x Buzzer
- 2x Function Key 
- 1x Power Port
- 1x DC Charging Port
  
----------------------------------------------------------

![Projektübersicht](pcf8591.jpg)

- PCF8591 AD/DA Konverter Modul  
- 3x LDR Photo Sensor
- 3x 10K Resistor
----------------------------------------------------------
16x LX-224HV High Power Servos

![Projektübersicht](LX-224HV-Servos.png)

- 20kg of lift force
- Serial Bus Servo
- High Voltage
- Compleat Metal Gear
- Aluminim Alloy Shell
- ID Identification, Bus Communication

----------------------------------------------------------

HBVCAM-V2101 HD Wide Angle Camera 

![Projektübersicht](HBVCAM-V2101-Camera.png)

- 640x480 Resulution
- 400mW 5V
- USB 2.0


----------------------------------------------------------

# What should the robot can do?

It should be able to walk in any Directions.
- Walks with 6-port Bus Servo LX-224HV-Servos 

It should be able to monitor its own battery.
- Voltage will monitor with a INA226 voltage/current module (I2C power monitoring)
  
It should be able to monitor its own Position in Room with x, y, z.
- Position will monitor with a GY-521 3-Achsen Gyroskop Sensor Beschleunigungssensor

It should be able to converse with People.
- Converse with People useing the USB Soundmodul Waveshare Modul.
  It has a intern Microfone and a 5W left/right Speaker.
  
It should be able to perceive its surroundings.
- He takes his surroundings with his HD Wide-Angle Camera (HBVCAM-V2101 V11) and a
  HW-SR06 Ultrasonic Distance Sensor.
  
It should be able to perceive the Sunlight and his Direction.
- 3x LDR Photo Sensor

It should be able to make Sounds or play Tones.
- It uses the USB Soundmodul Waveshare Modul for that.
  
It should be able to open his mouth, and also grasp and lift things with his mouth.
- It uses a 9g Servo for that.

  
----------------------------------------------------------

# Possible new Modules/Ideas?

For touch Feeling response:
- Grove Capacitive Touch Slide Sensor(CY8C4014LQI) - I2C Address 0x08 / 8

For Movement response between 3 to 5m:
- Soldered PIR-Bewegungssensor Breakout, AM312, ATTiny404, easyC / Qwiic - I2C Address 0x30-0x37 / 49-55

For wireless charging:
- 24V 3A Kabelloses Ladegerät, PCBA Leiterplatten für Ladegerät
  PCBA Spulen Sendermodul und Empfängermodul


----------------------------------------------------------

