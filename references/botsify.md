# Botsify operating profile

- Default production https://botsify.com/. Discover current staging URL from authorized context or ask; do not guess staging access.
- Owners: Farjad (review and team lead update), Sajjad (legacy content audit and approved handoff).
- ORG-04 weekly manual batch: 3h estimate per occurrence, beginning 14 Dec; initial priority inventory in December and continue through March as needed. Use GSC, GA4, backlinks, crawl, relevance, commercial intent, performance, conversions, duplication and outdated claims. Keep dated URL decisions, approval and monitoring. Flag inappropriate paid/guest links or manual-action questions to Farjad. No blanket deletion or ranking-oriented link purchases. Log actual time and evidence against existing ticket/linked sprint occurrence when authorized; clone/reuse manually, no automatic scheduling.
- F04-04: Farjad; Week 04 (21–31 Dec), target 24 Dec, reconciliation 31 Dec if needed; estimate 4h, not actual. Review existing agency partnership page and designs rather than redesign. Verify service catalogue, real demos, approved revenue-share and terms, distinct agency vs self-serve/managed destinations, historical /whitelabel-chatbot-platform redirect, canonical, sitemap, internal links, responsive CTA, 15-minute partnership booking and one real event record. No unapproved figures, fake proof or duplicate events. Existing tickets remain separate.
- Starting URLs to rediscover and verify each run: https://botsify.com/ , /qualified-leads , /whitelabel-chatbot-platform , /whitelabel-platform , /book-demo , /pricing/whitelabel-ai-agents , /pricing/done-for-you-agent , /blog/ . Compare alternate-host copies only where discovered (e.g. landing.botsify.com). Approved destination and commercial claims must come from current owner confirmation, not assumptions from live copy.
- Ticket IDs are identifiers supplied by Farjad; if a connector cannot locate them, leave a ready-to-paste update and do not create a replacement. 

## Daily production checks

Use this public routing profile for the daily command. Keep all account exports, approvals, ticket evidence and client records local. The current redirect and campaign exclusions are observation baselines pending owner confirmation. Check for drift without assuming business approval.

```json
{
  "id": "botsify",
  "keyword_market": "United Kingdom",
  "keyword_language": "English",
  "briefs": {
    "/whitelabel-ai-agent-platform": {
      "intent":"Agency owners comparing reseller platforms",
      "keywords":["white label AI platform","white label chatbot for agencies","white label AI agents"],
      "concepts":["client workspaces|client accounts","custom domain|own domain","pricing|fees","demo|walkthrough"],
      "next":"/pricing/whitelabel-ai-agents"
    },
    "/blog/white-label-ai-for-agencies/": {
      "intent":"Evaluate costs and first steps before reselling AI services",
      "keywords":["white label AI for agencies","how to resell AI services"],
      "concepts":["pricing|costs","profit margin|margins","onboarding|getting started","case study|example"],
      "next":"/whitelabel-ai-agent-platform"
    },
    "/blog/best-ai-agents/": {
      "intent":"Compare products for a specific business use case",
      "keywords":["best AI agents","best AI agents for business"],
      "concepts":["pricing|price","limitations|cons|drawbacks","methodology|how we tested|selection criteria","integrations"],
      "next":"/ai-agent-builder"
    },
    "/blog/10-websites-to-build-ai-agents-2025/": {
      "intent":"Choose an AI agent builder and understand setup effort",
      "keywords":["AI agent builder","websites to build AI agents"],
      "concepts":["free plan|free trial","pricing|cost","limitations|cons","deployment|deploy"],
      "next":"/ai-agent-builder"
    }
  },
  "gsc": {"prefix":"/blog/", "decisions":"2026-12-27/url-decisions.csv"},
  "origin": "https://botsify.com",
  "property": "Botsify - GA4",
  "diagnostic_path": "/login",
  "analytics_focus": [
    ["channels", "Organic Search", "Sessions"],
    ["events", "Book Demo [PV]", "Event count"],
    ["pages", "/pricing/whitelabel-ai-agents", "Sessions"],
    ["pages", "/book-demo", "Sessions"]
  ],
  "retired_links": {
    "/blog/aminadav-glickshtein-interview/": ["/blog/how-to-build-your-social-media-marketing-strategy-for-2020/"],
    "/blog/pinterest-redefining-ecommerce-marketing/": ["/blog/social-media-marketing/"]
  },
  "paths": ["/", "/qualified-leads", "/whitelabel-chatbot-platform", "/whitelabel-platform", "/whitelabel-ai-agent-platform", "/book-demo", "/pricing", "/pricing/whitelabel-ai-agents", "/pricing/done-for-you-agent", "/done-for-you-ai-agents", "/ai-agent-builder", "/blog/"],
  "sitemaps": ["/sitemap.xml", "/blog/post-sitemap.xml", "/blog/page-sitemap.xml"],
  "redirects": {"/whitelabel-chatbot-platform": "/", "/whitelabel-platform": "/whitelabel-ai-agent-platform"},
  "noindex": ["/qualified-leads"],
  "links": {"/qualified-leads": ["#booking", "/book-demo"], "/pricing": ["/pricing/whitelabel-ai-agents", "/pricing/done-for-you-agent"]},
  "events": ["qualified_leads_form_submit", "Book Demo [PV]", "Booked-Demo", "call_booked", "booking_complete"],
  "review": [
    "Check campaign intent before changing partnership indexability. Verify the partnership calendar separately from the sales demo.",
    "Reconcile a redacted provider confirmation against one conversion. Never sum booking aliases.",
    "Check blog tracking coverage and use Search Console page and query data before prioritizing editorial changes."
  ]
}
```

FAR-W04 / SEO07 uses the approved BOT-4400 URL cohort. Farjad owns the technical review, estimated at five hours. Sajjad approves editorial changes. Keep the three-hour weekly review separate and continue manually through March as needed. Use the cohort protocol. Flag sponsored placements and manual actions to Farjad. Daily runs do not create additional tickets or execute cleanup.
