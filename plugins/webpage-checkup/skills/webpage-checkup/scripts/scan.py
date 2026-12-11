#!/usr/bin/env python3
"""
scan.py - find security, data-exposure, privacy, and accessibility *candidates*
in a static website or dashboard project.

This script does not judge. It finds lines worth a look and prints them as
JSON. Claude reads each candidate in context and decides what is real.

Usage:
    python3 scan.py <folder-or-zip> [--audit] [--max-per-rule N]

Threat model:
    - What it protects: this script's output must not carry the secrets and
      personal data of the scanned files. The AI may still open a file
      itself; SKILL.md tells it never to repeat a full secret.
    - How: a secret finding prints only the key's shape (its prefix and last
      4 characters), never the line. Data files are summarized (column names
      and counts), never printed. Every other snippet is masked: known key
      formats, secret-looking assignments, long random strings, emails, and
      ID numbers. Masking is a second guard. It cannot catch every format.
    - Out of scope: a hostile project. The files are the person's own, and
      the script runs in their own session. The zip and file size limits
      only stop an accidental huge file.

Safety:
    - Never runs the project's code. No npm install, no builds.
    - --audit copies only package.json + package-lock.json to a fresh temp
      folder and runs `npm audit --package-lock-only` there, so the project's
      own .npmrc or scripts are never used.

Standard library only.
"""

import argparse
import colorsys
import csv
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from html.parser import HTMLParser

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

SKIP_DIRS = {"node_modules", ".git", ".svn", ".hg", ".next", "__pycache__",
             ".venv", "venv", ".cache", ".parcel-cache", ".turbo", "__MACOSX"}
TEXT_EXT = {".html", ".htm", ".js", ".mjs", ".cjs", ".jsx", ".ts", ".tsx",
            ".vue", ".svelte", ".astro", ".json", ".toml", ".yaml", ".yml",
            ".env", ".md", ".txt", ".rules", ".sql", ".map", ".php", ".xml",
            ".css", ".scss", ".njk", ".liquid", ".hbs", ".ejs", ".py", ".sh",
            ".csv", ".tsv", ".geojson"}
MARKUP_EXT = {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".astro",
              ".njk", ".liquid", ".hbs", ".ejs", ".php"}
STYLE_EXT = {".css", ".scss", ".html", ".htm", ".vue", ".svelte", ".astro"}
DATA_EXT = {".csv", ".tsv", ".json", ".geojson", ".xlsx", ".xls", ".xlsm",
            ".ods", ".accdb", ".mdb", ".sqlite", ".sqlite3", ".db", ".parquet"}
NOT_DATA_JSON = {"package.json", "package-lock.json", "tsconfig.json", "jsconfig.json",
                 "manifest.json", "composer.json", "components.json", "renovate.json",
                 "firebase.json", "vercel.json", "staticwebapp.config.json",
                 "database.rules.json", ".eslintrc.json", ".prettierrc.json",
                 "app.json", "deno.json", "turbo.json", "nx.json", "lerna.json"}
MAX_FILE_BYTES = 5 * 1024 * 1024
# An uploaded zip may claim small sizes and unpack to far more.
MAX_ZIP_BYTES = 200 * 1024 * 1024
MAX_ZIP_ENTRIES = 5000
DEPLOY_DIR_NAMES = {"dist", "build", "out", "public", "_site", "www", "docs"}
SNIPPET_RADIUS = 60

# ---------------------------------------------------------------------------
# Secret patterns. Matches are masked before printing.
# ---------------------------------------------------------------------------

