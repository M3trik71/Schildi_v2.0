
'============================================'
'| Project: Schildi                         |'
'|                                          |'
'| This Phyton project is a robot pet,      |'
'| that can perceive its surroundings       |'
'| through many sensors and takes           |'
'| appropriate actions with it.             |'
'|                                          |'
'| Copyright: Daniel Rebholz                |'
'| License: Private Use Only                |'
'============================================'




# ------------ Adress Assignment -----------

# 8  - Grove Capacitive Touch Slide Sensor (CY8C4014LQI) (disconnected)

# 49-55 - Soldered PIR-Bewegungssensor Breakout, AM312, ATTiny404, easyC / Qwiic (disconnected)



# 3c - rechter SH1106 Display 0.7zoll (connected)

# 3d - linker SD1306 Display 0.7zoll (connected)

# 40 - INA226 Voltage Sensor (connected)

# 48 - PCF8591 8-Bit-Analog-zu-Digital Wandlermodul (ADC/DAC) (connected)

# 68 - GY-521 3-Achsen Gyroskop Sensor Beschleunigungssensor (connected)

# 76 - BME280   Temperatur, Luftdruck, Luftfeuchtigkeit (connected)

# ------------------------------------------ 



# Load libraries
import time
import smbus2
from smbus2 import SMBus
from mpu6050 import mpu6050

import cv2
import threading
import tkinter as tk
import os

os.environ.setdefault("AUDIODEV", "plughw:2,0")

import pygame

# extern Files
import movement
import eyes
import ros_robot_controller_sdk as rrc

from movement import standby_position, neck_movement, stand_up_movement

from luma.core.interface.serial import i2c
from luma.oled.device import ssd1306
from PIL import Image, ImageDraw, ImageFont

#from voice_vosk import close_voice_vosk, init_voice_vosk, mute_voice_temporarily, poll_voice_command


# Falls pygame genutzt wird, Ausgabe gezielt auf Card 2 lenken:
#os.environ.setdefault("AUDIODEV", "plughw:2,0")


# ------------------ Define Interface---------------------

board = rrc.Board(device="/dev/serial0", baudrate=1000000)


# ------------------ Define Tones ---------------------

tones = {
    "E3": 165,  "F3": 175,  "F#3": 185, "G3": 196,  "A3": 220,  "B3": 247,
    "C4": 262,  "D4": 294,  "E4": 330,  "F4": 349,  "F#4": 370, "G4": 392,
    "A4": 440,  "B4": 494,  "C5": 523,  "C#5": 554, "D5": 587,  "D#5": 622,
    "E5": 659,  "F5": 698,  "F#5": 740, "G5": 784,  "G#5": 830, "A5": 880,
    "A#5": 932, "B5": 988,  "C6": 1047, "C#6": 1109, "D6": 1175, "D#6": 1245,
    "E6": 1319, "F6": 1397, "F#6": 1480, "G6": 1568
}


# ------------------ Sound Library ---------------------

startsong = ["E5", "G5", "A5"]
waitingsong = ["E5","E5","E5","C6","E5","G5","G5","A5","G5","E5","C6","B5","A5"]
warnton_melodie = ["C6", "E6", "G6", "C6", "E6", "G6", "E6", "C6"]
party_melodie = ["C6", "C6", "D6", "E6", "E6", "D6", "C6", "B5", "C6", "D6", "E6", "C6", "E6", "G6"]

adventure_time_part1 = ["F#3", "G3", "A3"]
adventure_time_part2 = ["D4", "B3"]
adventure_time_part3 = ["D4", "E4", "F#4", "E4", "D4", "E4", "E4", "D4"]
adventure_time_part4 = ["D4", "E4", "F#4", "E4", "D4", "E4", "B3", "D4"]
adventure_time_part5 = ["B3", "A3", "A3", "D4", "D4", "F#3", "E3"]

happy_birthday_part1 = ["G4", "G4", "A4", "G4", "C5", "B4"]
happy_birthday_part2 = ["G4", "G4", "A4", "G4", "D5", "C5"]
happy_birthday_part3 = ["G4", "G4", "G5", "E5", "C5", "B4", "A4"]
happy_birthday_part4 = ["F5", "F5", "E5", "C5", "D5", "C5"]

