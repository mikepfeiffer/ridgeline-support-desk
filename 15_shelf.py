# Lesson 15: A small computer vision application, built two ways.
#   Part 1: A multimodal model answers a question about a store shelf photo.
#   Part 2: Azure Vision finds objects, and we draw a box around each one.
# Run it:  python 15_shelf.py
# The annotated photo is saved to output/shelf_annotated.png

import base64
import os
from dotenv import load_dotenv
from PIL import Image, ImageDraw
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.vision.imageanalysis import ImageAnalysisClient
from azure.ai.vision.imageanalysis.models import VisualFeatures

load_dotenv()
credential = DefaultAzureCredential()
photo = "sample-data/shelf.png"

with open(photo, "rb") as f:
    image_bytes = f.read()

# Part 1: multimodal model. Any question, answered in plain language.
project = AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential)
chat_client = project.get_openai_client()

image_b64 = base64.b64encode(image_bytes).decode("utf-8")
response = chat_client.responses.create(
    model=os.environ["CHAT_MODEL"],
    input=[{
        "role": "user",
        "content": [
            {"type": "input_text",
             "text": "List the kinds of products on this shelf. "
                     "Does any part of the shelf look empty?"},
            {"type": "input_image",
             "image_url": f"data:image/png;base64,{image_b64}"}]}])

print("Multimodal model:")
print(response.output_text)

# Part 2: Azure Vision. Fixed features, with exact positions and confidence scores.
vision_client = ImageAnalysisClient(
    endpoint=os.environ["FOUNDRY_RESOURCE_ENDPOINT"], credential=credential)

result = vision_client.analyze(
    image_data=image_bytes,
    visual_features=[VisualFeatures.TAGS, VisualFeatures.OBJECTS])

print("\nAzure Vision tags:", ", ".join(tag.name for tag in result.tags.list))

# Draw a box and a label for each object Azure Vision is confident about.
image = Image.open(photo).convert("RGB")
draw = ImageDraw.Draw(image)

for obj in result.objects.list:
    tag = obj.tags[0]
    if tag.confidence < 0.5:
        continue                      # skip uncertain detections
    box = obj.bounding_box
    draw.rectangle(
        [box.x, box.y, box.x + box.width, box.y + box.height],
        outline="lime", width=4)
    draw.text((box.x + 6, box.y + 6), f"{tag.name} {tag.confidence:.2f}", fill="lime")
    print(f"Object: {tag.name} ({tag.confidence:.2f})")

os.makedirs("output", exist_ok=True)
image.save("output/shelf_annotated.png")
print("Saved the annotated photo to output/shelf_annotated.png")
