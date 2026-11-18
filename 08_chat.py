# Lesson 8: A chat client for the Ridgeline Outfitters support desk.
# Run it:  python 08_chat.py      Type "quit" to stop.

import os
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

load_dotenv()  # reads the values in your .env file

# Connect to the Foundry project. DefaultAzureCredential uses your "az login" sign-in.
project = AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential())

client = project.get_openai_client()

instructions = (
    "You are a support assistant for Ridgeline Outfitters, an outdoor gear store. "
    "Be friendly and keep answers short.")

last_id = None  # the ID of the previous reply, so the model remembers the conversation

while True:
    prompt = input("You: ")
    if prompt.lower() == "quit":
        break

    request = {
        "model": os.environ["CHAT_MODEL"],    # your deployment name
        "instructions": instructions,         # the system message
        "input": prompt,                      # the user message
    }
    # After the first turn, point to the previous reply so the model
    # sees the whole conversation.
    if last_id is not None:
        request["previous_response_id"] = last_id

    response = client.responses.create(**request)

    last_id = response.id
    print("Assistant:", response.output_text)
