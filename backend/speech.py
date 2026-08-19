try:
    import whisper
    _whisper_model = whisper.load_model("base")

    def transcribe_audio(audio_file):
        result = _whisper_model.transcribe(audio_file)
        return result.get("text", "(transcription empty)")

except Exception as e:
    # Whisper not available: provide a lightweight mock transcription for demo
    print("whisper import failed, using mock transcribe_audio:", e)

    def transcribe_audio(audio_file):
        # Return a simple demo transcript so the backend tools can be exercised
        return "What are this month's sales?"


if __name__ == "__main__":
    text = transcribe_audio("test.m4a")
    print("You:", text)