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

- An Azure subscription where you have the **Owner** role (a personal or free trial
  subscription gives you this)
- Python 3.10 or later
- The [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli), version
  2.80.0 or later. Check with `az version`, and update with `az upgrade`.

## Setup

There are five steps: get the code, create your Foundry resource, install the Python
packages, fill in your `.env` file, and run a lesson.

### Step 1: Get the code

Download or clone this repo, and open a terminal in its folder.

### Optional: let an AI coding assistant help

If you use an AI coding assistant such as Claude Code or OpenAI Codex, it can walk
you through Steps 2 to 5. This is optional. Every step below also works by hand.

Open the assistant in this repo's folder and paste in this prompt:

```text
I'm a student in the AI-901 course and I want to follow along with the demos
in this repo. Please help me get this computer set up.

Start by reading README.md. Then take me through its Setup steps, one at a time:

1. Check that I have Python 3.10 or later and Azure CLI 2.80.0 or later. If
   either is missing or too old, tell me how to install it on my operating
   system and wait until I've done it.
2. Create the Python virtual environment and install the packages in
   requirements.txt.
3. Copy .env.example to .env, unless I already have a .env file.
4. Help me sign in with "az login" and create the Foundry resource and project
   from Step 2 of the README. Change the commands to suit my terminal, for
   example PowerShell on Windows. Ask me for a unique resource name first.
5. Put the project endpoint and resource endpoint into my .env file.

Rules:
- I may not have a development background. Explain each step in plain language
  before you do it.
- Ask me before you install anything or create anything in Azure. Azure
  resources cost money.
- Never show or read my key. Give me the command that prints it, and I'll paste
  it into .env myself.
- Don't deploy any models. I'll do that in the Foundry portal during the lessons.
- Don't change the lesson files.

When you finish, tell me what is set up, what I still need to do myself, and
how to run the Lesson 8 script.
```

Read what the assistant plans to do before you approve each step. It works on your
computer and in your Azure subscription.

### Step 2: Create your Foundry resource

A Foundry resource is the Azure resource that all the demos use. You can create it
in the Foundry portal, as Lesson 6 shows, or with the Azure CLI commands below.

