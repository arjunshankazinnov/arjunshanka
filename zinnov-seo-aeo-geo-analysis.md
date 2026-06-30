# Zinnov SEO / AEO / GEO / LLM Optimisation Analysis

**Scope:** `zinnov.com/en-in` vs `zinnov.com/en-eu` vs `ansr.com` vs `bain.com` vs `mckinsey.com`
**Date of audit:** 30 Jun 2026
**Lens:** Traditional SEO + AEO (Answer Engine Optimisation) + GEO (Generative Engine Optimisation) + LLM crawlability/citability

> Method note: Findings below are based on live inspection of rendered content, raw HTML `<head>` markup, JSON‑LD structured data, `robots.txt`, sitemaps and `llms.txt` for each domain. `mckinsey.com` fully blocked automated requests at the edge (every request returned no response), which is itself a relevant finding (see §5).

---

## 1. Executive summary

- **Most optimised Zinnov page: `zinnov.com/en-in`.** It carries roughly **2× the structured data** of the EU page (6 JSON‑LD nodes vs 3), a **cleaner hreflang cluster**, a **deeper, more extractable heading hierarchy** (16 `<h3>` sub‑sections vs 0), complete Open Graph **and** Twitter cards, and quantified, answer‑ready content (e.g. "GCC setup 1 yr → 90 days", "220+ GCCs", "250K+ talent"). These are exactly the signals answer engines and LLMs extract and cite.
- **`zinnov.com/en-eu` is weaker and has a real bug.** Its hreflang block opens with a malformed, self‑contradicting tag (`hreflang="en-us"` pointing at the `/en-eu/` URL), it exposes fewer schema nodes, its body is a flat carousel of links (many rendered as raw URLs) with **no `<h3>` structure**, and its Twitter Card is incomplete.
- **Zinnov is, at the domain level, ahead of all four competitors on AEO/GEO plumbing.** It ships a **hand‑written, content‑rich `llms.txt`** and a **sophisticated `robots.txt` with an explicit AI/LLM crawler allow‑list** (GPTBot, AI2Bot, Timpibot, etc.) and no crawl‑delay for those agents. ANSR's `llms.txt` is a thin Yoast auto‑export; Bain's is good but service‑level only; McKinsey blocks crawlers outright.
- **Biggest gaps vs Bain/McKinsey are content-authority signals, not plumbing:** Article/BlogPosting + Person (author) schema on insights, FAQ/Q&A blocks, and `sameAs` entity links. Zinnov has built the rails; it now needs to put richly-attributed, entity-linked content on them.

### Comparative scorecard (0–5; 5 = best in class)

| Signal | en‑in | en‑eu | ANSR | Bain | McKinsey* |
|---|:--:|:--:|:--:|:--:|:--:|
| Title / meta description quality | 4 | 4 | 4 | 5 | 5 |
| Canonical correctness | 5 | 5 | 4 | 5 | n/a |
| hreflang / international targeting | 4 | 2 | 1 | 4 | n/a |
| Structured data depth (JSON‑LD) | 4 | 3 | 2 | 2 | n/a |
| Heading hierarchy / extractability | 5 | 2 | 3 | 2 | n/a |
| Open Graph / Twitter completeness | 5 | 3 | 3 | 4 | n/a |
| `robots.txt` + AI crawler policy | 5 | 5 | 3 | 4 | 1 (blocks) |
| `llms.txt` quality | 5 | 5 | 2 | 4 | 0 |
| Author / E‑E‑A‑T schema (Person/Article) | 2 | 2 | 2 | 4 | 5 |
| Content authority / citation footprint | 3 | 3 | 3 | 5 | 5 |

\* McKinsey could not be crawled directly; its scores reflect known public posture + the fact that it hard‑blocks bots.

**Verdict: `en-in` > `en-eu`.** Use `en-in`'s patterns as the template and bring `en-eu` (and the rest of the locale tree) up to it.

---

## 2. What each acronym means here (so recommendations map cleanly)

- **SEO** – ranking in classic Google/Bing results: crawlability, indexation, titles, canonicals, hreflang, internal links, Core Web Vitals.
- **AEO** – being the *extracted answer* in Google AI Overviews, featured snippets, voice. Rewards crisp Q&A, definitions, lists, tables, and FAQ schema.
- **GEO** – being *synthesised and cited* by generative engines (Perplexity, ChatGPT Search, Gemini, Copilot). Rewards clear entities, statistics, original data, quotable sentences, and clean machine‑readable structure.
- **LLM crawlability** – whether AI training/answer bots can fetch you at all (`robots.txt` AI agents, `llms.txt`, server‑rendered HTML, no bot‑walls).