SECRET_RULES = [
    ("openai_key",       r"sk-(?:proj-|svcacct-|admin-)?[A-Za-z0-9_\-]{20,}"),
    ("anthropic_key",    r"sk-ant-[A-Za-z0-9_\-]{20,}"),
    ("stripe_secret",    r"(?:sk|rk)_live_[A-Za-z0-9]{16,}"),
    ("github_token",     r"(?:ghp|gho|ghs|ghu)_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}"),
    ("slack_token",      r"xox[abposr]-[A-Za-z0-9\-]{10,}"),
    ("aws_access_key",   r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    ("private_key",      r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    ("supabase_service", r"service_role"),
    ("groq_key",         r"gsk_[A-Za-z0-9]{20,}"),
    ("hf_token",         r"hf_[A-Za-z0-9]{30,}"),
    ("sendgrid_key",     r"SG\.[A-Za-z0-9_\-]{16,}\.[A-Za-z0-9_\-]{16,}"),
    ("airtable_pat",     r"\bpat[A-Za-z0-9]{14}\.[a-f0-9]{64}\b"),
    ("google_oauth_secret", r"GOCSPX-[A-Za-z0-9_\-]{20,}"),
    ("webhook_url",      r"https://(?:discord(?:app)?\.com/api/webhooks|hooks\.slack\.com/services)/[A-Za-z0-9_/\-]+"),
]

# Public by design. Reported so Claude can say "this is fine".
# Careful: Gemini API keys also start with AIza. See SKILL.md category A.
PUBLIC_RULES = [
    ("firebase_config",    r"firebaseConfig|apiKey\s*:\s*[\"']AIza"),
    ("google_api_key",     r"AIza[0-9A-Za-z_\-]{35}"),
    ("stripe_publishable", r"pk_(?:live|test)_[A-Za-z0-9]{16,}"),
    ("supabase_client",    r"createClient\s*\(|supabase\.co"),
]

# ---------------------------------------------------------------------------
# Code patterns (not secrets). Checked line by line.
# ---------------------------------------------------------------------------

BROWSER_PREFIX = r"(?:VITE_|NEXT_PUBLIC_|REACT_APP_|PUBLIC_|GATSBY_|EXPO_PUBLIC_)"
SECRETY_NAME = r"[A-Z0-9_]*(?:SECRET|PRIVATE|PASSWORD|SERVICE_ROLE|OPENAI|ANTHROPIC|CLAUDE|GEMINI|GROQ|STRIPE_SECRET|TOKEN|API_KEY|AIRTABLE|AZURE)[A-Z0-9_]*"

CODE_RULES = {
    "secrets": [
        ("browser_build_var_secret", BROWSER_PREFIX + SECRETY_NAME),
        ("auth_header_in_browser",   r"[\"'](?:Authorization|x-api-key|api-key|Ocp-Apim-Subscription-Key)[\"']\s*:"),
        ("hosting_config_env",       r"^\s*\[build\.environment\]|\"env\"\s*:\s*\{"),
    ],
    "ai_api_direct": [
        ("ai_api_endpoint", r"api\.openai\.com|api\.anthropic\.com|generativelanguage\.googleapis\.com|api\.groq\.com|openrouter\.ai/api|api\.mistral\.ai|api\.cohere\.ai|openai\.azure\.com|cognitiveservices\.azure\.com|models\.inference\.ai\.azure\.com|api-inference\.huggingface\.co"),
    ],
    "public_data_sources": [
        ("powerbi_publish_to_web", r"app\.powerbi\.com/view\?r="),
        ("powerbi_secure_embed",   r"app\.powerbi\.com/(?:reportEmbed|groups/)"),
        ("tableau_public",         r"public\.tableau\.com"),
        ("google_sheet_published", r"docs\.google\.com/spreadsheets/d/e/|docs\.google\.com/spreadsheets/[^\s\"'`]*(?:output=(?:csv|tsv|xlsx)|/gviz/tq|/export\?)"),
        ("google_sheet_link",      r"docs\.google\.com/spreadsheets/d/(?!e/)"),
        ("looker_studio",          r"lookerstudio\.google\.com|datastudio\.google\.com"),
        ("sharepoint_onedrive",    r"sharepoint\.com/:[a-z]:/|1drv\.ms/|onedrive\.live\.com"),
        ("airtable_shared_view",   r"airtable\.com/(?:embed/)?(?:app\w+/)?shr\w+"),
        ("smartsheet_published",   r"publish\.smartsheet\.com"),
        ("file_share_link",        r"dl\.dropboxusercontent\.com|dropbox\.com/s(?:cl)?/|app\.box\.com/s/|drive\.google\.com/(?:file/d|uc\?)"),
        ("github_raw",             r"raw\.githubusercontent\.com|gist\.githubusercontent\.com"),
    ],
    "fake_security": [
        ("password_compare", r"(?:password|passcode|passwd|\bpin|secret)\w*\s*(?:===?|!==?)\s*[\"'`]"),
        ("hardcoded_password", r"\b(?:const|let|var)\s+\w*(?:password|passcode|passwd|pin|accesscode)\w*\s*=\s*[\"'`][^\"'`]+[\"'`]"),
        ("admin_flag",       r"\b(?:isAdmin|is_admin|isPremium|isPaid|role)\s*(?:===?|=)\s*(?:true|[\"'`]admin)"),
        ("client_price",     r"\b(?:price|total|amount)\s*[:=].*(?:checkout|stripe|payment)"),
        ("client_filter_by_user", r"\.filter\s*\(.*(?:user|email|owner|department|dept|instructor|advisor|role)\w*\s*===?"),
    ],
    "xss_sinks": [
        ("innerHTML",        r"\.(?:innerHTML|outerHTML)\s*\+?=(?!=)"),
        ("insertAdjacentHTML", r"insertAdjacentHTML\s*\("),
        ("document_write",   r"document\.write(?:ln)?\s*\("),
        ("eval",             r"(?<![\w.])eval\s*\(|new\s+Function\s*\("),
        ("settimeout_string", r"set(?:Timeout|Interval)\s*\(\s*[\"'`]"),
        ("react_dangerous",  r"dangerouslySetInnerHTML"),
        ("vue_v_html",       r"\bv-html\s*="),
        ("svelte_html",      r"\{@html\b"),
        ("astro_set_html",   r"\bset:html\s*="),
        ("jquery_html",      r"\.html\s*\(\s*[^)\s]"),
        ("href_from_data",   r"\.(?:href|src)\s*=\s*(?![\"'`])\w"),
    ],
    "markdown": [
        ("markdown_lib",     r"\bmarked\s*(?:\.parse)?\s*\(|markdown-?it|new\s+showdown|from\s+[\"'](?:marked|markdown-it|showdown|snarkdown|micromark)[\"']"),
        ("dompurify",        r"DOMPurify|dompurify|sanitize-html|isomorphic-dompurify"),
    ],
    "redirects_messages": [
        ("redirect_from_param", r"(?=(?:window\.)?location)(?=.*(?:searchParams|URLSearchParams|\.get\(|location\.search|location\.hash))(?:window\.)?location(?:\.href|\.replace|\.assign)?\s*(?:=(?!=)|\()"),
        ("message_listener",    r"addEventListener\s*\(\s*[\"']message[\"']|onmessage\s*="),
    ],
    "storage_and_transport": [
        ("localstorage_token", r"(?:localStorage|sessionStorage)\.setItem\s*\(\s*[\"'`][^\"'`]*(?:token|jwt|auth|session|password|email)"),
        ("console_log_pii",    r"console\.log\s*\(.*(?:email|password|phone|ssn|address|token|student)"),
        ("plain_http",         r"(?:fetch\s*\(|action\s*=|axios\.\w+\s*\(|src\s*=)\s*[\"'`]http://(?!localhost|127\.0\.0\.1)"),
    ],
    "third_party_forms": [
        ("form_service", r"formspree\.io|docs\.google\.com/forms|forms\.office\.com|forms\.microsoft\.com|getform\.io|formsubmit\.co|basin\.|hooks\.zapier\.com|hook\.\w+\.make\.com|airtable\.com/v0|api\.sheetbest|sheet\.best|sheetdb\.io|webhook\.site|script\.google\.com/macros"),
    ],
    "trackers": [
        ("analytics",      r"googletagmanager\.com|google-analytics\.com|gtag\s*\(|connect\.facebook\.net|fbq\s*\(|analytics\.tiktok\.com|snap\.licdn\.com|static\.ads-twitter\.com|segment\.com/analytics|cdn\.mxpnl\.com|posthog"),
        ("session_replay", r"hotjar|clarity\.ms|fullstory|logrocket|mouseflow|smartlook|inspectlet"),
        ("privacy_friendly", r"plausible\.io|usefathom\.com|cdn\.usefathom|simpleanalytics|goatcounter|umami"),
        ("embeds",         r"youtube\.com/embed|youtube-nocookie|player\.vimeo\.com|maps\.google|google\.com/maps/embed|platform\.twitter\.com|widget\.intercom|tawk\.to|crisp\.chat|disqus"),
    ],
    "student_or_sensitive_fields": [
        ("sensitive_field", r"(?:name|id|placeholder)\s*=\s*[\"'][^\"']*(?:student.?id|studentnumber|emplid|employee.?id|gpa|grade|accommodation|disability|ssn|social.?security|dob|date.?of.?birth|diagnos|medical|passport|bank|salary)[^\"']*[\"']"),
    ],
    "accessibility": [
        ("viewport_zoom_blocked", r"user-scalable\s*=\s*(?:no|0)|maximum-scale\s*=\s*1(?:\.0)?\b"),
        ("positive_tabindex",     r"tab[iI]ndex\s*=\s*[{\"']*\s*[1-9]"),
        ("focus_outline_removed", r"outline\s*:\s*(?:none|0)\b"),
        ("motion_or_refresh",     r"<meta[^>]*http-equiv\s*=\s*[\"']refresh|<marquee|<blink|\bautoplay\b|set(?:Interval|Timeout)\s*\(.*location\.reload"),
        ("chart_library",         r"new\s+Chart\s*\(|chart\.js|\bd3\.(?:select|scale)|Plotly\.(?:newPlot|react)|echarts\.init|Highcharts\.chart|google\.visualization|from\s+[\"']recharts[\"']|new\s+ApexCharts|vegaEmbed|<(?:LineChart|BarChart|PieChart|AreaChart)\b"),
    ],
}

# Rules where a single finding per file is enough.
ONCE_PER_FILE = {"accessibility/chart_library"}

CDN_SCRIPT_TAG = re.compile(r"<script\b[^>]*\bsrc\s*=\s*[\"'](https?:)?//[^\"']+[\"'][^>]*>", re.I)
CDN_LINK_TAG = re.compile(r"<link\b[^>]*\brel\s*=\s*[\"']stylesheet[\"'][^>]*\bhref\s*=\s*[\"'](https?:)?//[^\"']+[\"'][^>]*>", re.I)
JQUERY_VERSION = re.compile(r"jquery[-.@/](\d+)\.(\d+)(?:\.(\d+))?", re.I)

JUNK_FILE = re.compile(r"(^\.env(\..+)?$)|(\.map$)|(\.bak$)|(\.old$)|(\.orig$)|(\.sql$)|(\.zip$)|(\.tar(\.gz)?$)|(\.sqlite3?$)|(\.db$)|(\.accdb$)|(\.mdb$)|(~$)|(^~\$)")

DB_RULE_FILES = {"firestore.rules", "database.rules.json", "storage.rules"}
HOSTING_FILES = {"netlify.toml", "_headers", "_redirects", "vercel.json",
                 "staticwebapp.config.json", "firebase.json", "amplify.yml", "CNAME"}
LOCK_FILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lockb"}

# ---------------------------------------------------------------------------
# Personal data patterns (for data files and inline data)
# ---------------------------------------------------------------------------

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b")
SSN_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
SENSITIVE_COLUMN = re.compile(
    r"(?:^|[_\s\-.])?(?:student.?(?:id|number|no|name)|emplid|employee.?(?:id|name)|staff.?id|"
    r"ssn|social.?sec|sin\b|dob|birth|age\b|gpa|grades?\b|score|mark|exam|"
    r"e-?mail|phone|mobile|address|street|zip|postal|"
    r"gender|sex\b|ethnic|race\b|disab|accommodat|iep\b|504|medical|health|diagnos|"
    r"salary|wage|pay\b|compensation|bank|account.?(?:no|number)|"
    r"first.?name|last.?name|full.?name|surname|given.?name|^name$|"
    r"passport|license|visa|citizenship|religion|financial.?aid|pell|fafsa|discipline|conduct)",
    re.I)

# ---------------------------------------------------------------------------
# Masking
# ---------------------------------------------------------------------------

# A Google key is public by design, but it is still masked in what is shown.
MASKED_RULES = SECRET_RULES + [r for r in PUBLIC_RULES if r[0] == "google_api_key"]
ALL_SECRET_RE = re.compile("|".join(f"(?:{p})" for _, p in MASKED_RULES))
URL_SCHEME = r"(?:https?|ftp|wss?|postgres(?:ql)?|mysql|mariadb|mongodb(?:\+srv)?|redis|rediss|amqps?|mssql|sqlserver|jdbc:\w+)://"
KNOWN_PREFIX = re.compile(
    r"^(?:sk-(?:proj-|ant-|svcacct-|admin-)?|[sr]k_live_|pk_(?:live|test)_|gh[pousr]_|github_pat_|"
    r"xox\w-|AKIA|ASIA|gsk_|hf_|SG\.|AIza|pat|GOCSPX-|eyJ|" + URL_SCHEME + r"[^/\s?#\"'`]+)", re.I)
# Everything between the scheme and the LAST @ before the path is user:password.
# Greedy on purpose: "user:p@ss@host" hides "user:p@ss".
URL_USERINFO = re.compile("(" + URL_SCHEME + r")[^/\s?#\"'`]*@", re.I)


def is_masked(value: str) -> bool:
    """True only for the exact forms mask_value writes. A "…" alone proves
    nothing: the scanned file may contain one."""
    if re.fullmatch(r"\[hidden, \d+ chars\]", value):
        return True
    m = KNOWN_PREFIX.match(value)
    return bool(m) and re.fullmatch(r"…\S{0,4}", value[m.end():]) is not None


def mask_value(value: str) -> str:
    """Show a recognizable key prefix (sk-proj-, AIza, a URL host) and the last 4
    characters. Values without a known prefix are hidden entirely."""
    if is_masked(value):
        return value
    m = KNOWN_PREFIX.match(value)
    if m:
        prefix = URL_USERINFO.sub(r"\1", m.group(0))  # never show user:password@
        tail = "" if "://" in prefix or len(value) < 20 else value[-4:]
        return f"{prefix}…{tail}"
    return f"[hidden, {len(value)} chars]"


def mask_email(m) -> str:
    local, _, domain = m.group(0).partition("@")
    return f"{local[:1]}…@{domain}"


# Each entry: (pattern, replacement function). mask_text applies them in
# order; snippet() uses the same patterns to avoid cutting a secret in half.
MASKERS = [
    (URL_USERINFO, lambda m: m.group(1) + "[hidden]@"),
    (ALL_SECRET_RE, lambda m: mask_value(m.group(0))),
    (re.compile(r"((?:" + SECRETY_NAME + r")\s*[:=]\s*[\"'`]?)([^\s\"'`,;]{6,})"),
     lambda m: m.group(1) + mask_value(m.group(2))),
    (re.compile(r"((?:password|passcode|passwd|\bpin|accesscode|secret|api_?key|access_?key|private_?key|token)\w*[\"']?\s*(?:===?|!==?|=|:)\s*[\"'`])([^\"'`]+)", re.I),
     lambda m: m.group(1) + mask_value(m.group(2))),
    # A header value, after an optional scheme. A template such as ${apiKey}
    # names a variable, not a key, so it stays visible.
    (re.compile(r"([\"'](?:Authorization|x-api-key|api-key|Ocp-Apim-Subscription-Key)[\"']\s*:\s*[\"'`](?![^\"'`]*\$\{)(?:(?:Bearer|Basic|Token)\s+)?)([^\"'`]+)", re.I),
     lambda m: m.group(1) + mask_value(m.group(2))),
    (re.compile(r"([?&](?:key|api_?key|token|access_token|auth|secret|sig|signature|password|pwd|code|client_secret)=)([^&#\s\"'`]+)", re.I),
     lambda m: m.group(1) + mask_value(m.group(2))),
    (re.compile(r"eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}"),
     lambda m: mask_value(m.group(0))),
    # The backstop for formats that no rule names: a long run of letters and
    # digits, as random keys are. A long name with no digits stays visible.
    (re.compile(r"(?<![\w\-])(?=[\w\-+]*\d[\w\-+]*\d[\w\-+]*\d[\w\-+]*\d)(?=[\w\-+]*[A-Za-z][\w\-+]*[A-Za-z][\w\-+]*[A-Za-z][\w\-+]*[A-Za-z])[\w\-+]{20,}"),
     lambda m: mask_value(m.group(0))),
    (EMAIL_RE, mask_email),
    (SSN_RE, lambda m: "***-**-****"),
]
SNIPPET_MAX = 240


def mask_text(text: str) -> str:
    """Mask secrets, secret-looking assignments, URL credentials and key
    parameters, JWTs, emails, and SSN-shaped numbers."""
    for rx, fn in MASKERS:
        text = rx.sub(fn, text)
    return text


def mask_and_trim(text: str) -> str:
    """Mask first, then shorten, so a cut never leaves part of a secret visible."""
    text = mask_text(text)
    return text if len(text) <= SNIPPET_MAX else text[:SNIPPET_MAX] + "…"


ENV_NAME = re.compile(r"^(?:export\s+)?[A-Za-z_][A-Za-z0-9_.]*$")


def mask_env_line(line: str) -> str:
    """In .env files, hide every value, whatever its name. A line whose left
    side is not a variable name is hidden whole: the key may be on that side."""
    name, sep, value = line.partition("=")
    name = name.strip()
    if not sep or not ENV_NAME.match(name):
        return f"[hidden, {len(line)} chars]"
    value = value.strip().strip("\"'")
    return f"{name}={mask_value(value) if value else ''}"


def snippet(line: str, start: int, end: int) -> str:
    lo = max(0, start - SNIPPET_RADIUS)
    hi = min(len(line), end + SNIPPET_RADIUS)
    # Widen the window so it never ends inside something that mask_text hides.
    changed = True
    while changed:
        changed = False
        for rx, _ in MASKERS:
            for m in rx.finditer(line):
                if m.start() < lo < m.end():
                    lo, changed = m.start(), True
                if m.start() < hi < m.end():
                    hi, changed = m.end(), True
    # Mask before adding the "…" markers, so a marker never joins a value.
    s = mask_text(line[lo:hi].strip())
    if lo > 0:
        s = "…" + s
    if hi < len(line):
        s = s + "…"
    return s


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def safe_extract(zip_path: str, dest: str) -> None:
    """Extract a zip, refusing paths that escape dest and skipping symlinks.
    Raise ValueError when the zip is over MAX_ZIP_ENTRIES or MAX_ZIP_BYTES."""
    dest_real = os.path.realpath(dest)
    with zipfile.ZipFile(zip_path) as zf:
        infos = zf.infolist()
        if len(infos) > MAX_ZIP_ENTRIES:
            raise ValueError(f"the zip has more than {MAX_ZIP_ENTRIES} files")
        if sum(i.file_size for i in infos) > MAX_ZIP_BYTES:
            raise ValueError(f"the zip unpacks to more than {MAX_ZIP_BYTES // (1024 * 1024)} MB")
        written = 0
        for info in infos:
            if (info.external_attr >> 16) & 0o170000 == 0o120000:
                continue
            target = os.path.realpath(os.path.join(dest, info.filename))
            if not target.startswith(dest_real + os.sep) and target != dest_real:
                continue
            if info.is_dir():
                os.makedirs(target, exist_ok=True)
                continue
            os.makedirs(os.path.dirname(target), exist_ok=True)
            # The declared sizes can be false, so count what is written.
            with zf.open(info) as src, open(target, "wb") as out:
                while chunk := src.read(1024 * 1024):
                    written += len(chunk)
                    if written > MAX_ZIP_BYTES:
                        raise ValueError(f"the zip unpacks to more than {MAX_ZIP_BYTES // (1024 * 1024)} MB")
                    out.write(chunk)


def is_text_file(path: str, name: str) -> bool:
    ext = os.path.splitext(name)[1].lower()
    if ext in TEXT_EXT or name.startswith(".env") or name in DB_RULE_FILES | HOSTING_FILES:
        return True
    if ext:
        return False
    try:
        with open(path, "rb") as f:
            return b"\0" not in f.read(2048)
    except OSError:
        return False


def in_deploy_dir(rel: str) -> bool:
    return rel.split(os.sep, 1)[0] in DEPLOY_DIR_NAMES


def is_data_file(name: str) -> bool:
    ext = os.path.splitext(name)[1].lower()
    if ext not in DATA_EXT:
        return False
    if ext == ".json":
        low = name.lower()
        if low in NOT_DATA_JSON or low.startswith(("tsconfig", ".")) or low.endswith((".config.json", ".rules.json")):
            return False
    return True


def line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def looks_minified(text: str) -> bool:
    lines = text.count("\n") + 1
    return len(text) / lines > 400


# ---------------------------------------------------------------------------
# Data files: summarize, never print values
# ---------------------------------------------------------------------------

def summarize_data_file(path: str, name: str) -> dict:
    ext = os.path.splitext(name)[1].lower()
    info = {"size_bytes": os.path.getsize(path)}
    if ext in {".xlsx", ".xlsm"}:
        info.update(describe_columns(xlsx_rows(path)))
    if ext not in {".csv", ".tsv", ".json", ".geojson"} or info["size_bytes"] > MAX_FILE_BYTES:
        if "columns" in info:
            info["sensitive_columns"] = [c for c in info["columns"] if SENSITIVE_COLUMN.search(c)]
        return info
    try:
        with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
            text = f.read()
    except OSError:
        return info
    if ext in {".csv", ".tsv"}:
        try:
            dialect = csv.Sniffer().sniff(text[:4096]) if ext == ".csv" else csv.excel_tab
        except csv.Error:
            dialect = csv.excel
        rows = list(csv.reader(io.StringIO(text), dialect))
        info["rows"] = max(0, len(rows) - 1)
        info.update(describe_columns(rows))
        info["small_counts"] = small_count_cells(rows)
    else:
        # Field names repeat across records; a key seen once may be data used
        # as a key (e.g. {"Jane Doe": 3.2}), so only repeated keys are shown.
        seen = {}
        for k in re.findall(r"\"([A-Za-z_][\w \-]{0,40})\"\s*:", text):
            seen[k] = seen.get(k, 0) + 1
        info["keys"] = sorted(mask_text(k) for k, n in seen.items() if n >= 2)[:80]
        hidden = sum(1 for n in seen.values() if n < 2)
        if hidden:
            info["keys_hidden"] = f"{hidden} keys seen only once (may be data); not shown"
        info["records_estimate"] = text.count("{")
    names = info.get("columns") or info.get("keys") or []
    info["sensitive_columns"] = [c for c in names if SENSITIVE_COLUMN.search(c)]
    info["email_values"] = len(EMAIL_RE.findall(text))
    info["ssn_like_values"] = len(SSN_RE.findall(text))
    return info


DATE_OR_NUMBER = re.compile(r"^[\s$€£%()+\-.,/:\d]+$")


ID_SHAPED = re.compile(r"^[A-Za-z]{0,3}[-_]?\d{4,}[A-Za-z]?$")
HIDDEN_NOTE = "first row may be data, not column names; names not shown"


def _looks_like_value(cell: str) -> bool:
    return bool(EMAIL_RE.search(cell) or SSN_RE.search(cell)
                or DATE_OR_NUMBER.match(cell) or ID_SHAPED.match(cell))


def safe_columns(rows: list):
    """Return masked column names, or None unless the first row clearly is a
    header. Fails closed: one row only, any value-shaped cell, or a first row
    that doesn't differ from the rows below it all mean "don't print"."""
    if len(rows) < 2:
        return None
    cells = [str(h).strip() for h in rows[0]]
    if not any(cells) or any(_looks_like_value(c) for c in cells if c):
        return None
    buf = io.StringIO()
    csv.writer(buf).writerows([[str(c) for c in r] for r in rows[:50]])
    try:
        if not csv.Sniffer().has_header(buf.getvalue()):
            return None
    except csv.Error:
        return None
    return [mask_text(c)[:60] for c in cells if c][:80]


def describe_columns(rows: list) -> dict:
    cols = safe_columns(rows)
    if cols is None:
        return {"column_count": len(rows[0]) if rows else 0, "columns_hidden": HIDDEN_NOTE}
    return {"columns": cols}


def small_count_cells(rows: list) -> int:
    """Count numeric cells between 1 and 9 in columns whose header suggests a
    count (n, count, students, enrolled, headcount). Used to hint at
    small-group re-identification risk in summary tables."""
    if len(rows) < 2:
        return 0
    header = rows[0]
    cols = [i for i, h in enumerate(header)
            if re.search(r"^(?:n|count|num|number|students|enrolled|headcount|total|responses)\b", h.strip(), re.I)]
    n = 0
    for r in rows[1:]:
        for i in cols:
            if i < len(r) and r[i].strip().isdigit() and 1 <= int(r[i]) <= 9:
                n += 1
    return n


def read_capped(zf, name: str) -> str:
    """Read a zip member as text, stopping at MAX_FILE_BYTES. Only the first
    rows are needed, and the member may unpack to far more than its zip."""
    with zf.open(name) as f:
        return f.read(MAX_FILE_BYTES).decode("utf-8", "replace")


def xlsx_rows(path: str, limit: int = 50) -> list:
    """Read the first rows of the first sheet of an .xlsx (values as text)."""
    try:
        with zipfile.ZipFile(path) as zf:
            names = zf.namelist()
            shared = []
            if "xl/sharedStrings.xml" in names:
                xml = read_capped(zf, "xl/sharedStrings.xml")
                for si in re.findall(r"<si>(.*?)</si>", xml, re.S):
                    shared.append("".join(re.findall(r"<t[^>]*>(.*?)</t>", si, re.S)))
            sheet = next((n for n in sorted(names) if n.startswith("xl/worksheets/sheet")), None)
            if not sheet:
                return []
            xml = read_capped(zf, sheet)
            rows = []
            for row in re.findall(r"<row[^>]*>(.*?)</row>", xml, re.S)[:limit]:
                out = []
                for attrs, body in re.findall(r"<c\b([^>]*)>(.*?)</c>", row, re.S):
                    v = re.search(r"<v>(.*?)</v>", body)
                    if 't="s"' in attrs and v and v.group(1).isdigit() and int(v.group(1)) < len(shared):
                        out.append(shared[int(v.group(1))])
                    else:
                        t = re.search(r"<t[^>]*>(.*?)</t>", body)
                        out.append(t.group(1) if t else (v.group(1) if v else ""))
                rows.append(out)
            return rows
    except (zipfile.BadZipFile, OSError, KeyError):
        return []


# ---------------------------------------------------------------------------
# Accessibility: whole-file checks on markup (WCAG 2.1 AA candidates)
# ---------------------------------------------------------------------------

LABEL_ATTR = re.compile(r"\baria-label(?:ledby)?\s*=|\btitle\s*=", re.I)
TAG_STRIP = re.compile(r"<[^>]+>|\{[^}]*\}")
VAGUE_LINK = re.compile(r"(?:click here|here|read more|more|link|learn more|this)\.?", re.I)
CLICKABLE_TAGS = {"div", "span", "li", "td", "tr", "p", "section", "img", "i", "svg"}
INPUT_SKIP_TYPES = {"hidden", "submit", "button", "reset", "image"}
VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
             "meta", "source", "track", "wbr"}
SPA_ROOT = re.compile(r"<div\s+id=[\"'](?:root|app)[\"']", re.I)


def a11y_markup(text: str, ext: str, add) -> None:
    """HTML files go through a real parser. JSX, Vue, Svelte, templates, and
    HTML built inside JavaScript strings use the regex checks, because they
    aren't valid HTML."""
    if looks_minified(text):
        return
    if ext in {".html", ".htm"}:
        try:
            A11yHTMLParser(text, add).run()
            return
        except Exception:  # malformed beyond what html.parser tolerates
            pass
    a11y_markup_regex(text, ext, add)


def _named(a: dict) -> bool:
    return any(a.get(k, "").strip() for k in ("aria-label", "aria-labelledby", "title"))


class A11yHTMLParser(HTMLParser):
    """Walks an HTML file once and reports accessibility candidates.
    Inline <script> contents are passed to the regex checks, so HTML built
    in JavaScript strings (common in dashboards) is still checked."""

    def __init__(self, text: str, add):
        super().__init__(convert_charrefs=True)
        self.text, self.add = text, add
        self.html_tag = None          # (line, snippet, has_lang)
        self.title_text = []
        self.in_title = False
        self.svg_depth = 0
        self.in_script = False
        self.headings = []            # (level, line)
        self.label_depth = 0
        self.label_for = set()
        self.inputs = []              # (line, snippet, id, inside_label)
        self.name_stack = []          # open <a>/<button>: dicts
        self.tables = []
        self.canvas = None

    def run(self):
        self.feed(self.text)
        self.close()
        self.finish()

    # -- tags -------------------------------------------------------------
    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        line = self.getpos()[0]
        snip = self.get_starttag_text() or f"<{tag}>"
        named = _named(a)

        if tag == "script":
            self.in_script = True
        elif tag == "html":
            self.html_tag = (line, snip, bool(a.get("lang", "").strip()))
        elif tag == "title":
            self.in_title = True
        elif tag == "svg":
            self.svg_depth += 1
        elif len(tag) == 2 and tag[0] == "h" and tag[1] in "123456":
            self.headings.append((int(tag[1]), line))

        if self.canvas is not None and tag != "canvas":
            self.canvas["has_content"] = True
        if named or (tag == "img" and a.get("alt", "").strip()):
            for el in self.name_stack:
                el["has_name"] = True

        if tag == "img" and "alt" not in a:
            self.add("img_no_alt", line, snip)
        if tag == "iframe" and not a.get("title", "").strip():
            self.add("iframe_no_title", line, snip)
        if tag in CLICKABLE_TAGS and "onclick" in a and "role" not in a and "tabindex" not in a:
            self.add("clickable_not_keyboard", line, snip)
        if tag == "a":
            href = a.get("href")
            if href is not None and (href.strip() == "#" or href.strip().lower().startswith("javascript:")):
                self.add("link_used_as_button", line, snip)
        if tag in ("a", "button"):
            self.name_stack.append({"tag": tag, "line": line, "snip": snip, "has_name": named,
                                    "text": [], "is_link": tag == "button" or "href" in a})
        if tag in ("input", "select", "textarea"):
            if a.get("type", "").lower() not in INPUT_SKIP_TYPES and not named:
                self.inputs.append((line, snip, a.get("id"), self.label_depth > 0))
        if tag == "label":
            self.label_depth += 1
            if a.get("for"):
                self.label_for.add(a["for"])
        if tag == "table":
            self.tables.append({"line": line, "snip": snip, "has_th": False,
                                "presentation": a.get("role", "").lower() in ("presentation", "none")})
        if tag == "th" and self.tables:
            self.tables[-1]["has_th"] = True
        if tag == "canvas":
            self.canvas = {"line": line, "snip": snip, "named": named or "role" in a,
                           "has_content": False}

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID_TAGS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_script = False
        elif tag == "title":
            self.in_title = False
        elif tag == "svg":
            self.svg_depth = max(0, self.svg_depth - 1)
        elif tag == "label":
            self.label_depth = max(0, self.label_depth - 1)
        elif tag in ("a", "button"):
            for i in range(len(self.name_stack) - 1, -1, -1):
                if self.name_stack[i]["tag"] == tag:
                    self._check_name(self.name_stack.pop(i))
                    break
        elif tag == "table" and self.tables:
            t = self.tables.pop()
            if not t["has_th"] and not t["presentation"]:
                self.add("table_no_headers", t["line"], t["snip"])
        elif tag == "canvas" and self.canvas is not None:
            c = self.canvas
            if not c["named"] and not c["has_content"]:
                self.add("canvas_no_text", c["line"], c["snip"])
            self.canvas = None

    def handle_data(self, data):
        if self.in_script:
            if "<" in data:
                offset = self.getpos()[0] - 1
                a11y_markup_regex(data, ".js",
                                  lambda r, ln, s: self.add(r, ln + offset, s), fragment=True)
            return
        if self.in_title:
            if self.svg_depth:
                if data.strip():
                    for el in self.name_stack:
                        el["has_name"] = True
            else:
                self.title_text.append(data)
            return
        for el in self.name_stack:
            el["text"].append(data)
        if self.canvas is not None and data.strip():
            self.canvas["has_content"] = True

    # -- checks -----------------------------------------------------------
    def _check_name(self, el):
        if not el["is_link"]:
            return  # <a name="..."> anchor, not a link
        text = "".join(el["text"]).strip()
        if el["has_name"] or "{" in text:  # aria-label/title, or filled in by a template
            return
        if not text:
            self.add(f"{el['tag']}_no_name", el["line"], el["snip"])
        elif el["tag"] == "a" and VAGUE_LINK.fullmatch(text):
            self.add("vague_link_text", el["line"], el["snip"])

    def finish(self):
        for el in self.name_stack:  # unclosed
            self._check_name(el)
        if self.html_tag:
            line, snip, has_lang = self.html_tag
            if not has_lang:
                self.add("html_no_lang", line, snip)
            if not "".join(self.title_text).strip():
                self.add("page_no_title", line, "no <title> with text")
        for line, snip, el_id, inside_label in self.inputs:
            if not inside_label and not (el_id and el_id in self.label_for):
                self.add("input_no_label", line, snip)
        prev = 0
        for lvl, line in self.headings:
            if prev and lvl > prev + 1:
                self.add("heading_skipped_level", line, f"h{prev} then h{lvl}")
            prev = lvl
        if self.headings and not any(l == 1 for l, _ in self.headings) and not SPA_ROOT.search(self.text):
            self.add("no_h1", self.headings[0][1], "page has headings but no <h1>")


def a11y_markup_regex(text: str, ext: str, add, fragment: bool = False) -> None:
    """Regex checks for markup that isn't plain HTML (JSX, Vue, templates) or
    for HTML inside JavaScript strings (fragment=True: skip page-level checks)."""
    t = text

    for m in re.finditer(r"<img\b(?![^>]*\balt\s*=)[^>]*>", t, re.I):
        add("img_no_alt", line_of(t, m.start()), m.group(0))

    for m in re.finditer(r"<canvas\b([^>]*)>(.*?)</canvas>", t, re.I | re.S):
        if not (LABEL_ATTR.search(m.group(1)) or re.search(r"\brole\s*=", m.group(1))) and not TAG_STRIP.sub("", m.group(2)).strip():
            add("canvas_no_text", line_of(t, m.start()), m.group(0))

    for m in re.finditer(r"<iframe\b(?![^>]*\btitle\s*=)[^>]*>", t, re.I):
        add("iframe_no_title", line_of(t, m.start()), m.group(0))

    for m in re.finditer(r"<(?:div|span|li|td|tr|p|section|img|i|svg)\b[^>]*\bon[cC]lick\s*=[^>]*>", t):
        if not re.search(r"\brole\s*=|\btab[iI]ndex\s*=", m.group(0)):
            add("clickable_not_keyboard", line_of(t, m.start()), m.group(0))

    for m in re.finditer(r"<a\b[^>]*\bhref\s*=\s*[\"'](?:#|javascript:[^\"']*)[\"'][^>]*>", t, re.I):
        add("link_used_as_button", line_of(t, m.start()), m.group(0))

    for tag in ("button", "a"):
        for m in re.finditer(rf"<{tag}\b([^>]*)>(.*?)</{tag}>", t, re.I | re.S):
            attrs, inner = m.group(1), m.group(2)
            if LABEL_ATTR.search(attrs) or re.search(r"\balt\s*=\s*[\"'][^\"']+", inner) or LABEL_ATTR.search(inner):
                continue
            text_inside = TAG_STRIP.sub("", inner).strip()
            if not text_inside and "{" not in inner and "${" not in inner:
                add(f"{tag}_no_name", line_of(t, m.start()), m.group(0))
            elif tag == "a" and VAGUE_LINK.fullmatch(text_inside):
                add("vague_link_text", line_of(t, m.start()), m.group(0))

    label_for = set(re.findall(r"\b(?:for|htmlFor)\s*=\s*[\"'{]?\s*[\"']?([\w\-:.]+)", t))
    for m in re.finditer(r"<(input|select|textarea)\b([^>]*)>", t, re.I):
        attrs = m.group(2)
        if re.search(r"\btype\s*=\s*[\"']?(?:hidden|submit|button|reset|image)\b", attrs, re.I):
            continue
        if LABEL_ATTR.search(attrs):
            continue
        idm = re.search(r"\bid\s*=\s*[\"'{]?\s*[\"']?([\w\-:.]+)", attrs)
        if idm and idm.group(1) in label_for:
            continue
        if t.rfind("<label", 0, m.start()) > t.rfind("</label", 0, m.start()):
            continue
        add("input_no_label", line_of(t, m.start()), m.group(0))

    for m in re.finditer(r"<table\b.*?</table>", t, re.I | re.S):
        if not re.search(r"<th\b", m.group(0), re.I) and not re.search(r"role\s*=\s*[\"']presentation", m.group(0)[:200]):
            add("table_no_headers", line_of(t, m.start()), m.group(0))

    if fragment:
        return
    levels = [(int(h.group(1)), h.start()) for h in re.finditer(r"<h([1-6])\b", t, re.I)]
    prev = 0
    for lvl, pos in levels:
        if prev and lvl > prev + 1:
            add("heading_skipped_level", line_of(t, pos), f"h{prev} then h{lvl}")
        prev = lvl


# ---------------------------------------------------------------------------
# Accessibility: color contrast
# ---------------------------------------------------------------------------

HEX = r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b"
RGB = r"rgba?\(\s*\d{1,3}\s*,\s*\d{1,3}\s*,\s*\d{1,3}(?:\s*,\s*[\d.]+)?\s*\)"
COLOR = rf"(?:{HEX}|{RGB}|\bwhite\b|\bblack\b)"


def parse_color(s: str):
    s = s.strip().lower()
    if s == "white":
        return (255, 255, 255)
    if s == "black":
        return (0, 0, 0)
    if s.startswith("#"):
        h = s[1:]
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    m = re.match(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)(?:\s*,\s*([\d.]+))?", s)
    if m:
        if m.group(4) is not None and float(m.group(4)) < 1:
            return None  # transparency: can't judge without the backdrop
        return tuple(min(255, int(m.group(i))) for i in (1, 2, 3))
    return None


def luminance(rgb) -> float:
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b) -> float:
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return round((la + 0.05) / (lb + 0.05), 2)


