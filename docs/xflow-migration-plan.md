# Migration Plan: Hadaf Desk & Hadaf WhatsApp → XFlow Desk & XFlow WhatsApp on accflex.com

**Status:** Draft for review
**Owner:** _TBD_
**Target window:** ~10 weeks from kickoff

---

## 1. Decisions this plan is built on

| Decision | Choice |
|---|---|
| Scope | Full product migration — marketing pages, app entry points, docs, support, billing, email |
| Destination | Subfolders on `accflex.com` (inherits existing domain authority) |
| Naming | Rebrand to **XFlow Desk** and **XFlow WhatsApp** |
| Old domain | `hadaf-flow.com` fully retired |

### Assumptions to confirm before build starts

These could not be verified from this environment (network policy blocked both domains, Semrush MCP not on the current plan). Each one changes work below if wrong:

1. `accflex.com` serves Arabic at the root and English under `/en/` (observed from search results, e.g. `accflex.com/en/Accounts-programs`), with Arabic URL slugs for Arabic content.
2. Both products are marketed **and** operated by the same legal entity that owns AccFlex. If the legal entity changes, tax/e-invoicing work in §7 grows substantially.
3. Hadaf Desk and Hadaf WhatsApp are the only products on `hadaf-flow.com` (implied by "fully retired").
4. The apps are served from their own subdomains today, not from paths under `hadaf-flow.com`.
5. **"XFlow" has been cleared for use** — no trademark conflict, name available in the Meta app directory, app stores, and social handles. This is a hard blocker; verify before any asset is renamed. See §2.

---

## 2. Sequencing recommendation (read before scheduling)

A domain move and a brand rename each cost organic traffic. Combined in one cutover, a post-launch drop is **undiagnosable** — you cannot tell whether redirects are misfiring or brand-query demand has evaporated, and you cannot roll back one without the other.

**Recommended:** two stages, ~6 weeks apart.

- **Stage A (§3–§5, §7–§9):** move everything to `accflex.com`, keeping the names Hadaf Desk / Hadaf WhatsApp. Measure for 4–6 weeks against the baseline from §3.
- **Stage B (§6):** once traffic on the moved URLs is back within ~10% of baseline, rename to XFlow. URLs stay put; only names, assets, and copy change.

**If you cutover in one shot instead:** everything below still applies, but merge §6 into the §5 cutover, expect a 2–4 month recovery instead of 4–8 weeks, and accept that attribution of any drop will be guesswork. The one-shot path is defensible if the rename is commercially urgent — it is not defensible for SEO reasons.

The rest of this plan is written so either sequencing works.

---

## 3. Phase 1 — Discovery & baseline (Week 1–2)

**Nothing gets built until this is done.** You cannot write a redirect map or prove the migration worked without a baseline.

### 3.1 Crawl and export

- Full crawl of `hadaf-flow.com` (Screaming Frog or equivalent): every URL with status code, title, meta description, canonical, hreflang, word count, indexability.
- Google Search Console: 16 months of Performance data exported by **page** and by **query**. This is the baseline. GSC only retains 16 months — export it now, it cannot be recovered later.
- GA4: landing pages, sessions, conversions, trial signups, revenue attribution per page, last 12 months.
- Backlinks: export from GSC Links report plus Ahrefs/Semrush if available. Identify the 20–50 pages holding the most referring domains — these are the pages whose redirects must be perfect.
- Rank tracking: capture current positions for the full target keyword set (AR and EN) **before** anything changes.

### 3.2 Non-web asset inventory

This is where migrations actually break. Enumerate and assign an owner to each:

**Shared**
- DNS zone for `hadaf-flow.com` (all records, TTLs), TLS certs, CDN/WAF config
- Email sending domains — SPF, DKIM, DMARC records; transactional email templates and their `From:` addresses
- Support inbox(es), shared mailboxes, forwarding rules
- Help center / knowledge base URLs
- Status page
- Mobile apps (store listings, bundle IDs, deep links, `apple-app-site-association`, `assetlinks.json`)
- Social handles, YouTube channel links, ad accounts and their landing-page URLs
- Payment gateway statement descriptors, invoice branding and footer URLs
- Google Business Profile, directory listings, review-site profiles

