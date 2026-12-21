import math
import threading
import time

import behavior

import smbus2
from mpu6050 import mpu6050
from smbus2 import SMBus

# ----------------------------- INA226 Konfiguration ----------------------------------

BUS_NUM = 1
DEVICE_ADDR = 0x40
REG_CONFIG = 0x00
REG_SHUNTVOLTAGE = 0x01
REG_BUS_VOLTAGE = 0x02

SHUNT_OHMS = 0.002
VOLTAGE_CORRECTION = 0.998  # statt 0.975

# Spannungsgrenzen fuer 3S LiPo
VOLT_MAX = 12.60  # 100% (voll geladen)
VOLT_MIN = 10.50  # 0%   (nutzbares Minimum)

# Timer-Variablen fuer das Batterie-Intervall
last_battery_check = 0
BATTERY_CHECK_INTERVAL = 60  # 60 Sekunden = 1 Minute
i2c_bus = None

i2c_lock = threading.Lock()

# ------------------ BMP280 Konfiguration ---------------------

BMP280_ADDR = 0x76

# Timer-Variablen fuer Umwelt-Intervall
last_env_check = 0
ENV_CHECK_INTERVAL = 60  # 60 Sekunden


# ------------------ PCF8591 Konfiguration ---------------------

PCF8591_ADDR = 0x48
PCF8591_CHANNELS = [0x40, 0x41, 0x42, 0x43]  # AIN0, AIN1, AIN2, AIN3

# Zuordnung der Photosensoren am Panzer (bei Bedarf anpassen)
SUN_CHANNEL_FRONT = 0
SUN_CHANNEL_LEFT = 1
SUN_CHANNEL_RIGHT = 2
SUN_ACTIVE_LOW = False
SUN_MIN_SIGNAL = 15.0
SUN_ANGLE_OFFSET_DEG = 0.0
last_sun_direction_deg = None
last_sun_strength = 0.0

# Timer-Variablen fuer ADC-Intervall
last_adc_check = 0
ADC_CHECK_INTERVAL = 60  # 60 Sekunden


# ------------------ GY-521 (MPU6050) Konfiguration ---------------------

MPU6050_ADDR = 0x68
mpu_sensor = None  # Wird in setup() zugewiesen

last_imu_check = 0
IMU_CHECK_INTERVAL = 60  # 60 Sekunden


# ------------------------ Sensor-Funktionen ---------------------------

def get_i2c_bus():
    """Gibt den geteilten SMBus zurück oder öffnet ihn bei Bedarf."""
    global i2c_bus
    if i2c_bus is None:
        i2c_bus = smbus2.SMBus(BUS_NUM)
    return i2c_bus


def estimate_sun_direction(
    front: float,
    left: float,
    right: float,
    *,
    active_low: bool = False,
    min_signal: float = 15.0,
    front_deg: float = 0.0,
    right_deg: float = 120.0,
    left_deg: float = 240.0,
    angle_offset_deg: float = 0.0,
):
    """
    Berechnet die ungefähre Richtung der Lichtquelle (0..360°, im Uhrzeigersinn).
    Gibt (angle_deg, strength) zurück; angle_deg ist None, wenn es zu dunkel ist.
    """
    values = [front, left, right]
    if active_low:
        values = [max(0.0, 255.0 - v) for v in values]

    f_val, l_val, r_val = [max(0.0, float(v)) for v in values]

    baseline = min(f_val, l_val, r_val)
    f_net = max(0.0, f_val - baseline)
    l_net = max(0.0, l_val - baseline)
    r_net = max(0.0, r_val - baseline)

    total_net = f_net + l_net + r_net
    max_val = max(f_val, l_val, r_val)

    if max_val < min_signal or total_net <= 1e-6:
        return None, 0.0

    sensors = (
        (f_net, front_deg),
        (r_net, right_deg),
        (l_net, left_deg),
    )

    x = sum(w * math.sin(math.radians(deg)) for w, deg in sensors)
    y = sum(w * math.cos(math.radians(deg)) for w, deg in sensors)

    if math.hypot(x, y) <= 1e-6:
        return None, 0.0

    angle = (math.degrees(math.atan2(x, y)) + angle_offset_deg) % 360.0
    strength = min(1.0, total_net / (3.0 * 255.0))
    return round(angle, 1), round(strength, 3)


def read_register_16(bus, reg):
    raw = bus.read_i2c_block_data(DEVICE_ADDR, reg, 2)
    val = (raw[0] << 8) | raw[1]
    if val > 32767:
        val -= 65536
    return val


