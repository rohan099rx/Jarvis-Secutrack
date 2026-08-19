import subprocess


def speak(text: str):
    subprocess.run(["say", text])


if __name__ == "__main__":
    speak("Hello, I am JARVIS.")