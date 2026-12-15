import pygame
import glob
import os
import time

SOUND_DIR = "/home/schildi/Desktop/sounds"

pygame.mixer.init()

files = sorted(glob.glob(os.path.join(SOUND_DIR, "*.mp3")))

print("========================================")
print(" Waveshare USB Sound Card Audio Test")
print("========================================")
print(f"Gefundene Dateien: {len(files)}")
print()

for i, filename in enumerate(files, 1):

    print(f"[{i}/{len(files)}] Spiele ab:")
    print(f"    {os.path.basename(filename)}")

    pygame.mixer.music.load(filename)
    pygame.mixer.music.play()

    # Warten, bis die Datei fertig abgespielt wurde
    while pygame.mixer.music.get_busy():
        time.sleep(0.1)

    print("    ? Wiedergabe beendet\n")

pygame.mixer.quit()

print("========================================")
print(" Alle Dateien wurden abgespielt.")
print(" TEST ABGESCHLOSSEN")
print("========================================")