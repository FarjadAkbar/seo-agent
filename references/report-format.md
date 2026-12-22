# Report format

Create exactly these two narrative reports plus data artifacts. Prefer readable Markdown for narratives and CSV or JSON for spreadsheets and ledgers. If the user requests Excel, produce a usable sheet with the same columns.

## 1. Findings and action report

Include site, environment, date/time zone, scope, sources, audit gates and coverage. Executive summary: verified findings with severity (P0 critical, P1 important, P2 improvement), affected URL, evidence, user/business impact, proposed next action, owner, status, approval, and acceptance test. Include a technical checklist and separate ORG-04 and F04-04 sections if relevant. Explicitly mark what was verified, what was proposed, what was actually changed and what needs more data. Cite direct URLs or evidence file locations. Include monitoring dates only as proposed unless agreed.

## 2. Farjad's team-lead update

Short first-person update in straightforward English. Include date, ticket(s), what I checked, what I found, what I completed, what remains, next actions/owners, blocks/approvals, actual time if measured, and link to detailed evidence. Do not imply that I performed browser, GSC, GA4, backlink, live publishing or booking tests when they were not performed. Use updates ready to paste into ticket/Slack; do not send without explicit authorization.

## 3. Data artifacts and history

Maintain one dated folder per run, site-scoped. Use a unique run ID; never overwrite prior evidence. Retain:

- url-decisions.csv: run_id,date,url,final_url,http_status,canonical,robots,source_lastmod,relevance,intent,gsc_clicks,gsc_impressions,gsc_ctr,gsc_position,ga4_sessions,ga4_key_events,ref_domains,duplicate_evidence,outdated_claims,proposed_decision,rationale,confidence,owner,approval,status,evidence.
- action-ledger.csv: finding_id,ticket,url,severity,observed_evidence,proposed_action,owner,approval,status,actual_change,verified_on,verification_result,monitoring_window.
- evidence.json: source, timestamp, scope, raw observations or export references, browser viewport and capture IDs, errors, metrics/date ranges, and notes. Minimize personal data.
- run-log.csv: run_id,date,site,ticket,scope,actual_minutes,coverage,completed,pending,report_path.

Use empty numeric cells for unavailable metrics with an explicit source note. Keep recommendations pending until approval and implementation evidence. On later runs append status/events rather than pretending a proposal was performed; preserve an evidence link to each change.