**XFlow WhatsApp specifically** — the highest-risk surface, start earliest:
- Meta Business Manager: WABA (WhatsApp Business Account) IDs, phone numbers and their verification state
- **Display name change on a verified WABA requires Meta re-approval** — this is a review process measured in days-to-weeks, not minutes. If rebranding, submit this first and treat it as the long pole.
- Message templates — approved templates are tied to the WABA; any containing the old brand name need re-submission and re-approval
- Webhook callback URL and verify token
- Embedded Signup configuration
- Meta App settings: App Domains, OAuth redirect URIs, **Privacy Policy URL and Terms of Service URL** (Meta validates these — a dead link can put the app into review)
- Tech Provider / Solution Partner settings if applicable

**XFlow Desk specifically:**
- The customer-facing chat widget snippet (`<script src=...>`) — customers have pasted this into their own sites and will never update it
- Email piping addresses (`support@customer.com` forwarding into Desk)
- Customer-mapped custom domains and the CNAME target they point at
- API base URL and version, plus any customer-configured outbound webhooks
- Agent portal URL (bookmarked by every agent)
- SSO / SAML metadata URLs and ACS endpoints for enterprise customers

### 3.3 Name clearance (blocking, do in parallel)

"XFlow" is a generic-sounding mark with existing users in other sectors. Before a single asset is renamed:
- Trademark search in every operating market (EG, SA, UAE at minimum)
- Domain availability if any XFlow domain is wanted defensively
- Meta app name, app store names, social handles
- Confirm no conflict with an existing AccFlex product name

**Exit criteria for Phase 1:** signed-off asset inventory with owners, exported baselines archived outside the container, name cleared.

---

## 4. Phase 2 — URL map & build on AccFlex (Week 2–5)

### 4.1 Target URL structure

Marketing in subfolders (as decided), app on a subdomain (standard — an app does not benefit from subfolder authority and complicates the web stack):

```
Arabic  (root)     accflex.com/xflow-desk
                   accflex.com/xflow-desk/الأسعار
                   accflex.com/xflow-whatsapp
English (/en/)     accflex.com/en/xflow-desk
                   accflex.com/en/xflow-whatsapp
Blog/articles      accflex.com/مقالات/<existing-slug-pattern>
App                desk.accflex.com   |   wa.accflex.com   (or app.accflex.com/desk)
Docs               accflex.com/docs/xflow-desk  (or existing AccFlex docs IA)
```

Use **Latin slugs for the product names** even in the Arabic tree — brand names are searched in Latin script too, and it keeps the two language trees symmetrical. Match the existing AccFlex slug convention for everything else.

### 4.2 Redirect map

One row per old URL. Rules:

- **Every** old URL with any traffic, any ranking, or any backlink gets a **1:1 301** to its closest equivalent.
- Only genuinely dead pages may point at a section hub. Mass-redirecting to the homepage is the single most common way domain moves fail — treat it as a defect, not a shortcut.
- No redirect chains. Old URL → final URL in one hop. Audit for chains before and after cutover.
- Redirect the naked/`www` variants, `http`, and trailing-slash variants too.
- Old sitemap URLs and `robots.txt` stay reachable and 301 as well.

Deliverable: a reviewed CSV, `source_url,target_url,status,owner,verified`, covering 100% of crawled URLs.

### 4.3 Build

- Build on AccFlex staging, `noindex` until cutover.
- Port content **substantively 1:1**. Do not redesign, rewrite, consolidate, or prune while migrating — if rankings drop you must be able to rule out content change as the cause. Content improvements are a separate project, 4+ weeks after cutover.
- Per page: self-referencing canonical, `hreflang` ar/en + `x-default`, breadcrumbs, `SoftwareApplication`/`Product` and `Organization` schema.
- Integrate into AccFlex IA: main product nav, footer, XML sitemaps, and **internal links from relevant existing AccFlex pages** (ERP/CRM/sector pages → Desk and WhatsApp). Internal links from established pages are how the new URLs inherit authority fastest.
- Analytics: GA4 property/stream decision (merge into AccFlex property vs. keep separate), consent banner, conversion events re-registered, ad platform pixels and conversion actions repointed.

**Exit criteria:** staging passes a full crawl with zero broken links, correct canonicals/hreflang, and the redirect map validated against staging targets.

---

## 5. Phase 3 — Product & app migration (Week 4–7, overlaps build)

The rule that governs this entire phase: **never break an integration a customer controls.** Anything a customer pasted into their own site, server, or Meta config must keep working at the old address **permanently** — as a live alias, not a redirect, because scripts, API clients, and webhook receivers do not all follow redirects.