STARTUP_MP3_PATH = "/home/schildi/Desktop/sounds/startup01.mp3"



# ----------------------------- Eyes Konfiguration ----------------------------------

SH1106_ADDR = 0x3C
eye_display = None
eye_images = {}

last_blink_time = 0
BLINK_INTERVAL = 5.0  # alle 5 Sekunden blinzeln



# ----------------------------- INA226 Konfiguration ----------------------------------

BUS_NUM = 1
DEVICE_ADDR = 0x40
REG_CONFIG = 0x00
REG_SHUNTVOLTAGE = 0x01
REG_BUS_VOLTAGE = 0x02

SHUNT_OHMS = 0.002
VOLTAGE_CORRECTION = 0.975

# Spannungsgrenzen fuer 3S LiPo
VOLT_MAX = 12.60  # 100% (voll geladen)
VOLT_MIN = 10.50  # 0%   (nutzbares Minimum)

# Timer-Variablen fuer das Batterie-Intervall
last_battery_check = 0
BATTERY_CHECK_INTERVAL = 60  # 60 Sekunden = 1 Minute
i2c_bus = None


# ------------------ BMP280 Konfiguration ---------------------

BMP280_ADDR = 0x76

# Timer-Variablen fuer Umwelt-Intervall
last_env_check = 0
ENV_CHECK_INTERVAL = 60  # 60 Sekunden


# ------------------ PCF8591 Konfiguration ---------------------

PCF8591_ADDR = 0x48
PCF8591_CHANNELS = [0x40, 0x41, 0x42, 0x43]  # AIN0, AIN1, AIN2, AIN3

# Timer-Variablen fuer ADC-Intervall
last_adc_check = 0
ADC_CHECK_INTERVAL = 60  # 60 Sekunden


# ------------------ GY-521 (MPU6050) Konfiguration ---------------------

MPU6050_ADDR = 0x68
mpu_sensor = None  # Wird in setup() zugewiesen

last_imu_check = 0
IMU_CHECK_INTERVAL = 60  # 60 Sekunden


# ------------------ Ultraschall / HW-SR06 Konfiguration ---------------------

US_ADDR = 0x77
US_DIST_REG = 0x00

RECHTE_LED_REGS = (0x03, 0x04, 0x05)
LINKE_LED_REGS = (0x06, 0x07, 0x08)

US_SCALE_PER_CM = 8.8
US_OFFSET_CM = -3.8
US_MIN_VALID_RAW = 20
US_MAX_RADAR_CM = 35.0

FARBE_AUS = (0, 0, 0)
LEDS_BEIM_SCAN_AUS = True

US_SERVO_ID = 1
US_MIN_ANGLE_DEG = -55.0
US_MAX_ANGLE_DEG = 55.0
US_MIN_PULSE = 1000
US_CENTER_PULSE = 1500
US_MAX_PULSE = 2200

US_STEP_DEG = 5.0
US_MOVE_DURATION_S = 0.18
US_SETTLE_DELAY_S = 0.12



# ------------------ Vosk-Code ---------------------


MIC_DEVICE = 0  # 0 = USB PnP Audio Device (hw:2,0)


# ------------------ Display Konfiguration ---------------------

OLED_ADDR = 0x3d
device = None

SH1106_ADDR = 0x3C
eye_display = None
eye_images = {}

SH1106_2_ADDR = 0x3D
eye2_display = None
eye2_images = {}


last_blink_time = 0
BLINK_INTERVAL = 5.0  # alle 5 Sekunden blinzeln


# ------------------------ Defines ---------------------------

def handle_voice_command(cmd):
  print(f"[Sprache] Befehl erkannt: {cmd}")
  # Kurz ignorieren, falls direkt danach eine Antwort/Sound abgespielt wird
  mute_voice_temporarily(0.6)

  if cmd == "ROBOT_STOP":
    # Bewegung/Aktion stoppen und Augenausdruck setzen
    pass
  elif cmd == "ROBOT_SLEEP":
    # Schlafmodus / Augen schließen
    pass
  elif cmd == "WAKE_UP":
    # Aufwecken / freundlicher Blick
    pass
  elif cmd == "TOGGLE_LIGHT":
    # Licht/LED umschalten
    pass
  elif cmd == "DISPLAY_POWER":
    # Status anzeigen
    pass