def check_battery():
    """Liest die Akkudaten aus und gibt sie im Terminal aus."""
    global last_battery_check

    current_time = time.time()
    if current_time - last_battery_check >= BATTERY_CHECK_INTERVAL:
        last_battery_check = current_time

        try:
            with i2c_lock:
                bus = get_i2c_bus()
                raw_v = read_register_16(bus, REG_BUS_VOLTAGE)
                raw_s = read_register_16(bus, REG_SHUNTVOLTAGE)

            voltage = (raw_v * 0.00125) * VOLTAGE_CORRECTION
            shunt_mV = raw_s * 0.0025
            current_A = (shunt_mV / 1000.0) / SHUNT_OHMS
            power_W = voltage * current_A

            rest_volt = max(0.0, voltage - VOLT_MIN)
            battery_pct = ((voltage - VOLT_MIN) / (VOLT_MAX - VOLT_MIN)) * 100
            battery_pct = max(0.0, min(100.0, battery_pct))

            print("\n--- [Batterie Status Check] ---")
            print(f"Spannung:   {voltage:.2f} V")
            print(f"Strom:      {current_A:.2f} A ({current_A * 1000:.0f} mA)")
            print(f"Leistung:   {power_W:.2f} W")
            print(f"Akku Stand: {battery_pct:.1f} %  (Noch {rest_volt:.2f} V bis 10.5V)")

            bar_length = 20
            filled = int(bar_length * battery_pct / 100)
            bar = "#" * filled + "-" * (bar_length - filled)
            print(f"Kapazitaet: [{bar}]")

            if battery_pct <= 10.0:
                print("[!] WARNUNG: Akku kritisch leer!")
            print("-" * 31 + "\n")

        except Exception as e:
            print(f"[!] Fehler beim Batterie-Auslesen: {e}")


def read_bmp280():
    """Liest Rohdaten aus dem BMP280 und rechnet Temperatur & Druck um."""
    with i2c_lock:
        bus = get_i2c_bus()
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


def check_environment():
    """Fuehrt bei Faelligkeit die Umweltdatenabfrage aus."""
    global last_env_check

    current_time = time.time()
    if current_time - last_env_check >= ENV_CHECK_INTERVAL:
        last_env_check = current_time
    try:
          temp, pressure = read_bmp280()
          behavior.set_environment_sample(temp, pressure)
          print("--- [Umwelt Sensor Check] ---")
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
    """Liest alle Analogeingaenge des PCF8591 in Intervallen aus und schätzt die Sonnenrichtung."""
    global last_adc_check, last_sun_direction_deg, last_sun_strength

    current_time = time.time()
    if current_time - last_adc_check >= ADC_CHECK_INTERVAL:
        last_adc_check = current_time
        try:
            with i2c_lock:
                bus = get_i2c_bus()
                ain0 = read_pcf8591_channel(bus, PCF8591_CHANNELS[0])
                ain1 = read_pcf8591_channel(bus, PCF8591_CHANNELS[1])
                ain2 = read_pcf8591_channel(bus, PCF8591_CHANNELS[2])

            channels = (ain0, ain1, ain2)
            sun_deg, sun_strength = estimate_sun_direction(
                front=channels[SUN_CHANNEL_FRONT],
                left=channels[SUN_CHANNEL_LEFT],
                right=channels[SUN_CHANNEL_RIGHT],
                active_low=SUN_ACTIVE_LOW,
                min_signal=SUN_MIN_SIGNAL,
                angle_offset_deg=SUN_ANGLE_OFFSET_DEG,
            )
            last_sun_direction_deg = sun_deg
            last_sun_strength = sun_strength

            print("--- [PCF8591 ADC Check] ---")
            print(f"AIN0: {ain0} | AIN1: {ain1} | AIN2: {ain2}")
            if sun_deg is None:
                print("Sonnenrichtung: nicht erkennbar (zu dunkel / ausgeglichen)")
            else:
                print(f"Sonnenrichtung: {sun_deg:.1f}° (Stärke: {sun_strength:.3f})")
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
                with i2c_lock:
                    accel = mpu_sensor.get_accel_data()
                    gyro = mpu_sensor.get_gyro_data()
                    temp = mpu_sensor.get_temp()

                behavior.record_imu_sample(accel, gyro)

                print("--- [GY-521 MPU-6050 Check] ---")
                print(f"Beschleunigung (m/s2): X={accel['x']:.2f} | Y={accel['y']:.2f} | Z={accel['z']:.2f}")
                print(f"Gyroskop (deg/s):     X={gyro['x']:.2f} | Y={gyro['y']:.2f} | Z={gyro['z']:.2f}")
                print(f"Sensor-Temperatur:    {temp:.2f} C")
                print("-" * 31 + "\n")
            except Exception as e:
                print(f"[!] Fehler beim GY-521-Auslesen: {e}")
        else:
            print("[!] MPU-6050 nicht initialisiert.")              
              