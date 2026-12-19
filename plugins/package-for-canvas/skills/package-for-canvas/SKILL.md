---
name: package-for-canvas
description: Package a static HTML dashboard or web page as a SCORM file to upload to a Canvas course, so it is shown inside the course. Use when the person asks to put, add, upload, host or embed a dashboard or page they built with you in Canvas, a Canvas course or module, or the LMS, or asks for a SCORM package.
---

# Package a dashboard for Canvas

Canvas hosts SCORM packages: a ZIP of web files that Canvas shows inside a course. This skill turns a static dashboard folder into a SCORM 1.2 ZIP. The person uploads it to their course; Claude cannot upload to Canvas.

The package hosts the dashboard. When someone opens it, it tells Canvas the page was opened. It does not send answers, scores or anything else. What Canvas records and shows is up to Canvas and the course's settings.

If the person wants a public link instead, or as well, and a `publish-dashboard` skill is installed, use it.

## Who can see it

Anyone who can open the page in Canvas can see the dashboard and every file in the ZIP, including its data files, and can save them. Who that is depends on the course's settings. Before packaging, check the data with the person:
- Include individual students' information (names, IDs, emails, grades) only if everyone who can open the page may see it.
- Leave out credentials, API keys and tokens.
- Ask about anything else that looks confidential.

## Build the dashboard

- Put the site in one folder with `index.html` directly inside it, and a `<head>` section in `index.html`.
- Use relative paths for everything (`app.js`, `data/values.json`), never a leading `/`: Canvas serves the package from its own address, and `/` points elsewhere.
- Load anything from outside the package over `https://`; browsers block `http://` content inside Canvas. Prefer bundling libraries as local files, so the dashboard does not depend on a CDN.
- Static files only: there is no server (no PHP, Python or databases). Load data from files in the folder, with `fetch("data/values.json")`.
- Leave out `imsmanifest.xml` and ZIP files: the script writes the package's own.
- Keep the layout working in a frame about 1000 pixels wide; Canvas may show it inside the course page.

## Package

```sh
python3 <this skill>/scripts/package_scorm.py <folder> <name>-scorm.zip --title "Title shown in Canvas"
```

The script checks the folder against the rules above and lists anything to fix. It does not change the folder: the ZIP gets `imsmanifest.xml`, `scorm-completion.js` and a copy of `index.html` that loads it. Without `--title` it uses the page's `<title>`. Re-run it after every change to the dashboard.

To preview, open the folder's `index.html` in a browser as usual (through a local web server if it loads data files). The added script does nothing outside an LMS.

## Finish: give the person the ZIP and the Canvas steps

Always end by giving the person the ZIP (in claude.ai or Copilot, as a file to download) and the steps below, in your reply. Most people will not look up the steps anywhere else, so your reply is their guide. Give the first-upload steps for a new dashboard, and the update steps when the package replaces one already in Canvas. Keep the steps short, and keep each one.

### First upload

1. In the course, open **SCORM** in the course menu. If it is not there, check **Settings → Navigation**: it may be hidden. Hidden is fine and usual, since students do not use that link. If SCORM is not listed in Navigation at all, the course's Canvas admins need to turn on the SCORM tool.
2. Upload the ZIP **without unzipping it**.
3. Choose **page** as the import type. The dashboard becomes a course page and does not appear in the gradebook. Choosing a graded assignment instead adds a gradebook column. The import type cannot be changed later; to change it, delete the package on the SCORM page and upload it again.
4. The new page starts unpublished. Find it under **Pages** and publish it, and add it to a module (**+** on the module, then **Page**) if students work through Modules.
5. Check it in **Student View**: the dashboard should load with its data.

### Update

Canvas cannot replace a package: every upload makes a new package and a new page. To update:
1. Package the new version and upload it on the SCORM page, again as a page, and publish the new page.
2. Put the new page where students reach the old one: in the module, remove the old page and add the new one, and update any links to it.
3. Then delete the old package on the SCORM page. Deleting a package also deletes its page, so do this last.

Links to the old page elsewhere (announcements, the syllabus, other pages) break when it is deleted. Suggest linking students to the dashboard from one module item only, so an update means changing one place.

## When something goes wrong

- **The dashboard is blank or missing its data in Canvas**: usually a path starting with `/`, an `http://` link, or a file missing from the folder. Check the browser console in Student View, fix the folder, and package again.
- **Canvas rejects the upload**: make sure the person uploaded the ZIP the script made, unchanged, not a re-zipped or unzipped copy. Canvas may refuse packages over 500 MB.
- **It works for the teacher but students cannot see it**: the page is not published, or its module is not.
