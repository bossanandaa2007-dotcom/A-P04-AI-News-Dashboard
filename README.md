# AI News Dashboard

Week 4 Sunday project: a beginner-friendly, modular AI news pipeline that fetches RSS news, summarizes each story, and exports both CSV and PDF reports.

## Features

- Fetches world/tech news from RSS (no news API key required)
- Supports feed sources:
  - BBC World
  - Reuters World
  - The Verge
- Extracts title, link, date, source, and description
- Filters by optional keywords in `config.py`
- Summarizes each article with Gemini (`gemini-1.5-flash` by default) when `GEMINI_API_KEY` is available
- Falls back to first 2 description sentences when key is missing or API fails
- Exports:
  - `outputs/news.csv`
  - `outputs/news_report.pdf`
- Logs runtime activity to `logs/app.log`

## Project Structure

```text
A-P04-AI NEWS DASHBOARD/
|-- main.py
|-- config.py
|-- requirements.txt
|-- README.md
|-- .gitignore
|-- .env.example
|-- collectors/
|   |-- __init__.py
|   `-- rss_collector.py
|-- ai/
|   |-- __init__.py
|   `-- summarizer.py
|-- exporters/
|   |-- __init__.py
|   |-- csv_exporter.py
|   `-- pdf_exporter.py
|-- outputs/
|   |-- news.csv
|   `-- news_report.pdf
`-- logs/
    `-- app.log
```

## Windows PowerShell Setup and Run

```powershell
cd "A-P04-AI NEWS DASHBOARD"

python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

copy .env.example .env
# then edit .env and paste your GEMINI_API_KEY

python main.py
```

## Output Files

- CSV report: `outputs/news.csv`
- PDF report: `outputs/news_report.pdf`
- Logs: `logs/app.log`

## Gemini Key Behavior

- If `GEMINI_API_KEY` exists in `.env`:
  - The app uses Gemini to generate 2 bullets + 1 "Why it matters" line per article.
- If `GEMINI_API_KEY` is missing:
  - The app automatically uses fallback summaries from article descriptions.

## Configuration

Edit `config.py`:

- `RSS_FEEDS`: source feed list
- `TOP_N`: max articles to keep (default `10`)
- `KEYWORDS`: optional keyword filter list (default `[]` = no filtering)
- `REQUEST_TIMEOUT`: HTTP timeout in seconds
- `PDF_TITLE`: PDF header text
- `GEMINI_MODEL`: default Gemini model name

## Troubleshooting

- Network errors (RSS fetch fails):
  - Check internet connection and retry.
  - Some feed endpoints may be temporarily unavailable.
- Gemini API errors:
  - Verify `.env` key value for `GEMINI_API_KEY`.
  - Confirm your key is active in Google AI Studio.
  - If API fails, app still completes using fallback summary.
- Empty outputs:
  - Check `KEYWORDS` in `config.py`; strict keywords may filter out all articles.
  - Check `logs/app.log` for detailed error messages.

## Notes

- Built for Windows PowerShell compatibility.
- Uses relative paths with `pathlib` for clean portability.
- Code is modular for future ML feature upgrades.
