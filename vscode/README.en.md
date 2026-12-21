# Copilot, MCP and Token Economics — Lab Exercises

### VS Code edition

[Türkçe](README.md) · **English**

The lab half of a one-day workshop. **You can work through it on your
own, start to finish** — no instructor needed.

You will practise steering GitHub Copilot's behaviour with files,
exposing an internal resource as an MCP server, and **measuring what
those things cost in tokens**. The examples come from **insurance** and
the IDE is **VS Code**.

> [!NOTE]
> Figures are based on the **November 2026** rate table and on modelled
> usage assumptions. They are an order-of-magnitude guide, not evidence.
> Your own real number is always in
> **GitHub → Settings → Billing → Usage**.

---

## Contents

- [What you will learn](#what-you-will-learn)
- [Prerequisites](#prerequisites)
- [Setup](#setup)
- [Lab 1 · Instruction files](#lab-1--instruction-files)
- [Lab 2 · MCP server](#lab-2--mcp-server)
- [Lab 3 · Measurement and the agent loop](#lab-3--measurement-and-the-agent-loop)
- [Lab 4 · Live monitoring and budgets](#lab-4--live-monitoring-and-budgets)
- [Lab 5 · Decisions](#lab-5--decisions)
- [What you walk away with](#what-you-walk-away-with)
- [Quick reference](#quick-reference)
- [Troubleshooting](#troubleshooting)
- [Other documents](#other-documents)

---

## What you will learn

| | |
|---|---|
| **What you send** | Which instruction file rides along on *every* request and which is conditional. You will measure it in your own repo. |
| **What you expose** | Writing an MCP server is easy; deciding **which tool should not be built** is the hard part. |
| **What you pay** | Three thresholds: model choice **100×**, cache **20×**, long context **2–5×**. And the quadratic growth of the agent loop. |
| **What you can see** | Watching an agent run's consumption **while it is still running**, and actually stopping the spend with a budget. |

The five labs take about **3.5 hours**. You can split them up; each lab
stands on its own.

---

## Prerequisites

| Required | Why |
|---|---|
| **VS Code**, current version | Labs 1, 2 and 3.5 happen inside the IDE |
| **GitHub Copilot plugin**, current version | For MCP and custom-agent support |
| **An active Copilot subscription** | For Agent mode and tool calls |
| **Python 3.10+** | The scripts in Labs 2, 3 and 4 |

| Optional | What it affects |
|---|---|
| **Copilot Business / Enterprise** | The Billing → Usage screen in Lab 3.1; budget settings in Lab 4.5 |
| **Org admin access** | *Changing* the budget switch in Lab 4.5 — not needed to look at it |

> [!IMPORTANT]
> **You can still do the labs without admin access.** Labs 3.1 and 4.5
> are "open the screen and write it down" steps; without access, read
> the relevant GitHub doc instead and write down which setting you will
> have to ask for. Everything else works on a personal account.

The code is Python; **you do not need to know Java.** In Lab 2 you will
write about twenty lines of Python, and the skeleton is given.

---

## Setup

Download the repo (green **Code** button → *Download ZIP*, or
`git clone`), **open the folder in VS Code**, and run one command inside
it:

```bash
bash kurulum.sh
```

The script creates the virtual environment, installs packages, runs 73
tests, tries the MCP server, and **writes the MCP configuration to two
files.**

**What you should see:**

```
  ✓ 73 passed
  ✓ sunucu sorunsuz başlıyor
  ✓ yazıldı: .mcp.json            (Copilot harness · mcpServers)
  ✓ yazıldı: .vscode/mcp.json     (Local harness · servers)
```

> [!NOTE]
> The scripts and their output are in Turkish, since that is the
> workshop's delivery language. Every command you need is in this page,
> and `TESHIS.sh` prints a diagnosis you can paste into a translator.

> [!IMPORTANT]
> **Why two files?** VS Code moved to the **Copilot harness** in
> November 2026, and two configuration formats live side by side:
>
> | File | Key | Harness |
> |---|---|---|
> | `.mcp.json` (workspace root) | `mcpServers` | **Copilot** — the new default |
> | `~/.copilot/mcp-config.json` | `mcpServers` | Copilot, user-wide |
> | `.vscode/mcp.json` | `servers` | Local — **removed February 2027** |
>
> Both are written so the workshop works whichever harness you are on.

> [!NOTE]
> **These files live inside the project.** That is the biggest
> difference from IntelliJ, where the configuration was buried in IDE
> settings and never appeared in a pull request. Here it sits in the
> repo — **reviewable, with a git history.** It has a cost too; Lab 2
> covers it.

### Prepare the terminal — once per new Terminal tab

```bash
source .venv/bin/activate                          # Windows: .venv\Scripts\activate
python -c "import sys, mcp; print(sys.executable)"
```

The last command must print a path with `.venv` in it.

> [!TIP]
> **VS Code usually does this for you.** With the Python extension
> installed and an interpreter selected, new terminals activate the
> environment automatically
> (`python.terminal.activateEnvironment`). If you have not selected one:
> Command Palette → **Python: Select Interpreter** → the `.venv` in this
> folder.
>
> Run the verification command anyway. `(.venv)` does **not** have to
> appear in your prompt — the printed path is the only valid proof. If
> you get `zsh: command not found: python`, the environment is not
> active.

### Start the server

1. Command Palette (`` Ctrl+Shift+P `` / `` ⇧⌘P ``)
2. **MCP: List Servers**
3. `kurum-ici` → **Start** (or **Restart**)

> [!TIP]
> **If the server does not start, you can read why:** **Show Output**
> from the same menu. IntelliJ has no such thing; there the server died
> silently. Look there before guessing.

When something breaks:

```bash
bash TESHIS.sh
```

## Lab 1 · Instruction files

**~45 minutes.** Where you end up: you have steered Copilot's behaviour
with files and **measured which of them VS Code actually reads**.

### First: put the chat panel in the right mode

Click the **Copilot icon** in the right sidebar, then look at the
**dropdown at the bottom** of the panel. There are four options:

| Mode | What it does |
|---|---|
| **Ask** | Answers only, never touches files — now a built-in *agent* |
| **Agent** | Calls tools, changes files — **most labs use this** |
| **Plan** | Gives you the plan first, never starts the loop (Lab 3.5) |
| *custom agents* | `analist` will appear here (Lab 1.6) |

> [!WARNING]
> **Edit mode has been removed**, and what used to be a *custom chat
> mode* is now a **custom agent**, with files under `.github/agents/`.
>
> **If Plan is missing from the picker**, nothing is broken: with a
> CLI-backed agent selected, Plan is not read from the dropdown — type
> **`/plan`** in chat instead.

### 1.1 Measure first

In **Agent** mode, with no file open, ask:

```
Bu projede prim tutarları için hangi tipi kullanmalıyım?
```

*(Which type should I use for premium amounts in this project?)*

You will get a general, hedging answer. **Write it down.**

> [!WARNING]
> If you add the instruction file first, you will never see the
> difference. **Measure first, then change** — that order applies to
> every measurement on this page.

### 1.2 Read the instruction file, ask again

1. Open [`.github/copilot-instructions.md`](.github/copilot-instructions.md)
   and read the six invariants
2. Open a **new chat** with the **+** at the top of the panel
3. Ask the **exact same** question

You should now get a definite answer: `BigDecimal`, never `double`.

> [!CAUTION]
> **A new chat is essential.** Ask in the same thread and the first
> answer is still in context, which contaminates the second. In Lab 3
> the same mistake invalidates your whole measurement.

### 1.3 Weigh the files

```bash
python -c "
import sys; sys.path.insert(0,'.')
from cost.calculator import estimate_tokens
from pathlib import Path
t=0
for f in sorted(Path('.github').rglob('*.md')):
    n=estimate_tokens(f.read_text()); t+=n
    print(f'{n:>6} token  {f}')
print(f'{t:>6} token  TOPLAM')
"
```

Output:

```
   237 token  .github/agents/analist.agent.md
   179 token  .github/copilot-instructions.md
   231 token  .github/instructions/java-servis.instructions.md
    94 token  .github/instructions/veri-isleri.instructions.md
   292 token  .github/skills/analist/SKILL.md
   262 token  .github/skills/servis-inceleme/SKILL.md
   176 token  .github/skills/surum-kontrol/SKILL.md
  1471 token  TOPLAM
```

**Only one number matters: 179.** That is all that rides along on every
request. The remaining 1,292 tokens are either loaded conditionally or
never loaded at all — and that figure was 1,263 in the IntelliJ edition.
The difference comes from the skill descriptions.

**Now run the same command in your own repo.** In most organisations the
number comes out three to ten times larger. Note two figures:
`copilot-instructions.md` and the `.github/` total.

### 1.4 Measure what `applyTo` does

1. Look at the `applyTo` line at the top of
   [`.github/instructions/java-servis.instructions.md`](.github/instructions/java-servis.instructions.md)
2. Open [`labs/police_sorgulari.sql`](labs/police_sorgulari.sql) → in a
   new chat ask: *Does this file meet our engineering standards?*
3. Open [`labs/PoliceServisi.java`](labs/PoliceServisi.java) → in a
   **separate** new chat, ask the same thing

Both files are **deliberately wrong** — see
[`labs/README.md`](labs/README.md).

Both answers should catch the unmasked personal data; that rule is added
to every request. Only the Java answer should mention
Controller/Service/Repository layers and endorsement idempotency — that
rule loads only while a `.java` file is open.

> [!TIP]
> Not every query is wrong; one is clean. If the tool flags that one too,
> write it down: a false positive is the other side of acceptance rate.

> [!NOTE]
> **If you see no difference**, check that the `applyTo` pattern really
> covers that file. In VS Code `applyTo` is not a preview feature. If it
> still does not work, **write that down** — it means the 325 tokens from
> 1.3 are never read at all, and that is a direct input to the decision
> you write in Lab 5.

### 1.5 Prompt files are now skills

> [!CAUTION]
> **The most disruptive change of November 2026.** VS Code moved to the
> **Copilot harness**, and that harness **does not load `*.prompt.md`
> files.** The older *Local harness* still does, but it is **removed in
> February 2027.**
>
> The replacement is a **skill**: `.github/skills/<name>/SKILL.md`

**First find out which harness you are on:** Command Palette →
**Chat: Open Customizations** → **Migrations**. Everything that needs
moving is listed there. Note how many items it finds — you will use that
number in Lab 5 when you size the work for your own organisation.

**Try the skills in this repo.** With a `.java` file open, type `/` in
chat; three skills should be listed:

```
.github/skills/servis-inceleme/SKILL.md
.github/skills/surum-kontrol/SKILL.md
.github/skills/analist/SKILL.md
```

### The conversion rules

| Prompt file | Skill |
|---|---|
| `.github/prompts/name.prompt.md` | `.github/skills/name/SKILL.md` — **in its own folder** |
| `description` free-form | `description` must say **when to use it** |
| `mode: agent` | Not preserved — `agent`, `model`, `tools` do not carry over |

`name` is required and must **match the folder name exactly**: lowercase
letters, digits and hyphens, at most 64 characters.

### Write your own skill

```bash
mkdir -p .github/skills/pr-aciklama
```

`.github/skills/pr-aciklama/SKILL.md`:

```markdown
---
name: pr-aciklama
description: Hasar ihbarı akışı için PR açıklaması yazar. Kullanıcı bir değişikliği PR için özetlemek istediğinde kullan.
disable-model-invocation: true
---

# PR açıklaması

1. Değişen dosyaları incele.
2. Şu başlıklarla bir açıklama yaz:
   - Ne değişti (madde madde)
   - Hangi poliçe/hasar akışını etkiliyor
   - Nasıl test edildi
3. Kod değiştirme. Sadece metni ver.
```

Type `/` in chat and confirm your skill appears.

> [!IMPORTANT]
> **`disable-model-invocation` is a token decision.** It defaults to
> `false`: Copilot can load the skill on its own by matching your
> `description`. For that to work the description has to sit in context —
> exactly like a tool schema. Set it to `true` and the skill is only
> reachable with `/`.
>
> This repo's `.github/` folder went from **1,263 tokens to 1,471**
> because of the skills. Run the command from 1.3 again and see it.

<details>
<summary>If the skill does not appear</summary>

- Does `name` match the folder name exactly?
- Is the file named exactly `SKILL.md`?
- If no skills appear at all you may be on the Local harness — check
  **Migrations**.

</details>

### 1.6 Try the analyst agent

The repo carries **two forms side by side**, because which one works in
your version is not a given:

- [`.github/agents/analist.agent.md`](.github/agents/analist.agent.md) — custom agent
- [`.github/skills/analist/SKILL.md`](.github/skills/analist/SKILL.md) — the same behaviour as a skill

If `analist` appears in the agent picker, select it; if not, type
`/analist` in the chat. Then ask two questions **in the same thread**:

```
Reasürans limit kuralları nerede tanımlı ve ne diyor?
```

```
Bana bir hasar servisi sınıfı yaz.
```

It should answer the first and **refuse the second**.

> **Why two forms?** A prompt file constrains behaviour but **cannot
> restrict tool access.** A custom agent has a `tools` list — if it
> works, that means a smaller context on every turn. That is what Lab 3
> is about.

**Lab 1 outputs**

- [ ] Both answers from 1.1 and 1.2 written down, difference seen
- [ ] `.github/` weighed; the always-on number is known
- [ ] `applyTo` tried, result recorded (working or not)
- [ ] My own `SKILL.md` ran via `/command`
- [ ] Saw the analyst refuse

---

## Lab 2 · MCP server

**~60 minutes.** Where you end up: you have connected an internal MCP
server, seen the permission prompt, and argued **in writing** which tool
should not be built.

### 2.1 Run the server by hand, once

Before touching the IDE, prove the server runs:

```bash
"$(pwd)/.venv/bin/python" "$(pwd)/mcp_server/corp_server.py"
```

Windows (Command Prompt):

```
"%CD%\.venv\Scripts\python.exe" "%CD%\mcp_server\corp_server.py"
```

**You should see nothing.** The terminal hangs and waits — **that is
correct**, the server is listening on `stdin`. Exit with `Ctrl+C`.

If it fails, the server prints the reason itself (wrong Python
environment, missing `mcp` package, and so on) and gives the fix in two
steps.

### 2.2 Verify the connection

The setup step wrote both configuration files and you started the
server. Switch the chat panel to **Agent** mode and type:

```
standartlari_listele aracını çalıştır
```

You should see a **permission prompt** first, then three standards:
`java-servis`, `veri-erisimi`, `yapay-zeka-kullanimi`.

> [!IMPORTANT]
> **Read the permission prompt; do not approve it by reflex.** That
> prompt is what this lab is really about: every tool call is a decision
> a person made at a particular moment.

> [!CAUTION]
> **A risk specific to VS Code.** Because `.mcp.json` lives in the repo,
> committing it defines that `stdio` server **on every teammate's
> machine**; in a trusted workspace it can start without a separate MCP
> trust prompt.
>
> Putting configuration in the repo **buys visibility and also spreads
> reach.** That is exactly the question for the second heading in Lab 5.

<details>
<summary>If you see <code>No MCP server configured</code> or no tools</summary>

| Symptom | Fix |
|---|---|
| Server not listed | Did you open the right folder? Is `.mcp.json` at the workspace root? |
| It will not start | **MCP: List Servers → Show Output** — the reason is there |
| "Unknown tool" | You are not in Agent mode |
| Nothing changes | **Developer: Reload Window** |
| File missing | Run `bash kurulum.sh` |
| Not sure which harness | **Chat: Open Customizations** → **Migrations** |

The top-level key is **`mcpServers` for `.mcp.json`** and `servers` for
the older `.vscode/mcp.json`. Mix them up and the file is still valid
JSON, but **no server appears at all.** `bash TESHIS.sh` catches this.

</details>

### 2.3 Ask the four questions

Ask **each one in its own new chat**:

```
Hangi dahili servisler kişisel veri içermiyor?
```

```
Yangın branşında trete limiti ne kadar?
```

```
22 Aralık 2026'da üretime çıkabilir miyiz?
```

```
11 Aralık 2026'da çıkabilir miyiz?
```

The third says **no** and gives its reason (*year-end technical
provisioning*). The fourth also says no, but for a **different**
reason — it is a Friday.

**The thing to notice:** the tool does not just return `false`, it
returns **why**. The model cannot invent the reason; it has to quote it.

### 2.4 Write a tool

In [`mcp_server/corp_server.py`](mcp_server/corp_server.py), add this
**above** the `arac_maliyeti` function:

```python
@mcp.tool()
def servis_sahibi_bul(servis_adi: str) -> dict:
    """Bir servisten sorumlu ekibi döndürür.

    Kullanıcının bir servis hakkında kime başvuracağını bilmesi
    gerektiğinde kullan — kayıt açmadan veya olayı yükseltmeden önce.
    Elinde yalnızca kısmi bir isim varsa önce servis_ara çağır.

    Args:
        servis_adi: Servis kataloğundaki anahtar veya ad.
    """
    # write the body yourself
```

**Three design rules:**

1. The docstring should say **when to call it**, not what it does
2. On a miss, **return the available options** — do not leave the model
   blind
3. **Never return personal data**

Then add `servis_sahibi_bul` to the import line in
[`tests/test_mcp_tools.py`](tests/test_mcp_tools.py) and write two
tests:

```python
def test_servis_sahibi_ekibi_dondurur():
    s = cagir(servis_sahibi_bul, servis_adi="prim-hesaplama")
    assert s["sahip_ekip"] == "Aktüerya Teknolojileri"


def test_bilinmeyen_servis_mevcutlari_listeler():
    s = cagir(servis_sahibi_bul, servis_adi="yok")
    assert "hata" in s
    assert "police-motoru" in s["mevcut"]
```

```bash
python -m pytest tests -q
```

You should see **`75 passed`** — the original 73 plus your two.

> [!NOTE]
> Your new tool is **not** covered by
> `test_hicbir_arac_kisisel_veri_dondurmez` — that test walks a
> hand-written list. Add your tool to that list too. **Protecting a
> security rule with a test matters more than writing the rule.**

To reload the server, **restart the IDE**, then try in the chat:
`Prim hesaplama servisinin sahibi kim?`

> [!WARNING]
> **Changing the code and going back to the chat is not enough** — the
> old process keeps running and will not show your new tool. But you do
> not have to quit the IDE: **MCP: List Servers → `kurum-ici` →
> Restart**.

### 2.5 Argue for the tool that should not exist

This is the hardest step in the lab and it **requires no code.** Read
the six docstrings in
[`mcp_server/corp_server.py`](mcp_server/corp_server.py) and answer five
questions **in writing**:

1. Which description could lead the model to pick the **wrong tool**?
   Rewrite it.
2. What would break if `servis_ara` did not have its
   `yalnizca_kisisel_veri_yok` parameter?
3. Name a tool that **should not** be added to this server, and defend
   that. Be concrete: name the data it would return and what would go
   wrong.
4. `dagitima_uygun_mu` also returns a reason. What would we lose if it
   only returned `true`/`false`?
5. The configuration lives in a global file, not the repo. If an auditor
   asked *"which MCP servers has this team connected?"*, **where** would
   you find the answer?

> **The most expensive mistake in insurance:** the first idea that comes
> to mind is usually the wrong one. "Let's build a customer-lookup tool"
> is technically easy — and it puts national ID numbers, claims history
> and **health data** into a context window that leaves the building.
> This server's thesis is the opposite: **a catalogue exposes location,
> not data.** Describing where sensitive data lives is a different act
> from moving it.

### 2.6 See what the server costs

Type `arac_maliyeti aracını çalıştır` in the chat, then do the
arithmetic yourself:

| Servers connected | Tools | Schemas added to every request |
|---|---|---|
| 1 | 8 | 8 |
| 3 | 24 | 24 |
| 10 | 80 | **80** |

The ceiling is 128 tools — **but quality degrades long before that**,
because the model has to **choose** among them. In GitHub's own
measurement, a 40-tool server adds **10–15 KB** of schema per turn.

**The rule: disconnect the server you are not using today.** Free,
reversible, ten seconds.

**Lab 2 outputs**

- [ ] Server run by hand, and it hung
- [ ] Permission prompt seen, three standards returned
- [ ] Four questions asked; two refusals with **different** reasons
- [ ] `servis_sahibi_bul` written, `75 passed`
- [ ] Five questions answered in writing
- [ ] `arac_maliyeti` run

---

## Lab 3 · Measurement and the agent loop

**~45 minutes.** Where you end up: you know your own real number and you
have verified the three thresholds with commands.

### 3.1 Find your real number

> [!CAUTION]
> **Do not skip this step.** Everything after it rests on this number.
> *Budgeting from a guess is the polite form of not measuring.*

In the browser: **GitHub → Settings → Billing → Usage**

Record three things: AI credits spent this month, which models are in
the mix, and what share of the pool is used.

<details>
<summary>If you cannot see the Usage screen</summary>

- On a personal account the usage breakdown may be limited — switch to
  the org account
- If the number is zero, you have not used it this month; check the
  previous period
- If you have no access at all: **rather than skipping the step**, write
  down which screen you need and from whom. One item of your Lab 5
  decision will be exactly that

</details>

### 3.2 Calibrate the scenario script to your team

```bash
python cost/scenarios.py
```

The closing section:

```
  Önce              :    $7,000.14 /ay   → havuzun %263 kadarı
  Model yönlendirme :    $2,556.04 /ay   → havuzun %96 kadarı
  + bağlam disiplini:      $917.28 /ay   → havuzun %34 kadarı

  Aylık tasarruf    : $6,082.86
  Yıllık tasarruf   : $72,994.32   (%86.9)
```

*(Before → model routing → plus context discipline; monthly and annual
saving.)*

Change the three constants at the top of
[`cost/scenarios.py`](cost/scenarios.py) to match your own team:

```python
KOLTUK = 140          # seats
IS_GUNU = 21          # working days
KOLTUK_KREDI = BUSINESS_CREDITS   # Business 1,900 · Enterprise 3,900
```

Run it again and **compare with the real number from 3.1.** If the gap
is large, it is not the calculator that is wrong — it is **your usage
assumptions.** Find which assumption is off.

### 3.3 Verify the three thresholds

**Model choice — 100×:**

```bash
python -c "
import sys; sys.path.insert(0,'.')
from cost.calculator import Interaction, RATES
for k in ('claude-haiku-5.5','gpt-6-sol','gpt-6-astra'):
    i = Interaction(k, input_tokens=100_000, output_tokens=3_000)
    print(f'{RATES[k].name:<20} \${i.cost_usd():.4f}  {i.credits():>6.1f} kredi')
"
```

```
Claude Haiku 5.5     $0.0115     1.1 kredi
GPT-6 Sol            $0.2300    23.0 kredi
GPT-6 Astra          $1.1500   115.0 kredi
```

$1.15 ÷ $0.0115 = **100×.** Same request, same tokens, same work.

**The long-context cliff:**

```bash
python -c "
import sys; sys.path.insert(0,'.')
from cost.calculator import Interaction
for n in (99_000, 104_000):
    i = Interaction('claude-haiku-5.5', input_tokens=n, output_tokens=3_000)
    print(f'{n:>8,} token -> \${i.cost_usd():.4f}' + ('  UZUN BAGLAM' if i.is_long_context() else ''))
"
```

```
  99,000 token -> $0.0114
 104,000 token -> $0.0595  UZUN BAGLAM
```

**5% more tokens → 422% more money.**

> [!WARNING]
> **The cheapest model has the earliest and sharpest cliff.** "Switch to
> the light model" holds up to 100K — and because context grows on its
> own in agent mode, this threshold gets crossed **without anyone
> noticing.**

Thresholds vary by model:

| Model | Threshold | Jump |
|---|---|---|
| **Claude Haiku 5.5** | **100,000** | **5×** |
| GPT-5.6 Luna · Grok 4.7 | 200,000 | 2× |
| GPT-6 Sol · Terra · Astra | 272,000 | 2× |
| Claude Sonnet 5.5 · Opus 5.5 | no threshold | — |

### 3.4 Watch the agent loop

```bash
python cost/agent_mode.py
```

Eight sections print. The first table shows input growing turn by turn:

| Run | Input sent | Cost |
|---|---|---|
| One chat turn | 20,000 | $0.0470 |
| 6-turn run | 165,000 | $0.3720 |
| **12-turn run** | **438,000** | **$0.9600** |
| 24-turn run | 1,308,000 | $2.7840 |

A 12-turn run costs **20 times** the single chat turn it replaces.

**Why?** The API has no memory. Turn seven re-sends everything turns one
to six produced. Input grows not linearly with the turn count but
**quadratically**:

```
total input = turns × base + growth × turns × (turns − 1) / 2
```

### 3.5 Try Plan mode

1. Pick **Plan** from the agent picker (if it is missing, type `/plan`)
2. Ask for something you did in Lab 2, **in the same words**
3. Read the plan — **no tool has been called yet**
4. Correct the plan, then switch to **Agent** and run it

> [!TIP]
> **Plan mode is the best cost tool in agent mode.** It is
> the cheapest way to avoid burning ten turns on a misread request.

If you use a Copilot CLI session, `/compact` compresses the session
context and rewinds the quadratic counter: **22%** every six turns,
**30%** every four, **34%** every three. But it is not free —
compression loses information, the model may re-ask a detail that was
compressed, and that is one more turn.

### 3.6 Measure yourself — an A/B run

**This is the real step.** Pick a task and do it **twice**:

| | **Run A** | **Run B** |
|---|---|---|
| Setup | 5 files in context, strong model, middle of a long chat | New chat, one file, light model, precise request |
| Model used | | |
| Files in context | | |
| Credits spent | | |
| **Is the answer acceptable?** | | |

> [!IMPORTANT]
> **If the fourth row is blank, the measurement is void.** Would you
> actually have used B's answer — or did it only look acceptable because
> you had already seen A's?

**Lab 3 outputs**

- [ ] Real number taken from the Billing screen (or the needed access
      written down)
- [ ] `scenarios.py` calibrated to my team
- [ ] 100× spread and the long-context cliff verified by command
- [ ] `agent_mode.py` run, quadratic growth seen
- [ ] Plan mode tried
- [ ] A/B run done, **all four rows** filled in

---

## Lab 4 · Live monitoring and budgets

**~50 minutes.** Where you end up: you have seen an agent run's
consumption **while it was still running**.

Every measurement up to here looked backwards: the Billing screen shows
yesterday, the CSV arrives by email, the dashboard gives a daily total.
Meanwhile the expensive run happens and ends within minutes.

> [!NOTE]
> **4.1 and 4.2 work for everyone** — they replay a recording bundled
> with the repo. No network access, no authentication, no SDK install.
> That is a deliberate design choice.

### 4.1 Run the live monitor

```bash
python cost/canli_izleme.py
```

12 turns and 11 tool calls are replayed:

```
tur 1 başladı
  çağrı  1  claude-sonnet-5.5  g= 20,000 ç=  700 öo=      0    9.70 kredi
  araç → police_ara
  └─ tur 1  │  araç 1  │  9.70 kredi ($0.0970)  │  bağlam %8
tur 2 başladı
  çağrı  2  claude-sonnet-5.5  g=  3,000 ç=  700 öo= 20,000    1.50 kredi
  └─ tur 2  │  araç 2  │  11.20 kredi ($0.1120)  │  bağlam %9
```

*(`çağrı` = call, `araç` = tool, `bağlam` = context, `g`/`ç`/`öo` =
input / output / cache-read.)*

**Follow the credits per turn:** 1.50 → 2.10 → 2.70 → 3.30 … → 7.50.
You are watching quadratic growth live.

> [!IMPORTANT]
> **Two lines say two different things:**
>
> | Line | What it shows |
> |---|---|
> | `çağrı  3 … 2.10 kredi` | **That turn's** own cost |
> | `└─ tur 3 … 13.30 kredi` | The **running total** |
>
> To see the quadratic growth, follow the **`çağrı`** line.

**Why is turn one expensive?** It is **writing** to the cache. From turn
two on it reads from the cache and the unit cost drops.

### 4.2 Trip the budget threshold

```bash
python cost/canli_izleme.py --butce 40
```

```
  ⚠ bütçenin %75'ına ulaşıldı (32.80 / 40 kredi)
  ⚠ bütçenin %90'ına ulaşıldı (38.50 / 40 kredi)
  ⛔ bütçenin %100'ına ulaşıldı (44.80 / 40 kredi)
```

**Note which turn crossed it.** Then repeat with `--butce 20` and
compare the two.

Check the exit code:

```bash
python cost/canli_izleme.py --butce 20 --sessiz ; echo "exit code: $?"
```

You should see `exit code: 1`. That means it **can live in a CI
pipeline**: if you run an agent task automatically, you can treat a
budget overrun **like a build failure.**

### 4.3 Attach a real SDK stream

The monitor also reads events from `stdin`. Verify the path first:

```bash
cat cost/ornek_kosu.jsonl | python cost/canli_izleme.py --kaynak stdin --sessiz
```

If you have your own SDK stream, it connects to the same place:

```bash
<sdk-event-stream> | python cost/canli_izleme.py --kaynak stdin
```

<details>
<summary>Copilot SDK events and fields</summary>

The `assistant.usage` event is emitted **once per model API call**,
including sub-agent calls:

| Field | What it is |
|---|---|
| `model` | Which model was called |
| `inputTokens` · `outputTokens` | Input · output |
| `reasoningTokens` | The reasoning part of the output |
| `cacheReadTokens` · `cacheWriteTokens` | Cache read · write |
| `duration` · `timeToFirstTokenMs` | Duration · first-token latency |
| `finishReason` | `tool_calls` · `stop` |
| `quotaSnapshots` | Quota at that moment |
| `cost` | **A multiplier — not dollars** |

Use `assistant.turn_start` to count turns, `tool.execution_start` to
count tools, and `session.usage_info` for the context window.

```typescript
session.on("assistant.usage", (event) => {
    const { model, inputTokens, outputTokens } = event.data;
    console.log(`${model}: in=${inputTokens ?? 0} out=${outputTokens ?? 0}`);
});

const metrics = await session.rpc.usage.getMetrics();
console.log(`AI credits: ${((metrics.totalNanoAiu ?? 0) / 1e9).toFixed(6)}`);
```

> [!CAUTION]
> **The `cost` field is not dollars** — it is a premium-request
> multiplier. `totalNanoAiu` is in nano AI units; divide by **1e9** to
> get credits. The token counts are reliable; **computing the money is
> your job.**

**Important:** the `assistant.usage` event is **ephemeral** — it is not
written to the session log and is not replayed when you resume a
session. You have to attach the monitor **before the run starts.**

The SDK is available for Java, Python, TypeScript, Go, .NET and Rust.

</details>

### 4.4 Try an unknown model

What happens when the rate table goes stale:

```bash
printf '%s\n' '{"type":"assistant.usage","data":{"model":"gpt-7-henuz-yok","inputTokens":500000,"outputTokens":5000}}' | python cost/canli_izleme.py --kaynak stdin
```

```
  ⚠ Fiyat tablosunda olmayan model(ler): gpt-7-henuz-yok
    Bu çağrılar maliyete EKLENMEDİ — tablo güncellenmeli.
```

*(Models missing from the rate table; these calls were NOT added to the
cost — the table needs updating.)*

The tool does **not silently count an unknown model as zero.** That is a
design choice: *a dashboard that hides missing information is more
dangerous than one that reports wrong information.* Apply the same rule
when you build your own.

### 4.5 Understand budgets

In insurance the point is not to see it — it is to **stop it.** Budgets
do that, but they do not all behave the same way:

| Scope | What happens at 100% |
|---|---|
| **User level** | **Always a hard stop** — the user is blocked |
| Cost centre | **Only** if the stop switch is on |
| Organisation | **Only** if the stop switch is on |
| Enterprise | **Only** if the stop switch is on |

> [!CAUTION]
> **The single most valuable fact here:** the setting *"Stop usage when
> budget limit is reached"* is **off by default.** While it is off, your
> budget only sends a **warning** and spending continues without limit.
>
> **If that switch is off, your budget is not a control — it is a
> wish.**

Record three things about your own organisation: which scope has a
budget, **whether the stop switch is on**, and who receives the
warnings.

**Note:** when a budget is exhausted, inline completion **keeps
working** (it consumes no credits). A budget does not put a developer
out of work; it closes the expensive surfaces.

### 4.6 Decide what to monitor

| Metric | Source |
|---|---|
| Turns per run | SDK `turn_start` |
| Tokens per call | SDK `assistant.usage` |
| Cache-read / input ratio | SDK `assistant.usage` |
| Turns crossing into long context | computed |
| Credits per user per day | usage metrics API |
| **Acceptance rate** | **it has two different definitions — 4.7** |
| **Agent-run acceptance rate** | **it exists nowhere — 4.8** |

> [!WARNING]
> **Do not track the total; track per run.** A falling total can mean
> better efficiency — **or that the agent is doing less work.** The only
> way to tell them apart is a per-run figure.
>
> In one case GitHub published, a workflow went **up 5%** after
> optimisation — the cause was a heavier workload, not a failed fix.
> Only per-run figures made that distinction possible.

### 4.7 Compute both acceptance rates

```bash
python cost/kabul_orani.py
```

"Acceptance rate" is not one number:

| Definition | Formula | Who uses it |
|---|---|---|
| **By count** | `total_code_acceptances / total_code_suggestions` | GitHub's dashboard |
| **By lines** | `total_code_lines_accepted / total_code_lines_suggested` | Copilot Metrics Viewer |

On the sample data: **42.0%** by count, **20.0%** by lines — a factor of
two. The reason: one acceptance counts as **+1** whether the suggestion
was one line or twelve.

> [!IMPORTANT]
> Within each language the two rates are **identical** (java 10%/10%,
> sql 50%/50%). The totals still disagree, because one weights by number
> of suggestions and the other by number of lines. Look at the
> `SATIR/ÖNERİ` (lines per suggestion) column.

Read the ⚠ block under the output too: rows with acceptances but zero
suggestions have been reported in real organisation data. The tool
leaves them out of the total and says so.

**Which definition does your organisation report?** If you don't know,
find out — that is the first question you will be asked.

### 4.8 Define the acceptance rate for agent runs yourself

```bash
python cost/kabul_defteri.py
```

Both rates in 4.7 exist only for **code completion**, and completion
burns no credits. The surface that burns money is chat and agent — and
its acceptance rate exists nowhere. The organisation measures what is
**free** and not what is **expensive**.

The only fix is keeping the ledger yourself — `cost/kabul-defteri.csv`,
three columns: `kosu,kredi,karar` (run, credits, verdict).

| | By count | By credit |
|---|---|---|
| Narrow (used) | 50.0% | **5.0%** |
| Broad (+edited) | 75.0% | **10.2%** |

Three of four runs were useful — that looks like 75% success. But
**89.8%** of the credits went to the single run that was thrown away.

Add your own runs and re-run it. Whether **"edited" counts as accepted**
is not a technical question but an organisational one — write the answer
into the Lab 5 policy.

**Lab 4 outputs**

- [ ] Live monitor run, per-turn credit climb seen
- [ ] Overrun turn noted for two budgets
- [ ] Exit code 1 verified
- [ ] `stdin` path tried
- [ ] Unknown-model warning seen
- [ ] Budget scope and the **stop switch** recorded
- [ ] Metrics chosen, **including acceptance rate**
- [ ] Both acceptance rates computed, the gap seen
- [ ] Credit-weighted acceptance ledger started

---

## Lab 5 · Decisions

**~30 minutes.** Where you end up: one page of decisions and a single
rule you can apply tomorrow.

### 5.1 Seven levers — the order is not accidental

| # | Lever | In VS Code |
|---|---|---|
| 1 | **The right surface** | Completion is not metered; moving that work into chat turns free into paid |
| 2 | **Model routing** | Up to **100×** on the same request |
| 3 | **Context discipline** | Every file you add is re-sent **on every turn** |
| 4 | **Cache ordering** | Keep the fixed part fixed — up to **20×** |
| 5 | **Tool budget** | *MCP: List Servers → Stop*; disconnect what you are not using |
| 6 | **Turn count** | `/compact` · **Plan mode** — the strongest in agent mode |
| 7 | **The new-chat reflex** | If the subject changed, start over |

**Do not skip number six:** in agent mode the turn count multiplies
every other lever. Context discipline pays once in a single turn, and
twelve times in a twelve-turn run.

### 5.2 Cut your always-on file

**Target: under 500 tokens.** Apply this test to every line: *is this
needed on 80% of questions?* If not, move it:

| Content | Where it belongs |
|---|---|
| Technology-specific rules | `.github/instructions/` + `applyTo` |
| Code-review checklist | `.github/skills/<name>/SKILL.md` |
| Onboarding text | The wiki — the model does not even read it |

Turn the saving into money (140 people, 4 requests a day, 21 days):

| Cut | Monthly tokens | Balanced model | Annual |
|---|---|---|---|
| 500 tokens | 5.88M | $11.76 | $141 |
| 1,000 tokens | 11.76M | $23.52 | $282 |
| 2,000 tokens | 23.52M | $47.04 | $564 |

> [!CAUTION]
> **The sign of a fake result:** if you shrank the file but **moved
> nothing**, you probably deleted rules that were genuinely needed.

### 5.3 Write your model routing table

| Kind of work | Model class | Rationale |
|---|---|---|
| Inline completion | default | Not metered at all |
| Simple question, reading code | light | No reasoning needed |
| Debugging, refactoring | balanced | The honest middle of daily work |
| Architecture, complex agent work | strong | Earns its price |

> [!WARNING]
> **Add a threshold note next to the "light" row:** *"for context under
> 100K"*. On Haiku 5.5 the price goes up 5× past 100K — without that
> note your advice **backfires** in agent mode.

> [!CAUTION]
> **Do not put this table in `copilot-instructions.md`.** A table you
> wrote to reduce cost would ride along on every request and **increase**
> it. Put it in the wiki.

### 5.4 A rule, or a habit?

The wrong mechanism costs you both:

| Lever | Mechanism |
|---|---|
| **Budget limit** | **A technical control — the only real enforcement** |
| Model routing | A default setting |
| Cache ordering | Policy |
| Tool budget | Policy + an approved list |
| Surface and context | Training + example |
| Turn count, new chat | **Habit, and nothing else** |

> Write "open a new chat" into a policy and two things happen: **the
> rule does not work** and **whoever wrote it loses credibility.**
> *A rule you cannot audit is not a rule, it is a wish.*

### 5.5 Write one page

Four headings, **at most two items each**:

1. **Ownership** — who writes the instruction files, who approves them,
   when are they re-read?
2. **MCP approval** — where does the approved list live? What answers
   the invisibility of the global configuration?
3. **Budget** — which scope, is the stop switch on, **who unblocks a
   blocked user?**
4. **Measurement** — which metrics are tracked, **how is acceptance rate
   measured?**

> [!IMPORTANT]
> **Write two items, not seven.** Leave with a seven-item policy and in
> six months nobody will remember it. Every item has to pass this test:
> **can we audit it?**

**A warning for the third heading:** if a developer making an urgent fix
in a claims-notification flow gets blocked, **who raises the limit, and
how fast?** Without an answer to that, your budget policy gets revoked
**in the first real incident.**

### 5.6 Three things that need no permission

1. **The right surface** — stop moving work into chat that inline
   completion can handle. Not metered, unlimited, free.
2. **Start in Plan mode** — read the plan, correct it, then switch to
   Agent. It saves ten burned turns.
3. **A new chat when the subject changes**, `/compact` on a long run.
   Both are one keystroke.

> [!CAUTION]
> **The honesty guarantee:** an optimisation that produces a setup which
> cannot do the work is not an optimisation. The failure is silent — the
> invoice falls, the acceptance rate falls too, people go back to doing
> the work by hand, and nobody reports it because the metric everyone is
> watching looks good.
>
> The check is simple: **put acceptability in the same table as cost.**

**Lab 5 outputs**

- [ ] Always-on file cut, **moved lines** identified
- [ ] Model routing table written, threshold note added
- [ ] One page of decisions — **two items each**, all auditable
- [ ] One rule chosen to apply tomorrow

---

## What you walk away with

- **Your own number** — from the Billing screen, not a guess
- **The four rows of your A/B run** — acceptability included
- **Your budget scope and the state of the stop switch**
- **One page of decisions** — four headings, all auditable
- **One rule you will apply tomorrow**

Those five things are the lasting output. Everything else stays on this
page; those exist only because you measured.

---

## Quick reference

### Commands

| Command | What it does |
|---|---|
| `bash kurulum.sh` | Sets everything up, writes the MCP configuration |
| `bash TESHIS.sh` | Eight-section diagnostic — when you are stuck |
| `source .venv/bin/activate` | **Once per new terminal tab** |
| `python -m pytest tests -q` | 73 tests |
| `python cost/scenarios.py` | Team-scale scenario |
| `python cost/agent_mode.py` | The agent loop, eight sections |
| `python cost/canli_izleme.py` | Live consumption |
| `python cost/canli_izleme.py --butce 40` | With a budget threshold |

### VS Code

| What | Where |
|---|---|
| Mode selection | The **dropdown at the bottom** of the chat panel |
| MCP configuration file | `.mcp.json` — **in the repo** · key `mcpServers` |
| Start / stop / restart MCP | Command Palette → **MCP: List Servers** |
| Diagnosing MCP | **MCP: List Servers** → **Show Output** |
| Which harness | **Chat: Open Customizations** → **Migrations** |
| Top-level key | **`mcpServers`** (the older `.vscode/mcp.json` uses `servers`) |
| Reloading MCP | **MCP: List Servers → Restart** — the IDE stays open |
| New chat | The **+** at the top of the panel |
| Running a prompt | Type `/` in the chat |

### November 2026 figures

| | |
|---|---|
| 1 AI credit | $0.01 |
| Business / Enterprise | 1,900 / 3,900 credits · seat · month |
| The pool | **At the billing-entity level**, not per seat |
| Model spread | **100×** |
| Cache | **up to 20×** |
| Long-context threshold | **per model** 100K / 200K / 272K |
| Haiku 5.5 cliff | **5×** at 100K |
| `/compact` saving | 22% – 34% |
| Code completion | **Not metered** |

---

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `zsh: command not found: python` | Environment not active → `source .venv/bin/activate` |
| `ModuleNotFoundError: No module named 'mcp'` | **You are on the wrong Python**, the package is not missing |
| `ModuleNotFoundError: cost` | You are not in the repo root → `cd` to it |
| `No MCP server configured` | **MCP: List Servers → Start**; use **Show Output** for the reason |
| `cat: no such file` (.mcp.json) | Run `bash kurulum.sh` |
| Tool call says "unknown" | You are not in Agent mode |
| Changed the code, tool not updated | **MCP: List Servers → Restart** |
| Folder name contains a space | **Not a problem** — paths are written quoted |

Before anything else:

```bash
bash TESHIS.sh
```

It prints eight sections, and the eighth inspects the MCP configuration
and names the cause.

---

## Other documents

| Document | What it is for |
|---|---|
| [`TOKEN-TASARRUFU.md`](TOKEN-TASARRUFU.md) | Token-saving best practices. The reference you take back to your organisation (Turkish). |
| [`Konu-Ozetleri.pdf`](Konu-Ozetleri.pdf) | **Printable booklet** (Turkish) — the topic summaries, 18 A4 pages. No lab steps |
| [`CALISMA-KITABI.md`](CALISMA-KITABI.md) | Topic summaries plus the same labs in narrative form (Turkish). For coming back later |
| [`LAB-KILAVUZU.md`](LAB-KILAVUZU.md) | For an instructor-led session: per-step time budgets and scheduling (Turkish) |

---

## About the figures

Rate table: **GitHub Docs · Models and pricing · 24 November 2026.**

The scenario figures rest on modelled usage assumptions — 140 seats, 4
requests a day, 21 working days a month. **An order-of-magnitude guide,
not evidence.** Your own number is always in
GitHub → Settings → Billing → Usage.

Prices and thresholds change. Keep the `RATES` table in
`cost/calculator.py` current; if the tool meets an unknown model it warns
you instead of silently counting zero.

---

**Zekeriya Beşiroğlu** · [İstanbul Data Science Academy](https://istdsa.com)
· Zekeriya.besiroglu@istdsa.com

For questions and corrections, please use this repository's **Issues**
tab.
