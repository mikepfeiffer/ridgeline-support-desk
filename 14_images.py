# Lesson 14: Understand an image, then generate a new one.
#   Part 1: A multimodal model describes a product photo.
#   Part 2: An image model creates a promotional image.
# Run it:  python 14_images.py
# The new image is saved to output/promo.png

import base64
import os
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from openai import AzureOpenAI

load_dotenv()

# Part 1: ask a question about a photo.
project = AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential())
chat_client = project.get_openai_client()

with open("sample-data/product.png", "rb") as f:
    image_b64 = base64.b64encode(f.read()).decode("utf-8")

response = chat_client.responses.create(
    model=os.environ["CHAT_MODEL"],             # must be a vision-capable model
    input=[{
        "role": "user",
        "content": [
            {"type": "input_text",
             "text": "Describe this product in three short bullet points."},
            {"type": "input_image",
             "image_url": f"data:image/png;base64,{image_b64}"}]}])

print("What the model sees:")
print(response.output_text)

# Part 2: generate a new image from a text prompt.
image_client = AzureOpenAI(
    azure_endpoint=os.environ["FOUNDRY_RESOURCE_ENDPOINT"],
    api_key=os.environ["FOUNDRY_KEY"],
    api_version="2025-04-01-preview")

result = image_client.images.generate(
    model=os.environ["IMAGE_MODEL"],            # your image deployment name
    prompt=("A promotional poster for an outdoor gear store: a small orange tent "
            "beside a mountain lake at sunrise, warm light, no text"),
    n=1,
    size="1024x1024",
    quality="medium")

# The image comes back as base64 text. Decode it and save it as a file.
os.makedirs("output", exist_ok=True)
with open("output/promo.png", "wb") as f:
    f.write(base64.b64decode(result.data[0].b64_json))
print("\nSaved the generated image to output/promo.png")
