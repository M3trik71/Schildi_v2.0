import time
from luma.core.interface.serial import i2c
from luma.oled.device import ssd1306
from PIL import Image, ImageDraw, ImageFont

# I2C-Schnittstelle auf Adresse 0x3c initialisieren
serial = i2c(port=1, address=0x3d)

# Device explizit als SSD1306 festlegen
device = ssd1306(serial, rotate=2)

print("SSD1306 Display wird angesteuert...")

# 1. Bild im Speicher anlegen (128x64 Pixel)
image = Image.new("1", (device.width, device.height))
draw = ImageDraw.Draw(image)

# 2. Schriftart laden
font = ImageFont.load_default()

# 3. Rahmen und Text zeichnen
# Rechteck am Aussenrand zeichnen
draw.rectangle((0, 0, device.width - 1, device.height - 1), outline=255, fill=0)

# Textzeilen setzen
draw.text((10, 8),  "SSD1306 Display", font=font, fill=255)
draw.text((10, 24), "Raspberry Pi 5",  font=font, fill=255)
draw.text((10, 40), "Status: OK",        font=font, fill=255)

# 4. Bild an Display senden
device.display(image)

print("Erfolgreich gesendet!")
time.sleep(5)

# Display am Ende leeren
device.clear()