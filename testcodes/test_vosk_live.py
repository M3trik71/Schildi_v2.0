import json
import queue
import sounddevice as sd
from vosk import KaldiRecognizer, Model

MODEL_PATH = "/home/schildi/models/vosk-model-small-de-0.15"
MIC_DEVICE = 0  # USB PnP Audio Device (hw:2,0)
SAMPLE_RATE = 16000

ALLOWED_WORDS = [
    "stopp",
    "halt",
    "schlafen",
    "nacht",
    "hallo",
    "aufwachen",
    "schildi",
    "licht",
    "lampe",
    "status",
    "akku",
    "[unk]",
]

COMMAND_MAP = {
    "stopp": "ROBOT_STOP",
    "halt": "ROBOT_STOP",
    "schlafen": "ROBOT_SLEEP",
    "nacht": "ROBOT_SLEEP",
    "hallo": "WAKE_UP",
    "aufwachen": "WAKE_UP",
    "schildi": "WAKE_UP",
    "licht": "TOGGLE_LIGHT",
    "lampe": "TOGGLE_LIGHT",
    "status": "DISPLAY_POWER",
    "akku": "DISPLAY_POWER",
}


audio_queue = queue.Queue()


def audio_callback(indata, frames, time_info, status):
  if status:
    print(f"[Audio] {status}")
  audio_queue.put(bytes(indata))


model = Model(MODEL_PATH)
rec = KaldiRecognizer(model, SAMPLE_RATE, json.dumps(ALLOWED_WORDS))

print("Sprich jetzt eins der Testwörter (hallo, stopp, schlafen, licht, status) – Strg+C zum Beenden.")

with sd.RawInputStream(
    device=MIC_DEVICE,
    samplerate=SAMPLE_RATE,
    blocksize=8000,
    dtype="int16",
    channels=1,
    callback=audio_callback,
):
  while True:
    data = audio_queue.get()
    if rec.AcceptWaveform(data):
      res = json.loads(rec.Result())
      text = res.get("text", "").strip()
      if text:
        print(f"Erkannt (final): '{text}'")
    else:
      partial = json.loads(rec.PartialResult()).get("partial", "").strip()
      if partial:
        print(f"Teilwort: '{partial}'", end="\r")