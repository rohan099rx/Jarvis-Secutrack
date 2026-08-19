from backend.microphone import record_audio, transcribe_audio
from backend.tts import speak
from backend.llm import ask_llm, execute_tool, generate_response
import json


def run_jarvis(command: str):

    # Ask LLM what to do
    result = ask_llm(command)

    tool_call = json.loads(result)

    # No tool required
    if not tool_call["tool"]:
        return "I don't have a tool for that yet."

    # Execute selected tool
    tool_result = execute_tool(
        tool_call["tool"],
        tool_call["arguments"]
    )

    # Generate final natural response
    return generate_response(
        command,
        tool_result
    )


def run_voice_jarvis():

    record_audio()

    command = transcribe_audio()

    print("🗣️ You:", command)

    response = run_jarvis(command)

    print("🤖 JARVIS:", response)
    speak(response)


if __name__ == "__main__":
    run_voice_jarvis()
