# Lesson 12: Listen, answer, and talk back with Azure Speech.
#   1. Speech to text turns a spoken question into text.
#   2. The chat model writes an answer.
#   3. Text to speech reads the answer aloud.
# Run it with your microphone:   python 12_voice.py
# Or with a recorded question:   python 12_voice.py sample-data/question.wav

import os
import sys
from dotenv import load_dotenv
import azure.cognitiveservices.speech as speechsdk
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

load_dotenv()

speech_config = speechsdk.SpeechConfig(
    subscription=os.environ["FOUNDRY_KEY"],
    endpoint=os.environ["FOUNDRY_RESOURCE_ENDPOINT"])
speech_config.speech_recognition_language = "en-US"
speech_config.speech_synthesis_voice_name = "en-US-AvaMultilingualNeural"

# Step 1: speech to text. Use a file if one was given, otherwise the microphone.
if len(sys.argv) > 1:
    audio_input = speechsdk.audio.AudioConfig(filename=sys.argv[1])
else:
    audio_input = speechsdk.audio.AudioConfig(use_default_microphone=True)
    print("Ask your question now...")

recognizer = speechsdk.SpeechRecognizer(
    speech_config=speech_config, audio_config=audio_input)
heard = recognizer.recognize_once_async().get()

if heard.reason != speechsdk.ResultReason.RecognizedSpeech:
    print("No speech was recognized.")
    sys.exit()

print("You said:", heard.text)

# Step 2: send the text to the chat model, as in Lesson 8.
project = AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential())
client = project.get_openai_client()

response = client.responses.create(
    model=os.environ["CHAT_MODEL"],
    instructions=(
        "You are a phone support assistant for Ridgeline Outfitters, an outdoor "
        "gear store. Answer in one or two short sentences."),
    input=heard.text)

print("Assistant:", response.output_text)

# Step 3: text to speech, played on the default speaker.
audio_output = speechsdk.audio.AudioOutputConfig(use_default_speaker=True)
synthesizer = speechsdk.SpeechSynthesizer(
    speech_config=speech_config, audio_config=audio_output)
spoken = synthesizer.speak_text_async(response.output_text).get()

if spoken.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
    print("(Answer spoken aloud)")