---

## 3. Detailed findings

### 3.1 `zinnov.com/en-in` (the strongest page)

**Strengths**
- `robots`: `index, follow, max-video-preview:-1, max-image-preview:large, max-snippet:-1` — explicitly permits full‑length AI snippets and large image previews. Ideal for AEO.
- Canonical self‑references correctly: `https://zinnov.com/en-in/`.
- **6 JSON‑LD nodes**: `Organization`, `WebSite`, `WebPage` (×2), `SearchAction`, `ContactPoint`, `PostalAddress` — a coherent entity graph with NAP (name/address/phone) data that grounds the brand for GEO.
- **49 hreflang alternates**, mapping each European country code to `/en-eu/`, IN→`/en-in/`, US/CA/MX→`/en-us/`. Broad, deliberate locale strategy.
- **Deep, scannable structure**: 1×`<h1>`, 3×`<h2>`, **16×`<h3>`** — answer engines slice content at sub‑headings; this page gives them many clean extraction points.
- **Quantified, answer‑ready copy**: "Cuts GCC setup time from 1 year to 90 days", "220+ GCCs setup & transformed", "250K+ talent employed", "2,117 GCCs powering a USD 98.4 Bn market". Statistics are the single most‑cited content type in generative answers.
- Complete social cards: `og:title/description/url/site_name/locale/type` **and** `twitter:card/site/title/description`.
- All 12 images carry `alt` text.
- An interactive "Where do you want to win?" decision flow that maps user intent to services — strong for engagement and intent‑coverage.

**Weaknesses**
- No `Article`/`BlogPosting` or `Person` (author) schema on the linked insights — the homepage is an entity hub but the editorial layer is not yet machine‑attributed (the key gap vs Bain/McKinsey).
- No `FAQPage`/Q&A block, despite the page literally answering "What is a GCC / where to win" questions.
- `og:type` is `article` on a homepage (should be `website`).

### 3.2 `zinnov.com/en-eu` (weaker; fix to match en‑in)

**Strengths**
- Same strong `robots` directive and a correct canonical (`/en-eu/`).
- Shares the domain‑level `llms.txt` and AI‑crawler allow‑list (see §3.6).
- 49 images, all with `alt`.

**Weaknesses / defects**
- **Malformed hreflang.** The block opens with:
  `<link rel="alternate" href= "https://zinnov.com/en-eu/" hreflang="en-us"/>`
  i.e. it declares the EU page as the **`en-us`** alternate, conflicting with the later, correct `en-US → /en-us/` tag. Conflicting hreflang values cause Google to ignore the cluster and can mis‑route the wrong locale into results. (Also note the stray space in `href= "..."`.)
- **Only 3 JSON‑LD nodes** vs 6 on en‑in — half the entity context.
- **Flat content structure: 8×`<h2>`, `0×<h3>`.** No sub‑section granularity, so far fewer clean extraction points for AEO/GEO.
- **Incomplete Twitter Card** — `twitter:card` and `twitter:site` present, but `twitter:title`/`twitter:description` not emitted (en‑in has them).
- Rendered body leaks **raw URLs as visible text** (e.g. full `https://zinnov.com/strategy-and-ops/...` strings) instead of anchored link text — poor for users and dilutes anchor relevance.
- Title uses "Partnership Strategy" while en‑in uses "Partner Strategy" — minor brand/keyword inconsistency across locales.

### 3.3 `ansr.com` (closest direct competitor on topic)

- Single JSON‑LD block: `Organization` + `ImageObject` only — **thin entity graph**, no WebSite/WebPage/Breadcrumb/Article.
- **hreflang count = 1** → effectively no international targeting despite a global GCC audience.
- Canonical normalises `www` → root (`https://ansr.com/`) — fine.
- `llms.txt` exists but is a **Yoast auto‑generated stub** ("Generated by Yoast SEO v27.9") — just a flat list of page/post titles, no company overview, no positioning, no statistics. Weak for GEO.
- Heavy homepage payload (~457 KB of HTML) — Core Web Vitals risk.
- Content strength: strong concrete proof points (225K+ hired, 210+ centers, $2.5B+ capital, named client quotes from Target/NAB) — good raw material, under‑structured.
- **Net:** Zinnov out‑engineers ANSR on schema, hreflang and `llms.txt`. ANSR's edge is named marquee‑client testimonials.

