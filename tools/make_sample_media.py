# Maintainer tool: creates the audio, image, and video files in sample-data/.
# Students do not need to run this: the finished files are in the repo.
#
# It uses your own Azure resources, so every file is original to this project:
#   - Azure Speech (text to speech) makes the .wav files
#   - your image model deployment makes the .png files
#   - ffmpeg (installed separately) turns three images and a narration into the .mp4
#
# Run it from the repo root:  python tools/make_sample_media.py

import base64
import os
import subprocess
from dotenv import load_dotenv
import azure.cognitiveservices.speech as speechsdk
from openai import AzureOpenAI

load_dotenv()
OUT = "sample-data"

# ---------- Audio ----------
speech_config = speechsdk.SpeechConfig(
    subscription=os.environ["FOUNDRY_KEY"],
    endpoint=os.environ["FOUNDRY_RESOURCE_ENDPOINT"])

CUSTOMER = "en-US-AndrewMultilingualNeural"
AGENT = "en-US-AvaMultilingualNeural"


def speak(filename, turns):
    """turns is a list of (voice, text). Each turn is spoken by its voice."""
    ssml = '<speak version="1.0" xml:lang="en-US" xmlns="http://www.w3.org/2001/10/synthesis">'
    for voice, text in turns:
        ssml += f'<voice name="{voice}">{text}<break time="400ms"/></voice>'
    ssml += "</speak>"
    path = os.path.join(OUT, filename)
    synthesizer = speechsdk.SpeechSynthesizer(
        speech_config=speech_config,
        audio_config=speechsdk.audio.AudioOutputConfig(filename=path))
    result = synthesizer.speak_ssml_async(ssml).get()
    if result.reason != speechsdk.ResultReason.SynthesizingAudioCompleted:
        raise RuntimeError(f"Speech synthesis failed for {filename}: {result.reason}")
    print("Created", path)


speak("question.wav", [
    (CUSTOMER, "Hi, how long do I have to return a backpack I haven't used?")])

speak("voicemail.wav", [
    (CUSTOMER, "Hi, this is Jordan. I ordered the Creekside boots two weeks ago, and the "
               "left sole is already coming off. I've only worn them twice. "
               "Can you tell me what my options are? Thanks.")])

speak("support-call.wav", [
    (AGENT, "Thank you for calling Ridgeline Outfitters. This is Priya. How can I help?"),
    (CUSTOMER, "Hi Priya. My Trail 2 tent arrived yesterday, and the rain fly has a tear along the seam."),
    (AGENT, "I'm sorry about that. Damage in shipping is covered. Could you email us a photo of the tear?"),
    (CUSTOMER, "Sure, I can send that today. I have a trip next weekend, so I'd like a replacement, not a refund."),
    (AGENT, "No problem. Once we have the photo, I'll ship a replacement with two-day delivery "
            "and email you a prepaid label to return the damaged tent."),
    (CUSTOMER, "That works. Thanks for sorting it out so quickly."),
    (AGENT, "You're welcome. You'll get the return label by email within the hour. Enjoy your trip.")])

speak("narration.wav", [
    (AGENT, "Meet the Ridgeline Trail 2, a two-person tent that weighs three and a half pounds. "
            "It sets up in about ten minutes with two color-coded poles. "
            "The waterproof rain fly keeps you dry when the weather turns.")])

# ---------- Images ----------
image_client = AzureOpenAI(
    azure_endpoint=os.environ["FOUNDRY_RESOURCE_ENDPOINT"],
    api_key=os.environ["FOUNDRY_KEY"],
    api_version="2025-04-01-preview")

IMAGES = {
    "product.png": "Studio product photo of an orange two-person camping tent on a plain "
                   "light grey background, no people, no text, no logos",
    "shelf.png": "Photo of a store shelf in an outdoor gear shop holding hiking backpacks, "
                 "water bottles and hiking boots, with one section of the shelf empty, "
                 "no people, no readable text, no logos",
    "damaged-boot.png": "Close-up photo of a brown hiking boot on a wooden table with the front "
                        "of the sole peeling away from the boot, no people, no text, no logos",
    "clip-2.png": "Photo of an orange two-person tent being set up on grass with two tent "
                  "poles laid out beside it, no people, no text, no logos",
    "clip-3.png": "Photo of an orange two-person tent with a rain fly in light rain beside "
                  "a mountain lake, no people, no text, no logos",
}

for filename, prompt in IMAGES.items():
    path = os.path.join(OUT, filename)
    if os.path.exists(path):              # keep an image you already added
        print("Kept", path)
        continue
    result = image_client.images.generate(
        model=os.environ["IMAGE_MODEL"], prompt=prompt,
        n=1, size="1024x1024", quality="medium")
    with open(path, "wb") as f:
        f.write(base64.b64decode(result.data[0].b64_json))
    print("Created", path)

# ---------- Video: three still images with the narration ----------
video = os.path.join(OUT, "product-clip.mp4")
inputs = []
for name in ("product.png", "clip-2.png", "clip-3.png"):
    inputs += ["-loop", "1", "-t", "5", "-i", os.path.join(OUT, name)]

subprocess.run(
    ["ffmpeg", "-y", *inputs, "-i", os.path.join(OUT, "narration.wav"),
     "-filter_complex", "[0:v][1:v][2:v]concat=n=3:v=1:a=0,format=yuv420p[v]",
     "-map", "[v]", "-map", "3:a", "-r", "24", "-c:v", "libx264", "-c:a", "aac",
     "-shortest", video],
    check=True)
print("Created", video)

# The extra frames and narration are only needed to build the video.
for name in ("clip-2.png", "clip-3.png", "narration.wav"):
    os.remove(os.path.join(OUT, name))
print("Done. Review the files in sample-data/, then commit them.")
