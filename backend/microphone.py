import sounddevice as sd
import scipy.io.wavfile as wav
import whisper


SAMPLE_RATE = 16000
DURATION = 5

model = whisper.load_model("base")


def record_audio(filename="recording.wav"):
    print("🎤 Speak now...")

    audio = sd.rec(
        int(DURATION * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16"
    )

    sd.wait()

    wav.write(filename, SAMPLE_RATE, audio)

    print("✅ Recording complete")


def transcribe_audio(filename="recording.wav"):
    result = model.transcribe(filename)
    return result["text"].strip()


if __name__ == "__main__":
    record_audio()

    text = transcribe_audio()

    print("🗣️ You:", text)