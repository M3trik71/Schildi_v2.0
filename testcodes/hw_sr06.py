import time
import smbus2

BUS_ID = 1
ADDR = 0x77
DIST_REG = 0x00

RECHTE_LED_REGS = (0x03, 0x04, 0x05)
LINKE_LED_REGS = (0x06, 0x07, 0x08)

SCALE_PER_CM = 8.8
OFFSET_CM = -3.8


def clamp_rgb(r: int, g: int, b: int) -> tuple[int, int, int]:
  return (
      max(0, min(255, int(r))),
      max(0, min(255, int(g))),
      max(0, min(255, int(b))),
  )


def set_rechte_led(bus: smbus2.SMBus, r: int, g: int, b: int) -> None:
  r, g, b = clamp_rgb(r, g, b)
  for reg, val in zip(RECHTE_LED_REGS, (r, g, b)):
    bus.write_byte_data(ADDR, reg, val)


def set_linke_led(bus: smbus2.SMBus, r: int, g: int, b: int) -> None:
  r, g, b = clamp_rgb(r, g, b)
  for reg, val in zip(LINKE_LED_REGS, (r, g, b)):
    bus.write_byte_data(ADDR, reg, val)


def set_beide_leds(bus: smbus2.SMBus, r: int, g: int, b: int) -> None:
  set_rechte_led(bus, r, g, b)
  set_linke_led(bus, r, g, b)


def read_distance_cm(bus: smbus2.SMBus) -> tuple[float | None, int]:
  val = bus.read_byte_data(ADDR, DIST_REG)
  # Sehr kleine Rohwerte deuten oft auf kein klares Echo / außerhalb Bereich hin
  if val < 20:
    return None, val
  dist_cm = max(0.0, (val / SCALE_PER_CM) + OFFSET_CM)
  return dist_cm, val


def main() -> None:
  print(
      f"Starte Distanzmessung an 0x{ADDR:02x} (Reg 0x{DIST_REG:02x})... Beenden"
      " mit Strg+C."
  )
  with smbus2.SMBus(BUS_ID) as bus:
    try:
      set_beide_leds(bus, 0, 0, 0)
      while True:
        dist_cm, raw_val = read_distance_cm(bus)
        if dist_cm is None:
          print(
              f"Rohwert: {raw_val:3d} | Kein klares Echo / außerhalb Bereich",
              flush=True,
          )
        else:
          print(
              f"Rohwert: {raw_val:3d} | Abstand: {dist_cm:5.1f} cm", flush=True
          )

        # Hier kannst du später je nach Abstand oder Zustand die LEDs schalten, z. B.:
        # set_rechte_led(bus, 255, 0, 0)
        # set_linke_led(bus, 0, 255, 0)

        time.sleep(0.25)
    except KeyboardInterrupt:
      try:
        set_beide_leds(bus, 0, 0, 0)
      except OSError:
        pass
      print("\nBeendet.")


if __name__ == "__main__":
  main()