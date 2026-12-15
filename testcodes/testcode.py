import time
import ros_robot_controller_sdk as rrc

# Board initialisieren
board = rrc.Board(device="/dev/ttyAMA0", baudrate=1000000)

# ------------------------------ Servo-Grenzen & Kalibrierung -------------------
# Format pro Bein:
#   "horiz":  (servo_id, min_val, home_val, max_val, fwd_dir)
#   "beuger": (servo_id, min_val, home_val, max_val, lift_dir)
#   "finger": (servo_id, min_val, home_val, max_val, open_dir)
#
# Hinweis zu fwd_dir:
#   +1 = höherer Servo-Wert schwenkt nach vorne (Richtung Kopf)
#   -1 = niedrigerer Servo-Wert schwenkt nach vorne (Richtung Kopf)

LEG_SERVOS = {
    "HL": {  # Bein hinten links
        "horiz":  (10, 250, 500, 650, -1),
        "beuger": (11, 200, 500, 650,  1),
        "finger": (12, 490, 740, 740, -1),
    },
    "HR": {  # Bein hinten rechts
        "horiz":  (1,  350, 500, 750,  1),
        "beuger": (3,  200, 290, 650, -1),
        "finger": (2,  250, 250, 500,  1),
    },
    "VR": {  # Bein vorne rechts
        "horiz":  (16, 150, 500, 600,  1),
        "beuger": (17, 400, 500, 800, -1),
        "finger": (18, 225, 225, 475,  1),
    },
    "VL": {  # Bein vorne links
        "horiz":  (8,  350, 500, 800, -1),
        "beuger": (14, 150, 500, 650,  1),
        "finger": (15, 250, 500, 500, -1),
    },
}

GAIT_ORDER = ["HR", "VR", "HL", "VL"]


def _clamp(val, min_val, max_val):
    """Begrenzt einen Servo-Wert sicher auf [min_val, max_val]."""
    return int(round(max(min_val, min(max_val, val))))


def _send_all_legs(board, duration, leg_positions):
    """Sendet die Zielpositionen aller 4 Beine über den Bus."""
    for leg in ["HL", "HR", "VR", "VL"]:
        h_id, b_id, f_id = (
            LEG_SERVOS[leg]["horiz"][0],
            LEG_SERVOS[leg]["beuger"][0],
            LEG_SERVOS[leg]["finger"][0],
        )
        h_pos, b_pos, f_pos = leg_positions[leg]
        board.bus_servo_set_position(duration, [[h_id, h_pos], [b_id, b_pos], [f_id, f_pos]])


# ------------------------------ Definitions ------------------------------------

def set_robot_home_position(board, duration=1.2):
    """Bringt alle 4 Beine in die kalibrierte Ausgangsposition (Stromsparmodus)."""
    print("[Movement] Fahre in Ausgangsposition...")
    board.bus_servo_set_position(duration, [[10, 500], [11, 500], [12, 740]])  # hinten links
    board.bus_servo_set_position(duration, [[1,  500], [3,  290], [2,  250]])  # hinten rechts
    board.bus_servo_set_position(duration, [[16, 500], [17, 500], [18, 225]])  # vorne rechts
    board.bus_servo_set_position(duration, [[8,  500], [14, 500], [15, 500]])  # vorne links
    time.sleep(duration)


