import smbus2
import time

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

def read_register_16(bus, reg):
    raw = bus.read_i2c_block_data(DEVICE_ADDR, reg, 2)
    val = (raw[0] << 8) | raw[1]
    if val > 32767:
        val -= 65536
    return val

try:
    bus = smbus2.SMBus(BUS_NUM)
    bus.write_i2c_block_data(DEVICE_ADDR, REG_CONFIG, [0x41, 0x27])
    
    print("Starte Batterie-Monitoring...\n")

    while True:
        # 1. Spannung lesen & korrigieren
        raw_v = read_register_16(bus, REG_BUS_VOLTAGE)
        voltage = (raw_v * 0.00125) * VOLTAGE_CORRECTION

        # 2. Stromfluss
        raw_s = read_register_16(bus, REG_SHUNTVOLTAGE)
        shunt_mV = raw_s * 0.0025
        current_A = (shunt_mV / 1000.0) / SHUNT_OHMS
        
        # 3. Leistung
        power_W = voltage * current_A

        # 4. Rest-Volt & Akku-Prozent berechnen
        rest_volt = max(0.0, voltage - VOLT_MIN)
        
        battery_pct = ((voltage - VOLT_MIN) / (VOLT_MAX - VOLT_MIN)) * 100
        battery_pct = max(0.0, min(100.0, battery_pct))

        # Output im Terminal
        print(f"Spannung:   {voltage:.2f} V")
        print(f"Strom:      {current_A:.2f} A ({current_A * 1000:.0f} mA)")
        print(f"Leistung:   {power_W:.2f} W")
        print(f"Akku Stand: {battery_pct:.1f} %  (Noch {rest_volt:.2f} V bis 10.5V)")
        
        # Ladebalken mit Standard-Zeichen (sicher gegen Encoding-Fehler)
        bar_length = 20
        filled = int(bar_length * battery_pct / 100)
        bar = '#' * filled + '-' * (bar_length - filled)
        print(f"Kapazitaet: [{bar}]")

        # Warnung bei niedrigem Stand
        if battery_pct <= 10.0:
            print("[!] WARNUNG: Akku kritisch leer!")

        print("-" * 45)
        print("")
        time.sleep(1.0)

except Exception as e:
    print(f"Fehler beim Auslesen: {e}")