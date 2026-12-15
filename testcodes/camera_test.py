
'============================================'
'| Project: Schildi                         |'
'|                                          |'
'| This Phyton project is a robot pet,      |'
'| that can perceive its surroundings       |'
'| through many sensors and takes           |'
'| appropriate actions with it.             |'
'|                                          |'
'| Copyright: Daniel Rebholz                |'
'| License: Private Use Only                |'
'============================================'


# Load libraries

import time
import ros_robot_controller_sdk as rrc
import cv2
import threading
import tkinter as tk

from luma.core.interface.serial import i2c
from luma.oled.device import ssd1306
from PIL import Image, ImageDraw, ImageFont



# ------------------ Define Interface---------------------

board = rrc.Board(device="/dev/serial0", baudrate=1000000)

CAMERA_INDEX = 0

cap = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_V4L2)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)


# ------------------ Main Programm ---------------------


print("Roboter ist bereit!")
time.sleep(2)
print()

print("Kamera gestartet! Drcke 'Q' im Bildfenster zum Beenden.")

print()

            # ------------------ Camera Start -------------------
if not cap.isOpened():
    print(f"Fehler: Kamera unter /dev/video{CAMERA_INDEX} konnte nicht goeffnet werden.")
    print("Versuche einen anderen Index (z. B. CAMERA_INDEX = 1 oder 2).")
    exit()

while True:
    ret, frame = cap.read()
    if not ret:
        print("Fehler beim Empfangen des Bildframes.")
        break

    cv2.imshow('Schildi - Live Stream', frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

            # ---------------------------------------------------


print("Fertig!")
