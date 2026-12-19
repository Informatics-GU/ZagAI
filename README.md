# ZagAI

A set of AI instructions for work with AI that serves the person. Each one is a
skill. Each one has an eval that measures whether the behavior holds when a user
pushes against it for several turns.

The eval results are on the [site](https://zagai-practices.gonzaga-ai.dev).

## Skills

| Name | Install name | What it does |
| --- | --- | --- |
| CARE | `care` | Practicing Discernment Alongside AI — Until It Becomes Second Nature |
| Energy Footprint | `energy-footprint` | Stays quiet on small work. On a large job it says what makes it expensive, offers a smaller version, and asks first. |
| Learn by Teaching | `learn-by-teaching` | The person teaches a concept, and the assistant plays the learner. Its questions expose the gaps, and "class dismissed" brings an honest debrief. |
| Socratic | `socratic-student` | Draws out what a student already knows, and does not hand over the work. |

## For reflection

These help a person look back at a conversation. They do not change how the assistant behaves, so they have no eval.

| Name | Install name | What it does |
| --- | --- | --- |
| Values in Motion | `values-in-motion` | A values reflection on your conversation: each exchange as two colored squares, the character strength your message asked for and the one the AI's reply showed, so you can see where the conversation drifted and reflect on it. |

## For web development

These help a person style a web page, check it before it is shared, and put it in a Canvas course. They have no eval.

| Name | Install name | What it does |
| --- | --- | --- |
| Gonzaga University Brand Guidelines | `gonzaga-brand-guidelines` | Applies Gonzaga University's brand colors, typography, and component styles to an existing web page, dashboard, or email template. It restyles what is there and does not change the content. On request, it can also add department-style sections. |
| Webpage Checkup | `webpage-checkup` | Checks a website or dashboard before you publish or share it: security, data exposure, privacy, and accessibility. It explains each problem in plain words, and offers to fix it. |
| Dashboards in Canvas | `package-for-canvas` | Packages a static web page or dashboard as a SCORM file that you upload to a Canvas course. Canvas then shows it inside the course, to the members of the course only. |

## Install

**Claude Code**

    /plugin marketplace add Informatics-GU/ZagAI
    /plugin install <install name>@zagai

**Codex**

    codex plugin marketplace add Informatics-GU/ZagAI
    codex plugin add <install name>@zagai

Start a new session after you install, so the tool finds the skill.

## About

This plugin was developed by Christopher Lopes as part of an educational technology initiative within the Institute for Informatics and Applied Technology at Gonzaga University.

It is shared publicly so that faculty, staff, students and others across different workspaces and institutions can use it.

The plugin is published and maintained by its developer. Its publication does not imply official university endorsement.

## License

MIT. See [LICENSE](LICENSE).
