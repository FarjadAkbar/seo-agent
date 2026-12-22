---
name: seo-audit
description: Audit website SEO with live browser verification, public crawl evidence, GSC, GA4 and backlink data when available. Default to Botsify and its ORG-04 and F04-04 tickets; also accepts any website. Produce findings and actions, a concise team-lead update in Farjad's voice, and a dated evidence and decision ledger.
---

# SEO audit

Audit the requested website, defaulting to https://botsify.com/ when none is supplied. Treat each run as a dated, read-mostly investigation. Never invent rankings, sales, analytics, backlink values, booking events, approvals, hours or work completed.

## Select the scope

- Full website or quick audit: start with the homepage, robots.txt, sitemap, commercial landing pages, representative content, and any user-specified URLs.
- Legacy blog batch: use the inventory workflow in [audit-method.md](references/audit-method.md). Default to 15–25 URLs per session, use actual GSC, GA4 and backlinks when available, and give a reason for every recommendation.
- Agency/booking audit: test commercial destinations, redirects, canonical, sitemap, offer copy, demos, mobile/desktop CTAs and the booking flow. For Botsify use [botsify.md](references/botsify.md).
- Follow-up: read prior runs and action ledger before checking the changed URLs and compare like-for-like data windows. Label new, recurring, resolved, and blocked issues.

## Evidence first

1. Use the available browser automation surface to open real pages, inspect rendered content, navigate relevant links and verify desktop/mobile behavior where possible. Record URLs, screenshot or observation IDs, viewport, timestamps and exact actions. Use the browser's documented APIs. For HTTP status, redirects, robots, sitemap and raw HTML metadata use an authorized public HTTP client or crawl tool. Distinguish raw HTML from rendered observations. If browser automation cannot start, retry a supported browser and document the unavailable checks.
2. Check connected sources for GSC, GA4, backlinks, crawl data and relevant tickets. Use existing authenticated sessions, read-only connectors or user-supplied exports with explicit property and date ranges. A public crawl is useful while access is missing; mark private metrics as unavailable. Do not infer zero.
3. Read [audit-method.md](references/audit-method.md) for technical, on-page, content, intent, performance, structured data, off-page and conversion checks. Verify each material finding with current evidence. A tool score, sitemap membership or canonical tag does not prove Google indexed a page. Flag missing or contradictory sources.
4. Use [report-format.md](references/report-format.md) every run. Create a detailed findings/action report and a short team-lead update, plus structured audit history. Use a user-selected destination, or a site-scoped dated folder under seo-audits in the current workspace. Include explicit scope, limitations, actual versus planned work, owner, approval needed, and evidence links. Reuse existing tickets when identified; do not create duplicates.
5. Only claim a change verified after collecting before/after evidence. For live content edits, deletion, noindex, redirects, tracking changes, publication, form submission or a real booking, follow user authorization and obtain any missing approval. Use approved test identities and event-deduplication checks for booking tests. Draft the team lead update for Farjad to send unless sending is explicitly authorized.
6. Do not create a recurring automation merely because ORG-04 is weekly. Record one occurrence at a time and keep future sprints manually reusable unless scheduling is specifically requested.

## Output

Always return the report paths or requested destination, one clear summary of confirmed findings, outstanding evidence, and next approved actions. Preserve previous audit history. For any audit interrupted by access or browser failures, still deliver completed evidence and mark the remaining checks pending.
