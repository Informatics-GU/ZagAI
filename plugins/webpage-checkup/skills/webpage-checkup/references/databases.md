# Databases: Supabase and Firebase

Teach this first: **the public key is like the address of the building. The rules are the locks.** A public key is normal. Missing rules mean anyone with the key can read or change every row.

Never query, write to, or probe their live database. Judge only from files and what they tell you.

## Supabase

**What to look for:**

- SQL in `supabase/migrations/`, `supabase/*.sql`, or SQL pasted into docs.
- `table_without_rls_in_file`: a table created without `alter table ... enable row level security` in the same file. Check other migration files before reporting. RLS may be turned on elsewhere.
- `open_policy`: `using (true)` or `with check (true)`. Fine for truly public data (a list of blog posts). A problem for anything personal (profiles, messages, orders, emails).
- `disable row level security` anywhere.
- `service_role` anywhere in browser code. This key skips all rules. Always 🔴.

**If no SQL is in the upload:** you can't verify. Put it in "Check this yourself":

> In your Supabase dashboard, open **Table Editor**. Every table should show "RLS enabled". Then open **Authentication → Policies** and check that no policy on private data says `true` for everyone.

Note: tables made by an AI tool through the API don't get RLS by default. Tables made in the dashboard do.

**Prompt for their AI (adapt to the table):**

> Turn on Row Level Security for every table in my Supabase project. Add policies so users can only read and change their own rows, matched on auth.uid(). Public tables like [name] can stay readable by everyone but not writable. Show me the SQL before running it.

## Firebase

**What to look for:**

- `firestore.rules`, `database.rules.json`, `storage.rules`.
- `open_rule`: `allow read, write: if true`, `".read": true` / `".write": true` on user data, or test-mode rules with a date (`request.time < timestamp.date(...)`). Test mode opens everything until that date.
- `allow write: if request.auth != null` on shared data. Any signed-in user can change anyone's data. 🟠.

**If no rules file is in the upload:** put it in "Check this yourself":

> In the Firebase console, open **Firestore Database → Rules** (and **Storage → Rules**). If you see `if true` or a date in the rules, your data is open.

**Prompt for their AI:**

> Rewrite my Firestore security rules so users can only read and write their own documents, matched on request.auth.uid. Remove any test-mode or "if true" rules. Explain each rule in a comment.

## Other backends

Airtable, Google Sheets, Notion or similar used as a database with a key in the browser: the key usually gives full access to the whole base. Treat as 🔴 category A.