### 3.4 `bain.com`

- Homepage JSON‑LD: `Organization` + `ImageObject` only — **light for a site of this authority** (deeper schema lives on interior article pages).
- **`<h1>` count = 0 on the homepage** — a genuine gap (likely a JS‑rendered hero); H1 is still a core SEO/accessibility signal.
- 9 hreflang alternates; **`robots.txt` ships 12 localized XML sitemaps** (en, pt‑br, es, es‑es, fr, de, it, el, ko, ja) plus dedicated **image and video sitemaps** — mature international + media indexing.
- **Excellent `llms.txt`**: each service line has a one‑paragraph, benefit‑led description with a canonical URL — exactly the "explain the entity + link the proof" pattern GEO engines reward.
- `Crawl-delay: 2` for generic bots; clean disallow patterns.
- **Net:** Bain wins on content authority, multilingual sitemap maturity and `llms.txt` richness; its homepage schema/H1 are surprisingly thin (an opportunity Zinnov can beat with its richer entity graph).

### 3.5 `mckinsey.com`

- **Hard‑blocked all automated access** (edge/bot management returned no response to repeated, browser‑identified requests, including `robots.txt` and `llms.txt`).
- Implication: McKinsey leans on **brand authority and a massive editorial corpus** (deep Article/Person/E‑E‑A‑T schema, named researchers, original survey data) to be cited by LLMs from third‑party indexes, while aggressively gating direct scraping. This is a *high‑authority, low‑access* posture — viable only when your brand is already an entity LLMs know cold.
- **Lesson for Zinnov:** do **not** copy the bot‑wall. Zinnov benefits more from being maximally crawlable (which it already is) until its citation footprint rivals McKinsey's.

### 3.6 Domain‑level AEO/GEO assets (apply to both Zinnov pages)

These are Zinnov's standout advantages and should be protected/extended:

- **`/llms.txt` — hand‑authored and rich.** Includes entity definition ("Zinnov LLC… global management consulting… end‑to‑end GCC setup"), HQ/phone/email, founding year, recognitions (Stevie, IAOP, Vault, Consulting Magazine), and a structured "Core Expertise" + "Flagship Offerings" breakdown. This is materially better than ANSR's stub and competitive with Bain's. It directly improves how ChatGPT/Gemini/Perplexity/Claude describe and cite Zinnov.
- **`/robots.txt` — explicit AI crawler governance.** A generic `Crawl-delay: 10` for legacy bots, but **dedicated allow‑blocks for AI/LLM agents (GPTBot, AI2Bot, Timpibot, …) with no crawl‑delay**, tracking‑param disallows (`utm_`, `gclid`, `fbclid`, `s=`, etc.) instead of a blunt `/*?` block, and a referenced `sitemap_index.xml`. This is more deliberate than any competitor's.

---

## 4. Recommendations — IMMEDIATE (quick wins, low effort / high impact)

Ordered by impact‑to‑effort. Most are template/`<head>` changes.

1. **Fix the `en-eu` hreflang bug.** Remove the malformed opening tag
   `<link rel="alternate" href= "https://zinnov.com/en-eu/" hreflang="en-us"/>`
   so the only `en-us` alternate points to `/en-us/`. Add a correct self‑referencing `x-default` and `en` alternate. Validate the whole cluster (return‑tags must be reciprocal). *This is a correctness defect, fix first.*
2. **Bring `en-eu` schema to parity with `en-in`.** Emit the same 6 nodes (`Organization`, `WebSite`+`SearchAction`, `WebPage`, `ContactPoint`, `PostalAddress`) on every locale homepage via the CMS template, ideally consolidated into one `@graph` block with `@id` cross‑references.
3. **Complete `en-eu` Twitter Card** — add `twitter:title`, `twitter:description`, `twitter:image` to match en‑in.
4. **Restructure `en-eu` body with `<h2>/<h3>` sub‑headings** mirroring en‑in (intro → services → case studies → insights → contact). Convert the raw‑URL link text into descriptive anchor text.
5. **Add an `FAQPage` block** to both homepages and to high‑intent service pages, answering the questions the pages already address: "What is a GCC?", "How long does GCC setup take?", "What does GCC‑as‑a‑Service include?", "India vs other GCC locations?". Keep answers 40–60 words, visible on page, schema mirroring the visible text. *Highest AEO leverage.*
6. **Add `Article` + `Person`(author) + `Organization`(publisher) schema to every insight/blog/report/podcast** (the homepage links many — they appear to lack attribution). Link each author via `sameAs` to their LinkedIn. *Highest GEO/E‑E‑A‑T leverage — this is the main gap vs Bain/McKinsey.*
7. **Add `sameAs` to the `Organization` schema** — LinkedIn, Crunchbase, X/@zinnov, Wikipedia/Wikidata if present, official directory listings — so engines resolve "Zinnov" to one verified entity.
8. **Fix `og:type`** on homepages from `article` → `website`.
9. **Normalise the cross‑locale title** ("Partner Strategy" vs "Partnership Strategy") and confirm each locale's meta description is localised, not duplicated verbatim (currently identical across en‑in/en‑eu).
10. **Add `BreadcrumbList` schema** site‑wide for richer SERP/answer context and better crawl path understanding.
11. **Keep extending `llms.txt`** — add a "Key statistics/proof points" section (220+ GCCs, 250K+ talent, USD 98.4 Bn market, 2,117 GCCs) and links to flagship reports, so generative engines cite Zinnov's *own numbers*.

