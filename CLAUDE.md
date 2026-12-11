# RoobetHub (roobethub.com) — working notes for Claude

Official Roobet rewards hub for the DailyGambling brand. Owner: Isac. Roobet only —
PackDraw (packdrawhub.com) lives in a separate repo; don't touch it from here.
Old domain roobetcasinorewards.com 301s here (Search Console change of address done).

## How the site works
- `build.py` generates every page (f-strings: double any literal `{` `}`).
  Never hand-edit the `.html` files — run `python build.py` and they're overwritten.
- `css/style.css`, `js/main.js` (vanilla, no deps), `api/` = Vercel Node functions,
  Upstash Redis via `lib/redis.js`. Deploy = push to `main` (Vercel auto-deploys).
- `admin.html` + `/api/content` (Redis key `site:content`) can override promos,
  transparency figures and the payout ledger on the live site. If a live page shows
  something different from build.py, check the admin panel first.
- `%`-formatted templates exist (e.g. `schedule_block`): a literal `%` there must be `&#37;`.

## Content data blocks in build.py (edit these, not markup)
- `ACTIVE_PROMOS` / `PAST_PROMOS` — when a promo ends, move it to the top of PAST_PROMOS.
  The "Last promotion paid out" box reads PAST_PROMOS[0] automatically.
  Optional promo keys: `link`/`link_label` (buttons go there), `deadline`, `stat_rows`,
  and `pitch`/`tiers`/`calendar`/`fine` (wide feature layout on /exclusive-promotions).
- `PAYOUTS` (ledger), `TRANSPARENCY` (rolling counter: base + rate/month + since date),
  `RAFFLE` (`live` flag gates raffle mentions; while False, nav/lists say "Stream Giveaways"
  via `GIVE_NAME`/`GIVE_SHORT`/`GIVE_LONG`), `ROOBET_STYLE_ITEMS` (roobet.style showcase).
- `MERCH` (live shirt designs, near the top) drives every design count via `MERCH_LIVE`;
  `MERCH_PLANNED` = 16 sets the locked "N more designs" card. Add a shirt there, not in copy.
- Roobet *affiliate* links need `rel="nofollow sponsored"`; help.roobet.com citations don't.
- Sitemap `lastmods` — bump a page's date only when its content really changed.
- Languages: a page dict can set `lang` ("es") and `alternates` (hreflang list). Spanish
  pages: `como-retirar-en-roobet` mirrors `how-to-withdraw-on-roobet` — change facts in both.
- Favicon: RH monogram (gold R, white H, navy disc), generated as `assets/rh-icon-*.png`,
  `rh-logo-512.png`, `rh-apple-touch-180.png`, root `favicon.ico`; SVG written by build.py.
  Never use Roobet's kangaroo chip as the favicon (it's roobet.com's own icon).
  `/assets/*` is cached immutable for a year: changed assets need NEW filenames.
- FAQ rich results: Google shows them only for government/health sites, so FAQ schema
  won't produce SERP dropdowns. Phrase FAQ questions like Google's "People also ask".

## Current offer facts (keep consistent everywhere)
- Welcome bonus (code DAILY): one-time 20% deposit match up to $500 (max on $2,500),
  no wagering on the match; 100 free spins at $10K all-time wager, 500 at $50K; $2 spins.
  Unconfirmed whether the spins stack (600) — copy says "up to 500".
- $50K monthly leaderboard (period resets the 16th, UTC), $11,350 wager milestones.
- Halloween Airdrop paid $29,433.71 (another site shows $29,415.19 — unconfirmed which).
- Paid-to-players counter: $2,304,492 tallied 6 Nov 2026, +$105,926/month.
- Merch shipped baseline: 27.

## Owner preferences
- Never publish community wager totals or player counts (competitors). Top-3 shows prizes, not wager.
- Design: clean and restrained — no AI-looking glows/pills, no "preschool" emojis, don't copy
  other sites' designs literally. Show a screenshot/preview before calling design work done.
- Facts must come from official sources (help.roobet.com etc.) — never invent numbers.
- SEO plan: one meaningful page update per week + one contextual link from owned sites
  (Slotessentials, HowToKYC.com, BigBassBlast). Done: restricted-countries,
  promo-codes-vs-referral-codes, deposit guide ETH section, Spanish withdrawal page (10 Dec 2026). Next: pick new weekly updates.
- Unconfirmed on help.roobet.com: minimum ETH deposit, which network to pick for ETH/Base/Arbitrum,
  ERC-20 address sharing. Don't state these until Roobet publishes them.

## Open items
- Month-by-month wager milestone figures (to replace the combined $131,640 ledger row).
- Advent Calendar (Dec 1–25) is in ACTIVE_PROMOS — move to PAST_PROMOS when it ends.

## Before pushing
Run `python build.py`, then check: tag balance, one h1/nav/footer per page, JSON-LD parses,
no duplicate FAQ questions sitewide, internal links resolve, Roobet links keep
`rel="nofollow sponsored"`.
