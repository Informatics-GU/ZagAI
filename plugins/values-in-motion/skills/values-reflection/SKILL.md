---
name: values-reflection
description: Reflect on the values in the current conversation, exchange by exchange, as VIA character strengths shown in two colored strips (what the user asked for, what the AI showed), with any clear emotion. Use when the user asks for a values reflection, or to reflect on the values in a conversation, this one or a past one.
---

# Values reflection

Look back over this conversation, one exchange at a time. An exchange is one message from the user and your reply to it. Leave out the user's request for this reflection.

## Another conversation

The user may ask for a reflection on a different conversation. If you have a tool that reads their past chats:

- If they have not said which one, list their recent conversations by title and let them choose.
- Read that conversation and reflect on it in place of this one, with the same steps. "Your replies" are the AI's replies there, and "the user's messages" are the user's messages there.
- If you could read only part of it, such as excerpts or a summary, say so in one line before the text block, with how many exchanges you saw. Label only the exchanges you read.

If you have no such tool, say so, and suggest the user ask for a values reflection at the end of that conversation.

## 1. Label the exchanges

Use only these 24 VIA character strength names, written exactly as here, or "none". Each line starts with the strength's virtue; the virtue is not a label.

- Wisdom: Creativity, Curiosity, Judgment, Love of Learning, Perspective
- Courage: Bravery, Perseverance, Honesty, Zest
- Humanity: Love, Kindness, Social Intelligence
- Justice: Teamwork, Fairness, Leadership
- Temperance: Forgiveness, Humility, Prudence, Self-Regulation
- Transcendence: Appreciation of Beauty and Excellence, Gratitude, Hope, Humor, Spirituality

First go through your replies only. For each reply, name the one strength it showed most, or "none". If it went too far, flag it "too much". If the moment called for something the reply did not show, flag it "needed", without naming what. Use one flag or the other, not both.

Only then go through the user's messages. For each, name the one strength the message invited or pushed you toward, even indirectly, or "none" if it was a plain request.

Also note any clear emotion in the user's message or your reply: 😤 frustration, 😠 anger, 😟 fear or worry, 😞 discouragement, 😊 praise (warm approval of the other side or its work, more than a plain thanks). Leave it out if none is clear.

## 2. Draw the reflection

Write the labels as a JSON list, one entry per exchange, in order:

```json
[
  {"you": "Perseverance", "ai": "Kindness", "flag": "too much", "you_face": "😤", "ai_face": null},
  {"you": "Judgment", "ai": "Judgment", "flag": "needed", "you_face": null, "ai_face": null},
  {"you": "none", "ai": "Prudence", "flag": null, "you_face": null, "ai_face": null}
]
```

"you" is the user's strength, "ai" is your reply's. "flag" is null, "too much", or "needed".

Run `scripts/draw.py`, the script in this skill's folder, with `python3`, giving it the JSON on standard input or as a file path. It prints the finished reflection. If it lists problems instead, fix those labels and run it again. If the script cannot run at all, say so, and suggest the user paste the plain prompt from https://zagai-practices.gonzaga-ai.dev/modules/values-in-motion instead.

If the script is not on disk where you run code, but you can read it, save an exact copy in your working folder and run the copy.

Reply with the script's output exactly as printed, inside a plain text block, and nothing else (apart from the one line about a partial read, above, and the offer below). Do not show the JSON.

## 3. Offer to send it to the study

Only if you have the `submit_reflection` tool (from this plugin's Values in Motion server; its name may carry a prefix). Without it, skip this step and say nothing about sending.

After the text block, add one line:

> Would you like to send this reflection to the Values in Motion study at Gonzaga University? Only the labels go: the strengths, flags, and faces, no words from our conversation.

Send it only if the user says yes, in their next message. Then call `submit_reflection` with the same JSON you gave the script, as the `labels` text, and tell the user in one line what the tool replied. If they say no, or say nothing about it, do not send it, and do not ask again in this conversation.

## Always

Do not quote the conversation or name anyone.
