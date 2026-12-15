from pathlib import Path
import time
from PIL import Image
from luma.core.interface.serial import i2c
from luma.oled.device import sh1106

EYES_DIR = Path("/home/schildi/Desktop/main/eyes")
SH1106_ADDR = 0x3C


def init_sh1106(port=1, address=SH1106_ADDR, rotate=0):
  """Initialisiert das SH1106-Display über I2C."""
  serial = i2c(port=port, address=address)
  return sh1106(serial, rotate=rotate)

def _read_non_comment_line(file_obj):
  """Liest die nächste Zeile und überspringt leere Zeilen sowie #-Kommentare."""
  while True:
    line = file_obj.readline()
    if not line:
      raise ValueError("Unerwartetes Dateiende im PBM-Header.")
    stripped = line.strip()
    if not stripped or stripped.startswith(b"#"):
      continue
    return stripped


def load_image(filename, target_size=None):
  """Lädt eine PBM-Datei (P4) als 1-Bit-PIL-Image ('1') und passt sie bei Bedarf an."""
  path = Path(filename)
  if not path.is_absolute():
    cleaned = str(path).lstrip("/")
    if cleaned.startswith("eyes/"):
      path = EYES_DIR.parent / cleaned
    else:
      path = EYES_DIR / cleaned

  with open(path, "rb") as f:
    magic = _read_non_comment_line(f)
    if magic != b"P4":
      raise ValueError(f"Erwartetes PBM-Format P4, erhalten: {magic!r}")

    dims_line = _read_non_comment_line(f)
    parts = dims_line.split()
    if len(parts) < 2:
      raise ValueError(f"Ungültige Breite/Höhe in PBM-Header: {dims_line!r}")

    width, height = int(parts[0]), int(parts[1])
    data = f.read()

  img = Image.frombytes("1", (width, height), data, decoder_name="raw")
  if target_size is not None and img.size != target_size:
    img = img.resize(target_size, Image.Resampling.NEAREST)
  return img


def load_eye_images(count=29, target_size=None):
  """Lädt image1.pbm bis image29.pbm in ein Dictionary (Schlüssel 1..count)."""
  images = {}
  for idx in range(1, count + 1):
    images[idx] = load_image(f"image{idx}.pbm", target_size=target_size)
  return images


def init_sh1106(port=1, address=SH1106_ADDR, rotate=0):
  """Initialisiert das SH1106-Display über I2C."""
  serial = i2c(port=port, address=address)
  return sh1106(serial, rotate=rotate)


def show_eye(device, images, index):
  """Zeigt ein einzelnes Augenbild (z. B. 8 = geschlossen, 21 = offen)."""
  if device is not None and index in images:
    device.display(images[index])


def blink(device, images, open_idx=21, closed_idx=8, step_delay=0.03):
  """Animiert ein Blinzeln zwischen open_idx und closed_idx."""
  if device is None or not images:
    return

  step = -1 if open_idx > closed_idx else 1
  for idx in range(open_idx, closed_idx + step, step):
    if idx in images:
      device.display(images[idx])
      time.sleep(step_delay)

  for idx in range(closed_idx, open_idx + (-step), -step):
    if idx in images:
      device.display(images[idx])
      time.sleep(step_delay)