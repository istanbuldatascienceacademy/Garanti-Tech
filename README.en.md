# Copilot, MCP and Token Economics

[Türkçe](README.md) · **English**

The **participant material** for a one-day workshop. You can work through
the labs on your own, start to finish.

There are two editions. **Open the folder that matches your IDE:**

| Folder | For |
|---|---|
| **[`intellij/`](intellij/)** | IntelliJ IDEA and other JetBrains IDEs |
| **[`vscode/`](vscode/)** | Visual Studio Code |

---

## Getting started

> [!IMPORTANT]
> **Open the folder for your IDE as the workspace — not the repository
> root.**
>
> Copilot looks for instruction files (`.github/`) and the MCP
> configuration (`.mcp.json`) **at the workspace root**. Open the repo
> from its root and it finds neither, and the labs will not work.

**VS Code:** `File → Open Folder…` → pick `vscode`
**IntelliJ:** `File → Open…` → pick `intellij`

Then, in a terminal inside that folder:

```bash
bash kurulum.sh
```

The folder's own `README.md` takes it from there.

---

## What is in the folder

| File | What it is |
|---|---|
| `README.md` | **The labs** — step by step, self-paced |
| `LAB-KILAVUZU.md` | The same labs as a printable guide with tables to fill in (Turkish) |
| `CALISMA-KITABI.md` | Topic summaries plus the labs, for coming back later (Turkish) |
| `Konu-Ozetleri.pdf` | The topic summaries as a printable booklet, 18–20 A4 pages (Turkish) |
| `kurulum.sh` | One-command setup |
| `TESHIS.sh` | An eight-section diagnostic for when you are stuck |
| `cost/` `mcp_server/` `tests/` | The code you run in the labs |

> [!NOTE]
> The scripts and their output are in Turkish, since that is the
> workshop's delivery language. Every command you need is in the English
> page, and `TESHIS.sh` prints a diagnosis you can paste into a
> translator.

---

## Prerequisites

| Required | Why |
|---|---|
| **VS Code** or **IntelliJ IDEA** 2025.2+ | Labs 1, 2 and 3.5 happen in the IDE |
| **GitHub Copilot extension**, current version | MCP, custom agents and skills |
| **An active Copilot subscription** | Agent mode and tool calls |
| **Python 3.10+** | The scripts in Labs 2, 3 and 4 |

The code is Python; **you do not need to know Java.** One step in Lab 2
has you write about twenty lines, and the skeleton is given.

> [!NOTE]
> Two steps need the Billing screen and budget settings (Labs 3.1 and
> 4.5). Without admin access you can **still do the labs** — write down
> which screen you need and from whom.

---

## Why the two editions differ

The code is the same; what changes is how Copilot behaves in the IDE. As
of November 2026:

| | IntelliJ | VS Code |
|---|---|---|
| MCP configuration | `~/.config/github-copilot/intellij/mcp.json` — **global** | `.mcp.json` — **in the repo, reviewable in a PR** |
| Top-level key | `servers` | `mcpServers` |
| Reloading the server | Quit the IDE completely and reopen | **MCP: List Servers → Restart** |
| When it will not start | Dies silently | **Show Output** tells you why |
| Prompt files | `.prompt.md` works | **Not loaded** → `.github/skills/<name>/SKILL.md` |

That last row is the most disruptive change of November 2026: VS Code
moved to the **Copilot harness**, and that harness does not load prompt
files. The older *Local harness* still does, but it is **removed in
February 2027.**

---

## About the figures

Rate table: **GitHub Docs · Models and pricing · 24 November 2026.**
The scenario figures rest on modelled usage assumptions — **an
order-of-magnitude guide, not evidence.** Your own number is always in
**GitHub → Settings → Billing → Usage**.

Prices and thresholds change; keep the `RATES` table in
`cost/calculator.py` current.

---

**Zekeriya Beşiroğlu** · [İstanbul Data Science Academy](https://istdsa.com)
· Zekeriya.besiroglu@istdsa.com

For questions and corrections, please use this repository's **Issues** tab.
