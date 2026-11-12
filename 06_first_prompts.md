# Lesson 6: Deploy a model and try it in the playground

There is no code in this lesson. Everything happens in the Foundry portal.

1. Create a Foundry resource and a project.
2. Deploy a chat model. Write down the deployment name: it goes in `CHAT_MODEL` in your `.env` file.
3. Open the deployment in the chat playground and try these prompts.

## Prompts to try

```
What should I pack for a two-day hike in the mountains in October?
```

```
I bought a tent three weeks ago and one of the poles snapped. What can I do?
```

Notice that the model answers the second question with general advice. It knows
nothing about Ridgeline Outfitters or its returns policy. Lessons 7 and 9 fix that.

## Then change the system message

Paste this into the instructions box and ask the second question again:

```
You are a support assistant for Ridgeline Outfitters, an outdoor gear store.
Be friendly and brief. If you don't know a store policy, say so.
```

## Finally, review the deployment

Open the deployment details and find: the deployment name, the deployment type,
the tokens-per-minute limit, the guardrail, and the endpoint.
