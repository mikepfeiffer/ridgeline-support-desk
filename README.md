# Ridgeline Support Desk

Demo code for the **AI-901: Microsoft Azure AI Fundamentals** course.

Ridgeline Outfitters is a fictional outdoor gear store. Across Lessons 6 to 18 you
build the pieces of its AI support desk: a chat assistant, a returns agent, review
analysis, a voice line, image tools, and document processing.

Each lesson has one small file. Every script stands on its own, so you can run any
lesson without doing the earlier ones (except Lesson 10, which calls the agent you
create in Lesson 9).

> **Status: pre-release.** These demos are still being tested against Azure.

## The lessons

| Lesson | File | What it does |
|---|---|---|
| 6 | [06_first_prompts.md](06_first_prompts.md) | Deploy a model and try it in the playground |
| 7 | [07_prompts.md](07_prompts.md) | Compare four system messages |
| 8 | [08_chat.py](08_chat.py) | Chat with the support assistant |
| 9 | [09_agent_setup.md](09_agent_setup.md) | Build the returns agent in the portal |
| 10 | [10_agent_client.py](10_agent_client.py) | Talk to the returns agent from Python |
| 11 | [11_reviews.py](11_reviews.py) | Analyze customer reviews |
| 12 | [12_voice.py](12_voice.py) | Ask a question out loud and hear the answer |
| 13 | [13_voicemail.py](13_voicemail.py) | Reply to a customer voicemail |
| 14 | [14_images.py](14_images.py) | Describe a product photo and generate a poster |
| 15 | [15_shelf.py](15_shelf.py) | Find products in a shelf photo |
| 16 | [16_invoice.md](16_invoice.md) | Extract fields from an invoice in the portal |
| 17 | [17_media.py](17_media.py) | Extract information from a photo, a call, and a video |
| 18 | [18_extract.py](18_extract.py) | An invoice extraction application |

Files ending in `.md` are portal walkthroughs with no code. Files ending in `.py` are
Python scripts.

## What you need

- An Azure subscription
- Python 3.10 or later
- The [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli)
- In Microsoft Foundry: a Foundry resource and project, with these deployed as you
  reach each lesson:
  - a chat model that accepts images (Lesson 6 onward)
  - an audio model such as `gpt-audio-mini` (Lesson 13)
  - an image generation model from the `gpt-image` series (Lesson 14)
  - Content Understanding set up with its default models (Lessons 16 to 18)

Not every region offers every model. Check the model card before you create your resource.

## Setup

1. Download or clone this repo, and open a terminal in its folder.

2. Create a virtual environment and install the packages:

   ```
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to a new file named `.env`, and fill in your values. The
   comments in the file say where to find each one.

4. Sign in to Azure:

   ```
   az login
   ```

   Your account needs the **Azure AI User** role on the Foundry resource.

5. Run a lesson:

   ```
   python 08_chat.py
   ```

## Where the results go

Scripts that create files (a spoken reply, a generated image, an annotated photo)
save them in an `output` folder.

## Costs and cleanup

These demos use pay-as-you-go Azure services, so running them costs money. The
amounts are small for a few runs, but they are not zero. When you finish the course,
delete the resource group that holds your Foundry resource so nothing keeps billing.

## Sample data

Everything in `sample-data` is fictional and was created for this course. The audio
and images were generated with Azure Speech and Azure OpenAI image models.

## License

[MIT](LICENSE)
