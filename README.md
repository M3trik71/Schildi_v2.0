# Schildi_v2.0
![Projektübersicht](finish.jpg)

This Python project is a newer android-robotic-pet from one of my earlier Projects called "Schildi_v1.0". The Base is a "Hiwonder SpiderPi Standard", equipped with clever sensors, it continuously scans its surroundings, processes data in real-time, and reacts completely autonomously with appropriate actions.

![Projektübersicht](image2.jpg)

----------------------------------------------------------

# Topside

Here are the following Components for the Topside:

- 3x LDR Photo Sensor
- 1x HW-SR06 Ultrasonic Distance Sensor
- 1x 9g Servo
- 1x 1W left/right Speaker
  
----------------------------------------------------------

# Upperside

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

![Projektübersicht](image3.jpg)

And the Wireing-Diagram for the Upperside:

![Projektübersicht](image7.jpg)

----------------------------------------------------------

# Underside

Here are the following Components for the Underside:

![Projektübersicht](image5.jpg)

- 1x Red Power 10000mAh 3S1P 11.1V 35c/70c Battery 
- 1x Main Switch
- 1x F5AL230V Fuse
- 1x INA226 Spannungs Strom Modul
- 1x Free Positiv Cable
- 1x Free Negative Cable

And the Wireing-Diagram for the Underside:

![Projektübersicht](image11.jpg)

----------------------------------------------------------

# Frontside

Here are the following Components for the Frontside:

![Projektübersicht](image4.jpg)

- 1x HBVCAM-V2101 HD Wide Angle Camera 
- 2x AZDelivery 0,96 Zoll OLED Display I2C - SSD1306 Modul
- 1x OLED Display SH1106 Modul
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

For wireless charging:
- 24V 3A Kabelloses Ladegerät, PCBA Leiterplatten für Ladegerät
  PCBA Spulen Sendermodul und Empfängermodul


----------------------------------------------------------

