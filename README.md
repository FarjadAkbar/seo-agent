# SEO Audit Agent

Run a daily technical SEO check with optional GA4 analytics or use the Codex skill for deeper investigations. Each run saves a private Markdown report and live crawl evidence. No automatic site edits, bookings or scheduling.

## Run from the repository root

Use Python 3.10+ in a virtual environment.

```sh
python -m pip install -r requirements.txt
python scripts/daily.py references/botsify.md
```

For any other site save a trusted profile as private/site.json and pass that path instead.

```json
{
  "id": "example",
  "origin": "https://example.com",
  "property": "Example - GA4",
  "paths": ["/", "/pricing", "/contact", "/old"],
  "sitemaps": ["/sitemap.xml"],
  "redirects": {"/old": "/pricing"},
  "noindex": [],
  "links": {"/": ["/pricing"]},
  "events": ["generate_lead"],
  "review": ["Verify lead quality against CRM records."]
}
```

Use a unique id per site and environment. Supply only trusted public HTTPS origins and read-only paths. The crawler checks up to 50 paths, same-origin redirects, robots rules and up to ten URL sitemaps. Configure child maps for indexes. Optional retired_links maps source paths to previously broken references. Recheck target status separately. Raw HTML does not establish Google index status or rendered behavior.

## Data and privacy

Place English GA4 CSV exports in data/SITE_ID/ with original comment headers and matching Property. Supported dimensions are Session default channel group, Landing page and Event name. Use consistent filters and segments. Refresh exports for current analytics. No automatic account access is included.

The latest period is compared with the nearest earlier non-overlapping period per dimension. Counts are normalized by inclusive days, rates use percentage points. Repeated labels are excluded. Missing values are unknown. Check weekday mix and seasonality before acting.

Outputs go to reports/SITE_ID/daily/DATE/TIME/daily.md. Use --offline for analytics only. Exit 2 indicates a partial live run. Inspect warnings even on success. Inputs and reports are Git-ignored. Keep them private and never force-add them.

## Scheduling

Set the scheduler working directory to this repository and run the daily command with the virtual environment Python after fresh exports arrive. Retain reports for drift detection. For Codex skill discovery install this repository as seo-audit under your skills directory. Example scheduled prompt follows.

> Use $seo-audit with private/site.json for today's daily report. Compare with prior evidence, verify high-impact findings, flag stale data and save the top three actions with success checks locally. Make no site changes.

See [SKILL.md](SKILL.md) for focused audits. Run python scripts/test_daily.py and python evaluate.py for offline tests and the [experiment protocol](references/cohort.md).
