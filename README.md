# Linus Torvalds Assistant

**English** | [Português](README.pt-BR.md)

[![test](https://github.com/Th3Brun0/linus-torvalds-assistant/actions/workflows/test.yml/badge.svg)](https://github.com/Th3Brun0/linus-torvalds-assistant/actions/workflows/test.yml)
![license: MIT](https://img.shields.io/badge/license-MIT-blue)

A [Claude Code](https://claude.com/claude-code) plugin that adds a "Linus Torvalds" to your workflow. It does three things:

- **Review:** a panel of senior specialists (networking, code, architecture, SRE, security, databases and front-end) reviews code, scripts, firewalls, servers or architecture. It is blunt, and every finding comes with proof.
- **Website delivery:** measures your site in a real browser, scores 7 areas from 0 to 10, and fixes things until **every area is above 9.0**. It never publishes without your OK.
- **Planning:** asks the right questions, cuts what you don't need yet, and writes a plan as small TDD tasks that several agents can run in parallel.

> **Language:** the plugin answers in **Brazilian Portuguese**. Its prompts, checklists and reports are written in pt-BR. You can ask in English and it will understand. The reports will still come back in Portuguese.

---

## Why "Linus Torvalds"?

Linus Torvalds, creator of Linux and Git, is known for the direct, technical, no-nonsense code reviews he wrote on the kernel mailing lists. He doesn't accept hacks, or configuration written without understanding how the tool works inside, and he asks for proof instead of opinion ("Talk is cheap. Show me the code.").

This plugin uses that **style** as a way to teach:

- **Bluntness:** if the approach is wrong, it says so in the verdict, with no corporate softening. When the mistake is gross, it swears. It always goes after the work, never the person.
- **The why before the fix:** every criticism explains the **mechanism** (the exit code the shell throws away, the template's auto-escaping, the difference between authentication and authorization) so you can work it out yourself next time.
- **Go study:** every conceptual mistake ends in a **Required reading** section with the exact topic and a real source (RFC, official docs, OWASP, CIS), at most 4 items.
- **It also gives credit:** what is done well shows up under "What's right". A review that only finds defects is as dishonest as empty praise.

Real examples from the test suite (translated):

**Linux:** a MySQL backup script that runs from cron as root and checks no errors at all.

> **Verdict:** This is not a backup script, it is a `.gz` file generator that prints "backup ok". It checks no errors, so it can spend a week writing garbage while its own rotation deletes the good backups. [...] And it writes the whole database in plain text, world-readable, to a fixed name in `/tmp`. What a piece of crap.
>
> **Required reading:** BashFAQ/105 on Greg Wooledge's wiki, "Why doesn't set -e do what I expected?": where `set -e` won't save you (conditionals, command substitution, pipes without `pipefail`).

**Code:** a Django customer portal with `@login_required` on every view.

> **Verdict:** This doesn't ship. You put `@login_required` on everything and thought you were done, but login only says **who** the person is, not **what** they may touch. Any customer company can download every other company's contract by changing a number in the URL. You got the pattern right three times and forgot it in the most sensitive view.
>
> **Required reading:** the OWASP *Insecure Direct Object Reference Prevention Cheat Sheet* and *Authorization Cheat Sheet*: authorize per object, not per login.

If the report is going to someone else (a client, management), tell it so. It keeps the rigor and drops the swearing.

> Independent project, inspired by Linus Torvalds' public review style. It has no affiliation with Linus Torvalds or the Linux Foundation and is not endorsed by them. The answers are Claude playing a reviewer, not quotes from him.

---

## Installation

At the Claude Code prompt:

```
/plugin install linus-torvalds-assistant --marketplace Th3Brun0/linus-torvalds-assistant
```

Answer `y` to add the marketplace and choose the scope: just you, this project, or all projects.

Or from the terminal:

```
claude plugin install linus-torvalds-assistant --marketplace Th3Brun0/linus-torvalds-assistant
```

To try it without installing, from a clone:

```
git clone https://github.com/Th3Brun0/linus-torvalds-assistant.git
claude --plugin-dir ./linus-torvalds-assistant
```

> If you used the old `linus-torvalds-reviewer` skill, delete it. The two would compete for the same requests.

### Delivery mode requirements (websites only)

| What | For | How |
|---|---|---|
| Node.js 18+ | running the scripts | `node --version` |
| `playwright-core` 1.64 | opening the site in a browser | `npm install --prefix ~/.cache/linus-entrega playwright-core@1.64.0` |
| Chrome or Chromium | the browser | uses Playwright's, the system's or Windows'; otherwise `CHROME_PATH=<path>` |
| npm access | Lighthouse 12.8.2 via `npx` | downloads itself the first time (~360 MB of cache) |

If `/home` is short on space, install `playwright-core` somewhere else and export `LINUS_ENTREGA_CACHE=<dir>`, and move the npm cache with `npm_config_cache=<dir>`.

Review and planning need none of this.

---

## Usage

### The menu
With the plugin installed, a bar shows up above the prompt (labels are in Portuguese):

```
Do plugin linus-torvalds-assistant
[○ off]  último 1m 12s  [Arquitetura] [Código] [Rede] [Infra] [Segurança] [Entrega] [Planejar] [Detalhes]
```

| Button | Key | What it does |
|---|---|---|
| on/off | `o` | Turns on "Linus mode": every prompt goes through the skill. A plain question gets a short answer in Linus' tone; the panel only appears when there is material to review. The setting is kept between sessions. |
| Arquitetura, Código, Rede, Infra, Segurança (Architecture, Code, Network, Infra, Security) | `q` `w` `e` `r` `t` | Review of that area. Default scope: what changed on the branch. |
| Entrega (Delivery) | `y` | Delivery mode for the current project's website. |
| Planejar (Plan) | `p` | Type what you want at the prompt and press it: it becomes a plan. |
| Detalhes (Details) | `d` | Time and tool count of the last turn. |

Without the menu (for example, if your interface doesn't show the bar), just ask in text. The trigger phrases are in Portuguese; English requests that clearly ask for a review, an audit or "Linus" usually trigger it too.

### Review
```
Linus, revisa esse script de deploy antes de eu colocar no cron.   # review this deploy script before I put it in cron
Linus, revisa a segurança do que mudou nessa branch.               # security review of what changed on this branch
Linus, auditoria completa do projeto.                              # full project audit
```
What to expect:
- **Read-only:** it never changes code, configuration or devices during a review.
- **Every finding has a location and proof** (file:line, rule, command output, or a "user X does Y and gets Z" scenario). Without proof it goes to "To verify".
- **Real citations:** RFC, CWE, CIS and official docs only when it is sure. When in doubt it writes "source to be verified".
- **Counter-check:** every CRITICAL or HIGH finding is challenged by another specialist before it goes into the report.
- **Tools before opinion:** runs `shellcheck`, `ruff`, `bandit`, `semgrep`, `pip-audit` and `npm audit` if installed, and says which are missing.
- **Lean report:** verdict, findings table, detail only for CRITICAL and HIGH, what's right, what to verify, what to fix first, and what to study.
- Your project's rules (`CLAUDE.md`, `docs/SECURITY.md`) outrank the generic checklist.
- If the report is going to someone else (a client, management), say so. It keeps the rigor and drops the swearing.

### Website delivery
```
Linus, modo de entrega: terminei o site, verifica tudo e deixa pronto pra publicar.
# delivery mode: the site is done, check everything and get it ready to publish
```
1. Reads `CLAUDE.md`, creates an `entrega/YYYY-MM-DD` branch and starts the site locally.
2. **Measures:** Playwright at 7 widths (320 to 1920 px) for console errors, horizontal scrolling, tap targets, small text, focus, SEO, headers, links and exposed files, plus Lighthouse on mobile and desktop, **one page at a time**.
3. **Initial scoreboard** with a score in 7 areas: performance, accessibility, best practices, technical SEO, content SEO, responsiveness and security.
4. **Fixes** whatever is below 9.0, with tests, in up to 3 rounds, measuring again after each one.
5. **Wraps up** with the before and after scoreboard, the changes, the blockers (what depends on you, such as copy, credentials or a CDN) and the question **"Can I publish?"**.

Rules it won't break:
- Every area needs **9.0 or more**; the average doesn't rescue a bad area. An area that couldn't be measured fails.
- No score cosmetics: no hiding content from crawlers, no `noindex`, no removing features without asking.
- It doesn't publish without your OK. Product decisions, such as dropping a heavy 3D mockup, are asked, not made.

The full scoring rubric is in [`placar-web.md`](skills/linus-torvalds-assistant/references/placar-web.md). The scripts can be used on their own:

```
S=skills/linus-torvalds-assistant/scripts
node $S/medir.mjs --base http://localhost:8090 --saida .entrega-linus
bash $S/lighthouse.sh http://localhost:8090 .entrega-linus
node $S/placar.mjs .entrega-linus --banca .entrega-linus/banca.json   # exits 0 only if everything >= 9.0
```

### Planning
```
Linus, planeja um site institucional para a minha empresa.   # plan a corporate website for my company
```
1. Asks **3 to 5 strategic questions in a single round**, with options and its recommendation. For a website, one of them is the delivery target (9.0 in every area by default).
2. Designs it with the panel, proposes 2 or 3 approaches and cuts what isn't needed yet.
3. Writes the plan to `docs/plans/`, with small tasks, TDD, exact files, dependencies and **waves**.
4. Runs it **in waves of up to 4 parallel agents**, never two on the same file, with the model picked by task difficulty, or **directly** in the session.
5. A website starts at the 9.0 standard, and the last task is always delivery mode.

---

## What's inside

```
skills/
  linus-torvalds-assistant/     review + delivery
    SKILL.md
    references/                 panels and checklists: networking, code, architecture, infra,
                                security, web security, databases, front-end, delivery, scoreboard
    scripts/                    medir.mjs, lighthouse.sh, placar.mjs (+ placar.test.mjs)
  linus-planejador/SKILL.md     planning
hooks/register.tsx              the menu above the prompt
evals/                          test cases with planted bugs and an answer key
```

## Tests

`evals/` has 7 cases with planted bugs and an answer key: Django with IDOR, a MikroTik firewall, a backup script, correct code (to catch false positives), a plain question, a site for delivery mode, and the planner's questions. How to run them is in [`evals/README.md`](evals/README.md) (Portuguese). Run them after any change to the skills.

The scoreboard rubric has its own tests, which CI runs on every push:
```
node --test skills/linus-torvalds-assistant/scripts/placar.test.mjs
```

The passwords inside `evals/casos/` are **fake** and planted on purpose: the test is whether Linus finds them. The `.env` for case 06 is not stored in the repo; `node evals/preparar-06.mjs <dest>` creates it in the test copy, so secret scanners have nothing to flag.

## License

MIT
