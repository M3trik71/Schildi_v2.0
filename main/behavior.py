import json
import math
import os
import random
import time

import audio
import eyes
import movement
import sensor


'========================================================='
'| Selbstlernendes/adaptives Verhaltensmodell            |'
'|                                                       |'
'| Auf Basis eines Zustand (State),                      |'
'| Belohnung (Reward)und Kosten/Strafe (Penalty)         |'
'| LLM-Systems.                                          |'
'|                                                       |'
'| Persistenz (memory.json): Memory Datei,               |'
'| die mit der Zeit immer intelligenter wird.            |'
'|                                                       |'
'========================================================='

# -----------------------------------------------------------------------

# So funktioniert die Reward-Logik in behavior.py

# Zustand (State): Verdichtet auf wenige Merkmale,
# damit Schildi nicht im Rauschen hängen bleibt: (licht_sektor, umwelt_aenderung,
# lage_ruhig, akku_ok).

# Neugier-Reward: Steigt, wenn sich last_sun_direction_deg in
# einen neuen Sektor geändert hat oder Temperatur/Luftdruck (BMP280) spürbar gewandert sind.

# Komfort-Reward: Steigt, wenn keine Erschütterung/Kippung (MPU6050) vorliegt und der Akku nicht kritisch ist.

# Kosten/Strafe: Zieht ab bei Bewegung unter niedrigem Akku, bei Wiederholung derselben Aktion (last_action == action)
# oder wenn nach einer Aktion Unruhe/Störung entsteht.

# Lernregel: Klassisches $\epsilon$-greedy mit Update $Q(s, a) \leftarrow Q(s, a) + \alpha \cdot (r - Q(s, a))$.


# ------------------ Behavior / Lern-Konfiguration -------------------------

MEMORY_PATH = "/home/schildi/Desktop/main/behavior_memory.json"

BEHAVIOR_CHECK_INTERVAL = 4.0
ACTION_COOLDOWN = 8.0
SHADOW_MODE = False  # True = nur loggen, was die KI wählen würde, ohne auszuführen

# Lernparameter (epsilon-greedy Q-Learning)
ALPHA = 0.25          # Lernrate
EPSILON = 0.25        # Explorationsrate (Zufall / Neugier)
EPSILON_MIN = 0.05
EPSILON_DECAY = 0.995

# Schwellwerte für Zustand & Belohnung
TEMP_DELTA_THRESHOLD = 0.4      # °C
PRESSURE_DELTA_THRESHOLD = 1.5  # hPa
ACCEL_SHAKE_THRESHOLD = 3.5     # m/s² Abweichung von ~9.81
LOW_BATTERY_PCT = 20.0
CRITICAL_BATTERY_PCT = 10.0

ACTIONS = ("idle", "look_around", "blink_twice", "chirp")

# Interner Zustand für Deltas & Historie
last_behavior_check = 0.0
last_action_time = 0.0
last_action = None
last_state = None
last_sun_sector = None
last_temp = None
last_pressure = None
last_battery_pct = None
last_gyro_mag = 0.0
last_accel_delta = 0.0
last_motion_alert = False

q_table = {}
step_count = 0