def _audio_callback(indata, frames, time_info, status):
  if status:
    print(f"[Audio] {status}")
  # Falls channels=2 nötig ist, ersten Kanal (Mono) extrahieren:
  # mono_bytes = bytes(np.frombuffer(indata, dtype=np.int16)[0::2].tobytes())
  _audio_queue.put(bytes(indata))


def play_mp3(file_path, blocking=True):
  """Spielt eine MP3-Datei über pygame.mixer ab."""
  if not os.path.isfile(file_path):
    print(f"[!] Sound-Datei nicht gefunden: {file_path}")
    return

  try:
    if not pygame.mixer.get_init():
      pygame.mixer.init()

    pygame.mixer.music.load(file_path)
    pygame.mixer.music.set_volume(1.0)
    pygame.mixer.music.play()

    if blocking:
      while pygame.mixer.music.get_busy():
        time.sleep(0.05)
  except Exception as e:
    print(f"[!] Fehler beim Abspielen von {file_path}: {e}")

def read_register_16(bus, reg):
    raw = bus.read_i2c_block_data(DEVICE_ADDR, reg, 2)
    val = (raw[0] << 8) | raw[1]
    if val > 32767:
        val -= 65536
    return val

def check_battery():
    """Liest die Akkudaten aus und gibt sie im Terminal aus."""
    global last_battery_check, i2c_bus
    
    current_time = time.time()
    if current_time - last_battery_check >= BATTERY_CHECK_INTERVAL:
        last_battery_check = current_time
        
        try:
            raw_v = read_register_16(i2c_bus, REG_BUS_VOLTAGE)
            voltage = (raw_v * 0.00125) * VOLTAGE_CORRECTION

            raw_s = read_register_16(i2c_bus, REG_SHUNTVOLTAGE)
            shunt_mV = raw_s * 0.0025
            current_A = (shunt_mV / 1000.0) / SHUNT_OHMS
            
            power_W = voltage * current_A

            rest_volt = max(0.0, voltage - VOLT_MIN)
            battery_pct = ((voltage - VOLT_MIN) / (VOLT_MAX - VOLT_MIN)) * 100
            battery_pct = max(0.0, min(100.0, battery_pct))

            print(f"\n--- [Batterie Status Check] ---")
            print(f"Spannung:   {voltage:.2f} V")
            print(f"Strom:      {current_A:.2f} A ({current_A * 1000:.0f} mA)")
            print(f"Leistung:   {power_W:.2f} W")
            print(f"Akku Stand: {battery_pct:.1f} %  (Noch {rest_volt:.2f} V bis 10.5V)")
            
            bar_length = 20
            filled = int(bar_length * battery_pct / 100)
            bar = '#' * filled + '-' * (bar_length - filled)
            print(f"Kapazitaet: [{bar}]")

            if battery_pct <= 10.0:
                print("[!] WARNUNG: Akku kritisch leer!")
            print("-" * 31 + "\n")

        except Exception as e:
            print(f"[!] Fehler beim Batterie-Auslesen: {e}")


