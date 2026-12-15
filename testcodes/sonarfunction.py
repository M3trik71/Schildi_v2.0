import os

# Wayland/Qt-Hinweis unterdrücken, damit die Konsole/Shell sauber bleibt
os.environ.setdefault("QT_LOGGING_RULES", "qt.qpa.wayland=false")

import statistics
import time
import matplotlib.pyplot as plt
import numpy as np
import ros_robot_controller_sdk as rrc
import smbus2

# I2C / Sensor (HW-SR06)
BUS_ID = 1
ADDR = 0x77
DIST_REG = 0x00

RECHTE_LED_REGS = (0x03, 0x04, 0x05)
LINKE_LED_REGS = (0x06, 0x07, 0x08)

# Platzhalter-Kalibrierung (erst aktiv nutzen, wenn der Sensor zuverlässig abstandsabhängige Werte liefert)
SCALE_PER_CM = 8.8
OFFSET_CM = -3.8

# Rohwerte außerhalb des gültigen Bereichs oder am Anschlag (z. B. 239 / 255) verwerfen
MIN_VALID_RAW = 20
MAX_VALID_RAW = 235

MAX_RADAR_CM = 300.0
WARN_DANGER_CM = 50.0
WARN_CAUTION_CM = 100.0

FARBE_AUS = (0, 0, 0)

# Servo 1 auf Robot Controller Board
SERIAL_DEV = "/dev/serial0"
BAUDRATE = 1000000
SERVO_ID = 1

MIN_ANGLE_DEG = -55.0
MAX_ANGLE_DEG = 55.0
MIN_PULSE = 1000
CENTER_PULSE = 1500
MAX_PULSE = 2200

STEP_DEG = 5.0
MOVE_DURATION_S = 0.18
SETTLE_DELAY_S = 0.12


def angle_to_pulse(angle_deg: float) -> int:
  clamped = max(MIN_ANGLE_DEG, min(MAX_ANGLE_DEG, angle_deg))
  if clamped <= 0.0:
    ratio = (clamped - MIN_ANGLE_DEG) / (0.0 - MIN_ANGLE_DEG)
    pulse = MIN_PULSE + ratio * (CENTER_PULSE - MIN_PULSE)
  else:
    ratio = clamped / MAX_ANGLE_DEG
    pulse = CENTER_PULSE + ratio * (MAX_PULSE - CENTER_PULSE)
  return int(round(pulse))


def set_servo_angle(
    board: rrc.Board, angle_deg: float, duration_s: float = MOVE_DURATION_S
) -> int:
  pulse = angle_to_pulse(angle_deg)
  board.pwm_servo_set_position(duration_s, [[SERVO_ID, pulse]])
  return pulse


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


def set_beide_leds(bus: smbus2.SMBus, rgb: tuple[int, int, int]) -> None:
  r, g, b = rgb
  set_rechte_led(bus, r, g, b)
  set_linke_led(bus, r, g, b)


def read_distance_smoothed(
    bus: smbus2.SMBus, samples: int = 5, delay_s: float = 0.03
) -> tuple[float | None, int | None]:
  raw_samples: list[int] = []
  for _ in range(samples):
    val = bus.read_byte_data(ADDR, DIST_REG)
    if MIN_VALID_RAW <= val < MAX_VALID_RAW:
      raw_samples.append(val)
    time.sleep(delay_s)

  if len(raw_samples) < 3:
    return None, (raw_samples[0] if raw_samples else None)

  med_raw = int(statistics.median(raw_samples))
  dist_cm = max(0.0, (med_raw / SCALE_PER_CM) + OFFSET_CM)
  if dist_cm > MAX_RADAR_CM:
    return None, med_raw
  return dist_cm, med_raw


def build_scan_angles(step_deg: float) -> list[float]:
  angles: list[float] = []
  current = MIN_ANGLE_DEG
  while current <= MAX_ANGLE_DEG + 1e-6:
    angles.append(round(current, 1))
    current += step_deg
  if angles[-1] != MAX_ANGLE_DEG:
    angles.append(MAX_ANGLE_DEG)
  return angles


