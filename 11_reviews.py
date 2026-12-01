# Lesson 11: Analyze customer reviews two ways.
#   Part 1: Azure Language finds the language, entities, and personal data.
#   Part 2: A generative model finds sentiment, key phrases, and a summary.
# Run it:  python 11_reviews.py

import json
import os
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.textanalytics import TextAnalyticsClient

load_dotenv()
credential = DefaultAzureCredential()

# Azure Language uses the RESOURCE endpoint (no /api/projects/...).
language_client = TextAnalyticsClient(
    endpoint=os.environ["FOUNDRY_RESOURCE_ENDPOINT"],
    credential=credential)

# The generative model uses the PROJECT endpoint, as in Lesson 8.
project = AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
    credential=credential)
model_client = project.get_openai_client()

instructions = """Analyze the customer review. Return JSON only, in this shape:
{"sentiment": "positive, negative, neutral, or mixed",
 "key_phrases": ["up to 5 phrases taken from the review"],
 "summary": "one sentence in English"}"""

with open("sample-data/reviews.txt", encoding="utf-8") as f:
    reviews = [line.strip() for line in f if line.strip()]

for review in reviews:
    print("\nREVIEW:", review)

    # Part 1: Azure Language. Each method takes a list of documents.
    language = language_client.detect_language(documents=[review])[0]
    print("  Language:", language.primary_language.name)

    entities = language_client.recognize_entities(documents=[review])[0]
    for entity in entities.entities:
        print("  Entity:", entity.text, "-", entity.category)

    pii = language_client.recognize_pii_entities(documents=[review])[0]
    print("  Redacted:", pii.redacted_text)

    # Part 2: generative model. One prompt does three kinds of analysis.
    response = model_client.responses.create(
        model=os.environ["CHAT_MODEL"],
        instructions=instructions,
        input="Analyze this review and reply in JSON:\n" + review,
        text={"format": {"type": "json_object"}})   # ask for valid JSON back

    result = json.loads(response.output_text)
    print("  Sentiment:", result["sentiment"])
    print("  Key phrases:", ", ".join(result["key_phrases"]))
    print("  Summary:", result["summary"])
