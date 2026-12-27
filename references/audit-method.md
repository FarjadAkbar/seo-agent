# Audit method

## Scope and tools

Record domain/property, subdomains, environment (live/staging), batch selection, date/time zone, source coverage and exclusions. Start with public pages and report access failures. Do not bypass logins, CAPTCHAs, robots restrictions or service limits. Use read-only browser interactions and bounded HTTP requests. Avoid fetching unrelated or sensitive URLs.

## Technical and rendered checks

- Check HTTPS, status codes, final destinations, redirect hops, canonical (host, protocol and trailing slash), robots.txt, meta-robots, X-Robots-Tag, sitemap index and sitemap URL coverage. Flag redirects, non-canonical URLs, broken links, loops and conflicting directives. Record declared crawlability separately from verified GSC indexing status.
- Inspect titles, descriptions, H1 and heading hierarchy, meaningful images/alt text, internal anchor context, page intent, duplication, content freshness, structured data types and validation errors. Inspect source and rendered DOM/accessibility views when available. Record observed claims and request their supporting approval.
- Check navigation, mobile layout, CTA visibility, forms, consent and accessibility basics. Run approved Lighthouse/PageSpeed or other performance tooling when available; capture actual run conditions, LCP/INP/CLS and field-vs-lab source. Never treat an unavailable metric as zero or simulate verification with a guess.
- For search performance, use GSC property, page and query dimensions, trailing 28/90 days and a comparable prior period; record clicks, impressions, CTR and position. For GA4 use correct property, organic landing pages, sessions, engagement and approved key-event/conversion definitions, dedupe and attribution limits. For backlinks record provider, snapshot date, referring domains, quality/relevance and lost/broken links. Avoid paid links for ranking. Flag questionable paid/guest links to the site owner and confirm manual actions in GSC when authorized.
- If several URLs cover equivalent intent, compare contents, GSC page/query data, internal links and backlinks before proposing a primary URL. Treat a canonical suggestion, consolidation, noindex or removal as a proposed action until approval.
- For analytics, book-demo or conversion flows, distinguish CTA link observed, form rendered, validation, approved completed booking and real event record. Verify event name, timestamp, one test booking ID or non-sensitive identifier, count and no duplicates. Never submit a real booking or publish a tracking event without approval. If tracking is inaccessible, mark it pending.

## Legacy blog workflow

Build inventory from current sitemap, crawl and supplied exports. Normalize URLs for joining data but preserve original URL and redirect evidence. Select 15–25 URLs based on business relevance, declining traffic, duplication risk, conversions, backlinks, outdated claims and oldest effective review date. Record selection rationale. Read content and external-link context; inspect suspicious paid/guest links without buying or deleting links. A sitemap lastmod is a signal only, not publication or factual verification.

For each URL assign proposed keep, refresh, consolidate, noindex or remove, citing evidence and confidence. Use pending review when evidence is inadequate, with tentative editorial prioritization if useful. Do not select remove/noindex based solely on age, low traffic or lack of access. Propose correct destination and verification plan when appropriate and require owner approval. Never delete or redirect personally without approval.

After approved changes, review status/canonical, internal links, sitemap, GSC indexing, clicks/impressions and GA4 conversions over comparable periods (e.g., 7/28 days and prior equivalent). Record actual data and uncertainty, including seasonality. Track work and real time per occurrence; no estimates represented as actuals.
