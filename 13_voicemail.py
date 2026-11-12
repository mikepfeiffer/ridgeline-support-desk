# Lesson 13: Answer a customer's voicemail with an audio-capable model.
# The model hears the recording directly: there is no separate transcription step.
# Run it:  python 13_voicemail.py
# The spoken reply is saved to output/voicemail_reply.wav

import base64
import os
from dotenv import load_dotenv
from openai import AzureOpenAI

load_dotenv()

client = AzureOpenAI(
    azure_endpoint=os.environ["FOUNDRY_RESOURCE_ENDPOINT"],
    api_key=os.environ["FOUNDRY_KEY"],
    api_version="2025-01-01-preview")

# Read the recording and encode it as base64 text so it can travel in the request.
with open("sample-data/voicemail.wav", "rb") as f:
    audio_b64 = base64.b64encode(f.read()).decode("utf-8")

completion = client.chat.completions.create(
    model=os.environ["AUDIO_MODEL"],                # your audio deployment name
    modalities=["text", "audio"],                   # reply with text AND speech
    audio={"voice": "alloy", "format": "wav"},
    messages=[
        {"role": "system", "content":
            "You are a support assistant for Ridgeline Outfitters, an outdoor gear "
            "store. Reply to the customer's voicemail in two or three sentences."},
        {"role": "user", "content": [
            {"type": "text", "text": "Please reply to this voicemail."},
            {"type": "input_audio",
             "input_audio": {"data": audio_b64, "format": "wav"}}]}])

reply = completion.choices[0].message.audio
print("Reply:", reply.transcript)

os.makedirs("output", exist_ok=True)
with open("output/voicemail_reply.wav", "wb") as f:
    f.write(base64.b64decode(reply.data))
print("Saved the spoken reply to output/voicemail_reply.wav")
