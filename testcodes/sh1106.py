import time
from luma.core.interface.serial import i2c
from luma.core.render import canvas
from luma.oled.device import sh1106

serial = i2c(port=1, address=0x77)
device = sh1106(serial, width=128, height=64)

try:
    for i in range(1, 11):
        with canvas(device) as draw:
            draw.rectangle((0, 0, 127, 63), outline="white")
            draw.text((10, 18), "SH1106 an 0x3C", fill="white")
            draw.text((10, 36), f"Test: {i}", fill="white")
        time.sleep(1)
finally:
    device.cleanup()