def init_radar_plot():
  plt.ion()
  fig = plt.figure(figsize=(7, 7), facecolor="#0b1318")
  ax = fig.add_subplot(111, polar=True, facecolor="#0f1f26")

  ax.set_theta_zero_location("N")
  ax.set_theta_direction(1)
  ax.set_thetamin(MIN_ANGLE_DEG)
  ax.set_thetamax(MAX_ANGLE_DEG)
  ax.set_rlim(0, MAX_RADAR_CM)
  ax.set_rticks([50, 100, 150, 200, 250, 300])
  ax.set_rlabel_position(0)

  ax.tick_params(colors="#8ad8b8", labelsize=9)
  ax.grid(color="#1f473d", linestyle="--", linewidth=0.8)
  ax.spines["polar"].set_color("#2e6f5e")
  ax.set_title(
      f"HW-SR06 Sonar-Radar ({MIN_ANGLE_DEG:.0f}° bis +{MAX_ANGLE_DEG:.0f}°, max. {MAX_RADAR_CM:.0f} cm)",
      color="#b8f5dc",
      pad=16,
      fontsize=12,
      fontweight="bold",
  )

  theta_arc = np.linspace(
      np.deg2rad(MIN_ANGLE_DEG), np.deg2rad(MAX_ANGLE_DEG), 100
  )
  ax.plot(
      theta_arc,
      np.full_like(theta_arc, WARN_DANGER_CM),
      color="#ff4d4d",
      lw=1.0,
      ls=":",
  )
  ax.plot(
      theta_arc,
      np.full_like(theta_arc, WARN_CAUTION_CM),
      color="#ffd23f",
      lw=1.0,
      ls=":",
  )

  (beam_line,) = ax.plot(
      [0, 0], [0, MAX_RADAR_CM], color="#39ff9c", lw=2.0, alpha=0.85
  )
  scatter = ax.scatter([], [], s=75, edgecolors="white", linewidths=0.8, zorder=5)
  info_text = ax.text(
      0.02,
      0.02,
      "Starte...",
      transform=ax.transAxes,
      color="#d8fff0",
      fontsize=10,
      bbox=dict(boxstyle="round,pad=0.35", facecolor="#0b1318", edgecolor="#2e6f5e"),
  )

  fig.canvas.draw()
  fig.canvas.flush_events()
  return fig, ax, beam_line, scatter, info_text


def update_radar_plot(
    fig,
    beam_line,
    scatter,
    info_text,
    current_angle_deg: float,
    scan_map: dict[float, float | None],
) -> None:
  beam_rad = np.deg2rad(current_angle_deg)
  beam_line.set_data([beam_rad, beam_rad], [0, MAX_RADAR_CM])

  thetas: list[float] = []
  radii: list[float] = []
  colors: list[str] = []

  for ang_deg, dist in scan_map.items():
    if dist is not None and dist <= MAX_RADAR_CM:
      thetas.append(np.deg2rad(ang_deg))
      radii.append(dist)
      if dist < WARN_DANGER_CM:
        colors.append("#ff3b30")
      elif dist <= WARN_CAUTION_CM:
        colors.append("#ffcc00")
      else:
        colors.append("#34c759")

  if thetas:
    scatter.set_offsets(np.column_stack([thetas, radii]))
    scatter.set_color(colors)
  else:
    scatter.set_offsets(np.empty((0, 2)))

  cur_dist = scan_map.get(current_angle_deg)
  dist_str = (
      f"{cur_dist:5.1f} cm"
      if cur_dist is not None
      else f"frei / >{MAX_RADAR_CM:.0f} cm"
  )
  info_text.set_text(f"Winkel: {current_angle_deg:+5.1f}° | Distanz: {dist_str}")

  fig.canvas.draw_idle()
  fig.canvas.flush_events()


def main() -> None:
  board = rrc.Board(device=SERIAL_DEV, baudrate=BAUDRATE)
  forward_angles = build_scan_angles(STEP_DEG)
  return_angles = list(reversed(forward_angles))
  scan_map: dict[float, float | None] = {ang: None for ang in forward_angles}

  fig, _, beam_line, scatter, info_text = init_radar_plot()

  with smbus2.SMBus(BUS_ID) as bus:
    try:
      set_beide_leds(bus, FARBE_AUS)
      set_servo_angle(board, 0.0, duration_s=0.5)
      time.sleep(0.5)

      sweep_num = 0
      while plt.fignum_exists(fig.number):
        sweep_num += 1
        sequence = forward_angles if sweep_num % 2 == 1 else return_angles

        for angle in sequence:
          if not plt.fignum_exists(fig.number):
            break

          set_servo_angle(board, angle)
          time.sleep(MOVE_DURATION_S + SETTLE_DELAY_S)

          dist_cm, _ = read_distance_smoothed(bus)
          scan_map[angle] = dist_cm
          update_radar_plot(
              fig, beam_line, scatter, info_text, angle, scan_map
          )

    except KeyboardInterrupt:
      pass
    finally:
      try:
        set_beide_leds(bus, FARBE_AUS)
        set_servo_angle(board, 0.0, duration_s=0.4)
      except OSError:
        pass
      plt.close("all")


if __name__ == "__main__":
  main()