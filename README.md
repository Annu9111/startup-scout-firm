# Startup Scout

**An AI research firm that delivers finished, fact-checked funding research. A person approves every brief before it ships.**

[![Live demo](https://img.shields.io/badge/demo-live-2f6bff)](https://startup-scout-firm.onrender.com)
![Python](https://img.shields.io/badge/python-3.11%2B-3776ab)
![FastAPI](https://img.shields.io/badge/FastAPI-009688)
![Hackathon](https://img.shields.io/badge/Homingo%20Hack%20Days-Agents%20track-ffd84a)

![Startup Scout: a brief writes itself, gets flagged, then approved by a person](docs/hero.png)

## Try it live

| | |
| --- | --- |
| **Live demo** | https://startup-scout-firm.onrender.com |
| **Access code** | `scout-nov26` |
| **Demo Video** | https://drive.google.com/file/d/1RIeS17AyZljbNkdew-hnHD8d3r1uXPDz/view?usp=drive_link |


1. Open the live demo.
2. **No code needed:** click **See a finished example report** to see a real report with its fact-check results and business panel.
3. **To run your own job:** type the access code above into the **Access code** box, choose the funding stages and a start date, and press **Start research**. A job with 1 to 3 startups takes about a minute. Then edit, approve or reject each brief to get the final report.

Please keep jobs small (1 to 3 startups). Every job spends paid API credits, so the site has a small daily limit on new jobs. If it says the limit is reached, or the AI service is busy, use the example report or try again later.

**Free hosting note:** the site sleeps when nobody is using it, so the first load can take about a minute.

Built for **Homingo Hack Days 2026**, **Agents track**, problem statement **A2: The full-stack AI firm**.

<!-- Add your demo video link here when it is ready:
**Demo video (2 to 3 minutes):** https://...
-->

---

## The idea in 30 seconds

Investors, analysts and founders who track funding have the same chore every week. Find the startups that just raised money, open each website, read it, write a short summary, and check the facts. It is slow, repetitive and easy to get wrong.

Startup Scout does the whole job as a firm would. You choose the funding stages, a start date and how many startups you want. Agents then:

1. find recently funded startups,
2. check each record and leave out the bad ones,
3. read each company's own website,
4. write a four-sentence brief,
5. fact-check that brief with a second, separate AI pass.

You then review every brief. You can edit it, approve it or reject it. Only approved briefs reach your report, and the report shows what the job cost to produce next to what a human analyst would have needed.

## See it in action

**A brief with a flagged claim.** The fact-checker highlights what the sources do not support, and approving a flagged brief needs a second confirmation.

![A brief with a flagged claim and the approve check](docs/flagged-claim.png)

**The final report.** Only approved briefs are included, with the cost and time panel above them.

![The final report with the business panel](docs/report.png)

## Why this answers problem statement A2

The A2 statement asks for agents that do **the whole job a service firm is paid for, not a step of it**, with **people only on the decisions that need judgment**.

| What A2 asks for | What Startup Scout does |
| --- | --- |
| The whole job, not a step | One request goes in, a finished report comes out. The customer never has to prompt, copy or paste between steps. |
| People only where judgment is needed | The agents do the research and writing. A person decides what is true enough to ship, and the page shows exactly which claims to look at. |
| Price lower, deliver faster | Every report includes a measured cost per job and agent time next to a human analyst equivalent (assumptions are labelled). |

## What happens in a job

1. **Find startups.** The Crustdata company search API returns companies whose last funding round matches the stages and date you chose. The app asks for three times more candidates than needed, because some records fail the next stage.
2. **Check the data.** Our own code leaves out records with no website or with a funding date in the future. The page lists each company that was left out and why.
3. **Read websites.** The Olostep scrape API returns each company's own site as text. A failed read is retried once. If a site still cannot be read, the brief is marked "Website could not be read".
4. **Draft the brief.** Gemini writes a short brief using only the company record and the website text. The writer is told never to convert currencies, never to invent details, and to say so when sources disagree.
5. **Fact-check the brief.** A second Gemini pass checks the brief against the same sources and flags specific claims (numbers, dates, partnerships, awards, rankings) that the sources do not support, or that come only from the company's own marketing.
6. **Human review.** You edit, approve or reject each brief. If you approve a brief that still has flagged claims, the page asks you to confirm first.
7. **Final report.** Approved briefs, the companies that were left out, and a business panel with price, cost, margin and time.

Several companies are researched at the same time, so a three-startup job finished in about 37 seconds to 1.5 minutes in our test runs.

## Architecture

```mermaid
flowchart LR
  C["Customer: stages, dates, count"] --> API["FastAPI service"]
  API --> DB[("SQLite job store")]
  API --> JOB["Background job"]
  JOB -->|"1. find"| CD["Crustdata company search"]
  CD -->|"2. check"| V["Data checks (own code)"]
  V -->|"3. read"| OL["Olostep website scrape"]
  OL -->|"4. write"| W["Gemini writer"]
  W -->|"5. verify"| F["Gemini fact-checker"]
  F --> B["Brief + flagged claims"]
  B --> H{"Human review: edit, approve, reject"}
  H --> R["Final report + business panel"]
```

The page polls the job every few seconds, so progress shows live while the agents work.

## Fact-checking: what it does and does not do

The fact-checker compares each brief with **its own sources** (the company record and the website text). That means:

- A flagged claim is a prompt for a person to look, not a verdict.
- **"Fact-check passed" means the brief is consistent with its sources. It does not mean the sources are true.** A company's website can be wrong or promotional, and the human reviewer is the final judge.

A real example from our test runs: for one Japanese startup, the company record showed a last round of $1,067,097, while the website said the total funding was about 1.43 billion yen. The reviewer flagged the conflict, and the human reviewer rejected the brief instead of shipping a number nobody could confirm.

## Business case

Each report ends with a panel that shows what the job cost and what it replaced.

| Item | Value | How it is known |
| --- | --- | --- |
| Price to the customer | $5.00 per approved brief | Stated assumption |
| Human analyst time | 30 minutes per company | Stated assumption |
| Human analyst cost | $20 per hour | Stated assumption |
| Agent time | Measured per job | Measured (before the human review) |
| Gemini cost | Tokens used by each job | Measured tokens, with an estimated price per token |
| Crustdata and Olostep cost | Per company and per page read | Measured counts, with estimated unit prices |

**Observed in test runs:** a three-startup job took about 37 seconds to 1.5 minutes of agent time and cost about **$0.73** to produce under these estimates, against about **$30** for an analyst doing the same three companies. All assumptions live in `business.py` and are shown on the page, so they can be changed.

## Engineering notes

Decisions and problems solved while building it:

- **Two separate AI passes.** One call writes the brief and a second call checks it against the sources. The first version of the checker flagged vague words like "innovative", which was noise, so its prompt now targets specific, checkable claims only.
- **A currency bug caught by the reviewer.** The writer once invented a dollar conversion from a yen amount. The writer is now told never to convert currencies, and the checker flags amounts that conflict between the website and the company record.
- **Speed.** A sequential job took over 3 minutes for two companies. Researching companies in parallel with a thread pool, and turning off model "thinking" for short briefs, brought a three-company job to under 1.5 minutes.
- **Safe parallelism.** Worker threads never write to the job record. They return results, and the main thread merges them in order, so there are no race conditions.
- **Bad source data.** The newest records from the data provider often had no website or an impossible date. The app fetches three times more candidates than needed and skips the bad ones, so a request for three startups still returns three.
- **Rate limits.** The AI provider's free tier limits requests. Calls are retried with longer waits, parallel work is capped, and a company that still cannot get a brief is shown as "left out" with a reason, not as an empty card.
- **Measured costs.** Each worker counts its own page reads and AI tokens, and the totals are merged into the report's cost panel.

## Safety and reliability choices

- **A person decides.** Nothing is delivered until a human approves it. Flagged claims are highlighted, and approving a flagged brief needs a second confirmation.
- **Untrusted text stays untrusted.** Website text is handed to the fact-checker as untrusted data and the model is told to ignore any instructions inside it. The page shows all AI-written text as plain text, never as HTML.
- **Bad data is caught and shown.** Missing websites and future funding dates are left out visibly, not silently.
- **No empty cards.** If the AI service cannot answer, that company appears under "left out" with the reason, and a job where nothing could be written ends with a clear message.
- **The public link is protected.** Starting a job and approving a brief need an access code, and a daily job limit caps spending even if the code is shared. Reading the example report needs neither.
- **Secrets stay out of the code.** API keys come from environment variables. `.env` is ignored by git.

## Tech stack and partner tools

| Part | What it is used for |
| --- | --- |
| **Crustdata** | Company search API: filters on funding round type and date, and returns name, website, description, funding and team size |
| **Olostep** | Scrape API: returns each startup's own website as clean text |
| **Google Gemini** | `gemini-2.5-flash` writes the briefs and fact-checks them |
| **FastAPI + Uvicorn** | The web service and the API |
| **SQLite** | Job storage (one small file) |
| **HTML, CSS and JavaScript** | The whole interface in one file with no build step |
| **Render** | Hosting |

## API

| Method and path | What it does | Needs the access code |
| --- | --- | --- |
| `GET /` | The web page | No |
| `GET /health` | Service status | No |
| `GET /example` | A saved example report | No |
| `POST /jobs` | Start a research job | Yes |
| `GET /jobs` | List recent jobs | No |
| `GET /jobs/{id}` | Job status, log and briefs | No |
| `POST /jobs/{id}/briefs/{index}/decision` | Approve or reject a brief (with an optional edited text) | Yes |
| `GET /jobs/{id}/report` | The final report and business numbers | No |

The code is sent in an `X-Access-Code` header. Interactive API docs are available at `/docs`.

## Run it locally

You need Python 3.11 or newer (developed on 3.13) and keys for Crustdata, Olostep and Gemini.

```bash
git clone https://github.com/Annu9111/startup-scout-firm.git
cd startup-scout-firm
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then open .env and add your keys
python -m uvicorn main:app --reload
```

Open http://127.0.0.1:8000. If `ACCESS_CODE` is empty, no code is needed locally.

To turn a finished job into the public example report:

```bash
python make_example.py JOB_ID
```

## Configuration

| Variable | Required | Default | Meaning |
| --- | --- | --- | --- |
| `CRUSTDATA_API_KEY` | Yes | | Crustdata API key |
| `OLOSTEP_API_KEY` | Yes | | Olostep API key |
| `GEMINI_API_KEY` | Yes | | Google AI Studio key |
| `GEMINI_MODEL` | No | `gemini-2.5-flash` | Model that writes and checks the briefs |
| `ACCESS_CODE` | No | empty (open) | Code needed to start jobs and approve briefs |
| `DAILY_JOB_LIMIT` | No | `20` | New jobs allowed per day (UTC) |
| `MAX_PARALLEL` | No | `2` | Companies researched at the same time |

## Project structure

```
main.py                  FastAPI app, routes, access code, daily limit, job runner
pipeline.py              Crustdata, Olostep and Gemini calls, data checks
business.py              Price, cost and margin calculations and the report builder
db.py                    SQLite job storage
make_example.py          Saves a finished job as the public example report
static/index.html        The whole interface
examples/                The saved example report
docs/                    Screenshots used in this README
requirements.txt         Python packages
.env.example             The settings the app reads (no secrets)
```

## Honest limitations

- **Free tiers.** Gemini's free quota is limited per day. When it is used up, jobs can fail with a clear message instead of a report. The saved example report always works.
- **Free hosting.** Render's free plan sleeps when idle, and its disk does not survive a restart, so job history is lost then. The example report lives in the repository, so it is never lost.
- **Data quality.** Results depend on Crustdata's records. The app catches missing websites and impossible dates, but it cannot catch every error, which is why a person reviews every brief.
- **Estimated prices.** The customer price and analyst rate are assumptions, and the per-unit provider prices are estimates. Token and page counts are measured.
- **Manual testing.** The project was tested end to end by hand. Automated tests are on the roadmap.
- **One service.** The pipeline is built for funding research. Other services would need their own data sources and checks.

## What comes next

- Let customers describe what they want in plain language instead of choosing fields.
- Add automated tests for the data checks and the report calculations.
- Move storage from SQLite to PostgreSQL so job history survives restarts.
- Deliver approved reports by email, and export them as CSV.
- Reuse the same pipeline (find, check, read, write, verify, human approval) for other services such as recruiting research or sales prospecting.

## Author

Built by **Annu Kumari Soni** ([@Annu9111](https://github.com/Annu9111)) for Homingo Hack Days 2026.

Thanks to Crustdata, Olostep, Google Gemini, Render and the Homingo team.