def crawl_gait_forward(board, steps=4, step_duration=0.35, stride=110, lift=65, finger_open=55):
    """
    Führt einen vorwärts gerichteten Crawl Gait aus (Sequenz: HR -> VR -> HL -> VL).

    Parameter:
      steps:          Anzahl der Einzelschritte (4 = ein kompletter Zyklus aller 4 Beine)
      step_duration:  Dauer pro Teilbewegung in Sekunden (kleiner = schneller)
      stride:         Schwenkweite des Horizontal-Servos aus der Mitte heraus (Servo-Einheiten)
      lift:           Anhebebewegung des Beuger-Servos beim Schritt
      finger_open:    Zusätzliche Öffnungs-/Ausgleichsbewegung des Finger-Servos
    """
    print(f"[Movement] Starte Crawl Gait vorwärts ({steps} Schritte)...")

    # Aktuelle Stance-Position jedes Beins (startet leicht nach hinten versetzt)
    # stride_state: -1.0 = hinten, +1.0 = vorne
    stride_state = {
        "HR": -0.6,
        "VR": -0.2,
        "HL":  0.2,
        "VL":  0.6,
    }

    def calc_leg_targets(leg, s_norm, is_lifting=False):
        cfg = LEG_SERVOS[leg]

        # Horizontal
        _, h_min, h_home, h_max, h_dir = cfg["horiz"]
        h_val = _clamp(h_home + h_dir * s_norm * stride, h_min, h_max)

        # Beuger (heben beim Schritt)
        _, b_min, b_home, b_max, b_lift_dir = cfg["beuger"]
        b_lift_delta = b_lift_dir * lift if is_lifting else 0
        b_val = _clamp(b_home + b_lift_delta, b_min, b_max)

        # Finger
        _, f_min, f_home, f_max, f_open_dir = cfg["finger"]
        f_open_delta = f_open_dir * finger_open if is_lifting else 0
        f_val = _clamp(f_home + f_open_delta, f_min, f_max)

        return (h_val, b_val, f_val)

    # Initiale Stance-Haltung einnehmen
    init_targets = {leg: calc_leg_targets(leg, stride_state[leg], False) for leg in LEG_SERVOS}
    _send_all_legs(board, 0.8, init_targets)
    time.sleep(0.8)

    try:
        for step_idx in range(steps):
            swing_leg = GAIT_ORDER[step_idx % len(GAIT_ORDER)]
            print(f"[Crawl] Schritt {step_idx + 1}/{steps}: Hebe Bein {swing_leg}")

            # 1. Teilphase: Swing-Bein anheben und nach vorne (+1.0) schwenken,
            #    während die 3 Standbeine den Körper leicht nach hinten schieben (-0.25)
            swing_up_targets = {}
            for leg in LEG_SERVOS:
                if leg == swing_leg:
                    stride_state[leg] = 1.0
                    swing_up_targets[leg] = calc_leg_targets(leg, stride_state[leg], is_lifting=True)
                else:
                    stride_state[leg] = max(-1.0, stride_state[leg] - 0.25)
                    swing_up_targets[leg] = calc_leg_targets(leg, stride_state[leg], is_lifting=False)

            _send_all_legs(board, step_duration, swing_up_targets)
            time.sleep(step_duration)

            # 2. Teilphase: Swing-Bein wieder auf den Boden absetzen
            place_down_targets = dict(swing_up_targets)
            place_down_targets[swing_leg] = calc_leg_targets(swing_leg, stride_state[swing_leg], is_lifting=False)
            _send_all_legs(board, step_duration * 0.6, place_down_targets)
            time.sleep(step_duration * 0.6)

    finally:
        # Immer sauber in die stromsparende Ausgangsposition zurückkehren
        set_robot_home_position(board, duration=1.0)


def servo_routine(board):
    """Testet einzelne PWM-Servos nacheinander."""
    time.sleep(1.0)

    print("Test: NUR Servo 1 bewegen...")
    board.pwm_servo_set_position(1.0, [[1, 1500]])
    time.sleep(1.5)
    board.pwm_servo_set_position(1.0, [[1, 2500]])
    time.sleep(1.5)
    board.pwm_servo_set_position(1.0, [[1, 500]])
    time.sleep(1.5)
    board.pwm_servo_set_position(1.0, [[1, 1500]])
    time.sleep(1.5)

    print("Test: NUR Servo 2 bewegen...")
    board.pwm_servo_set_position(1.0, [[2, 1500]])
    time.sleep(1.5)
    board.pwm_servo_set_position(1.0, [[2, 2500]])
    time.sleep(1.5)
    board.pwm_servo_set_position(1.0, [[2, 500]])
    time.sleep(1.5)
    board.pwm_servo_set_position(1.0, [[2, 1500]])
    time.sleep(1.5)

    print("Servo-Test beendet!")


# ------------------------------ Ausführung -------------------------------------
if __name__ == "__main__":
    set_robot_home_position(board)
    time.sleep(0.5)
    crawl_gait_forward(board, steps=4, step_duration=0.35, stride=110, lift=65, finger_open=55)
    time.sleep(0.5)
    crawl_gait_forward(board, steps=4, step_duration=0.35, stride=110, lift=65, finger_open=55)
    time.sleep(0.5)
    crawl_gait_forward(board, steps=4, step_duration=0.35, stride=110, lift=65, finger_open=55)
    
    
    