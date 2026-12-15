import time
from mpu6050 import mpu6050

# Initialisiert den Sensor auf Bus 1 mit Adresse 0x68
sensor = mpu6050(0x68)

print("Lese GY-521 Sensorwerte aus... (Abbrechen mit Strg + C)\n")

try:
    while True:
        # Daten abrufen
        accel_data = sensor.get_accel_data()
        gyro_data = sensor.get_gyro_data()
        temp = sensor.get_temp()

        # Werte formatiert ausgeben
        print("--- Beschleunigung (m/s2) ---")
        print("X: " + str(round(accel_data['x'], 2)) + " | Y: " + str(round(accel_data['y'], 2)) + " | Z: " + str(round(accel_data['z'], 2)))
        
        print("--- Gyroskop (deg/s) ---")
        print("X: " + str(round(gyro_data['x'], 2)) + " | Y: " + str(round(gyro_data['y'], 2)) + " | Z: " + str(round(gyro_data['z'], 2)))

        print("--- Temperatur: " + str(round(temp, 2)) + " C ---\n")

        time.sleep(0.5)

except KeyboardInterrupt:
    print("\nProgramm beendet.")