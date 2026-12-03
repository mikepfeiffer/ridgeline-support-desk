# Lesson 18: An information extraction application.
# It sends a document to Azure Content Understanding, waits for the result,
# prints each field, and flags low-confidence values for a person to review.
# Run it:                      python 18_extract.py
# Try another analyzer/file:   python 18_extract.py ridgeline_damage sample-data/damaged-boot.png

import os
import sys
import time
import requests
from dotenv import load_dotenv

load_dotenv()

analyzer_id = sys.argv[1] if len(sys.argv) > 1 else "prebuilt-invoice"
file_path = sys.argv[2] if len(sys.argv) > 2 else "sample-data/invoice.pdf"

endpoint = os.environ["FOUNDRY_RESOURCE_ENDPOINT"]
key_header = {"Ocp-Apim-Subscription-Key": os.environ["FOUNDRY_KEY"]}

# Step 1: check the input before sending it.
if not os.path.exists(file_path):
    sys.exit(f"File not found: {file_path}")

# Step 2: submit the file. A bad key or unknown analyzer fails here.
with open(file_path, "rb") as f:
    submit = requests.post(
        f"{endpoint}/contentunderstanding/analyzers/{analyzer_id}:analyzeBinary"
        "?api-version=2025-11-01",
        headers={**key_header, "Content-Type": "application/octet-stream"},
        data=f.read())

if submit.status_code != 202:
    sys.exit(f"The request was rejected ({submit.status_code}): {submit.text}")

result_url = submit.headers["Operation-Location"]

# Step 3: poll until the analysis finishes, for up to two minutes.
print("Analyzing", file_path, "with", analyzer_id)
for attempt in range(60):
    result = requests.get(result_url, headers=key_header).json()
    print("  status:", result["status"])
    if result["status"] not in ("NotStarted", "Running"):
        break
    time.sleep(2)

if result["status"] != "Succeeded":
    sys.exit(f"Analysis ended with status {result['status']}")

# Step 4: print each field with its type, value, and a review flag.
content = result["result"]["contents"][0]


def field_value(field):
    """Return the simple value of a field, or a note for nested values."""
    for key in ("valueString", "valueNumber", "valueInteger", "valueDate", "valueBoolean"):
        if key in field:
            return field[key]
    if "valueArray" in field:
        return f"({len(field['valueArray'])} items)"
    if "valueObject" in field:
        return "(nested fields)"
    return None   # the field was not found in the document


print()
for name, field in content["fields"].items():
    value = field_value(field)
    confidence = field.get("confidence")

    if value is None:
        flag = "MISSING"
    elif confidence is not None and confidence < 0.8:
        flag = "REVIEW"     # a person should check this value
    else:
        flag = "ok"

    print(f"{name:28} {field['type']:8} {str(value):36} {flag}")

# Step 5: keep the full text. It is useful for search or as grounding for an agent.
os.makedirs("output", exist_ok=True)
with open("output/extracted.md", "w", encoding="utf-8") as f:
    f.write(content.get("markdown", ""))
print("\nSaved the document text to output/extracted.md")
