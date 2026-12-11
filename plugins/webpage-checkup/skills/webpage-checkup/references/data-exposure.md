# Data exposure and who can see the page

Teach this first: **if the browser shows a number, the browser downloaded the data behind it.** A chart of totals can sit on top of a file with every row. Hiding a column, filtering rows, or only drawing a chart changes what's on screen, not what's downloaded. Anyone can open developer tools, go to the Network tab, and save the file.

Don't give legal advice or decide whether a law applies. Point them to the data owner, registrar, HR, or privacy office.

## 1. Who can see the page?

Compare what the page shows with who they said should see it.

| They said | Raw records about people | Totals and counts only |
|---|---|---|
| Anyone / public | 🔴 Remove before publishing | Fine, but check small groups (section 4) |
| People in the organization, a team, or only me | 🔴 if hosted somewhere public | 🟠 if hosted somewhere public; decide with the data owner |

**Public by default:** GitHub Pages, Netlify, Vercel, Cloudflare Pages, Firebase Hosting, Azure Static Web Apps (unless sign-in is set up), and a file emailed or posted in a shared drive.

Teach these points when they apply:

- **A secret or unlisted URL isn't protection.** Links get forwarded, pasted into chats, saved in browser history, and found by search engines.
- **GitHub Pages on a free account publishes the repository too.** Every data file committed there is public even if the page doesn't load it, and it stays in the history after you delete it.
- **A password typed into the page (checked in JavaScript) isn't a lock.** The data is already in the download. See category D in SKILL.md.

**When the page is meant only for some people**, the fix isn't in the code. It needs hosting that makes people sign in before anything downloads. Say:

> This page needs to be somewhere that checks who people are before it shows anything, usually your organization's sign-in. If your organization has an approved place for internal dashboards, use it. If not, ask IT or your data owner before publishing. Until then, publish only totals that are safe for anyone to see, or don't publish it.

Don't recommend a specific host as "approved". You may name examples of hosting with sign-in (Microsoft Entra sign-in on Azure Static Web Apps, Cloudflare Access, Netlify or Vercel password protection) as things to ask IT about, not as the answer.

## 2. Data files loaded by the page [`data_files`, `personal_data_in_code`]

For each entry in `data_files` with `likely_published: true`, or loaded by `fetch`/`import` in browser code:

- `sensitive_columns` not empty, or `email_values` / `ssn_like_values` above 0: it holds records about people. 🔴 if the page is or might be public.
- Columns the page never displays are still downloaded. Say which ones aren't used, if you can tell.
- Excel files (`.xlsx`) next to `index.html` in a plain HTML site are published even if no link points to them. Check every tab, not just the one used. The scanner reads only the first sheet's header.
- `personal_data_in_code`: records pasted into a script (`const students = [...]`). Same issue.

`columns_hidden` or `keys_hidden` means the scanner couldn't be sure the first row was a header, so it printed nothing that might be a person's data. Treat the file as unknown, not as safe. Read it yourself to judge, and report only what kinds of columns it has (for example "names and grades"), never the values.

`sensitive_columns` uses name matching. "Score" in a product table isn't sensitive. Read the column names in context before reporting.

**Fix:** create a summary file with only what the charts need (totals by group, not rows by person), load that, and remove the full file from the published folder. Never delete their original data; just keep it out of the published folder.

**Prompt for their AI:**

> My dashboard loads [file], which has a row for every [student/employee] with [columns]. Change it to load a new summary file with only [the totals the charts show]. Make the summary with a script I run on my computer, not in the page. Don't include names, IDs, emails, or any per-person rows in anything the page loads.

## 3. Data from outside sources [`public_data_sources`]

| Scan rule | What it means | Severity |
|---|---|---|
| `powerbi_publish_to_web` | Power BI "Publish to web": anyone on the internet with the link can see the report and its data, without signing in. Microsoft says not to use it for confidential data. | 🔴 if the data isn't meant to be public |
| `powerbi_secure_embed` | Secure embed: visitors must sign in with access. | Fine. "What's fine". |
| `tableau_public` | Everything on Tableau Public is public, and the data can often be downloaded. | 🔴 if not meant to be public |
| `google_sheet_published` | "Published to the web" sheet: anyone can read it, often every tab. | 🔴 if it holds personal data |
| `google_sheet_link` | A sheet link. Can't tell its sharing from the files. | "Check this yourself": is it "Anyone with the link"? |
| `looker_studio` | Looker Studio report. Sharing is set in Looker. | "Check this yourself" |
| `sharepoint_onedrive`, `file_share_link` | A shared file link. Anyone who gets the link may open it. | "Check this yourself": the link type and who can open it |
| `airtable_shared_view`, `smartsheet_published` | A public view of a base or sheet. | 🟠 if it holds personal data |
| `github_raw` | Data loaded from a GitHub repository, which is public on free accounts. | 🟠 if it holds personal data |

If the scan finds a source but you can't see its contents, don't guess. Say what the link type means and put "open it in a private browser window while signed out; if you can see the data, so can everyone" in "Check this yourself".

**Fix steps are theirs:** turn off "Publish to web", delete the embed code under "Manage embed codes" in Power BI, or switch to an embed that requires sign-in. Turning it off is the real fix; removing the iframe alone isn't, because the public link still works.

## 4. Small groups

Totals can still identify people. "1 student in the Art program who is a veteran" points to one person.

- `small_counts` above 0 means the summary has counts from 1 to 9.
- If the counts are about people and broken down by more than one category (program × gender × year), say so. 🟡, or 🟠 for student, health, or HR data.
- Don't set a rule for them. Say: "Many organizations hide or combine groups smaller than a set size (often 10). Ask your data owner what yours uses."

## 5. Filtering by user in the browser [`fake_security/client_filter_by_user`]

`data.filter(r => r.department === user.dept)` shows each person their own rows, but everyone downloads all rows. 🔴 when the rows are about people. The fix is a server or hosting with sign-in that sends each person only their data. A static page alone can't do it.