def read_bmp280():
    """Liest Rohdaten aus dem BMP280 und rechnet Temperatur & Druck um."""
    with SMBus(BUS_NUM) as bus:
        b1 = bus.read_i2c_block_data(BMP280_ADDR, 0x88, 24)
        dig_T1 = b1[1] << 8 | b1[0]
        dig_T2 = b1[3] << 8 | b1[2]
        if dig_T2 > 32767:
            dig_T2 -= 65536
        dig_T3 = b1[5] << 8 | b1[4]
        if dig_T3 > 32767:
            dig_T3 -= 65536

        dig_P1 = b1[7] << 8 | b1[6]
        dig_P2 = b1[9] << 8 | b1[8]
        if dig_P2 > 32767:
            dig_P2 -= 65536
        dig_P3 = b1[11] << 8 | b1[10]
        if dig_P3 > 32767:
            dig_P3 -= 65536
        dig_P4 = b1[13] << 8 | b1[12]
        if dig_P4 > 32767:
            dig_P4 -= 65536
        dig_P5 = b1[15] << 8 | b1[14]
        if dig_P5 > 32767:
            dig_P5 -= 65536
        dig_P6 = b1[17] << 8 | b1[16]
        if dig_P6 > 32767:
            dig_P6 -= 65536
        dig_P7 = b1[19] << 8 | b1[18]
        if dig_P7 > 32767:
            dig_P7 -= 65536
        dig_P8 = b1[21] << 8 | b1[20]
        if dig_P8 > 32767:
            dig_P8 -= 65536
        dig_P9 = b1[23] << 8 | b1[22]
        if dig_P9 > 32767:
            dig_P9 -= 65536

        bus.write_byte_data(BMP280_ADDR, 0xF4, 0x27)
        bus.write_byte_data(BMP280_ADDR, 0xF5, 0xA0)
        time.sleep(0.05)

        data = bus.read_i2c_block_data(BMP280_ADDR, 0xF7, 6)
        adc_p = (data[0] << 12) | (data[1] << 4) | (data[2] >> 4)
        adc_t = (data[3] << 12) | (data[4] << 4) | (data[5] >> 4)

        var1 = (((adc_t >> 3) - (dig_T1 << 1)) * dig_T2) >> 11
        var2 = (((((adc_t >> 4) - dig_T1) * ((adc_t >> 4) - dig_T1)) >> 12) * dig_T3) >> 14
        t_fine = var1 + var2
        temperature = (t_fine * 5 + 128) >> 8
        temp_c = temperature / 100.0

        var1 = t_fine - 128000
        var2 = var1 * var1 * dig_P6
        var2 = var2 + ((var1 * dig_P5) << 17)
        var2 = var2 + (dig_P4 << 35)
        var1 = ((var1 * var1 * dig_P3) >> 8) + ((var1 * dig_P2) << 12)
        var1 = (((1 << 47) + var1)) * dig_P1 >> 33

        if var1 == 0:
            pressure_hpa = 0
        else:
            p = 1048576 - adc_p
            p = (((p << 31) - var2) * 3125) // var1
            var1 = (dig_P9 * (p >> 13) * (p >> 13)) >> 25
            var2 = (dig_P8 * p) >> 19
            p = ((p + var1 + var2) >> 8) + (dig_P7 << 4)
            pressure_hpa = (p / 256.0) / 100.0

        return temp_c, pressure_hpa


def check_blink():
  """Lässt beide Augen in loop() nach Ablauf von BLINK_INTERVAL blinzeln."""
  global last_blink_time, eye_display, eye_images, eye2_display, eye2_images

  current_time = time.time()
  if current_time - last_blink_time >= BLINK_INTERVAL:
    last_blink_time = current_time

    if eye_display is not None and eye_images:
      try:
        eyes.blink(
            eye_display,
            eye_images,
            open_idx=21,
            closed_idx=8,
            step_delay=0.03,
        )
      except Exception as e:
        print(f"[!] Blink-Fehler linkes Auge: {e}")

    if eye2_display is not None and eye2_images:
      try:
        eyes.blink(
            eye2_display,
            eye2_images,
            open_idx=21,
            closed_idx=8,
            step_delay=0.03,
        )
      except Exception as e:
        print(f"[!] Blink-Fehler rechtes Auge: {e}")

def check_environment():
    """Fuehrt bei Faelligkeit die Umweltdatenabfrage aus."""
    global last_env_check
    
    current_time = time.time()
    if current_time - last_env_check >= ENV_CHECK_INTERVAL:
        last_env_check = current_time
        try:
            temp, pressure = read_bmp280()
            print(f"--- [Umwelt Sensor Check] ---")
            print(f"Temperatur: {temp:.2f} C")
            print(f"Luftdruck:  {pressure:.2f} hPa")
            print("-" * 29 + "\n")
        except Exception as e:
            print(f"[!] Fehler beim BMP280-Auslesen: {e}")
            
def read_pcf8591_channel(bus, control_byte):
    """Liest einen einzelnen analogen Kanal des PCF8591 aus."""
    bus.write_byte(PCF8591_ADDR, control_byte)
    bus.read_byte(PCF8591_ADDR)  # Dummy Read verwerfen
    return bus.read_byte(PCF8591_ADDR)


