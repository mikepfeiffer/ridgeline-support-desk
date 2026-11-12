# Lesson 10: A client application for the returns agent you built in Lesson 9.
# Run it:  python 10_agent_client.py      Type "quit" to stop.

import os
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

load_dotenv()

project = AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential())

# Get a client that sends every request to the agent.
client = project.get_openai_client(agent_name=os.environ["AGENT_NAME"])

# A conversation stores the history on the service, so the agent remembers earlier turns.
conversation = client.conversations.create()

while True:
    prompt = input("You: ")
    if prompt.lower() == "quit":
        break

    # No model and no instructions here: both come from the agent.
    response = client.responses.create(
        conversation=conversation.id,
        input=prompt)

    print("Agent:", response.output_text)
