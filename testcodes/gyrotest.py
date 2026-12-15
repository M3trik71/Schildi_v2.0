import time

from ros_robot_controller_sdk import Board


def main():
    board = Board()

    print("=== Starte STM32 Board Test ===")

    try:
        board.enable_reception(True)
        time.sleep(0.5)

        print("Sende Signal: LED & Buzzer...")
        board.set_led(on_time=0.2, off_time=0.1, repeat=2)
        board.set_buzzer(freq=2400, on_time=0.1, off_time=0.1)
        time.sleep(0.5)

        print("\nLese IMU-Daten aus (Abbruch mit Ctrl+C)...\n")
        print(f"{'Time':<10} | {'Ax':<7} {'Ay':<7} {'Az':<7} | {'Gx':<7} {'Gy':<7} {'Gz':<7} | {'Akku (V)':<8}")
        print("-" * 70)

        start_time = time.time()

        while True:
            imu = board.get_imu()

            vbat_mv = board.get_battery()
            vbat_v = (vbat_mv / 1000.0) if vbat_mv is not None else 0.0

            elapsed = time.time() - start_time

            if imu is not None:
                ax, ay, az, gx, gy, gz = imu
                print(
                    f"{elapsed:6.1f}s    | "
                    f"{ax:6.2f} {ay:6.2f} {az:6.2f} | "
                    f"{gx:6.1f} {gy:6.1f} {gz:6.1f} | "
                    f"{vbat_v:6.2f}V"
                )
            else:
                print(f"{elapsed:6.1f}s    | Keine neuen IMU-Daten in Queue...", end="\r")

            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\nTest durch Benutzer abgebrochen.")

    finally:
        print("Stoppe Empfangsthread...")
        board.enable_reception(False)
        print("=== Test beendet ===")


if __name__ == "__main__":
    main()