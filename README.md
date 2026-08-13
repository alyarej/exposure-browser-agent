# Exposure Browser Agent

Exposure AI Academy — Project 8: [Browser Use](https://github.com/browser-use/browser-use) +
Gemma 4 31B (via [Amazon Bedrock Mantle](https://docs.aws.amazon.com/bedrock/latest/userguide/bedrock-mantle.html))
agent that completes the three **Agent Lab** challenges on
[student.exposureai.org](https://student.exposureai.org) (Beginner Track).

All three challenges run against Agent Lab's own **sandbox** pages — nothing
the agent does here touches your real profile, submissions, or score.

## Challenges

| # | Challenge | Success criteria | Docs |
|---|---|---|---|
| 1 | Student Profile Agent | "Kaydedildi ✓" | [docs/challenge1.md](docs/challenge1.md) |
| 2 | Project Submission Agent | "Doğru proje ✓" | [docs/challenge2.md](docs/challenge2.md) |
| 3 | Job Application Agent | "Challenge Complete ✓" + "10 / 10 Applications Submitted" | [docs/challenge3.md](docs/challenge3.md) |

Each doc spells out that challenge's Goal, Input, Login, Navigation, Tools,
Yasaklar (forbidden actions) and Recovery logic; the same structure is baked
directly into the agent's task prompt in the corresponding
`src/exposure_browser_agent/challenge*.py` file.

## Setup

Requires [uv](https://docs.astral.sh/uv/) (manages its own Python 3.12, no
system Python version conflicts).

```bash
uv sync
cp .env.example .env
```

Edit `.env`:

1. **AWS_REGION** — an AWS region that supports the `bedrock-mantle` endpoint
   (e.g. `us-east-1`, `us-west-2`, `eu-central-1`, `eu-west-1`...).
2. **BEDROCK_MANTLE_API_KEY** — a Bedrock API key
   ([how to create one](https://docs.aws.amazon.com/bedrock/latest/userguide/api-keys.html)).
   Ask your instructor if the academy provisions these centrally.
3. **BEDROCK_MODEL_ID** — run the helper script below to find the exact id
   for your Gemma 4 31B model once your key is set:

   ```bash
   uv run python scripts/list_models.py
   ```

## Your data

Nothing is hard-coded — each challenge reads a markdown file you write
yourself. Copy the templates and fill them in with your real information:

```bash
cp data/profile.example.md      data/profile.md        # Challenge 1
cp data/submission.example.md   data/submission.md      # Challenge 2 (GitHub + Demo URL ONLY, no project name)
cp data/job_profile.example.md  data/job_profile.md     # Challenge 3
```

`data/*.md` (the real files, not the `.example.md` templates) are
git-ignored — your personal information never gets committed.

## Running a challenge

```bash
uv run python run_challenge1.py
uv run python run_challenge2.py
uv run python run_challenge3.py
```

Each run:

1. Opens a **visible** Chromium window and navigates to the portal.
2. Pauses and waits for **you** to complete the Magic Link login by hand —
   press Enter in the terminal once you're logged in (or, if the script
   isn't attached to an interactive terminal, run
   `touch /tmp/exposure_browser_agent_login_done`).
3. Once you confirm, the agent takes over that same authenticated session
   and works the challenge end-to-end.
4. Prints the final result (BAŞARILI ✓ / BAŞARISIZ) once it has actually
   verified the success message on the page — never before.

If `BEDROCK_MODEL_ID` points at a text-only model, set `AGENT_USE_VISION=false`
in `.env` — otherwise leave it at the default (`true`), which is what
Gemma 4 31B needs.

## Design notes

- **Custom Responses-API LLM adapter** — `google.gemma-4-31b` on Bedrock
  Mantle only serves the OpenAI *Responses* API, not Chat Completions (which
  is all browser-use's built-in `ChatOpenAI` speaks). `bedrock_mantle_llm.py`
  implements browser-use's `BaseChatModel` protocol directly against
  `client.responses.create(...)`, reusing browser-use's own message
  serializer and JSON-schema optimizer so text, vision and structured `done`
  output all behave the same as with any other provider. If you swap
  `BEDROCK_MODEL_ID` to a model that *does* support Chat Completions, this
  adapter still works — it doesn't rely on anything Gemma-specific.
- **Tool allow-list** — every agent only gets `navigate`, `click`, `input`,
  `select_dropdown`, `dropdown_options`, `find_text`, `extract`, `scroll`,
  `wait`, `done`. Web search, file I/O, tab management, JS execution,
  screenshots and PDF export are all excluded
  (`src/exposure_browser_agent/browser.py::EXCLUDED_ACTIONS`) — the agent
  simply has no way to do anything beyond what these three forms need.
- **Domain lock** — `BrowserProfile.allowed_domains` is restricted to
  `student.exposureai.org` / `*.exposureai.org`; the agent cannot navigate
  anywhere else even if a prompt tried to talk it into it.
- **No hard-coded answers** — Challenge 2's correct project and Challenge 3's
  per-company field mappings are never hard-coded in code or prompts; the
  agent reads the live page and reasons about it every time.
- **Verification before "done"** — every challenge's task text explicitly
  forbids calling `done` on a successful click alone; the agent must
  `find_text`/`extract` the actual confirmation message first.
- **Resumable Challenge 3** — see [docs/challenge3.md](docs/challenge3.md)
  for why it's a Python loop of small, focused agent runs rather than one
  long `agent.run()`.

## Project structure

```
data/                       your input .md files (git-ignored) + .example.md templates
docs/                        Goal/Input/Login/Navigation/Tools/Yasaklar/Success/Recovery per challenge
scripts/list_models.py       list models available through your Bedrock Mantle key
src/exposure_browser_agent/
  config.py                  env vars, portal URLs, allowed domains
  llm.py                     ChatOpenAI pointed at Bedrock Mantle
  browser.py                 shared browser session, tool allow-list, manual-login pause
  profile_data.py            loads data/*.md
  challenge1_student_profile.py
  challenge2_project_submission.py
  challenge3_job_applications.py
run_challenge{1,2,3}.py       entry points
```
