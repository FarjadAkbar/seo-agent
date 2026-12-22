# SEO Audit Agent

A reusable Codex skill for SEO audits, with Botsify as the default website.

## Getting started

Copy this repository into your Codex skills directory as a folder named `seo-audit`. Open a new Codex session and invoke `$seo-audit`.

Example requests:

- Audit https://botsify.com/.
- Audit https://example.com/ for technical SEO and content issues.
- Review the next 20 legacy blog posts for ORG-04.
- Verify F04-04 agency destinations and partnership booking.
- Recheck previous findings and prepare my team-lead update.

## What it checks

- Crawlability, indexing signals, redirects, canonicals, sitemaps and robots.txt
- On-page SEO, content quality, duplication, search intent and internal links
- Mobile usability, performance and structured data
- GSC, GA4 and backlink data when access is available
- Browser-based verification of rendered pages, links and conversion flows

## Reports

Each run creates a dated directory under `seo-audits/<domain>/` by default:

- `findings-and-actions.md` — detailed findings, evidence and next actions
- `team-lead-update.md` — concise first-person update
- `url-decisions.csv` — page-level recommendations
- `action-ledger.csv` — action and verification history
- `run-log.csv` — audit scope and progress
- `evidence.json` — observations and source references

Browser automation and analytics access depend on the host environment. Missing evidence is marked pending. Live changes and real bookings require authorization.

## Botsify workflows

See [Botsify audit requirements](references/botsify.md), [audit methodology](references/audit-method.md) and [report format](references/report-format.md).

Audit history is generated locally and ignored by Git by default, so private analytics and business evidence stay out of the repository.