## 5. Recommendations — LONG TERM (structural / content / authority)

1. **Build a programmatic, entity‑linked content layer** around the topics LLMs are asked about: GCC setup, GCC locations (city‑by‑city), GCC cost benchmarks, AI GCCs, M&A, PE value creation, partner ecosystems. Each as a pillar page + supporting cluster, all interlinked and schema‑typed. This is how you accumulate the citation footprint McKinsey/Bain enjoy.
2. **Publish original, regularly‑updated data products** (the GCC Landscape, salary/attrition trends, State of Partnerships, the USD 1 Tn agentic report). Proprietary statistics are the most‑cited asset class in generative answers — make the data points crawlable as on‑page HTML tables (not locked solely behind gated PDFs).
3. **Establish strong author/expert entities.** Give each analyst a rich profile page (credentials, publications, talks, LinkedIn `sameAs`) with `Person` schema, and attribute every insight to them. This converts Zinnov's expertise into machine‑verifiable E‑E‑A‑T.
4. **Convert gated PDFs into HTML‑first reports** with a public, indexable summary + key findings + charts/tables, then offer the full PDF as a download. Gated‑only assets are invisible to SEO/AEO/GEO.
5. **Internationalisation maturity to Bain's level**: per‑locale XML sitemaps in `sitemap_index.xml`, dedicated **image and video sitemaps** (Zinnov has heavy video/podcast content that is currently under‑exposed to indexing), and full reciprocal hreflang across the locale tree.
6. **Core Web Vitals & rendering budget**: keep homepages server‑rendered (good for LLM fetchers that don't execute JS), audit LCP/CLS, and watch payload (ANSR's 457 KB is a cautionary example). Ensure all primary content is in the initial HTML, not client‑rendered.
7. **Topical FAQ/Q&A and "definition" hubs** ("What is a GCC", "GCC vs BOT vs Outsourcing", glossary) — these win AI Overviews and voice answers and feed `llms.txt`/FAQ schema.
8. **Off‑site entity building (for GEO/LLMs)**: maintain an accurate Wikipedia/Wikidata entity, consistent NAP across directories, earned media and analyst mentions, and presence in datasets LLMs train on. McKinsey's citability is mostly *off‑site* authority — Zinnov should grow this in parallel with on‑site work.
9. **Governance & monitoring**: track brand citations/share‑of‑voice in ChatGPT/Perplexity/Gemini answers, monitor AI‑crawler hits in server logs, and run scheduled schema/hreflang validation in CI so regressions like the `en-eu` hreflang bug are caught automatically.
10. **Decide an explicit AI‑access policy and apply it consistently.** Zinnov currently (correctly) favours openness via `llms.txt` + AI allow‑list. Keep it open for *answer/discovery* bots to maximise citation, and only consider selective gating of bulk *training* scrapers if there's a commercial reason — but do not adopt McKinsey's blanket bot‑wall, which would suppress Zinnov's still‑growing citation footprint.

---

## 6. One‑line takeaway

`zinnov.com/en-in` is the better‑optimised page and should be the template; `en-eu` has a hreflang defect and roughly half the structured data and heading depth. Zinnov already leads ANSR/Bain/McKinsey on AEO/GEO *plumbing* (`llms.txt` + AI‑crawler `robots.txt`); the remaining gap is **author‑attributed, FAQ‑rich, entity‑linked content** — close that and Zinnov competes for LLM citations with far larger firms.