def resolve_vars(text: str) -> str:
    defs = dict(re.findall(rf"(--[\w\-]+)\s*:\s*({COLOR})", text))
    return re.sub(r"var\(\s*(--[\w\-]+)\s*(?:,[^)]*)?\)", lambda m: defs.get(m.group(1), m.group(0)), text)


def a11y_contrast(text: str, ext: str, add) -> None:
    if looks_minified(text):
        return
    t = resolve_vars(text)
    seen = set()

    def check(fg_s, bg_s, pos, where):
        fg, bg = parse_color(fg_s), parse_color(bg_s)
        if not fg or not bg:
            return
        ratio = contrast(fg, bg)
        key = (fg_s.lower(), bg_s.lower())
        if ratio < 4.5 and key not in seen:
            seen.add(key)
            add("low_text_contrast", line_of(t, pos),
                f"{where}: text {fg_s} on {bg_s} = {ratio}:1 (needs 4.5:1, or 3:1 for large text)")

    if ext in STYLE_EXT:
        for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", t):
            body = m.group(2)
            fg = re.search(rf"(?<![\w-])color\s*:\s*({COLOR})", body, re.I)
            bg = re.search(rf"background(?:-color)?\s*:\s*[^;]*?({COLOR})", body, re.I)
            if fg and bg:
                check(fg.group(1), bg.group(1), m.start(), m.group(1).strip()[-60:])
    # Inline styles on one line (style="..." or style={{...}})
    for m in re.finditer(r"style\s*=\s*(?:\"[^\"]*\"|'[^']*'|\{\{[^}]*\}\})", t):
        s = m.group(0)
        fg = re.search(rf"(?<![\w-])color\s*:\s*[\"']?({COLOR})", s, re.I)
        bg = re.search(rf"background(?:-?[cC]olor)?\s*:\s*[\"']?[^;,]*?({COLOR})", s, re.I)
        if fg and bg:
            check(fg.group(1), bg.group(1), m.start(), "inline style")

    # Chart palettes: arrays of 2+ colors assigned to color-ish keys
    for m in re.finditer(rf"(?:colors?|backgroundColor|borderColor|fill|stroke|palette|scheme|colorway|range)\s*[:=]\s*\[([^\]]*)\]", t, re.I):
        cols = re.findall(COLOR, m.group(1))
        if len(cols) < 2:
            continue
        parsed = [(c, parse_color(c)) for c in cols]
        parsed = [(c, p) for c, p in parsed if p]
        vs_white = {c: contrast(p, (255, 255, 255)) for c, p in parsed}
        weak = [c for c, r in vs_white.items() if r < 3]
        red_green = _has_red_green_pair([p for _, p in parsed])
        if weak or red_green:
            note = []
            if weak:
                note.append(f"under 3:1 on white: {', '.join(f'{c} ({vs_white[c]}:1)' for c in weak[:6])}")
            if red_green:
                note.append("red and green both used (hard to tell apart for many color-blind visitors)")
            add("chart_palette", line_of(t, m.start()), "; ".join(note))


