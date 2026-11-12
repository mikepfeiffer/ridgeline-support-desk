# Lesson 17: Extract information from an image, a phone call, and a video
# with Azure Content Understanding. The same steps work for all three.
# Run it:  python 17_media.py

import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()

endpoint = os.environ["FOUNDRY_RESOURCE_ENDPOINT"]
key_header = {"Ocp-Apim-Subscription-Key": os.environ["FOUNDRY_KEY"]}
api_version = "api-version=2025-11-01"


def analyze(analyzer_id, file_path):
    """Send a file to an analyzer, wait for the result, and print it."""
    print(f"\n=== {file_path}  ->  {analyzer_id} ===")

    # Submit the file. The service answers straight away with a URL to check.
    with open(file_path, "rb") as f:
        submit = requests.post(
            f"{endpoint}/contentunderstanding/analyzers/{analyzer_id}:analyzeBinary?{api_version}",
            headers={**key_header, "Content-Type": "application/octet-stream"},
            data=f.read())
    submit.raise_for_status()
    result_url = submit.headers["Operation-Location"]

    # Check every two seconds until the analysis is finished.
    while True:
        result = requests.get(result_url, headers=key_header).json()
        if result["status"] not in ("NotStarted", "Running"):
            break
        time.sleep(2)

    if result["status"] != "Succeeded":
        print("Analysis ended with status:", result["status"])
        return

    # Every content type returns the same shape: a list of contents,
    # each with markdown text and extracted fields.
    for content in result["result"]["contents"]:
        for name, field in content.get("fields", {}).items():
            value = next((v for k, v in field.items() if k.startswith("value")), None)
            print(f"{name}: {value}")
        print("Markdown preview:", content.get("markdown", "")[:300].replace("\n", " "))


# Step 1: create a custom analyzer for photos of damaged products.
# The field schema says which fields we want back.
damage_analyzer = {
    "description": "Photos of damaged Ridgeline Outfitters products",
    "baseAnalyzerId": "prebuilt-image",
    "models": {"completion": os.environ["CU_COMPLETION_MODEL"]},
    "fieldSchema": {
        "fields": {
            "ProductType": {
                "type": "string", "method": "classify",
                "enum": ["Tent", "Backpack", "Footwear", "Clothing", "Other"]},
            "DamageType": {
                "type": "string", "method": "classify",
                "enum": ["Tear", "Broken part", "Sole separation", "Stain", "None"]},
            "Severity": {
                "type": "string", "method": "generate",
                "description": "Minor, moderate, or severe, with a short reason"}}}}

created = requests.put(
    f"{endpoint}/contentunderstanding/analyzers/ridgeline-damage?{api_version}",
    headers=key_header, json=damage_analyzer)

if created.status_code == 409:
    print("Analyzer ridgeline-damage already exists.")
else:
    created.raise_for_status()
    print("Creating analyzer ridgeline-damage...")
    time.sleep(10)   # give the service a moment to finish creating it

# Step 2: analyze one file of each type.
analyze("ridgeline-damage", "sample-data/damaged-boot.png")      # image, custom analyzer
analyze("prebuilt-callCenter", "sample-data/support-call.wav")   # audio, prebuilt analyzer
analyze("prebuilt-videoSearch", "sample-data/product-clip.mp4")  # video, prebuilt analyzer
