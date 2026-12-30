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

## Content and keyword research

In the profile, add a `briefs` object keyed by public page path. Each brief supports an intent, a keywords array, a concepts array with pipe-separated alternatives, and a next internal link. The live crawler checks main copy, headings, opening paragraphs, metadata and link coverage. Review matches in context before editing. The combined GSC report includes Content and Keywords tabs.

For market estimates, normalize provider results into `data/SITE_ID/keywords/volume.csv` with this header.

```csv
keyword,monthly_searches,provider,market,language,period,as_of
```

Supply one provider, target market, language, averaging period and ISO snapshot date per file. Use a nonnegative integer estimate per distinct keyword. Omit unavailable values and ranges. Match keyword_market and keyword_language exactly. Only the local CSV is read. GSC impressions and target page suggestions are separate from provider estimates.

## Scheduling

For Search Console, put standard English Performance XLSX exports in the same private site input directory. Set the profile's `gsc` object with a `prefix` such as `/blog/` and optionally a `decisions` CSV path relative to the site's reports folder. Supply two non-overlapping periods and a longer historical export using the same filters. Daily chart dates are deduplicated and checked for conflicts. Page and query comparisons use entire periods. Keep each site's data separate.

Open `reports/SITE_ID/index.html` for the latest combined review and `reports/SITE_ID/url-decisions.csv` for enriched decisions. Dated snapshots stay inside the repository's ignored reports directory even when the command runs from another working directory.

When GA4 exports are available, open dashboard.html beside daily.md in a browser. Search landing pages, events or channels and compare daily averages or totals. For monthly comparisons provide one export per dimension per calendar month with identical filters. The dashboard never splits aggregate periods into invented monthly values. Keep this self-contained file private because it embeds report data.

Set the scheduler working directory to this repository and run the daily command with the virtual environment Python after fresh exports arrive. Retain reports for drift detection. For Codex skill discovery install this repository as seo-audit under your skills directory. Example scheduled prompt follows.

> Use $seo-audit with private/site.json for today's daily report. Compare with prior evidence, verify high-impact findings, flag stale data and save the top three actions with success checks locally. Make no site changes.

See [SKILL.md](SKILL.md) for focused audits. Run python scripts/test_daily.py and python evaluate.py for offline tests and the [experiment protocol](references/cohort.md).
