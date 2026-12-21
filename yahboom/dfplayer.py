import serial
import time

ser = serial.Serial(
    "/dev/serial0",
    baudrate=9600,
    timeout=1
)

def send_cmd(cmd, param=0):
    checksum = 0xFFFF - (0xFF + 0x06 + cmd + 0x00 + (param >> 8) + (param & 0xFF)) + 1

    packet = bytes([
        0x7E,
        0xFF,
        0x06,
        cmd,
        0x00,
        (param >> 8) & 0xFF,
        param & 0xFF,
        (checksum >> 8) & 0xFF,
        checksum & 0xFF,
        0xEF
    ])

    ser.write(packet)

# Lautstärke 030
send_cmd(0x06, 20)
time.sleep(1)

# Spiele Titel 1
send_cmd(0x03, 1)

time.sleep(10)

ser.close()