Run these commands in a **Bash** terminal: the macOS or Linux terminal, WSL on
Windows, or [Azure Cloud Shell](https://shell.azure.com). They don't work as
written in Windows PowerShell.

First, choose your names. The resource name must be unique across all of Azure, so
add your initials or a few numbers to it.

```bash
RG=ridgeline-demo-rg
RESOURCE=ridgeline-demo-abc123        # change this to something unique
PROJECT=ridgeline-support-desk
LOCATION=westus3
```

Then sign in and create everything:

```bash
az login

# 1. A resource group to hold everything
az group create --name $RG --location $LOCATION

# 2. The Foundry resource
az cognitiveservices account create \
    --name $RESOURCE \
    --resource-group $RG \
    --kind AIServices \
    --sku S0 \
    --location $LOCATION \
    --custom-domain $RESOURCE \
    --assign-identity \
    --allow-project-management true

# 3. A project inside the resource
az cognitiveservices account project create \
    --name $RESOURCE \
    --resource-group $RG \
    --project-name $PROJECT \
    --location $LOCATION

# 4. Permission for your own account to call the models and tools
az role assignment create \
    --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
    --assignee-object-id $(az ad signed-in-user show --query id -o tsv) \
    --assignee-principal-type User \
    --scope $(az cognitiveservices account show --name $RESOURCE --resource-group $RG --query id -o tsv)
```

If step 2 fails with `CustomDomainInUse`, someone else already has that name. Change
`RESOURCE` and run step 2 again.

The long ID in step 4 is the **Foundry User** role, which older pages call
**Azure AI User**.

Keep this terminal open. Step 4 below uses the same names.

These commands create the resource and project only. You deploy models in the
portal as you reach each lesson:

| Lesson | What to deploy or set up |
|---|---|
| 6 | A chat model that accepts images |
| 13 | An audio model, such as `gpt-audio-mini` |
| 14 | An image generation model from the `gpt-image` series |
| 16 | Content Understanding, with its default models |

Not every region offers every model. If a model isn't available in your region,
the portal tells you when you try to deploy it.

### Step 3: Install the Python packages

```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Step 4: Fill in your `.env` file

The scripts read your settings from a file named `.env`. Each person has their own,
because it holds the details of your own Azure resource.

1. Make a copy of `.env.example` and name the copy `.env`:

   ```
   cp .env.example .env             # Windows: copy .env.example .env
   ```

2. Open `.env` in a text editor and replace each placeholder with your own value.
   Don't put quotes or spaces around the values.

| Setting | What it is | Where to find it |
|---|---|---|
| `FOUNDRY_PROJECT_ENDPOINT` | The address of your project | Command below, or the project's Home page in the Foundry portal |
| `FOUNDRY_RESOURCE_ENDPOINT` | The address of your resource | The project endpoint with `/api/projects/...` removed from the end |
| `FOUNDRY_KEY` | The key for your resource | Command below |
| `CHAT_MODEL` | Your chat deployment name | The name you chose when you deployed the model in Lesson 6 |
| `AUDIO_MODEL` | Your audio deployment name | The name you chose in Lesson 13 |
| `IMAGE_MODEL` | Your image deployment name | The name you chose in Lesson 14 |
| `AGENT_NAME` | Your agent's name | The name you gave the agent in Lesson 9 |
| `CU_COMPLETION_MODEL` | The model Content Understanding uses | The name of a model set as a default in Content Understanding setup (Lesson 16) |

To get the project endpoint and the key, run these in the terminal from Step 2:

```bash
# FOUNDRY_PROJECT_ENDPOINT
az cognitiveservices account project show \
    --name $RESOURCE --resource-group $RG --project-name $PROJECT \
    --query 'properties.endpoints."AI Foundry API"' --output tsv

# FOUNDRY_KEY
az cognitiveservices account keys list \
    --name $RESOURCE --resource-group $RG --query key1 --output tsv
```

A finished file looks like this:

```
FOUNDRY_PROJECT_ENDPOINT=https://ridgeline-demo-abc123.services.ai.azure.com/api/projects/ridgeline-support-desk
FOUNDRY_RESOURCE_ENDPOINT=https://ridgeline-demo-abc123.services.ai.azure.com
FOUNDRY_KEY=0123456789abcdef0123456789abcdef
CHAT_MODEL=my-chat-model
AUDIO_MODEL=my-audio-model
IMAGE_MODEL=my-image-model
AGENT_NAME=ridgeline-returns-agent
CU_COMPLETION_MODEL=gpt-5.2
```

You don't need every value on day one. For Lesson 8 you only need
`FOUNDRY_PROJECT_ENDPOINT` and `CHAT_MODEL`. Fill in the others when you reach the
lesson that uses them.

**Keep your `.env` file private.** Your key lets anyone use your Azure resource at
your cost. Git is set up to ignore the file, so it won't be uploaded if you push
this repo. Don't paste the key into chats, emails, or screenshots.

### Step 5: Run a lesson

Sign in to Azure if you haven't already in this terminal, then run a script:

```
az login
python 08_chat.py
```

## Where the results go

Scripts that create files (a spoken reply, a generated image, an annotated photo)
save them in an `output` folder.

## Costs and cleanup

These demos use pay-as-you-go Azure services, so running them costs money. The
amounts are small for a few runs, but they are not zero. When you finish the course,
delete the resource group so nothing keeps billing:

```bash
az group delete --name ridgeline-demo-rg --yes --no-wait
```

## Sample data

Everything in `sample-data` is fictional and was created for this course. The audio
and images were generated with Azure Speech and Azure OpenAI image models.

## Disclaimer

This code is for demonstration and education only. It is written to be short and
easy to read, not to be secure, complete, or ready for production use. Don't use it
as-is in a real application.

- **No warranty.** The code and sample data are provided "as is", without warranty
  of any kind. The authors are not liable for any claim, damages, or other
  liability that comes from using this repo. The [MIT license](LICENSE) has the
  full terms.
- **Your Azure subscription is your responsibility.** You are responsible for any
  charges on your account, for keeping your keys private, and for deleting the
  resources you create.
- **You are responsible for what you do with it.** That includes any data you send
  to the AI services, how you use what they return, and following the terms of the
  services you use. AI models can give wrong or inappropriate answers.
- **No guarantee of exam results.** This repo supports a training course. Working
  through it does not guarantee that you will pass any certification exam.
- **Not affiliated with Microsoft.** This is an independent project and is not
  endorsed or sponsored by Microsoft. Microsoft, Azure, and Microsoft Foundry are
  trademarks of the Microsoft group of companies.
- **Everything here is fictional.** Ridgeline Outfitters, its customers, and its
  suppliers are made up. Any resemblance to real companies or people is
  coincidental.

## License

[MIT](LICENSE)