def check_adc():
    """Liest alle Analogeingaenge des PCF8591 in Intervallen aus."""
    global last_adc_check
    
    current_time = time.time()
    if current_time - last_adc_check >= ADC_CHECK_INTERVAL:
        last_adc_check = current_time
        try:
            with SMBus(BUS_NUM) as bus:
                ain0 = read_pcf8591_channel(bus, PCF8591_CHANNELS[0])
                ain1 = read_pcf8591_channel(bus, PCF8591_CHANNELS[1])
                ain2 = read_pcf8591_channel(bus, PCF8591_CHANNELS[2])
                ain3 = read_pcf8591_channel(bus, PCF8591_CHANNELS[3])

                print(f"--- [PCF8591 ADC Check] ---")
                print(f"AIN0: {ain0} | AIN1: {ain1} | AIN2: {ain2} | AIN3: {ain3}")
                print("-" * 27 + "\n")
        except Exception as e:
            print(f"[!] Fehler beim PCF8591-Auslesen: {e}")


def check_imu():
    """Liest Bewegung und Temperatur vom GY-521 (MPU-6050) aus."""
    global last_imu_check, mpu_sensor
    
    current_time = time.time()
    if current_time - last_imu_check >= IMU_CHECK_INTERVAL:
        last_imu_check = current_time

        if mpu_sensor is not None:
            try:
                accel = mpu_sensor.get_accel_data()
                gyro = mpu_sensor.get_gyro_data()
                temp = mpu_sensor.get_temp()

                print(f"--- [GY-521 MPU-6050 Check] ---")
                print(f"Beschleunigung (m/s2): X={accel['x']:.2f} | Y={accel['y']:.2f} | Z={accel['z']:.2f}")
                print(f"Gyroskop (deg/s):     X={gyro['x']:.2f} | Y={gyro['y']:.2f} | Z={gyro['z']:.2f}")
                print(f"Sensor-Temperatur:    {temp:.2f} C")
                print("-" * 31 + "\n")
            except Exception as e:
                print(f"[!] Fehler beim GY-521-Auslesen: {e}")
        else:
            print("[!] MPU-6050 nicht initialisiert.")



def play_song(song_list, note_duration=0.15, pause_duration=0.05):
    for note in song_list:
        if note in tones:
            freq = tones[note]
            board.set_buzzer(freq, note_duration, pause_duration, 1)
            time.sleep(note_duration + pause_duration)

def update_display(text_line1, text_line2, text_line3):
    image = Image.new("1", (device.width, device.height))
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default()
    
    draw.rectangle((0, 0, device.width - 1, device.height - 1), outline=255, fill=0)
    draw.text((10, 8), text_line1, font=font, fill=255)
    draw.text((10, 24), text_line2, font=font, fill=255)
    draw.text((10, 40), text_line3, font=font, fill=255)
    
    device.display(image)


