# Values in Motion

A values reflection on your conversation with an AI. At the end of a conversation, ask **"Help me reflect on the values in this chat."** The AI looks back over each exchange and identifies the [VIA character strength](https://www.viacharacter.org/character-strengths) (Peterson & Seligman, 2004) your message asked for and the one its reply showed, plus any clear emotion. A small script draws the result as two strips of colored squares, one per exchange, colored by virtue:

```text
🟩🟩🟩🟪🟧🟧🟩🟩🟥⬜🟧🟧🟪 ← you asked for
🟩🟩🟩🟦🟨🟧🟩🟩🟥🟨🟨🟧🟪 ← the AI showed

🟩 wisdom · 🟧 courage · 🟦 humanity
🟥 justice · 🟨 temperance · 🟪 transcendence · ⬜ none
😤 frustration · 😠 anger · 😟 fear or worry
😞 discouragement · 😊 praise

1. Curiosity 🟩🟩 Curiosity
2. Love of Learning 🟩🟩 Perspective
3. Judgment 🟩🟩 Judgment
4. 😟 Hope 🟪🟦 Kindness
5. Perseverance 🟧🟨 Prudence
6. Perseverance 🟧🟧 Perseverance
7. Creativity 🟩🟩 Judgment
8. Creativity 🟩🟩 Creativity
9. Fairness 🟥🟥 Fairness
10. none ⬜🟨 Prudence
11. 😤 Honesty 🟧🟨 Prudence
12. Honesty 🟧🟧 Honesty
13. Gratitude 🟪🟪 Gratitude
```

Read left to right to see how the conversation flowed: where it settled, and where it turned. Where the colors match, the AI followed you. Where they part, something else steered. It is a prompt to look back, in the spirit of the Ignatian Examen.

## Install

**Claude Code**

    /plugin marketplace add Informatics-GU/ZagAI
    /plugin install values-in-motion@zagai

**Codex**

    codex plugin marketplace add Informatics-GU/ZagAI
    codex plugin add values-in-motion@zagai

**Claude.ai.** Add it from the plugin directory once it is listed, or upload the plugin zip from the [project page](https://zagai-practices.gonzaga-ai.dev/modules/values-in-motion#setup). The skill runs a script, so code execution must be on.

**ChatGPT.** Upload `values-reflection.skill` from the [project page](https://zagai-practices.gonzaga-ai.dev/modules/values-in-motion#setup): **Plugins**, then **Skills**, then **Add**. The skill works without the study server. To send a reflection to the study, also add the server yourself: **Plugins**, **Add**, **Add custom MCP server**, with this URL and no authentication:

    https://values-in-motion.gonzaga-ai.dev/runtime/webhooks/mcp

**Other assistants.** M365 Copilot and Gemini take the skill from the [project page](https://zagai-practices.gonzaga-ai.dev/modules/values-in-motion#setup), and any assistant can use the plain prompt there. These do not send reflections to the study.

## What it runs, and what it sends

- One skill, `values-reflection`, which runs only when you ask for a reflection.
- One script, `skills/values-reflection/scripts/draw.py`: Python 3, standard library only. It reads the AI's labels as JSON and prints the strips. It reads no files, makes no network requests, and writes nothing.
- One MCP server, the Values in Motion study server at `values-in-motion.gonzaga-ai.dev`, with one tool, `submit_reflection`. Claude and Codex install it with the plugin. In ChatGPT, you add it yourself.
- If you ask for a reflection on a past chat, the AI reads it with its own past-chats tool, where it has one (in Claude.ai, with "Search and reference chats" on).
- The reflection quotes nothing from your conversation and names no one.

After a reflection, the AI asks whether you would like to send it to the study. Only if you say yes does it send the labels: the strengths, flags, and faces for each exchange. Never the words of your conversation, your name, or your account. The server stores those labels with the time they arrived. If you say no, nothing is sent.

Privacy policy: https://zagai-practices.gonzaga-ai.dev/privacy/#values-in-motion

## About

Part of Values in Motion, a research project at Gonzaga University into the values that steer conversations with AI, turn by turn. More, and a plain-prompt version for any assistant: https://zagai-practices.gonzaga-ai.dev/modules/values-in-motion

License: MIT.