| Surface | Action | Risk if missed |
|---|---|---|
| Desk widget script | Keep old CDN URL serving forever; new URL for new installs | Every existing customer's chat widget dies |
| Public API base URL | Old host stays live as a permanent alias; announce but never force | Customer integrations break silently |
| Customer outbound webhooks | Old receiver endpoints stay live | Lost events, no error surfaced to customer |
| Customer custom-domain CNAMEs | Keep old CNAME target resolving; migrate customers gradually | Customer-branded portals go down |
| Auth / login domain | Cookie domain change forces re-login; comms required | Mass "I'm locked out" tickets on day one |
| Password reset / magic links | Templates and link domains updated together with the auth move | Users cannot recover accounts |
| SSO/SAML (enterprise) | Coordinate ACS URL + metadata change per customer, individually | Enterprise tenants locked out — needs their IT to act |
| Mobile deep links | New `apple-app-site-association` / `assetlinks.json`, app update shipped ahead of cutover | Links open the browser instead of the app |
| WhatsApp webhook URL | Change in Meta app config, verify token, confirm delivery | Inbound messages stop — invisible until customers complain |
| WhatsApp display name | Submit re-approval **early** (Stage B if rebranding) | Blocks the rename by weeks |
| WhatsApp templates | Re-submit any containing the old name | Outbound notifications rejected |
| Meta Privacy/Terms URLs | Update to accflex.com equivalents before old domain dies | App flagged in Meta review |
| Transactional email | New sending domain warmed, SPF/DKIM/DMARC published and validated ahead of time | Mail to spam at the worst moment |

Add: staging rehearsal of the auth cutover, and a written per-surface rollback step.

**Exit criteria:** every row above has a verified owner, a tested change, and a rollback step.

---

## 6. Phase 4 — Cutover (Week 7–8)

### Runbook (order matters)

1. **T-7d:** freeze content changes on both sites. Final crawl of `hadaf-flow.com` — this is the definitive source list.
2. **T-1d:** final redirect-map verification against production targets on staging.
3. **T-0:**
   1. Remove `noindex`, publish the new pages on `accflex.com`.
   2. Enable 301s at `hadaf-flow.com` (edge/CDN level preferred over app level).
   3. Update `robots.txt` on both.
   4. Submit the new XML sitemap in GSC for `accflex.com`.
   5. Submit the **old** sitemap one final time so Google recrawls the old URLs and discovers the 301s quickly.
   6. Repoint ad campaigns, social bios, email signatures, YouTube description links.
   7. Flip app/auth/webhook surfaces per §5.
4. **T+0 to T+2h:** smoke test — signup, login, password reset, trial start, checkout, inbound WhatsApp message, widget load on a real customer site, API call from an old client.

### Things that are easy to get wrong

- **The GSC Change of Address tool does not apply here.** It supports site moves to a **new domain**, not into a subdirectory of an existing one. Do not wait for it — 301s and internal links do the work.
- Verify `accflex.com` in GSC (all property variants) before cutover, not after.
- **Keep `hadaf-flow.com` registered, resolving, and serving redirects for a minimum of 12 months — realistically, indefinitely.** "Fully retired" means no content and no marketing, *not* letting the domain lapse. A dropped domain discards every backlink and lets someone else buy your traffic. Budget the renewal permanently and keep TLS renewing.
- Lower DNS TTLs on the old domain 48h before cutover.

---

## 7. Phase 5 — Rename to XFlow (Stage B, ~Week 12–14 under the recommended sequencing)

Only after Stage A metrics have stabilized. URLs do not change in this stage — if the URLs already contain `xflow` from day one (one-shot path), this stage merges into §6.

- In-app strings, emails, PDF/invoice templates, help center, macros, error messages
- Logos, favicons, app icons, OG images, store listings, ad creative
- WhatsApp display name re-approval (submitted in advance — see §5)
- Copy update pass across the moved pages; add "XFlow Desk (formerly Hadaf Desk)" to page titles and H1s for ~6 months so brand-query searchers still land
- Press/announcement, social handle changes, YouTube channel updates
- Support team briefed with a scripted answer for "what happened to Hadaf Desk?"

---

## 8. Commercial, legal & comms

