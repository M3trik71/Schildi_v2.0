import time
import board
from adafruit_bme280 import basic as adafruit_bme280

# I2C-Verbindung aufbauen
i2c = board.I2C()

# Sensor initialisieren (Standard-Adresse ist 0x76)
# Falls ein Fehler kommt, auf 0x77 aendern: adafruit_bme280.Adafruit_BME280_I2C(i2c, address=0x77)
try:
    bme280 = adafruit_bme280.Adafruit_BME280_I2C(i2c, address=0x76)
except Exception as e:
    print("Versuche Adresse 0x77...")
    bme280 = adafruit_bme280.Adafruit_BME280_I2C(i2c, address=0x77)

# Meeresspiegeldruck fuer die Hoehenberechnung (in hPa)
bme280.sea_level_pressure = 1013.25

print("Lese BME280 Sensorwerte aus... (Abbrechen mit Strg + C)\n")

try:
    while True:
        temp = bme280.temperature
        humidity = bme280.relative_humidity
        pressure = bme280.pressure
        altitude = bme280.altitude

        print("--- BME280 Werte ---")
        print("Temperatur: " + str(round(temp, 2)) + " C")
        print("Luftfeuchtigkeit: " + str(round(humidity, 2)) + " %")
        print("Luftdruck: " + str(round(pressure, 2)) + " hPa")
        print("Geschaetzte Hoehe: " + str(round(altitude, 2)) + " m\n")

        time.sleep(1)

except KeyboardInterrupt:
    print("\nProgramm beendet.")