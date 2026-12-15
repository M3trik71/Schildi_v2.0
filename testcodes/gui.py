import tkinter as tk
import cv2
import PIL.Image, PIL.ImageTk
import ros_robot_controller_sdk as rrc
import time

class CameraControlApp:
    def __init__(self, window, window_title):
        self.window = window
        self.window.title(window_title)
        
        # --- 1. Initialisierung: Board & Kamera ---
        try:
            self.board = rrc.Board(device="/dev/serial0", baudrate=1000000)
            self.board.set_buzzer(1000, 0.1, 0.1, 1) # Piep zur Bestaetigung
        except Exception as e:
            print(f"Fehler beim Verbinden zum Board: {e}")
            self.board = None

        self.cap = cv2.VideoCapture(0, cv2.CAP_V4L2)
        if not self.cap.isOpened():
            print("Fehler: Kamera konnte nicht geoeffnet werden.")
            
        # --- 2. Servo-Status (Mittelstellung = 1500) ---
        self.servo_pan = 1500  # Links / Rechts (Servo 1)
        self.servo_tilt = 1500 # Hoch / Runter (Servo 2)
        self.step_size = 100   # Bewegung pro Klick

        # --- 3. GUI Layout erstellen ---
        self.kamera_label = tk.Label(window)
        self.kamera_label.grid(row=0, column=0, padx=10, pady=10)
        
        control_frame = tk.Frame(window)
        control_frame.grid(row=0, column=1, padx=20, pady=10, sticky="n")
        
        tk.Label(control_frame, text="Kamera Steuerung", font=("Arial", 14, "bold")).pack(pady=10)
        
        # --- 4. Buttons erstellen (Neu zugeordnet) ---
        # HOCH (steuert jetzt Servo 1 nach Links/Plus)
        btn_up = tk.Button(control_frame, text="[^] HOCH", width=12, height=2, bg="#ddd",
                           command=lambda: self.move_servo("pan", +self.step_size))
        btn_up.pack(pady=5)
        
        # Mittlere Reihe
        mid_row_frame = tk.Frame(control_frame)
        mid_row_frame.pack(pady=5)
        
        # LINKS (steuert jetzt Servo 2 nach Hoch/Plus)
        btn_left = tk.Button(mid_row_frame, text="[<] LINKS", width=10, height=2, bg="#ddd",
                             command=lambda: self.move_servo("tilt", +self.step_size))
        btn_left.pack(side="left", padx=5)
        
        btn_reset = tk.Button(mid_row_frame, text="Mitte", width=8, height=2, bg="#fbb",
                              command=self.reset_servos)
        btn_reset.pack(side="left", padx=5)
        
        # RECHTS (steuert jetzt Servo 2 nach Runter/Minus)
        btn_right = tk.Button(mid_row_frame, text="RECHTS [>]", width=10, height=2, bg="#ddd",
                              command=lambda: self.move_servo("tilt", -self.step_size))
        btn_right.pack(side="left", padx=5)
        
        # RUNTER (steuert jetzt Servo 1 nach Rechts/Minus)
        btn_down = tk.Button(control_frame, text="[v] RUNTER", width=12, height=2, bg="#ddd",
                             command=lambda: self.move_servo("pan", -self.step_size))
        btn_down.pack(pady=5)

        # Status Label
        self.status_label = tk.Label(control_frame, text="Position: Pan=1500, Tilt=1500", fg="blue")
        self.status_label.pack(pady=15)
        
        # Beenden Button
        btn_quit = tk.Button(control_frame, text="Beenden", width=10, bg="#ff9999", command=self.quit_app)
        btn_quit.pack(side="bottom", pady=20)

        # --- 5. Start der Kamera-Update-Schleife ---
        self.update_kamera()
        self.reset_servos()

    def update_kamera(self):
        ret, frame = self.cap.read()
        if ret:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            self.photo = PIL.ImageTk.PhotoImage(image=PIL.Image.fromarray(frame))
            self.kamera_label.config(image=self.photo)
            
        self.window.after(10, self.update_kamera)        
        
    def move_servo(self, type, delta):
        if not self.board: return
        
        if type == "pan":
            self.servo_pan = max(500, min(2500, self.servo_pan + delta))
            self.board.pwm_servo_set_position(0.1, [[1, self.servo_pan]])
            
        elif type == "tilt":
            self.servo_tilt = max(500, min(2500, self.servo_tilt + delta))
            self.board.pwm_servo_set_position(0.1, [[2, self.servo_tilt]])
            
        self.status_label.config(text=f"Position: Pan={self.servo_pan}, Tilt={self.servo_tilt}")

    def reset_servos(self):
        if not self.board: return
        self.servo_pan = 1500
        self.servo_tilt = 1500
        self.board.pwm_servo_set_position(0.5, [[1, 1500], [2, 1500]])
        self.status_label.config(text="Position: Pan=1500, Tilt=1500")

    def quit_app(self):
        self.reset_servos()
        time.sleep(0.6)
        self.cap.release()
        self.window.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = CameraControlApp(root, "Schildi Robot - Kamera Konsole")
    root.mainloop()       
        
        
        