- **Customer comms sequence:** T-30 announcement, T-7 reminder with specifics (what breaks, what they must do), T-1, day-of, T+7 follow-up. Separate, more direct outreach for customers with custom domains, SSO, or API integrations — they have homework.
- In-app banner and WhatsApp broadcast to active users.
- **Invoicing and tax:** if the billing legal entity is unchanged, this is a branding-only change to invoice templates. If it changes, it pulls in e-invoicing registration (Egypt ETA / Saudi ZATCA), tax IDs, and contract novation for every customer — a separate workstream with legal, and a hard dependency on the go-live date.
- **Payment gateway statement descriptor** — update it at the same time as the rename, and mention the new descriptor in customer comms. Unrecognized descriptors generate chargebacks.
- Contracts, SLAs, DPAs, privacy policy and terms — update entity/product names and hosting locations if they moved.
- Reseller/partner materials and any co-marketing assets.

---

## 9. Phase 6 — Monitoring (T+0 to T+90)

**Daily for the first 14 days, then weekly:**

| Metric | Source | Alarm threshold |
|---|---|---|
| 404s on `accflex.com` and old-domain traffic | Server logs, GSC Coverage | Any 404 with prior traffic |
| Redirect chains / broken redirects | Scheduled crawl of the old URL list | Any non-200 final destination |
| Indexation of new URLs | GSC Coverage, `site:` checks | <80% indexed by T+21 |
| Organic clicks on moved pages | GSC, vs. §3.1 baseline | −25% sustained 7 days |
| Rankings, tracked keyword set | Rank tracker, vs. baseline | Top-10 keywords dropping >5 positions |
| Trial signups / conversion rate | GA4 | −15% vs. trailing 4 weeks |
| Support ticket volume & top topics | Helpdesk | 2× normal, or a recurring "broken" theme |
| Errors on legacy endpoints | App logs on old widget/API/webhook hosts | Any 5xx, or traffic dropping to zero (means it broke silently) |
| WhatsApp inbound message volume | App metrics | Any sustained drop — the classic silent webhook failure |
| Email deliverability | ESP dashboards, DMARC reports | Bounce or spam-rate rise |

**Rollback triggers and actions:**
- Redirects misconfigured → fix forward at the edge, minutes not days.
- App/auth surface broken → revert DNS/config to the old host; this is why the old host stays live and why every §5 row needs a rollback step.
- Traffic decline alone is **not** a rollback trigger. Some drop is expected; reverting a domain move mid-recovery causes strictly more damage than holding. Hold and diagnose.

Expected recovery: 4–8 weeks staged, 2–4 months if the move and rename ship together.

---

## 10. Timeline

| Week | Work |
|---|---|
| 1–2 | Discovery, baselines, asset inventory, XFlow name clearance |
| 2–5 | URL map, redirect map, build on AccFlex staging |
| 4–7 | App/product surfaces, WhatsApp Meta assets, email domain warm-up |
| 6–7 | Comms sequence begins (T-30), staging rehearsal |
| 7–8 | **Cutover** |
| 8–12 | Monitoring, fix-forward, redirect cleanup |
| 12–14 | **Stage B: XFlow rename** (recommended sequencing) |
| 14–20 | Post-rename monitoring, content improvement project can now start |

---

## 11. Top risks

| Risk | Impact | Mitigation |
|---|---|---|
| Domain move + rename shipped together | Undiagnosable traffic loss, no selective rollback | Two-stage sequencing (§2) |
| Customer-embedded widget/API/webhook URLs broken | Silent customer-facing outages, churn | Permanent aliases, never force-migrate (§5) |
| WhatsApp display-name / template re-approval delay | Rename blocked for weeks | Submit at the very start of Stage B prep |
| `hadaf-flow.com` allowed to lapse | Permanent loss of all backlink equity | Permanent renewal budget, owner assigned |
| Mass redirects to homepage | Rankings do not transfer | 1:1 map, 100% coverage, reviewed |
| Content rewritten during the move | Cannot attribute ranking changes | Strict 1:1 port; improvements deferred 4+ weeks |
| Legal entity change discovered late | Blocks billing, e-invoicing, contracts | Confirm in Week 1 (§1, assumption 2) |
| GSC 16-month data expiring un-exported | No baseline to measure against | Export in Week 1 |
| SSO/enterprise tenants locked out | Highest-value customers down, needs their IT | Individual coordination, scheduled per tenant |

---

## 12. Open questions

1. Is the billing legal entity changing, or only the brand?
2. Does the AccFlex site platform support the required subfolder structure and bilingual routing without a rebuild?
3. Are there enterprise customers on SSO or custom domains? How many, and who owns that outreach?
4. Has "XFlow" been cleared by legal?
5. One GA4 property or two? Who owns analytics continuity?
6. Who is the single accountable owner for the cutover runbook?