def _has_red_green_pair(rgbs) -> bool:
    hues = []
    for r, g, b in rgbs:
        h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        if s > 0.3 and 0.2 < l < 0.8:
            hues.append(h * 360)
    red = any(h < 20 or h > 340 for h in hues)
    green = any(80 < h < 160 for h in hues)
    return red and green


# ---------------------------------------------------------------------------
# Scan
# ---------------------------------------------------------------------------

def scan(root: str, max_per_rule: int) -> dict:
    findings = []
    counts = {}
    truncated = set()
    once_seen = set()
    files_seen = 0
    deploy_dirs = set()
    has_git = os.path.isdir(os.path.join(root, ".git"))
    whole_folder_site = not os.path.exists(os.path.join(root, "package.json"))
    found = {"hosting_config": [], "db_rules": [], "lockfiles": [],
             "package_json": [], "supabase_sql": [], "junk_files": []}
    data_files = []
    pii_in_code = []
    hints = set()

    def add(category, rule, rel, line_no, text):
        key = f"{category}/{rule}"
        if key in ONCE_PER_FILE:
            if (key, rel) in once_seen:
                return
            once_seen.add((key, rel))
        counts[key] = counts.get(key, 0) + 1
        if counts[key] > max_per_rule:
            truncated.add(key)
            return
        findings.append({"category": category, "rule": rule, "file": rel,
                         "line": line_no, "snippet": mask_and_trim(text)})

    def published(rel: str) -> bool:
        return in_deploy_dir(rel) or whole_folder_site

    compiled = {cat: [(r, re.compile(p, re.I if cat not in ("secrets",) else 0)) for r, p in rules]
                for cat, rules in CODE_RULES.items()}
    secret_res = [(r, re.compile(p)) for r, p in SECRET_RULES]
    public_res = [(r, re.compile(p)) for r, p in PUBLIC_RULES]

    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = os.path.relpath(dirpath, root)
        if ".git" in dirnames and rel_dir != "." and (in_deploy_dir(rel_dir) or whole_folder_site):
            found["junk_files"].append(os.path.join(rel_dir, ".git/"))
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]

        for name in filenames:
            path = os.path.join(dirpath, name)
            rel = os.path.normpath(os.path.join(rel_dir, name))
            if os.path.islink(path):
                continue
            first = rel.split(os.sep, 1)[0]
            if first in DEPLOY_DIR_NAMES and os.path.isdir(os.path.join(root, first)):
                deploy_dirs.add(first)
            ext = os.path.splitext(name)[1].lower()

            # File-level inventory
            if name in HOSTING_FILES:
                found["hosting_config"].append(rel)
            if name in DB_RULE_FILES:
                found["db_rules"].append(rel)
            if name in LOCK_FILES:
                found["lockfiles"].append(rel)
            if name == "package.json":
                found["package_json"].append(rel)
            if name.endswith(".sql") and "supabase" in rel.lower():
                found["supabase_sql"].append(rel)
            if name in {"vite.config.js", "vite.config.ts"}:
                hints.add("vite")
            if name.startswith("next.config"):
                hints.add("next")
            if name.startswith("astro.config"):
                hints.add("astro")
            if JUNK_FILE.search(name) and published(rel):
                found["junk_files"].append(rel)
            if is_data_file(name):
                try:
                    summary = summarize_data_file(path, name)
                except (OSError, csv.Error, ValueError):
                    summary = {}
                data_files.append({"file": rel, "likely_published": published(rel), **summary})

            try:
                if os.path.getsize(path) > MAX_FILE_BYTES or not is_text_file(path, name):
                    continue
                with open(path, "r", encoding="utf-8", errors="replace") as f:
                    text = f.read()
            except OSError:
                continue
            files_seen += 1
            lines = text.splitlines()
            is_env = name.startswith(".env")
            is_data = is_data_file(name)

            # Personal data embedded in code (e.g. const rows = [...] in a JS file)
            if not is_data and ext != ".map":
                emails = len(EMAIL_RE.findall(text))
                ssns = len(SSN_RE.findall(text))
                if emails >= 5 or ssns >= 1:
                    pii_in_code.append({"file": rel, "likely_published": published(rel),
                                        "email_values": emails, "ssn_like_values": ssns})

            if is_data:
                # Summarized above, so no row is printed. A secret finding
                # prints only the key's shape, so keys are still checked.
                for i, line in enumerate(lines, 1):
                    for rule, rx in secret_res:
                        for m in rx.finditer(line):
                            add("secrets", rule, rel, i, mask_value(m.group(0)))
                continue

            if ext in MARKUP_EXT:
                a11y_markup(text, ext, lambda r, ln, s: add("accessibility", r, rel, ln, s))
            elif ext in {".js", ".mjs", ".ts"} and "<" in text and not looks_minified(text):
                a11y_markup_regex(text, ext, lambda r, ln, s: add("accessibility", r, rel, ln, s), fragment=True)
            if ext in STYLE_EXT or ext in MARKUP_EXT or ext in {".js", ".ts", ".mjs"}:
                a11y_contrast(text, ext, lambda r, ln, s: add("accessibility", r, rel, ln, s))

            for i, line in enumerate(lines, 1):
                if not line.strip():
                    continue
                if is_env:
                    if "=" in line and not line.lstrip().startswith("#"):
                        add("env_file", "env_entry", rel, i, mask_env_line(line.strip()))
                    continue
                # A secret finding shows the key's shape, never the line.
                for rule, rx in secret_res:
                    for m in rx.finditer(line):
                        add("secrets", rule, rel, i, mask_value(m.group(0)))
                for rule, rx in public_res:
                    m = rx.search(line)
                    if m:
                        add("public_by_design", rule, rel, i, snippet(line, m.start(), m.end()))
                for cat, rules in compiled.items():
                    for rule, rx in rules:
                        m = rx.search(line)
                        if m:
                            add(cat, rule, rel, i, snippet(line, m.start(), m.end()))
                if "<script" in line.lower() or "<link" in line.lower():
                    for rx in (CDN_SCRIPT_TAG, CDN_LINK_TAG):
                        for m in rx.finditer(line):
                            tag = m.group(0)
                            if "integrity=" not in tag.lower():
                                add("third_party_code", "cdn_without_integrity", rel, i, tag)
                for m in JQUERY_VERSION.finditer(line):
                    major, minor = int(m.group(1)), int(m.group(2))
                    if major < 3 or (major == 3 and minor < 5):
                        add("third_party_code", "old_jquery", rel, i, snippet(line, m.start(), m.end()))
                if name in DB_RULE_FILES and re.search(r"if\s+true|\"\.(?:read|write)\"\s*:\s*true|request\.time\s*<", line):
                    add("database_rules", "open_rule", rel, i, line.strip())
                if name.endswith(".sql") and re.search(r"using\s*\(\s*true\s*\)|disable\s+row\s+level\s+security", line, re.I):
                    add("database_rules", "open_policy", rel, i, line.strip())

    # Supabase: tables created without RLS enabled anywhere in the SQL
    all_sql = ""
    for sql in found["supabase_sql"]:
        try:
            all_sql += open(os.path.join(root, sql), encoding="utf-8", errors="replace").read() + "\n"
        except OSError:
            pass
    for sql in found["supabase_sql"]:
        try:
            text = open(os.path.join(root, sql), encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        for t in re.findall(r"create\s+table\s+(?:if\s+not\s+exists\s+)?([\w.\"]+)", text, re.I):
            short = t.split(".")[-1].strip('"')
            if not re.search(r"alter\s+table\s+[\w.\"]*" + re.escape(short) + r"\"?\s+enable\s+row\s+level\s+security", all_sql, re.I):
                add("database_rules", "table_without_rls", sql, 0, f"table {t}")

    return {
        "root": root,
        "files_scanned": files_seen,
        "framework_hints": sorted(hints),
        "whole_folder_is_published": whole_folder_site,
        "deploy_dirs": sorted(deploy_dirs),
        "has_git_folder": has_git,
        "inventory": found,
        "data_files": data_files,
        "personal_data_in_code": pii_in_code,
        "counts": counts,
        "truncated_rules": sorted(truncated),
        "findings": findings,
    }


def npm_audit(root: str, lockfiles: list) -> dict:
    """Run npm audit against copies of package.json + package-lock.json only."""
    locks = [l for l in lockfiles if os.path.basename(l) == "package-lock.json"]
    if not locks:
        return {"ran": False, "reason": "no package-lock.json"}
    if not shutil.which("npm"):
        return {"ran": False, "reason": "npm not installed"}
    results = []
    for lock in locks:
        lock_path = os.path.join(root, lock)
        pkg = os.path.join(os.path.dirname(lock_path), "package.json")
        if not os.path.exists(pkg):
            results.append({"lockfile": lock, "ran": False, "reason": "no package.json next to lockfile"})
            continue
        root_real = os.path.realpath(root)
        if any(os.path.islink(f) or not os.path.realpath(f).startswith(root_real + os.sep)
               for f in (pkg, lock_path)):
            results.append({"lockfile": lock, "ran": False,
                            "reason": "package.json or lockfile is a link or points outside the project; skipped"})
            continue
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copy(pkg, tmp, follow_symlinks=False)
            shutil.copy(lock_path, tmp, follow_symlinks=False)
            try:
                p = subprocess.run(
                    ["npm", "audit", "--package-lock-only", "--omit=dev", "--json"],
                    cwd=tmp, capture_output=True, text=True, timeout=90,
                    env={**os.environ, "npm_config_ignore_scripts": "true"},
                )
            except subprocess.TimeoutExpired:
                results.append({"lockfile": lock, "ran": False, "reason": "timed out"})
                continue
        try:
            data = json.loads(p.stdout or "{}")
        except json.JSONDecodeError:
            results.append({"lockfile": lock, "ran": False, "reason": "could not read npm output",
                            "stderr": mask_and_trim(p.stderr or "")})
            continue
        if "error" in data:
            results.append({"lockfile": lock, "ran": False,
                            "reason": mask_and_trim(str(data["error"].get("summary", data["error"])))})
            continue
        vulns = data.get("vulnerabilities", {})
        serious = [
            {"package": name, "severity": v.get("severity"),
             "range": v.get("range"), "fix_available": bool(v.get("fixAvailable")),
             "via": [x.get("title") if isinstance(x, dict) else x for x in v.get("via", [])][:3]}
            for name, v in vulns.items() if v.get("severity") in ("high", "critical")
        ]
        results.append({"lockfile": lock, "ran": True,
                        "runtime_totals": data.get("metadata", {}).get("vulnerabilities", {}),
                        "high_or_critical_runtime": serious})
    return {"ran": any(r.get("ran") for r in results), "results": results}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", help="project folder or .zip")
    ap.add_argument("--audit", action="store_true", help="run npm audit on package-lock.json (reads lockfile only)")
    ap.add_argument("--max-per-rule", type=int, default=40)
    args = ap.parse_args()

    tmp = None
    root = args.target
    if os.path.isfile(root) and zipfile.is_zipfile(root):
        tmp = tempfile.mkdtemp(prefix="sitescan-")
        try:
            safe_extract(root, tmp)
        except ValueError as e:
            shutil.rmtree(tmp, ignore_errors=True)
            print(json.dumps({"error": f"not scanned: {e}"}))
            sys.exit(1)
        entries = [e for e in os.listdir(tmp) if not e.startswith("__MACOSX")]
        root = os.path.join(tmp, entries[0]) if len(entries) == 1 and os.path.isdir(os.path.join(tmp, entries[0])) else tmp
    elif os.path.isfile(root):
        # A single uploaded file (e.g. dashboard.html): scan its folder copy.
        tmp = tempfile.mkdtemp(prefix="sitescan-")
        shutil.copy(root, tmp)
        root = tmp
    elif not os.path.isdir(root):
        print(json.dumps({"error": f"not a folder, file, or zip: {root}"}))
        sys.exit(1)

    result = scan(os.path.abspath(root), args.max_per_rule)
    if args.audit:
        result["npm_audit"] = npm_audit(result["root"], result["inventory"]["lockfiles"])
    if tmp:
        result["extracted_to"] = root
    print(json.dumps(result, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
