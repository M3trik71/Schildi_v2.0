
import time
from smbus2 import SMBus

BUS = 1
ADDRESS = 0x76

def read_bmp280():
    with SMBus(BUS) as bus:
        # Kalibrierungsdaten lesen
        b1 = bus.read_i2c_block_data(ADDRESS, 0x88, 24)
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

        # Sensor konfigurieren (Normal Mode, Temp & Pressure Oversampling x1)
        bus.write_byte_data(ADDRESS, 0xF4, 0x27)
        bus.write_byte_data(ADDRESS, 0xF5, 0xA0)
        time.sleep(0.1)

        # Rohdaten lesen
        data = bus.read_i2c_block_data(ADDRESS, 0xF7, 6)
        adc_p = (data[0] << 12) | (data[1] << 4) | (data[2] >> 4)
        adc_t = (data[3] << 12) | (data[4] << 4) | (data[5] >> 4)

        # Temperatur berechnen
        var1 = (((adc_t >> 3) - (dig_T1 << 1)) * dig_T2) >> 11
        var2 = (((((adc_t >> 4) - dig_T1) * ((adc_t >> 4) - dig_T1)) >> 12) * dig_T3) >> 14
        t_fine = var1 + var2
        temperature = (t_fine * 5 + 128) >> 8
        temp_c = temperature / 100.0

        # Luftdruck berechnen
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

print("Lese BMP280 aus... (Abbrechen mit Strg + C)\n")

try:
    while True:
        temp, pressure = read_bmp280()
        print("Temperatur: " + str(round(temp, 2)) + " C")
        print("Luftdruck: " + str(round(pressure, 2)) + " hPa\n")
        time.sleep(1)

except KeyboardInterrupt:
    print("\nProgramm beendet.")
except Exception as e:
    print("Fehler: " + str(e))