import serial
import time

ser = serial.Serial(
    "/dev/serial0",
    baudrate=9600,
    timeout=1
)

def send_voice(cmd):
    # UART frame
    data = [
        0xAA,      # header
        0x55,      # header
        0x01,      # length
        cmd,       # voice id
    ]

    checksum = sum(data) & 0xFF
    data.append(checksum)

    ser.write(bytes(data))
    time.sleep(0.5)


# Test: "THIS IS RED"
send_voice(0x3D)

time.sleep(3)

ser.close()