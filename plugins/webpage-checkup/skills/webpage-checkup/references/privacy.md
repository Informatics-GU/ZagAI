# Privacy, trackers, and personal data

Teach this: **every third-party script or embed tells that company who visited.** That's often fine. Visitors deserve to know.

Don't give legal advice. Don't say a law applies or doesn't. Point them to the people who decide (their school, employer, or a privacy office).

## Trackers [`trackers/analytics`, `trackers/session_replay`]

- List each tracker found, by company name.
- **Session recording** (Hotjar, Microsoft Clarity, FullStory, LogRocket, Mouseflow, Smartlook): 🟠 on pages with forms. They can record what people type. Suggest turning off recording on form pages or masking inputs.
- Ad pixels (Meta, TikTok, LinkedIn, X): note that they share visits with ad networks.
- If any tracker is present and there's no privacy page or note, suggest a short one: what's collected, by whom, why.

Fine: privacy-friendly analytics [`trackers/privacy_friendly`] like Plausible, Fathom, GoatCounter, Umami. Put in "What's fine".

## Embeds [`trackers/embeds`]

YouTube, Vimeo, Google Maps, chat widgets, social buttons, comment systems. List them. One tip only where it's easy: `youtube-nocookie.com` for YouTube.

## Forms and personal data [`third_party_forms`, `storage_and_transport`]

- Form services and webhooks (Formspree, Google Forms, Getform, Zapier, Make, Airtable, Discord webhooks): tell them where the data goes. Beginners often don't realize a third party stores it.
- **Discord or Slack webhook URLs in browser code** are secrets: anyone can post to the channel. 🔴 category A.
- `http://` form actions or API calls: 🟠. Data travels unencrypted.
- Tokens, emails, or personal data in `localStorage`: 🟡. Any script on the page can read it.
- `console.log` of personal data: 🟡. Remove before publishing.

## Student or sensitive records [`student_or_sensitive_fields`]

Flag forms or data that collect student IDs, grades, schedules, accommodations, or health, financial, or government ID details.

This section is about **collecting** data through forms. For records the page **shows or downloads** (data files, embedded reports, pasted rows), use `data-exposure.md`.

Say:

> This form collects [kind of data]. Check with your school or organization before collecting it. There may be rules (like FERPA for student records) about where it can be stored and who can see it.

Don't decide whether a law applies. If the data goes to a free form service or a public spreadsheet, say that plainly too.

## Prompt for their AI

> Add a short privacy note to my site's footer that lists what it collects ([trackers, form data]), which companies receive it, and why. Keep it in plain language, under 100 words.