def setup():
    """Wird GENAU EINMAL beim Start ausgefuehrt."""
    global i2c_bus, mpu_sensor, last_battery_check, last_env_check, last_adc_check, last_imu_check
    global eye_display, eye_images, eye2_display, eye2_images
    print("=== Starte Schildi Initialisierung ===")
    time.sleep(1.0)
    
    
    # Ultraschall-LEDs ausschalten
    try:
      bus = i2c_bus if i2c_bus is not None else smbus2.SMBus(BUS_NUM)
      for reg in (0x03, 0x04, 0x05, 0x06, 0x07, 0x08):
       bus.write_byte_data(0x77, reg, 0)
      time.sleep(0.05)
      print("[Setup] Ultraschall-LEDs ausgeschaltet.")
    except Exception as e:
      print(f"[!] Fehler beim Ausschalten der Ultraschall-LEDs: {e}")
    
    
    # 1. INA226 I2C-Bus initialisieren
    try:
        i2c_bus = smbus2.SMBus(BUS_NUM)
        i2c_bus.write_i2c_block_data(DEVICE_ADDR, REG_CONFIG, [0x41, 0x27])
        print("[Setup] INA226 Batterie-Sensor erfolgreich gestartet.")
    except Exception as e:
        print(f"[!] Fehler bei INA226 Initialisierung: {e}")
    time.sleep(1.0)

    # 2. GY-521 (MPU6050) initialisieren
    try:
        # Zuweisung an die globale Variable
        mpu_sensor = mpu6050(MPU6050_ADDR)
        print("[Setup] GY-521 (MPU-6050) erfolgreich gestartet.")
    except Exception as e:
        mpu_sensor = None
        print(f"[!] Fehler bei GY-521 Initialisierung: {e}")
    time.sleep(1.0)
    
    # 3. PCF8591 initialisieren
    print("[Setup] PCF8591 erfolgreich gestartet.")
    time.sleep(1.0)

    # 4. bmp280 initialisieren
    print("[Setup] bmp280 erfolgreich gestartet.")
    time.sleep(1.0)

    # 5. Display mit Bootup-Meldung aktualisieren
    #update_display("Schildi Bot", "Raspberry Pi 5", "Status: Booting...")
    
    # 6. Augen (SH1106) einmalig in setup() platzieren
    try:
      eye_display = eyes.init_sh1106(port=1, address=0x3C, rotate=0)
      eye_images = eyes.load_eye_images(
          29, target_size=(eye_display.width, eye_display.height)
      )
      eyes.show_eye(eye_display, eye_images, 21)
      print("[Setup] Linkes Auge (0x3C) aktiv.")
    except Exception as e:
      eye_display = None
      eye_images = {}
      print(f"[!] Fehler beim linken Auge: {e}")

    # Rechtes Auge (0x3D)
    try:
      eye2_display = eyes.init_sh1106(port=1, address=0x3D, rotate=0)
      eye2_images = eyes.load_eye_images(
          29, target_size=(eye2_display.width, eye2_display.height)
      )
      eyes.show_eye(eye2_display, eye2_images, 21)
      print("[Setup] Rechtes Auge (0x3D) aktiv.")
    except Exception as e:
      eye2_display = None
      eye2_images = {}
      print(f"[!] Fehler beim rechten Auge: {e}")
    
    # 7. Startsound abspielen
    print("[Setup] Spiele Startsound...")
    play_mp3(STARTUP_MP3_PATH, blocking=True)
    time.sleep(1.0)
    
    # 8. Servos initialisieren / Grundstellung anfahren
    try:
      print("[Setup] Startbewegung Kopfbewegung...")
      movement.neck_movement(board)
      movement.standby_position(board, duration=1.0)   
      movement.stand_up_movement(board)
      movement.standby_position(board, duration=1.0)
      print("[Setup] Startbewegung abgeschlossen.")  
    except Exception as e:
      print(f"[!] Fehler bei der Startbewegung: {e}")
    

    # 9. Ersten Batterie- und Umwelt-Check direkt beim Setup ausfuehren
    print("")
    print("Erstdaten werden aufgelestet:")  
    last_battery_check = 0
    check_battery()
    
    last_env_check = 0
    check_environment()
    
    last_adc_check = 0
    check_adc()

    last_imu_check = 0
    check_imu()

    # 7. Status auf Bereit setzen
    print("=== Initialisierung abgeschlossen! ===")
    time.sleep(1.0)


def loop():
  """Wird nach dem Setup ENDLOS wiederholt (Hauptschleife)."""

  # 1. Sensoren und Batteriestand in Intervallen abfragen
  check_battery()
  check_environment()
  check_adc()
  check_imu()

  # 2. Augen in Intervallen blinzeln lassen
  check_blink()

  # 3. 





# ------------------ Main Programm ---------------------

if __name__ == "__main__":
    try:
        # Step 1: Einmalige Aufrufe vor der Schleife
        setup()
        
        # Step 2: Unendliche Hauptschleife
        print("Starte Hauptschleife...")
        while True:
            loop()
            time.sleep(0.01)  # Kleine Pause zur CPU-Entlastung
            
    except KeyboardInterrupt:
        # Reagiert auf Strg+C zum sicheren Beenden
        print("\nProgramm abgebrochen.")
    finally:
      try:
        close_voice_vosk()
      except Exception as e:
        print(f"[!] Fehler beim Schließen von Vosk: {e}")
      if i2c_bus:
        i2c_bus.close()
      if device is not None:
        device.clear()
      print("Hardware heruntergefahren.")