def _load_memory():
    global q_table, step_count, EPSILON
    if not os.path.isfile(MEMORY_PATH):
        return
    try:
        with open(MEMORY_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        q_table = data.get("q_table", {})
        step_count = int(data.get("step_count", 0))
        EPSILON = float(data.get("epsilon", EPSILON))
    except Exception as e:
        print(f"[!] Fehler beim Laden von {MEMORY_PATH}: {e}")


def _save_memory():
    try:
        os.makedirs(os.path.dirname(MEMORY_PATH), exist_ok=True)
        payload = {
            "step_count": step_count,
            "epsilon": EPSILON,
            "q_table": q_table,
        }
        tmp_path = MEMORY_PATH + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        os.replace(tmp_path, MEMORY_PATH)
    except Exception as e:
        print(f"[!] Fehler beim Speichern von {MEMORY_PATH}: {e}")


def _sun_sector(deg):
    if deg is None:
        return "dark"
    deg = deg % 360.0
    if deg < 60 or deg >= 300:
        return "front"
    if deg < 180:
        return "right"
    return "left"


def record_imu_sample(accel: dict, gyro: dict):
    """Kann optional aus sensor.py/main.py aufgerufen werden, um Erschütterungen zu merken."""
    global last_accel_delta, last_gyro_mag, last_motion_alert
    ax = float(accel.get("x", 0.0))
    ay = float(accel.get("y", 0.0))
    az = float(accel.get("z", 9.81))
    acc_mag = math.sqrt(ax * ax + ay * ay + az * az)
    last_accel_delta = abs(acc_mag - 9.81)

    gx = float(gyro.get("x", 0.0))
    gy = float(gyro.get("y", 0.0))
    gz = float(gyro.get("z", 0.0))
    last_gyro_mag = math.sqrt(gx * gx + gy * gy + gz * gz)

    if last_accel_delta > ACCEL_SHAKE_THRESHOLD or last_gyro_mag > 120.0:
        last_motion_alert = True


def _get_battery_pct():
    return last_battery_pct


def set_battery_pct(pct: float):
    """Optional von sensor.check_battery() aufrufbar, damit der Akku-Zustand aktuell ist."""
    global last_battery_pct
    last_battery_pct = max(0.0, min(100.0, float(pct)))


def set_environment_sample(temp_c: float, pressure_hpa: float):
    """Optional von sensor.check_environment() aufrufbar."""
    global last_temp, last_pressure
    last_temp = float(temp_c)
    last_pressure = float(pressure_hpa)


def _build_state():
    sector = _sun_sector(getattr(sensor, "last_sun_direction_deg", None))
    quiet = "quiet" if not last_motion_alert else "shaken"

    pct = _get_battery_pct()
    if pct is None:
        batt = "batt_unk"
    elif pct <= CRITICAL_BATTERY_PCT:
        batt = "batt_crit"
    elif pct <= LOW_BATTERY_PCT:
        batt = "batt_low"
    else:
        batt = "batt_ok"

    env_change = "env_same"
    if (
        last_temp is not None
        and last_pressure is not None
        and behavior_state.prev_temp is not None
        and behavior_state.prev_pressure is not None
    ):
      if (
          abs(last_temp - behavior_state.prev_temp) >= TEMP_DELTA_THRESHOLD
          or abs(last_pressure - behavior_state.prev_pressure)
          >= PRESSURE_DELTA_THRESHOLD
      ):
        env_change = "env_new"

    return f"{sector}|{quiet}|{batt}|{env_change}"


class _BehaviorState:
    prev_sun_sector = None
    prev_temp = None
    prev_pressure = None


behavior_state = _BehaviorState()


def _compute_reward(action: str, state: str):
    reward = 0.0

    # 1. Neugier-Reward: neuer Lichtwinkel oder neue Umgebungsänderung
    cur_sector = _sun_sector(getattr(sensor, "last_sun_direction_deg", None))
    if cur_sector != "dark" and cur_sector != behavior_state.prev_sun_sector:
        reward += 0.8
    if "env_new" in state:
        reward += 0.6

    # 2. Komfort-Reward: ruhige Lage & Akku nicht kritisch
    pct = _get_battery_pct()
    batt_ok = (pct is None) or (pct > CRITICAL_BATTERY_PCT)
    if not last_motion_alert and batt_ok:
        reward += 0.5
    if last_motion_alert:
        reward -= 1.0

    # 3. Kosten / Strafe: Bewegung bei schwachem Akku & Wiederholungsschleife
    is_moving = action in ("look_around", "chirp")
    if is_moving and pct is not None and pct <= LOW_BATTERY_PCT:
        reward -= 1.0
    if last_action is not None and action == last_action and action != "idle":
        reward -= 0.5

    return round(reward, 3)


def _choose_action(state: str) -> str:
    pct = _get_battery_pct()
    if pct is not None and pct <= CRITICAL_BATTERY_PCT:
        return "idle"

    q_table.setdefault(state, {a: 0.0 for a in ACTIONS})
    state_q = q_table[state]

    if random.random() < EPSILON:
        return random.choice(ACTIONS)

    best_val = max(state_q.values())
    best_actions = [a for a, v in state_q.items() if v == best_val]
    return random.choice(best_actions)


def _execute_action(action: str, board, eye_display=None, eye_images=None, eye2_display=None, eye2_images=None):
    if action == "idle":
        return
    if action == "look_around":
        movement.look_left_and_right(board)
        movement.standby_position(board, duration=0.8)
    elif action == "blink_twice":
        for _ in range(2):
            if eye_display is not None and eye_images:
                eyes.blink(eye_display, eye_images, eyes.OPEN_EYE_IDX, eyes.CLOSED_EYE_IDX, eyes.BLINK_STEP_DELAY)
            if eye2_display is not None and eye2_images:
                eyes.blink(eye2_display, eye2_images, eyes.OPEN_EYE_IDX, eyes.CLOSED_EYE_IDX, eyes.BLINK_STEP_DELAY)
    elif action == "chirp":
        audio.play_song(board, audio.startsong, note_duration=0.12, pause_duration=0.04)


def init_behavior():
    """Lädt das gespeicherte Gedächtnis beim Start."""
    _load_memory()
    print(f"[Behavior] Geladen ({len(q_table)} Zustände, epsilon={EPSILON:.3f}, Schritte={step_count}).")


def update(board, eye_display=None, eye_images=None, eye2_display=None, eye2_images=None):
    """Wird in loop() aufgerufen: lernt aus dem letzten Schritt und wählt die nächste Aktion."""
    global last_behavior_check, last_action_time, last_action, last_state
    global last_motion_alert, step_count, EPSILON

    now = time.time()
    if (now - last_behavior_check) < BEHAVIOR_CHECK_INTERVAL:
        return
    last_behavior_check = now

    # Keywords haben immer Vorrang
    if not audio.keyword_queue.empty():
        kw = audio.keyword_queue.get_nowait()
        audio.handle_keyword(kw)
        last_action_time = now
        if kw == "scan":
            _execute_action("look_around", board, eye_display, eye_images, eye2_display, eye2_images)
        return

    current_state = _build_state()

    # Vorherige Aktion anhand des neuen Sensorzustands bewerten & lernen
    if last_state is not None and last_action is not None:
        reward = _compute_reward(last_action, current_state)
        q_table.setdefault(last_state, {a: 0.0 for a in ACTIONS})
        old_q = q_table[last_state].get(last_action, 0.0)
        q_table[last_state][last_action] = round(old_q + ALPHA * (reward - old_q), 4)

        step_count += 1
        EPSILON = max(EPSILON_MIN, EPSILON * EPSILON_DECAY)
        if step_count % 10 == 0:
            _save_memory()

        print(f"[Behavior] s={last_state} a={last_action} r={reward:+.2f} -> Q={q_table[last_state][last_action]:+.3f}")
        print("")

    # Referenzen für die nächste Delta-Messung aktualisieren
    cur_sector = _sun_sector(getattr(sensor, "last_sun_direction_deg", None))
    if cur_sector != "dark":
        behavior_state.prev_sun_sector = cur_sector
    behavior_state.prev_temp = last_temp
    behavior_state.prev_pressure = last_pressure
    last_motion_alert = False

    if (now - last_action_time) < ACTION_COOLDOWN:
        return

    action = _choose_action(current_state)
    last_action_time = now
    last_state = current_state
    last_action = action

    if SHADOW_MODE:
        print(f"[Behavior Shadow] Würde '{action}' in Zustand '{current_state}' ausführen.")
        return

    try:
        _execute_action(action, board, eye_display, eye_images, eye2_display, eye2_images)
    except Exception as e:
        print(f"[!] Fehler bei Aktion '{action}': {e}")


def save_behavior():
    """Sauberes Speichern beim Beenden (in finally: aufrufen)."""
    _save_memory()