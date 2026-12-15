import tkinter as tk
import cv2
from PIL import Image, ImageTk

# --- HIER DEINE MOTOR-STEUERUNG IMPORTIEREN ---
# Beispiel: from gpiozero import Robot
# robot = Robot(left=(4, 14), right=(17, 18))

class RoboterApp:
    def __init__(self, window):
        self.window = window
        self.window.title("Roboter Steuerung")
        self.window.geometry("800x600")

        # Kamera initialisieren (0 ist meist die Standard-USB-Cam; 
        # bei Pi Camera Module 3 ggf. picamera2 nutzen)
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        # Label für das Kamerabild
        self.video_label = tk.Label(window)
        self.video_label.pack(pady=10)

        # Status-Anzeige für die Richtung
        self.status_label = tk.Label(window, text="Bereit (Pfeiltasten nutzen)", font=("Arial", 14, "bold"))
        self.status_label.pack(pady=10)

        # Tastatur-Events binden (Drücken & Loslassen)
        self.window.bind("<KeyPress-Up>", self.vorwaerts)
        self.window.bind("<KeyPress-Down>", self.rueckwaerts)
        self.window.bind("<KeyPress-Left>", self.links)
        self.window.bind("<KeyPress-Right>", self.rechts)
        
        # Wenn eine Pfeiltaste losgelassen wird -> Stopp
        self.window.bind("<KeyRelease-Up>", self.stopp)
        self.window.bind("<KeyRelease-Down>", self.stopp)
        self.window.bind("<KeyRelease-Left>", self.stopp)
        self.window.bind("<KeyRelease-Right>", self.stopp)

        # Kameraschleife starten
        self.update_kamera()

    def update_kamera(self):
        ret, frame = self.cap.read()
        if ret:
            # OpenCV nutzt BGR, Tkinter braucht RGB
            cv2image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(cv2image)
            imgtk = ImageTk.PhotoImage(image=img)
            self.video_label.imgtk = imgtk
            self.video_label.configure(image=imgtk)
        # Alle 30 Millisekunden neu aufrufen
        self.window.after(30, self.update_kamera)

    # --- MOTOR-FUNKTIONEN (Hier deine Logik einfügen) ---
    def vorwaerts(self, event=None):
        self.status_label.config(text="Fährt: VORWÄRTS", fg="green")
        # robot.forward()

    def rueckwaerts(self, event=None):
        self.status_label.config(text="Fährt: RÜCKWÄRTS", fg="orange")
        # robot.backward()

    def links(self, event=None):
        self.status_label.config(text="Fährt: LINKS", fg="blue")
        # robot.left()

    def rechts(self, event=None):
        self.status_label.config(text="Fährt: RECHTS", fg="blue")
        # robot.right()

    def stopp(self, event=None):
        self.status_label.config(text="STOPP", fg="red")
        # robot.stop()

    def beenden(self):
        self.cap.release()
        self.window.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = RoboterApp(root)
    root.protocol("WM_DELETE_WINDOW", app.beenden)
    root.mainloop()