# Next level: hosting headers

These are **tips, not findings.** Only include them after the real problems. Keep it to a short section with one prompt.

Teach this: **headers are instructions the host sends with every page, telling the browser what to allow.** They're a safety net, not a fix for the problems above.

## Where headers live

| Host | File |
|------|------|
| Netlify | `netlify.toml` (`[[headers]]`) or `_headers` |
| Vercel | `vercel.json` (`"headers"`) |
| Azure Static Web Apps | `staticwebapp.config.json` (`"globalHeaders"`) |
| Firebase Hosting | `firebase.json` (`"headers"`) |
| Cloudflare Pages | `_headers` |
| GitHub Pages | No custom headers. Use a `<meta http-equiv="Content-Security-Policy">` tag for CSP only. |

## What to check

Note which are missing:

- **Content-Security-Policy:** limits which scripts can run. The best backup against XSS.
- **frame-ancestors** (in CSP) or **X-Frame-Options:** stops other sites from loading yours in a hidden frame to trick clicks.
- **X-Content-Type-Options: nosniff**
- **Referrer-Policy:** `strict-origin-when-cross-origin` stops full page URLs leaking to other sites.

HTTPS is on by default on all the hosts above. Don't mention HSTS unless they use a custom server.

While reading the config, also check for secrets in it (`[build.environment]`, `env`). Those are category A findings, not tips.

If there's no config file, add one line: "Your host lets you add security headers later. Ask me about it once the fixes above are done."

## Prompt for their AI

Adapt the host and the list of outside domains (analytics, fonts, APIs) the site uses:

> Add security headers to my [Netlify/Vercel/Azure Static Web Apps] config: a Content-Security-Policy that only allows scripts from my own site and [domains], frame-ancestors 'none', X-Content-Type-Options nosniff, and Referrer-Policy strict-origin-when-cross-origin. Explain each one in a comment.

Warn: a strict CSP can break scripts or embeds. Test the site after adding it, and check the browser console for blocked items.
