import queue
import sounddevice as sd
from vosk import Model, KaldiRecognizer
import json
import os
import threading
import time

# ---------------------------------------------------------
# SELECT LANGUAGES
# ---------------------------------------------------------

lang1 = "portuguese"   # Laptop mic (device 1)
lang2 = "english"      # Headset mic (device 2)

# ---------------------------------------------------------
# DEVICE IDs (Change based on your system)
# ---------------------------------------------------------
MIC1 = 1   # Laptop microphone
MIC2 = 2   # Headset microphone

sample_rate = 16000

# ---------------------------------------------------------
# LANGUAGE MODELS
# ---------------------------------------------------------
options = {
    "english":      {"path": "models/vosk-model-small-en-us-0.15", "stop": "stop"},
    "chinese":      {"path": "models/vosk-model-small-cn-0.22",    "stop": "停止"},
    "portuguese":   {"path": "models/vosk-model-small-pt-0.3",     "stop": "parar"}
}

print("Loading models...")

model1 = Model(options[lang1]["path"])
model2 = Model(options[lang2]["path"])

rec1 = KaldiRecognizer(model1, sample_rate)
rec2 = KaldiRecognizer(model2, sample_rate)

stop1 = options[lang1]["stop"]
stop2 = options[lang2]["stop"]

# ---------------------------------------------------------
# AUDIO QUEUES
# ---------------------------------------------------------
queue1 = queue.Queue()
queue2 = queue.Queue()

# ---------------------------------------------------------
# CALLBACKS
# ---------------------------------------------------------
def callback1(indata, frames, time, status):
    queue1.put(bytes(indata))

def callback2(indata, frames, time, status):
    queue2.put(bytes(indata))

# ---------------------------------------------------------
# LISTENER THREAD FUNCTION
# ---------------------------------------------------------
def listener(q, recognizer, label, stop_word):
    print(f"[{label}] Listening started... stop word = '{stop_word}'")
    while True:
        data = q.get()
        if recognizer.AcceptWaveform(data):
            result = json.loads(recognizer.Result())
            text = result.get("text", "").lower()

            if text:
                print(f"[{label}] → {text}")

            if stop_word in text:
                print(f"[{label}] Detected stop command. Exiting...")
                os._exit(0)  # Immediately stop entire program
        else:
            pass

# ---------------------------------------------------------
# START MICROPHONE STREAMS
# ---------------------------------------------------------
stream1 = sd.RawInputStream(
    samplerate=sample_rate, blocksize=4000,
    dtype="int16", channels=1, callback=callback1,
    device=MIC1
)

stream2 = sd.RawInputStream(
    samplerate=sample_rate, blocksize=4000,
    dtype="int16", channels=1, callback=callback2,
    device=MIC2
)

stream1.start()
stream2.start()

# ---------------------------------------------------------
# START THREADS
# ---------------------------------------------------------
t1 = threading.Thread(target=listener,
                      args=(queue1, rec1, f"MIC1 ({lang1})", stop1),
                      daemon=True)

t2 = threading.Thread(target=listener,
                      args=(queue2, rec2, f"MIC2 ({lang2})", stop2),
                      daemon=True)

t1.start()
t2.start()

print("\n======= SYSTEM RUNNING =======")
print(f"MIC1 device {MIC1}: Language = {lang1}")
print(f"MIC2 device {MIC2}: Language = {lang2}")
print("Say your stop word to exit.\n")

# ---------------------------------------------------------
# KEEP ALIVE
# ---------------------------------------------------------
while True:
    pass
