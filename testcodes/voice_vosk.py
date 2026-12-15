import json
import queue
import time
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

_audio_queue = queue.Queue()
_model = None
_recognizer = None
_stream = None
_ignore_until = 0.0


def _audio_callback(indata, frames, time_info, status):
  if status:
    print(f"[Audio] {status}")
  if time.monotonic() >= _ignore_until:
    _audio_queue.put(bytes(indata))


def mute_voice_temporarily(seconds=0.6):
  """Blendet Audio während oder kurz nach eigener Soundausgabe aus."""
  global _ignore_until
  _ignore_until = max(_ignore_until, time.monotonic() + seconds)
  while not _audio_queue.empty():
    try:
      _audio_queue.get_nowait()
    except queue.Empty:
      break


def init_voice_vosk(
    model_path=MODEL_PATH, device=MIC_DEVICE, samplerate=SAMPLE_RATE
):
  global _model, _recognizer, _stream
  _model = Model(model_path)
  _recognizer = KaldiRecognizer(_model, samplerate, json.dumps(ALLOWED_WORDS))
  _stream = sd.RawInputStream(
      device=device,
      samplerate=samplerate,
      blocksize=4000,
      dtype="int16",
      channels=1,
      callback=_audio_callback,
  )
  _stream.start()


def poll_voice_command():
  """Gibt bei einem erkannten Befehl den Namen zurück, sonst None."""
  if _recognizer is None or time.monotonic() < _ignore_until:
    return None

  while not _audio_queue.empty():
    data = _audio_queue.get_nowait()
    if _recognizer.AcceptWaveform(data):
      result = json.loads(_recognizer.Result())
      spoken = result.get("text", "").strip().lower()
      if spoken in COMMAND_MAP:
        return COMMAND_MAP[spoken]
  return None


def close_voice_vosk():
  global _stream
  if _stream is not None:
    _stream.stop()
    _stream.close()
    _stream = None