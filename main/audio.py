import os
import queue
import shutil
import subprocess
import tempfile
import threading
import time

import pygame

# ------------------ Audio Konfiguration ---------------------

AUDIO_DEVICE = "default"
STARTUP_MP3_PATH = "/home/schildi/Desktop/sounds/startup01.mp3"
keyword_queue: queue.Queue[str] = queue.Queue()

# ------------------ Define Tones ---------------------

tones = {
    "E3": 165,  "F3": 175,  "F#3": 185, "G3": 196,  "A3": 220,  "B3": 247,
    "C4": 262,  "D4": 294,  "E4": 330,  "F4": 349,  "F#4": 370, "G4": 392,
    "A4": 440,  "B4": 494,  "C5": 523,  "C#5": 554, "D5": 587,  "D#5": 622,
    "E5": 659,  "F5": 698,  "F#5": 740, "G5": 784,  "G#5": 830, "A5": 880,
    "A#5": 932, "B5": 988,  "C6": 1047, "C#6": 1109, "D6": 1175, "D#6": 1245,
    "E6": 1319, "F6": 1397, "F#6": 1480, "G6": 1568,
}

# ------------------ Sound Library ---------------------

startsong = ["E5", "G5", "A5"]
waitingsong = ["E5", "E5", "E5", "C6", "E5", "G5", "G5", "A5", "G5", "E5", "C6", "B5", "A5"]
warnton_melodie = ["C6", "E6", "G6", "C6", "E6", "G6", "E6", "C6"]
party_melodie = ["C6", "C6", "D6", "E6", "E6", "D6", "C6", "B5", "C6", "D6", "E6", "C6", "E6", "G6"]

adventure_time_part1 = ["F#3", "G3", "A3"]
adventure_time_part2 = ["D4", "B3"]
adventure_time_part3 = ["D4", "E4", "F#4", "E4", "D4", "E4", "E4", "D4"]
adventure_time_part4 = ["D4", "E4", "F#4", "E4", "D4", "E4", "B3", "D4"]
adventure_time_part5 = ["B3", "A3", "A3", "D4", "D4", "F#3", "E3"]

happy_birthday_part1 = ["G4", "G4", "A4", "G4", "C5", "B4"]
happy_birthday_part2 = ["G4", "G4", "A4", "G4", "D5", "C5"]
happy_birthday_part3 = ["G4", "G4", "G5", "E5", "C5", "B4", "A4"]
happy_birthday_part4 = ["F5", "F5", "E5", "C5", "D5", "C5"]


# ------------------------ Audio-Funktionen ---------------------------

def speak_default_async(text: str, lang: str = "de") -> None:
    """Spricht eine Antwort über 'default' aus, ohne die Hauptschleife zu blockieren."""
    if shutil.which("espeak-ng") and shutil.which("aplay"):
        cmd = (
            f"espeak-ng -v {lang} --stdout {subprocess.list2cmdline([text])} "
            f"| aplay -q -D {AUDIO_DEVICE}"
        )
        subprocess.Popen(
            ["bash", "-c", cmd],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )


def transcribe_wav_stub(wav_path: str) -> str:
    """Platzhalter für Speech-to-Text (z. B. Vosk oder Whisper) -> gibt Kleinbuchstaben-Text zurück."""
    return ""


def listen_loop(stop_event: threading.Event) -> None:
    """Nimmt im Hintergrund kurze Blöcke auf und schickt erkannte Keywords an main.py."""
    if not shutil.which("arecord"):
        return

    while not stop_event.is_set():
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=True) as tmp:
            res = subprocess.run(
                [
                    "arecord",
                    "-q",
                    "-D",
                    AUDIO_DEVICE,
                    "-f",
                    "S16_LE",
                    "-r",
                    "16000",
                    "-c",
                    "1",
                    "-d",
                    "2",
                    tmp.name,
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            if res.returncode == 0:
                heard = transcribe_wav_stub(tmp.name)
                for kw in ("hallo", "stimmung", "scan", "müde", "pause"):
                    if kw in heard:
                        keyword_queue.put(kw)
                        break

        time.sleep(0.5)


def close_voice_vosk() -> None:
    """Beendet den Vosk-Lauscherthread und laufende Aufnahmeprozesse sauber."""
    stop_ev = globals().get("voice_stop_event")
    if stop_ev is not None:
        stop_ev.set()

    proc = globals().get("arecord_proc")
    if proc is not None and proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=1.0)
        except subprocess.TimeoutExpired:
            proc.kill()

    th = globals().get("voice_thread")
    if th is not None and th.is_alive():
        th.join(timeout=1.5)


def handle_keyword(kw: str) -> str:
    """Reagiert auf ein erkanntes Keyword (Stimmung, Ton, ggf. LED/Servo)."""
    if kw == "hallo":
        speak_default_async("Hallo! Ich höre dir zu.")
        return "neugierig"
    if kw == "stimmung":
        speak_default_async("Ich bin gerade ganz gut drauf.")
        return "neugierig"
    if kw == "scan":
        speak_default_async("Alles klar, ich schaue mich um.")
        return "wachsam"
    if kw in ("müde", "pause"):
        speak_default_async("Okay, ich mache es kurz ruhiger.")
        return "müde"
    return "neugierig"


def play_mp3(file_path, blocking=True, timeout=15.0):
    """Spielt eine MP3-Datei über pygame.mixer ab."""
    if not os.path.isfile(file_path):
        print(f"[!] Sound-Datei nicht gefunden: {file_path}")
        return

    try:
        if not pygame.mixer.get_init():
            print("[Audio] Initialisiere pygame.mixer...")
            pygame.mixer.init()

        print(f"[Audio] Lade {file_path}...")
        pygame.mixer.music.load(file_path)
        pygame.mixer.music.set_volume(1.0)
        print("[Audio] Starte Wiedergabe...")
        pygame.mixer.music.play()

        if blocking:
            start = time.time()
            while pygame.mixer.music.get_busy():
                if time.time() - start > timeout:
                    print("[!] Audio-Timeout erreicht, breche Warten ab.")
                    break
                time.sleep(0.05)
    except Exception as e:
        print(f"[!] Fehler beim Abspielen von {file_path}: {e}")


def play_song(board, song_list, note_duration=0.15, pause_duration=0.05):
    """Spielt eine Melodie über den Buzzer des Robot-Controllers ab."""
    for note in song_list:
        if note in tones:
            freq = tones[note]
            board.set_buzzer(freq, note_duration, pause_duration, 1)
            time.sleep(note_duration + pause_duration)


def quit_mixer():
    """Beendet pygame.mixer sauber, falls initialisiert."""
    try:
        if pygame.mixer.get_init():
            pygame.mixer.quit()
    except Exception:
        pass