import time
from smbus2 import SMBus

# I2C Bus 1 und Adresse 0x48
BUS_NUMBER = 1
ADDRESS = 0x48

# Register-Konfigurations-Bytes fuer die Eingaenge
# 0x40 = AIN0, 0x41 = AIN1, 0x42 = AIN2, 0x43 = AIN3
CHANNELS = [0x40, 0x41, 0x42, 0x43]

def read_analog(bus, control_byte):
    # Den Channel anfordern
    bus.write_byte(ADDRESS, control_byte)
    # Ein Dummy-Read ist beim PCF8591 noetig, um den alten Puffer-Wert zu verwerfen
    bus.read_byte(ADDRESS)
    # Den echten aktuellen Wert lesen (0 bis 255)
    return bus.read_byte(ADDRESS)

print("Lese PCF8591 Eingaenge aus... (Abbrechen mit Strg + C)\n")

try:
    with SMBus(BUS_NUMBER) as bus:
        while True:
            raw_ain0 = read_analog(bus, CHANNELS[0])
            raw_ain1 = read_analog(bus, CHANNELS[1])
            raw_ain2 = read_analog(bus, CHANNELS[2])
            raw_ain3 = read_analog(bus, CHANNELS[3])

            print("AIN0: " + str(raw_ain0) + " | AIN1: " + str(raw_ain1) + " | AIN2: " + str(raw_ain2) + " | AIN3: " + str(raw_ain3))
            
            time.sleep(0.5)

except KeyboardInterrupt:
    print("\nProgramm beendet.")
except Exception as e:
    print("Fehler beim Lesen: " + str(e))