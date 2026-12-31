# -*- coding: utf-8 -*-
"""Static site generator for roobethub.com"""
import os, re, json
from datetime import date

SITE = "https://roobethub.com"
ELITE = "https://roobet.com/?ref=elite"
DAILY = "https://roobet.com/?ref=daily"
KICK = "https://kick.com/dailygambling"
SLOTS = "https://slotessentials.com/rewards/sign-up-bonuses"
KYC = "https://www.howtokyc.com/"
TELEGRAM = "https://t.me/casinoperks"
DISCORD = "https://discord.gg/dailygamba"
SLOTS_MILES = "https://slotessentials.com/rewards/wager-milestones"
SLOTS_HOME = "https://slotessentials.com"
YOUTUBE = "https://www.youtube.com/@DAILYGambling"
ROOBET_REWARDS_SOURCE = "https://help.roobet.com/en/articles/9546773-rewards-explained"
ROOBET_PROMO_SOURCE = "https://help.roobet.com/en/articles/4739870-promo-codes-explained"
ROOBET_REFERRALS_SOURCE = "https://help.roobet.com/en/articles/5017835-referrals-explained"

# Weekly stream schedule (America/New_York). (day index 0=Sun, label, time or None, note)
SCHEDULE = [
    ("Mon", "2:45 PM", None),
    ("Tue", "2:45 PM", "Community Day"),
    ("Wed", "2:45 PM", None),
    ("Thu", "2:45 PM", None),
    ("Fri", "2:45 PM", None),
    ("Sat", "2:45 PM", "Slot Tournament"),
    ("Sun", None, None),
]

WEIGHTED = """<div style="margin-top:50px" class="rv"><h2 style="text-align:center">How Weighted Wagering Works</h2>
<p class="lead" style="margin:10px auto 26px;text-align:center">Different game types contribute at different rates — slots and similar gameplay count at the full rate and ensure full payout eligibility.</p>
<div class="cards c3">
  <div class="card center rv"><div class="glow"></div><p class="amount">100%</p><h3 style="font-size:1rem">97% RTP or lower</h3><p>Your full wager amount counts.</p></div>
  <div class="card center rv d1"><div class="glow"></div><p class="amount">50%</p><h3 style="font-size:1rem">Above 97% RTP</h3><p>Only half of your wager counts.</p></div>
  <div class="card center rv d2"><div class="glow"></div><p class="amount">10%</p><h3 style="font-size:1rem">98% RTP and above</h3><p>Mostly Roobet house games.</p></div>
</div></div>"""

LOGO = """<svg viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="24" cy="24" r="21" stroke="#ffc700" stroke-width="4" stroke-dasharray="9 5"/><circle cx="24" cy="24" r="14" fill="#ffc700"/><text x="24" y="30" text-anchor="middle" font-family="Outfit,Arial" font-weight="800" font-size="17" fill="#1a1230">R</text></svg>"""

CHEV = '<svg width="12" height="12" viewBox="0 0 24 24" fill="none"><path d="M6 9l6 6 6-6" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/></svg>'
ARR = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none"><path d="M5 12h14M13 6l6 6-6 6" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'

# ================= COMMUNITY RAFFLE =================
# Everything about the raffle is set here — change it and it updates sitewide
# (nav, homepage, the raffle page, the rewards list and the footer).
#   prize   : headline prize, e.g. "$500" — leave "" to show no figure at all
#   unit    : small label beside the prize, e.g. "CASH" — "" to hide
RAFFLE = dict(
    name="Community Raffle",
    # Flip to True when a raffle is actually running in /admin.html. While it is
    # False the site stops claiming one is open — the hero hook, the sitewide
    # banner and the ticker line all drop out. The /giveaways page stays up
    # (it also covers stream giveaways) and its widget reports the real state.
    live=False,
    prize="",
    unit="",
    short="Free to enter for active players",
    blurb="Sign in with Kick and you're entered in one click. One entry per account, "
          "drawn live on stream. No deposit, no catch &mdash; being an active player is the only requirement.",
)
RAFFLE_NOTE = (f'{RAFFLE["prize"]} {RAFFLE["unit"]} &middot; {RAFFLE["short"]}'.strip()
               if RAFFLE["prize"] else RAFFLE["short"])

# While no raffle is running, nav and reward lists point at /giveaways as stream
# giveaways instead of advertising an open raffle.
GIVE_NAME = RAFFLE["name"] if RAFFLE["live"] else "Stream Giveaways"
GIVE_SHORT = RAFFLE["short"] if RAFFLE["live"] else "Live drops on the Kick stream"
GIVE_LONG = ("Free to enter for active players. Sign in with Kick, enter in one click, winners drawn live on stream."
             if RAFFLE["live"] else
             "Giveaways and drops announced live on the DailyGambling Kick stream &mdash; being there is how you enter.")
RAFFLE_IN_LIST = "the free-to-enter Community Raffle, " if RAFFLE["live"] else "stream giveaways, "

# ================= MAX WIN MERCH DATA =================
# Live shirt designs. MERCH_PLANNED is the full planned set; the rest show as a
# locked "more designs" card until they drop.
MERCH = [
    ("le-bandit", "Le Bandit", "Hacksaw Gaming", "le-bandit-hacksaw.png"),
    ("six-six-six", "Six Six Six", "Hacksaw Gaming", "six-six-six-hacksaw.png"),
    ("gates-of-olympus", "Gates of Olympus", "Pragmatic Play", "gates-of-olympus-pragmatic.png"),
    ("sweet-bonanza", "Sweet Bonanza", "Pragmatic Play", "sweet-bonanza-pragmatic.png"),
    ("sugar-rush", "Sugar Rush", "Pragmatic Play", "sugar-rush-pragmatic.png"),
    ("big-bass", "Big Bass", "Pragmatic Play", "big-bass-pragmatic.png"),
    ("mental", "Mental", "Nolimit City", "mental-nolimit-city.png"),
    ("rip-city-benny-the-beer", "RIP City &amp; Benny the Beer", "Hacksaw Gaming", "rip-city-and-benny-the-beer-hacksaw.png"),
]
MERCH_LIVE = len(MERCH)
MERCH_PLANNED = 16

MENU_ITEMS = [
    ("leaderboard.html", "🏆", "$50K Wager Leaderboard", "Monthly cash-prize race"),
    ("wager-milestones.html", "🎯", "Wager Milestones", "Up to $11,350 extra / month"),
    ("max-win-merch.html", "👕", "Max Win Merch", "Free merch for every max win"),
    ("free-spins.html", "🎰", "Deposit Bonus & Free Spins", "20% match + up to 500 free spins"),
    ("elite-points.html", "⭐", "ELITE Points", "Redeem points for real prizes"),
    ("slot-challenges.html", "🎮", "Slot Challenges", "Complete challenges, win prizes"),
    ("giveaways.html", "🎁", GIVE_NAME, GIVE_SHORT),
    ("roobet-rewards.html", "💰", "Roobet Rewards", "Rakeback, vault & bonuses"),
]

REWARD_BAR = [
    ("/#rewards", "All Rewards"),
    ("/leaderboard", "$50K Leaderboard"),
    ("/wager-milestones", "Wager Milestones"),
    ("/free-spins", "Free Spins"),
    ("/max-win-merch", "Max Win Merch"),
    ("/vip-transfer", "VIP Transfer"),
    ("/giveaways", GIVE_NAME),
]

CHEV = ('<svg class="chev" width="10" height="10" viewBox="0 0 10 10" fill="none" aria-hidden="true">'
        '<path d="M2 4l3 3 3-3" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')

# Line icons \u2014 one consistent stroked set, no emoji.
ICON_PATHS = {
    "trophy": '<path d="M7 4h10v5a5 5 0 0 1-10 0V4Z"/><path d="M7 6H4v1a3 3 0 0 0 3 3"/><path d="M17 6h3v1a3 3 0 0 1-3 3"/><path d="M12 14v3"/><path d="M9 20h6"/><path d="M10 20a2 2 0 0 1 4 0"/>',
    "target": '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4"/><circle cx="12" cy="12" r="1" fill="currentColor" stroke="none"/>',
    "gift": '<rect x="3" y="9.5" width="18" height="11.5" rx="1.6"/><path d="M2.5 13.5h19"/><path d="M12 9.5V21"/><path d="M12 9.5S10.6 5.5 8.6 5.5a2 2 0 0 0 0 4Z"/><path d="M12 9.5s1.4-4 3.4-4a2 2 0 0 1 0 4Z"/>',
    "spin": '<path d="M20.5 12a8.5 8.5 0 1 1-2.5-6"/><path d="M20.5 3.5v5h-5"/>',
    "shirt": '<path d="M8 3 3.5 5.5 5.5 10 8 8.8V21h8V8.8L18.5 10l2-4.5L16 3a4 4 0 0 1-8 0Z"/>',
    "star": '<path d="m12 3.5 2.6 5.3 5.9.9-4.25 4.1 1 5.8-5.25-2.8-5.25 2.8 1-5.8L3.5 9.7l5.9-.9Z"/>',
    "gem": '<path d="M6 3h12l3 5.5-9 12.5L3 8.5Z"/><path d="M3 8.5h18"/><path d="M9 3 7.6 8.5 12 21"/><path d="M15 3l1.4 5.5L12 21"/>',
    "pad": '<path d="M7 11h4"/><path d="M9 9v4"/><path d="M15.5 10.5h.01"/><path d="M18 13h.01"/><path d="M6.6 7h10.8a4.5 4.5 0 0 1 4.45 3.8l.55 3.9A3.1 3.1 0 0 1 19.4 18c-1 0-1.9-.5-2.5-1.3l-.9-1.2H8l-.9 1.2A3.1 3.1 0 0 1 4.6 18a3.1 3.1 0 0 1-3-3.3l.55-3.9A4.5 4.5 0 0 1 6.6 7Z"/>',
    "coins": '<path d="M4 7c0-1.66 3.58-3 8-3s8 1.34 8 3-3.58 3-8 3-8-1.34-8-3Z"/><path d="M4 7v5c0 1.66 3.58 3 8 3s8-1.34 8-3V7"/><path d="M4 12v5c0 1.66 3.58 3 8 3s8-1.34 8-3v-5"/>',
    "spark": '<path d="m12 3 2.1 5.4 5.4 2.1-5.4 2.1L12 18l-2.1-5.4L4.5 10.5l5.4-2.1L12 3Z"/><path d="M19 17.5 19.7 19.3 21.5 20 19.7 20.7 19 22.5 18.3 20.7 16.5 20 18.3 19.3Z"/>',
}

def icon(name, size=20):
    return (f'<svg class="ico" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" '
            f'aria-hidden="true">{ICON_PATHS[name]}</svg>')

REWARD_GROUPS = [
    ("Cash Rewards", [
        ("/leaderboard", "trophy", "gold", "$50K Wager Leaderboard", "Monthly wager race &mdash; $12,500 top prize"),
        ("/wager-milestones", "target", "red", "Wager Milestones", "$11,350 in guaranteed payouts"),
        ("/giveaways", "gift", "pink", GIVE_NAME, "Free to enter, drawn live on stream" if RAFFLE["live"] else "Live drops on stream"),
    ]),
    ("Perks &amp; Merch", [
        ("/free-spins", "spin", "green", "Deposit Bonus", "20% match + up to 500 spins at $2"),
        ("/max-win-merch", "shirt", "cyan", "Max Win Merch", "Free shirts for every max win"),
        ("/elite-points", "star", "amber", "ELITE Points", "Earn daily, redeem in the Point Shop"),
    ]),
    ("Status &amp; Extras", [
        ("/vip-transfer", "gem", "violet", "VIP Transfer", "Bring your level from any casino"),
        ("/slot-challenges", "pad", "blue", "Slot Challenges", "Extra prizes while you play"),
        ("/roobet-rewards", "coins", "gold", "Roobet Rewards System", "Rakeback, Vault and rakeboosts"),
    ]),
]
REWARD_LINKS = [(u, ic, t) for _, items in REWARD_GROUPS for u, ic, _c, t, _d in items]

def nav(active=""):
    reward_slugs = {u.lstrip("/") for u, _, _ in REWARD_LINKS}
    # live-promo pill, sits beside the DailyGambling LIVE pill. Disappears on its
    # own the moment ACTIVE_PROMOS is emptied.
    promo_pill = ""
    if ACTIVE_PROMOS:
        _short = ACTIVE_PROMOS[0]["title"].replace("Roobet ", "").replace("The Daily ", "")
        _lk = ACTIVE_PROMOS[0].get("link")
        _tgt = f'href="{_lk}" target="_blank" rel="noopener"' if _lk else 'href="/exclusive-promotions"'
        promo_pill = (f'<a class="promo-pill" {_tgt} '
                      f'title="{ACTIVE_PROMOS[0]["title"]} is live">'
                      f'<span class="live-dot"></span>{_short}</a>')

    def item(u, ic, c, t, d):
        cls = " is-active" if u.lstrip("/") == active else ""
        return (f'<a class="mega-item{cls}" data-c="{c}" href="{u}"><span class="mi">{icon(ic)}</span>'
                f'<span class="mt"><b>{t}</b><i>{d}</i></span></a>')

    cols = "".join(
        f'<div class="mega-col"><h4>{title}</h4>{"".join(item(*i) for i in items)}</div>'
        for title, items in REWARD_GROUPS)

    def link(u, t):
        cls = ' class="active"' if u.lstrip("/") == active else ""
        return '<a href="%s"%s>%s</a>' % (u, cls, t)

    rewards_cls = ' class="active"' if active in reward_slugs else ""
    return f"""<nav aria-label="Main">
  <div class="nav-inner">
    <a class="brand" href="/"><img src="/assets/roobet-chip-256.webp" alt="RoobetHub" width="28" height="28"><span><span class="b1">ROOBET</span>HUB</span></a>
    <div class="nav-links">
      {link("/", "Home")}
      <div class="dropdown mega">
        <button aria-haspopup="true" aria-expanded="false"{rewards_cls}>Rewards {CHEV}</button>
        <div class="menu">
          <div class="mega-in">
            <a class="mega-feat" href="/leaderboard">
              <span class="mf-eyebrow"><span class="live-dot"></span>Running now</span>
              <span class="mf-amt">$50,000</span>
              <span class="mf-t">Monthly Wager Leaderboard</span>
              <span class="mf-p">$12,500 for first place. Every wager under code DAILY counts.</span>
              <span class="mf-timer">
                <span class="mf-timer-l">Resets in</span>
                <b data-deadline="period16">&mdash;</b>
              </span>
              <span class="mf-go">View live standings {ARR}</span>
            </a>
            <div class="mega-cols">{cols}</div>
          </div>
          <div class="mega-foot">
            <a href="/roobet-rewards">Every reward explained</a>
            <a href="/blog">Guides &amp; Blog</a>
            <a href="{TELEGRAM}" target="_blank" rel="noopener">Connect with our exclusive VIP team</a>
            <a href="/transparency">Transparency</a>
            <a class="mf-cta{' is-live' if ACTIVE_PROMOS else ''}" {(f'href="{ACTIVE_PROMOS[0]["link"]}" target="_blank" rel="noopener"' if ACTIVE_PROMOS and ACTIVE_PROMOS[0].get("link") else 'href="/exclusive-promotions"')}>{
              f'<span class="live-dot"></span>{ACTIVE_PROMOS[0]["title"]} is live' if ACTIVE_PROMOS
              else 'Exclusive Promotions'} {ARR}</a>
          </div>
        </div>
      </div>
      {link("/watch", "Watch Live")}
      {link("/youtube", "YouTube")}
      <a href="/#how-to-sign-up">How To Sign Up</a>
      {link("/transparency", "Transparency")}
      <a class="nav-m-only" href="/exclusive-promotions">Exclusive Promotions</a>
      <a class="nav-m-only" href="/blog">Guides &amp; Blog</a>
      <a class="nav-m-only" href="/contact">Contact</a>
    </div>
    <div class="nav-cta">
      <a class="live-pill" id="live-pill" href="/watch" title="DailyGambling is live"><span class="live-dot"></span>LIVE</a>
      {promo_pill}
      <a class="btn btn-ghost" href="/contact">Contact</a>
      <a class="btn btn-gold" href="{DAILY}" rel="nofollow sponsored" target="_blank">Join with DAILY</a>
      <button class="burger" aria-label="Menu" aria-expanded="false"><span></span><span></span><span></span></button>
    </div>
  </div>
</nav>"""

def footer():
    rew = "".join(f'<a href="/{f[:-5]}">{t}</a>' for f, _, t, _ in MENU_ITEMS[:4])
    rew2 = "".join(f'<a href="/{f[:-5]}">{t}</a>' for f, _, t, _ in MENU_ITEMS[4:])
    rew2 += '<a href="/vip-transfer">VIP Transfer</a><a href="/exclusive-promotions">Exclusive Promotions</a><a href="/transparency">Transparency Report</a><a href="/blog">Blog</a><a href="/watch">Watch Live</a><a href="/#faq">FAQ</a><a href="/contact">Contact Us</a>'
    return f"""<footer>
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <a class="brand" href="/"><img src="/assets/roobet-chip-256.webp" alt="RoobetHub" width="28" height="28"><span><span class="b1">ROOBET</span>HUB</span></a>
        <p style="color:var(--muted);font-size:.9rem;margin-top:16px;max-width:280px">The home of the biggest Roobet casino rewards — $100,000 in monthly rewards for players using code <b style="color:var(--gold)">ELITE</b> or <b style="color:var(--gold)">DAILY</b>.</p>
      </div>
      <div><h4>Rewards</h4>{rew}</div>
      <div><h4>More Rewards</h4>{rew2}</div>
      <div><h4>Get Started</h4>
        <a href="{DAILY}" rel="nofollow sponsored" target="_blank">Sign up with code DAILY</a>
        <a href="{ELITE}" rel="nofollow sponsored" target="_blank">Sign up with code ELITE</a>
        <a href="{TELEGRAM}" target="_blank" rel="noopener">VIP Team on Telegram</a>
        <a href="{DISCORD}" target="_blank" rel="noopener">Join our Discord</a>
        <a href="{KYC}" target="_blank" rel="noopener">How to KYC on Roobet</a>
        <a href="{SLOTS}" target="_blank" rel="noopener">Slotessentials Rewards</a>
        <a href="{KICK}" target="_blank" rel="noopener">Watch DailyGambling on Kick</a>
        <a href="{YOUTUBE}" target="_blank" rel="noopener">DailyGambling on YouTube</a>
      </div>
    </div>
    <div class="foot-note">
      <span class="badge-18">18+</span>
      <p>Gamble responsibly. You must be of legal gambling age in your jurisdiction to play at Roobet. Gambling involves risk — never wager more than you can afford to lose. If gambling stops being fun, seek help at <a href="https://www.begambleaware.org" style="color:var(--gold)">BeGambleAware.org</a>. This is an independent affiliate website; offers are provided in partnership with Roobet and Slotessentials and may change at any time. Terms &amp; conditions apply to all rewards.</p>
      <p style="margin-top:10px"><a href="/about" style="color:var(--gold)">About RoobetHub</a> &middot; <a href="/editorial-policy" style="color:var(--gold)">Editorial policy</a> &middot; <a href="/affiliate-disclosure" style="color:var(--gold)">Affiliate disclosure</a> &middot; <a href="/responsible-gambling" style="color:var(--gold)">Responsible gambling</a></p>
      <p style="margin-top:10px">© 2026 roobethub.com — All rights reserved.</p>
    </div>
  </div>
</footer>"""

ORG = {
    "@type": "Organization", "@id": SITE + "/#org",
    "name": "RoobetHub", "url": SITE + "/",
    "logo": {"@type": "ImageObject", "url": SITE + "/assets/rh-logo-512.png"},
    "description": "An independent Roobet rewards guide and player-rewards hub operated by the DailyGambling team.",
    "publishingPrinciples": SITE + "/editorial-policy",
    "sameAs": [KICK, YOUTUBE, DISCORD, TELEGRAM, "https://slotessentials.com"],
}

EDITORIAL_TEAM = {
    "@type": "Organization", "@id": SITE + "/#editorial-team",
    "name": "RoobetHub Editorial Team", "url": SITE + "/about",
    "parentOrganization": {"@id": SITE + "/#org"},
}

# Related-links pool for WebPage.isRelatedTo (mirrors the slotessentials schema pattern)
REL_POOL = [
    ("RoobetHub Homepage", SITE + "/"),
    ("$50,000 Roobet Wager Leaderboard", SITE + "/leaderboard"),
    ("Roobet Wager Milestones", SITE + "/wager-milestones"),
    ("Roobet Free Spins Bonus", SITE + "/free-spins"),
    ("Roobet Max Win Merch", SITE + "/max-win-merch"),
    ("ELITE Points Shop", SITE + "/elite-points"),
    ("Roobet Slot Challenges", SITE + "/slot-challenges"),
    (GIVE_NAME, SITE + "/giveaways"),
    ("Roobet Rewards Explained", SITE + "/roobet-rewards"),
    ("Transfer Your VIP Status to Roobet", SITE + "/vip-transfer"),
    ("Roobet Guides & Blog", SITE + "/blog"),
    ("Play on Roobet with code DAILY", DAILY),
    ("Slotessentials", "https://slotessentials.com/"),
    ("How to KYC on Roobet", KYC),
    ("Watch DailyGambling on Kick", KICK),
    ("About RoobetHub", SITE + "/about"),
    ("RoobetHub Editorial Policy", SITE + "/editorial-policy"),
]

# Which showcase banner each page carries above the footer. The homepage has both
# inline already, and no page advertises itself.
RAFFLE_BANNER_PAGES = {
    "watch", "youtube", "elite-points", "slot-challenges",
    "contact", "blog", "roobet-rewards", "free-spins",
}

def page_banner(slug):
    if slug in ("", "index"):
        return ""                      # homepage carries the promo banner inline
    # both of these pages now render the banner design inline as their main block
    # (the live raffle widget / the active-promotions slot), so no extra one
    if slug in ("exclusive-promotions", "giveaways", "about", "editorial-policy", "como-retirar-en-roobet",
                "affiliate-disclosure", "responsible-gambling"):
        return ""
    if slug in RAFFLE_BANNER_PAGES and RAFFLE["live"]:
        return home_raffle
    return home_promo

def promo_modal_html():
    """Entry pop-up: the live promo while one is running, the free-spins offer otherwise."""
    if ACTIVE_PROMOS:
        p = ACTIVE_PROMOS[0]
        return f"""<div class="modal-back" id="promo-modal" role="dialog" aria-modal="true" aria-label="{p['title']}">
  <div class="modal is-promo">
    <button class="modal-x" aria-label="Close">&times;</button>
    <span class="eyebrow"><span class="live-dot"></span> Live Now</span>
    <h2>{p['title']}</h2>
    <p class="modal-fig">{p['prize']}<span>{p.get('unit', '')}</span></p>
    <p class="lead" style="margin:10px auto 18px;max-width:440px">{p['terms'][0]}</p>
    {promo_ladder(p)}
    <div class="hero-cta" style="justify-content:center;margin-top:20px">
      <a class="btn btn-gold btn-lg pulse" href="{DAILY}" rel="nofollow sponsored" target="_blank">Join with code DAILY {ARR}</a>
      {(f'<a class="btn btn-ghost btn-lg" href="{p["link"]}" target="_blank" rel="noopener">{p.get("link_label", "Full details")}</a>' if p.get("link") else '<a class="btn btn-ghost btn-lg" href="/exclusive-promotions">Full details</a>')}
    </div>
  </div>
</div>"""
    return f"""<div class="modal-back" id="promo-modal" role="dialog" aria-modal="true" aria-label="Free spins offer">
  <div class="modal">
    <button class="modal-x" aria-label="Close">&times;</button>
    <span class="eyebrow">&#127873; Exclusive Offer</span>
    <h2>Join Roobet on code <span class="grad">DAILY</span></h2>
    <p class="lead" style="margin:12px auto 24px">&hellip;and get a <b style="color:var(--gold)">20% deposit match</b> up to $500, plus up to <b style="color:var(--gold)">500 free spins</b> at $2 each as you wager.</p>
    <div class="hero-cta" style="justify-content:center">
      <a class="btn btn-gold btn-lg pulse" href="{DAILY}" rel="nofollow sponsored" target="_blank">Claim with code DAILY {ARR}</a>
      <a class="btn btn-ghost btn-lg" href="/free-spins">See Free Spins Tiers</a>
    </div>
  </div>
</div>"""

def shell(fname, title, desc, kw, body, schema=None, og_type="website", og_image=None,
          lang="en", alternates=None):
    # alternates: [(hreflang, absolute url), ...] for pages that exist in more than one
    # language. Every version must list all versions (itself included) plus x-default.
    canon = SITE + ("/" if fname == "index.html" else "/" + fname[:-5])
    page_name = title.split(" — ")[0].split(" | ")[0]
    image_url = SITE + (og_image or "/assets/og-image.png")

    graph = [
        {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/",
         "name": "RoobetHub", "alternateName": ["Roobet Hub", "roobethub.com"],
         "publisher": {"@id": SITE + "/#org"}, "inLanguage": "en"},
        dict(ORG),
        dict(EDITORIAL_TEAM),
    ]
    webpage = {
        "@type": "WebPage", "@id": canon + "#webpage", "url": canon,
        "name": title, "description": desc,
        "isPartOf": {"@id": SITE + "/#website"},
        "primaryImageOfPage": {"@type": "ImageObject", "url": image_url},
        "inLanguage": lang,
        "isRelatedTo": [{"@type": "WebPage", "name": n, "url": u} for n, u in REL_POOL if u.rstrip("/") != canon.rstrip("/")][:12],
    }
    if fname != "index.html":
        webpage["breadcrumb"] = {"@id": canon + "#breadcrumb"}
        graph.append({
            "@type": "BreadcrumbList", "@id": canon + "#breadcrumb",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "RoobetHub", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": page_name, "item": canon},
            ]})

    # merge page-specific entities into the graph, cross-linked via @id
    extras = [schema] if schema and not isinstance(schema, list) else (schema or [])
    id_map = {"FAQPage": "#faq", "Article": "#article", "Product": "#product", "VideoGame": "#game"}
    article_entity = None
    for s in extras:
        s = dict(s); s.pop("@context", None)
        t = s.get("@type")
        if t in ("ContactPage", "AboutPage"):  # these entities ARE the WebPage
            webpage["@type"] = t
            continue
        s["@id"] = canon + id_map.get(t, "#entity")
        if "mainEntity" not in webpage and t in id_map:
            webpage["mainEntity"] = {"@id": s["@id"]}
        if t == "Article":
            s["inLanguage"] = lang
            s["author"] = {"@id": SITE + "/#editorial-team"}
            s["publisher"] = {"@id": SITE + "/#org"}
            s["mainEntityOfPage"] = {"@id": canon + "#webpage"}
            article_entity = s
        graph.append(s)

    if article_entity:
        ES_MONTHS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
                     "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
        def _pretty_date(value):
            try:
                parsed = date.fromisoformat(value)
                if lang == "es":
                    return f"{parsed.day} de {ES_MONTHS[parsed.month - 1]} de {parsed.year}"
                return f"{parsed.day} {parsed.strftime('%B %Y')}"
            except (TypeError, ValueError):
                return value or ""
        published = _pretty_date(article_entity.get("datePublished"))
        modified = _pretty_date(article_entity.get("dateModified"))
        dates = ""
        L = (dict(pub="Publicado", rev="Revisado", by="Por", team="Equipo editorial de RoobetHub",
                  how="Cómo verificamos la información de Roobet (en inglés)")
             if lang == "es" else
             dict(pub="Published", rev="Reviewed", by="By", team="RoobetHub Editorial Team",
                  how="How we verify Roobet information"))
        if published:
            dates += f"{L['pub']} {published}"
        if modified and modified != published:
            dates += (" &middot; " if dates else "") + f"{L['rev']} {modified}"
        editorial_bar = f"""<section style="padding:0"><div class="wrap" style="max-width:860px">
  <div class="card" style="padding:14px 18px;display:flex;gap:12px;align-items:center;justify-content:space-between;flex-wrap:wrap">
    <p style="margin:0;color:var(--muted);font-size:.9rem">{L['by']} <a href="/about" style="color:var(--gold);font-weight:700">{L['team']}</a>{(' &middot; ' + dates) if dates else ''}</p>
    <p style="margin:0;font-size:.85rem"><a href="/editorial-policy" style="color:var(--gold)">{L['how']}</a></p>
  </div>
</div></section>"""
        body = body.replace("</section>", "</section>\n" + editorial_bar, 1)

    graph.insert(2, webpage)
    hreflang_tags = "".join(f'\n<link rel="alternate" hreflang="{hl}" href="{u}">'
                            for hl, u in (alternates or []))
    schema_tag = f'<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": graph})}</script>'
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<!-- Google Analytics is queued immediately, then downloaded after first render.
     Production hostnames only — Vercel preview deployments carry this same file,
     and without the guard every preview visit lands in the production property. -->
<script>
  window.rrAnalytics = /(^|\\.)roobethub\\.com$/.test(location.hostname);
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  if (window.rrAnalytics) {{
  gtag('js', new Date());
  gtag('config', 'G-4XLL2RYBWD');
  window.addEventListener('load', function(){{
    var loadAnalytics = function(){{
      var script = document.createElement('script');
      script.async = true;
      script.src = 'https://www.googletagmanager.com/gtag/js?id=G-4XLL2RYBWD';
      document.head.appendChild(script);
    }};
    setTimeout(function(){{
      if ('requestIdleCallback' in window) requestIdleCallback(loadAnalytics, {{timeout:1200}});
      else loadAnalytics();
    }}, 1800);
  }}, {{once:true}});
  }}
</script>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="preload" href="/assets/fonts/outfit-latin.woff2" as="font" type="font/woff2" crossorigin>
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="keywords" content="{kw}">
<link rel="canonical" href="{canon}">{hreflang_tags}
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canon}">
<meta property="og:site_name" content="RoobetHub">
<meta property="og:image" content="{image_url}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{image_url}">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/assets/rh-icon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/rh-icon-96.png" sizes="96x96" type="image/png">
<link rel="icon" href="/assets/rh-icon-192.png" sizes="192x192" type="image/png">
<link rel="apple-touch-icon" href="/assets/rh-apple-touch-180.png">
<meta name="theme-color" content="#0d0919">
<link rel="stylesheet" href="/css/style.css">
{schema_tag}
</head>
<body{' class="home"' if fname == 'index.html' else ''}>
<div class="orbs"><div class="orb g"></div><div class="orb p"></div><div class="orb p2"></div></div>
<div class="grid-bg"></div>
{nav(active=canon.rsplit('/',1)[-1])}
<main>
{body}
{page_banner(canon.rsplit('/',1)[-1])}
</main>
{footer()}
{promo_modal_html()}
<script src="/js/main.js" defer></script>
</body>
</html>"""

def cta_banner(h, p, extra="", funnel=None):
    if funnel:  # primary CTA -> Slotessentials funnel
        btns = f"""<a class="btn btn-gold btn-lg pulse" href="{SLOTS}" target="_blank" rel="noopener">{funnel} {ARR}</a>
    <a class="btn btn-ghost btn-lg" href="{DAILY}" rel="nofollow sponsored" target="_blank">Or join Roobet with DAILY</a>"""
    else:
        btns = f"""<a class="btn btn-gold btn-lg pulse" href="{DAILY}" rel="nofollow sponsored" target="_blank">Sign up with code DAILY {ARR}</a>
    <a class="btn btn-ghost btn-lg" href="{KYC}" target="_blank" rel="noopener">How to KYC on Roobet</a>"""
    return f"""<section><div class="wrap"><div class="cta-banner rv">
  <span class="coins" style="top:14%;left:8%">🪙</span><span class="coins" style="bottom:18%;right:10%;animation-delay:-2s">💰</span>
  <h2>{h}</h2><p class="lead">{p}</p>
  <div class="hero-cta" style="justify-content:center">
    {btns}
  </div>{extra}
</div></div></section>"""


def schedule_block():
    if not SCHEDULE:
        return ""
    tiles = []
    for i, (d, t, note) in enumerate(SCHEDULE):
        cls = "day" if t else "day off"
        body = ('<span>%s</span>' % t) if t else '<span>Off</span>'
        extra = ('<em>%s</em>' % note) if note else ''
        tiles.append('<div class="%s" data-day="%s"><b>%s</b>%s%s</div>' % (cls, d, d.upper(), body, extra))
    days = "".join(tiles)
    return """<section class="watch-sec"><div class="wrap watch-wrap">
  <div class="sched rv">
    <div class="sched-next">
      <span class="earn-label">Next stream in</span>
      <p class="sched-count"><b data-deadline="nextstream" aria-live="off">&mdash;</b></p>
      <p class="sched-cap" id="sched-cap">Mon&ndash;Sat &middot; 2:45 PM EST</p>
    </div>
    <div class="sched-week">
      <span class="earn-label">Weekly schedule</span>
      <div class="days">%s</div>
    </div>
  </div>
</div></section>

<section class="watch-sec"><div class="wrap watch-wrap">
  <div class="sec-head rv">
    <div><span class="eyebrow">From the Stream</span><h2>Recent clips</h2></div>
    <a class="btn btn-ghost" href="https://kick.com/dailygambling/clips" target="_blank" rel="noopener">All clips on Kick</a>
  </div>
  <div class="vid-grid" id="clip-grid"><p style="color:var(--text-dim);font-size:14px;grid-column:1/-1">Loading recent clips&hellip;</p></div>
</div></section>

<section class="watch-sec"><div class="wrap watch-wrap">
  <a class="promo-banner rv" href="https://roobet.com/?ref=daily" rel="nofollow sponsored" target="_blank">
    <span class="pb-copy">
      <span class="pb-eyebrow">RoobetHub</span>
      <span class="pb-title"><b>$100,000</b> in monthly rewards</span>
      <span class="pb-sub">$50K leaderboard &middot; 20&#37; deposit match &middot; up to 500 free spins &mdash; all on code DAILY</span>
    </span>
    <span class="pb-cta">Join with DAILY</span>
  </a>
</div></section>""" % days

def crumb(name):
    return f'<p class="breadcrumb rv"><a href="/">Home</a> / <a href="/#rewards">Rewards</a> / {name}</p>'

PAGES = {}


# ================= BANNERS =================
# One clean banner component used across the site. Everything is optional except
# the title and the primary link, so it stays tidy however much you fill in.
#   eyebrow / title / text / cta / href / c (accent) / ic (icon key)
#   note      : small line under the buttons
#   deadline  : a data-deadline key ("period16"/"monthly"/"weekly"/"daily") for a countdown
#   ghost/ghost_href : optional secondary button
#   mark      : phrase inside the title to underline in gold
#   art       : list of (src, css-class) images composed on the right
#   stat      : dict(label=, value=, badge=, rows=[(emoji, text), …]) floating proof card
def banner(title, href, cta="Learn more", eyebrow="", text="", c="gold", ic="",
           note="", deadline="", deadline_label="Ends in", ghost="", ghost_href="",
           external=False, mark="", art=None, stat=None, ladder=""):
    rel = ((' rel="nofollow sponsored" target="_blank"' if any(d in href for d in ("roobet.com", "packdraw.com"))
            else ' rel="noopener" target="_blank"') if external else "")
    if mark and mark in title:
        title = title.replace(mark, f'<span class="bn-mark">{mark}</span>', 1)
    timer = (f'<span class="bn-timer"><span class="bn-timer-l">{deadline_label}</span>'
             f'<b data-deadline="{deadline}">&mdash;</b></span>') if deadline else ""
    ghost_btn = (f'<a class="btn btn-ghost" href="{ghost_href}" target="_blank" rel="noopener">{ghost}</a>'
                 if ghost and ghost_href else "")
    art_html = ("".join(f'<img class="{cls}" src="{src}" alt="" loading="lazy" aria-hidden="true">'
                        for src, cls in art) if art else "")
    stat_html = ""
    if stat:
        rows = "".join(f'<span><i>{e}</i>{t}</span>' for e, t in stat.get("rows", []))
        badge = (f'<span class="bs-badge">&#10003; {stat["badge"]}</span>' if stat.get("badge") else "")
        stat_html = f"""<div class="bn-stat">
        <div class="bs-top"><span class="bs-label">{stat.get('label','')}</span>{badge}</div>
        <p class="bs-value">{stat.get('value','')}</p>
        {f'<div class="bs-rows">{rows}</div>' if rows else ''}
      </div>"""
    right = (f'<div class="bn-right"><div class="bn-art">{art_html}</div>{stat_html}</div>'
             if (art or stat) else "")
    return f"""<section class="bn-wrap"><div class="wrap">
  <div class="bn rv{' has-right' if right else ''}" data-c="{c}">
    <div class="bn-left">
      {f'<span class="bn-eyebrow">{icon(ic, 14) if ic else ""}{eyebrow}</span>' if eyebrow else ''}
      <h2 class="bn-title">{title}</h2>
      {f'<p class="bn-text">{text}</p>' if text else ''}
      {ladder}
      {timer}
      <div class="bn-btns">
        <a class="btn btn-gold btn-lg" href="{href}"{rel}>{cta} {ARR}</a>
        {ghost_btn}
      </div>
      {f'<p class="bn-note">{note}</p>' if note else ''}
    </div>
    {right}
  </div>
</div></section>"""

# ================= EXCLUSIVE PROMOTIONS =================
# To publish a promo: add a dict to ACTIVE_PROMOS. When it ends, cut it and paste
# it into PAST_PROMOS. Nothing else needs touching — the promotions page AND the
# homepage block both read from here, and both handle the empty state themselves.
#   title  : headline                     prize : the payout, shown big
#   unit   : small label beside the prize  window: dates, however you write them
#   ic     : icon key from ICON_PATHS      c     : accent (gold/green/violet/cyan/pink)
#   terms  : list of bullet lines (HTML allowed, <b> for emphasis)
#   ladder : optional list of pool steps, e.g. ["$10K","$20K",…]
#   at     : index of the step currently reached (0 = first)
#   foot   : optional line under the ladder
#   deadline : optional ISO end time for countdowns
#   stat_rows: optional [(icon, text), ...] for the homepage stat box
#   link/link_label: optional external page with the full promo (buttons go there)
#   pitch/tiers/calendar/fine: optional — when present the promotions page shows the
#     wide feature layout (tiers as boxes, a day calendar, fine print) instead of a card
ACTIVE_PROMOS = []

PAST_PROMOS = [
    dict(
        title="The Daily Advent Calendar",
        prize="$30,000",
        unit="IN CHRISTMAS PRIZES",
        window="Dec 1 &ndash; 25, 2026",
        ic="gift", c="gold",
        terms=[
            "25 days of Christmas giveaways for code <b>DAILY</b> players, drawn live on stream",
            "Two daily tiers: <b>$1,000</b> and <b>$10,000</b> weighted wager",
            "Major gift days on Dec 5, 10, 15 and 20, and a mystery super gift on Christmas Day",
        ],
    ),
    dict(
        title="Roobet Halloween Airdrop",
        prize="$29,433.71",
        unit="PAID OUT",
        window="Sep 16 &ndash; Oct 31, 2026",
        ic="gift", c="gold",
        terms=[
            "Every dollar the community wagered on code <b>DAILY</b> grew the airdrop",
            "Final pool reached <b>$29,433.71</b> from a $10,000 starting point",
            "Paid out to <b>code DAILY</b> players on Halloween",
        ],
    ),
    dict(
        title="Raw Cash Wager Race",
        prize="$200",
        unit="RAW CASH",
        window="Aug 28 &ndash; Sep 4, 2026",
        ic="coins", c="green",
        terms=[
            "Wager <b>$30,000</b> between 8/28 &ndash; 9/4",
            "Playing under code <b>ELITE</b> or <b>DAILY</b>",
            "Receive <b>$200 RAW CASH</b> &mdash; no wagering requirement",
        ],
    ),
    dict(
        title="Double Monthly Bonus",
        prize="Double",
        unit="MONTHLY BONUS",
        window="August 2026",
        ic="coins", c="violet",
        terms=[
            "An <b>additional monthly bonus</b> on top of your regular Roobet Monthly Bonus",
            "For playing under code <b>ELITE</b> or <b>DAILY</b> and supporting Slotessentials through the month",
            "Announced in Discord &mdash; claimed straight from your Roobet account",
        ],
    ),
]

def promo_ladder(p):
    """The $10K -> $50K pool ladder, with everything up to `at` marked reached."""
    if not p.get("ladder"):
        return ""
    at = p.get("at", 0)
    steps = "".join(
        f'<span class="pl-step{" is-on" if k <= at else ""}{" is-now" if k == at else ""}">'
        f'<i></i><b>{s}</b></span>'
        for k, s in enumerate(p["ladder"]))
    pct = 0 if len(p["ladder"]) < 2 else round(at / (len(p["ladder"]) - 1) * 100)
    foot = f'<span class="pl-foot">{p["foot"]}</span>' if p.get("foot") else ""
    counter = (f'<span class="pl-count"><i>{p.get("counter_label", "Wagered so far")}</i>'
               f'<b>{p["counter"]}</b></span>') if p.get("counter") else ""
    return (f'<div class="pladder"><div class="pl-track"><i style="width:{pct}%"></i></div>'
            f'<div class="pl-steps">{steps}</div>{counter}{foot}</div>')

def promo_card(p, expired=False):
    terms = "".join(f"<li>{t}</li>" for t in p["terms"])
    badge = ('<span class="pr-badge is-done">&#10003; Paid out</span>' if expired else
             '<span class="pr-badge is-live"><span class="live-dot"></span>Live now</span>')
    if expired:
        cta = ""
    else:
        ghost = (f'<a class="btn btn-ghost pr-ask" href="{p["link"]}" target="_blank" rel="noopener">{p.get("link_label", "Full details")}</a>'
                 if p.get("link") else
                 f'<a class="btn btn-ghost pr-ask" href="{DISCORD}" target="_blank" rel="noopener">Questions? Ask in Discord</a>')
        cta = ghost + f'<a class="btn btn-gold pr-cta" href="{DAILY}" rel="nofollow sponsored" target="_blank">Join with code DAILY {ARR}</a>'
    unit = f'<span class="pr-unit">{p["unit"]}</span>' if p.get("unit") else ""
    return f"""<article class="promo{' is-expired' if expired else ''} rv" data-c="{p.get('c', 'gold')}">
  <div class="pr-head">
    <span class="pr-ic">{icon(p.get('ic', 'coins'), 22)}</span>
    {badge}
  </div>
  <p class="pr-prize">{p['prize']}{unit}</p>
  <h3>{p['title']}</h3>
  <ul class="pr-terms">{terms}</ul>
  {promo_ladder(p)}
  <div class="pr-foot"><span class="pr-when">{p['window']}</span>{cta}</div>
</article>"""

# chip anchors behind, one character in front — more than one reads as clutter
PROMO_ART = [("/assets/roobet-chip-256.webp", "a-main"),
             ("/assets/zeus-optimized.webp", "a-right")]
# "Last promotion paid out" box: always the newest entry in PAST_PROMOS, so archiving
# a promo updates it everywhere automatically.
_last = PAST_PROMOS[0] if PAST_PROMOS else None
PROMO_STAT = (dict(label="Last promotion paid out", value=_last["prize"], badge="Paid",
                   rows=[("&#127873;", _last["title"].replace("Roobet ", "")),
                         ("&#9989;", "Paid to code DAILY"),
                         ("&#128197;", _last["window"])])
              if _last else None)

# The "Active Promotions" block: real cards when something is running, otherwise the
# showcase banner carrying the same message.
def promo_feature(p):
    tiers = "".join(f'<div class="pf-tier"><span class="pf-tl">{n}</span><b>{amt}</b>'
                    f'<span class="pf-tw">weighted wager</span><span class="pf-tn">{note}</span></div>'
                    for n, amt, note in p.get("tiers", []))
    cal = p.get("calendar")
    cal_html = ""
    if cal:
        marks = cal.get("marks", {})
        cells = "".join(
            f'<span class="pf-day{" is-" + marks[d] if d in marks else ""}" data-d="{d}">{d}</span>'
            for d in range(1, cal["days"] + 1))
        cal_html = (f'<div class="pf-cal" data-start="{cal["start"]}" data-days="{cal["days"]}">'
                    f'<div class="pf-cal-h"><span>December</span><span class="pf-cal-n" aria-live="off"></span></div>'
                    f'<div class="pf-grid">{cells}</div>'
                    f'<div class="pf-key"><span><i class="k-gift"></i>Major gift + hunt</span>'
                    f'<span><i class="k-super"></i>Mystery super gift</span><span><i class="k-today"></i>Today</span></div></div>')
    link = (f'<a class="btn btn-ghost btn-lg" href="{p["link"]}" target="_blank" rel="noopener">{p.get("link_label", "Full details")}</a>'
            if p.get("link") else "")
    fine = "".join(f"<li>{t}</li>" for t in p.get("fine", []))
    return f"""<section class="pf-sec"><div class="wrap">
  <article class="pf rv" data-c="{p.get('c', 'gold')}">
    <div class="pf-main">
      <span class="pf-live"><span class="live-dot"></span>Live now &middot; {p['window']}</span>
      <p class="pf-prize">{p['prize']}</p>
      <p class="pf-unit">{p.get('unit', '').lower()}</p>
      <h3 class="pf-title">{p['title']}</h3>
      <p class="pf-pitch">{p.get('pitch', p['terms'][0])}</p>
      <div class="pf-cta">
        <a class="btn btn-gold btn-lg" href="{DAILY}" rel="nofollow sponsored" target="_blank">Join with code DAILY {ARR}</a>
        {link}
      </div>
    </div>
    <div class="pf-side">
      <div class="pf-tiers">{tiers}</div>
      {cal_html}
    </div>
    {f'<ul class="pf-fine">{fine}</ul>' if fine else ''}
  </article>
</div></section>"""

if ACTIVE_PROMOS and ACTIVE_PROMOS[0].get("tiers"):
    active_block = "".join(promo_feature(p) for p in ACTIVE_PROMOS)
elif ACTIVE_PROMOS:
    active_block = ('<section><div class="wrap"><div class="promo-grid" data-promo-slot="active">'
                    + "".join(promo_card(p) for p in ACTIVE_PROMOS)
                    + "</div></div></section>")
else:
    active_block = banner(
        title="No Promotion Running Right Now",
        mark="Right Now",
        eyebrow="Check Back Soon", ic="spark", c="gold",
        text="Exclusive promos drop regularly &mdash; "
             "airdrops, wager races, raw cash drops and bonus buys for players under code DAILY or ELITE. "
             "The fastest way to hear about the next one is the VIP Telegram or the stream.",
        href=TELEGRAM, cta="Get notified on Telegram", external=True,
        ghost="Watch on Kick", ghost_href=KICK,
        art=PROMO_ART, stat=PROMO_STAT)

past_html = "".join(promo_card(p, expired=True) for p in PAST_PROMOS)

# ================= PROOF OF PAYMENT =================
# Real payouts, newest first. This is the most persuasive content on the site —
# keep it current. (who, what, amount, when, kind)
#   kind: cash | merch | spins | bonus   — only changes the icon and accent
PAYOUTS = [
    ("32 viewers", "Live stream giveaway", "$10,000", "Nov 2026", "cash"),
    ("Top 100 players", "$50K monthly leaderboard, 1st&ndash;100th paid", "$50,000 / mo", "Every month", "cash"),
    ("~100 players", "Wager milestone bonuses, last 8 months combined", "$131,640", "Mar&ndash;Oct 2026", "bonus"),
    ("Code DAILY", "Halloween Airdrop payout", "$29,433.71", "Oct 2026", "cash"),
    ("Code DAILY", "Roobet Airdrop, previous cycle", "$28,243", "Previous cycle", "cash"),
    ("Mrt****", "1st place, monthly leaderboard", "$12,500", "Sep 2026", "cash"),
    ("Spi****", "2nd place, monthly leaderboard", "$7,000", "Sep 2026", "cash"),
    ("Mar****", "3rd place, monthly leaderboard", "$5,000", "Sep 2026", "cash"),
    ("kek****", "VIP status matched from BetFury", "VIP transfer", "Aug 2026", "bonus"),
    ("she****", "VIP status matched from Stake", "VIP transfer", "Jun 2026", "bonus"),
    ("Community", "Raw Cash Wager Race payout", "$200", "Sep 2026", "cash"),
    ("Community", "Double Monthly Bonus", "2x bonus", "Aug 2026", "bonus"),
]
PAYOUT_ICONS = {"cash": ("coins", "gold"), "merch": ("shirt", "cyan"),
                "spins": ("spin", "green"), "bonus": ("star", "violet")}

def payout_row(p):
    who, what, amt, when, kind = p
    ic, c = PAYOUT_ICONS.get(kind, ("coins", "gold"))
    return (f'<div class="pay-row" data-c="{c}"><span class="pay-ic">{icon(ic, 17)}</span>'
            f'<span class="pay-who">{who}</span><span class="pay-what">{what}</span>'
            f'<b class="pay-amt">{amt}</b><span class="pay-when">{when}</span></div>')

payout_rows = "".join(payout_row(p) for p in PAYOUTS)

proof_block = f"""
<section id="paid"><div class="wrap">
  <div class="center rv promo-head">
    <span class="eyebrow">&#10003; Receipts</span>
    <h2>Recently Paid Out</h2>
    <p class="lead">Everyone promises six figures. These actually went out &mdash; leaderboard cash,
      VIP transfers, promo payouts and merch, to players under code DAILY and ELITE.</p>
  </div>
  <div class="pay-list rv">{payout_rows}</div>
  <p class="pay-note rv">Usernames are masked the same way they appear on the
    <a href="/leaderboard">live leaderboard</a>. Winners are contacted by the VIP team directly &mdash;
    see the full <a href="/transparency">transparency report</a> for live wager and payout data.</p>
</div></section>"""

# Homepage block — the live promo in the showcase banner, or a teaser when there isn't one.
if ACTIVE_PROMOS:
    _p = ACTIVE_PROMOS[0]
    home_promo = banner(
        title=_p["title"],
        mark=_p["title"].split()[-1],
        eyebrow="Live Now", ic=_p.get("ic", "spark"), c=_p.get("c", "gold"),
        text=_p["terms"][0].replace("<b>", "<b style='color:var(--text)'>"),
        href=_p.get("link", "/exclusive-promotions"), cta=_p.get("link_label", "See the promo"),
        external=bool(_p.get("link")),
        art=PROMO_ART,
        stat=dict(label=_p.get("unit", "Current pool").title(), value=_p["prize"], badge="Live",
                  rows=_p.get("stat_rows") or [("&#128197;", _p["window"]), ("&#128200;", "Grows with community wager")]),
        ladder=promo_ladder(_p))
else:
    home_promo = banner(
        title="Short-Run Promos, Real Cash Payouts",
        mark="Real Cash",
        eyebrow="Limited Time", ic="spark", c="gold",
        text="Airdrops, wager races and raw cash drops &mdash; "
             "exclusive to players under code DAILY or ELITE.",
        href="/exclusive-promotions", cta="View promotions",
        art=PROMO_ART,
        stat=PROMO_STAT)

# Community raffle banner — reads from RAFFLE above
home_raffle = banner(
    title=RAFFLE["name"],
    mark="Raffle",
    eyebrow="Free to Enter", ic="gift", c="pink",
    text=RAFFLE["blurb"],
    href="/giveaways", cta="Enter the raffle",
    art=[("/assets/fox-vip.png", "a-main"),
         ("/assets/roobet-chip-256.webp", "a-left")],
    stat=dict(label="Entry cost", value="Free", badge="Kick verified",
              rows=[("&#127903;", "One entry per account"), ("&#128250;", "Drawn live on stream")]))

# Hero's no-deposit hook — only claim the raffle is open when it actually is.
hero_free = ("""<p class="hero-free rv d4">
        <span class="hf-tag">No deposit needed</span>
        Not ready to deposit? The <a href="/giveaways">Community Raffle</a> is free to enter &mdash;
        sign in with Kick, one click, winners drawn live on stream.
      </p>""" if RAFFLE["live"] else "")

# ================= HOME =================
faq_items = [
    ("What are the best Roobet casino rewards?",
     "Players using code ELITE or DAILY on Roobet unlock the full $100,000 monthly rewards package: the $50,000 Wager Leaderboard, up to $11,350 in Wager Milestones, exclusive Free Spins sign-up bonuses, Max Win Merch, ELITE Points, slot challenges, " + RAFFLE_IN_LIST + "and VIP status transfer — all stacked on top of Roobet's own rakeback, daily, weekly and monthly bonuses."),
    ("How do I claim Roobet free spins?",
     "Sign up at Roobet with code DAILY and you get a 20% deposit match up to $500 — it maxes out on a $2,500 deposit. On top of that, free spins unlock as your all-time wager grows: 100 free spins at $10,000 wagered and 500 free spins at $50,000 wagered, each spin worth $2."),
    ("How does the $50,000 Wager Leaderboard work?",
     "Every dollar you wager on Roobet under code ELITE or DAILY earns you a spot on the monthly leaderboard. The top wagerers split $50,000 in prizes each month — climb the ranks for cash prizes, free spins and redeemable points."),
    ("Is there a Roobet sign-up bonus?",
     "Yes — new players joining with code DAILY get a one-time 20% deposit match up to $500 with no wagering requirement on the match, then 100 free spins at $10,000 wagered and 500 free spins at $50,000 wagered. You also go straight into every monthly reward program, on top of Roobet's instant rakeback claimable every 30 minutes."),
    ("What is Roobet rakeback and how often can I claim it?",
     "Instant Rakeback is a percentage of your wagered amount, claimable every 30 minutes — and it never expires. Part is added instantly to your balance and part goes to your vault, which unlocks 3 claims per day. Rakeboosts of up to +20% multiply it further."),
    ("How do I get free Max Win Merch?",
     "Hit a max win on any Pragmatic Play, Hacksaw or Nolimit City slot while playing under code ELITE or DAILY and we'll ship you an exclusive Max Win shirt for that game — free. There are " + str(MERCH_LIVE) + " exclusive designs live now, with more on the way."),
    ("Is Roobet available in my country?",
     "Roobet is not available to residents of its restricted regions, which include the United States, the United Kingdom, Australia and the Netherlands. Our Roobet restricted countries guide lists every region from Roobet's official Help Center. Never use a VPN or false details to get around a restriction."),
    ("Can I transfer my VIP status to Roobet?",
     "Yes. If you hold VIP status at any other casino, you can transfer it directly to Roobet when you join under code ELITE or DAILY — keeping your level, rakeback rate and bonuses without starting over."),
] + ([("How does the Community Raffle work?",
     "The Community Raffle is free to enter for active players — sign in with your Kick account on the raffle page and you're entered in one click, one entry per account, and winners are drawn live on stream. Stay active by watching DailyGambling on Kick, wagering under code DAILY or ELITE on Roobet, and taking part in the community, and you'll also earn ELITE Points redeemable for real prizes.")]
    if RAFFLE["live"] else []) + [
    ("I have a question — how do I reach the VIP team?",
     f"Message our VIP team directly on Telegram at <a href='{TELEGRAM}' target='_blank' rel='noopener'>t.me/casinoperks</a> or join the <a href='{DISCORD}' target='_blank' rel='noopener'>DailyGambling Discord</a> and open a ticket. The VIP team handles reward claims, VIP transfers, merch shipping and any questions about your account."),
]
def linkify(t):
    """Hyperlink codes and channels inside plain-text answers."""
    A = 'style="color:var(--gold);font-weight:700" target="_blank"'
    t = t.replace("code ELITE or DAILY",
                  f'code <a href="{DAILY}" rel="nofollow sponsored" {A}>DAILY</a> or <a href="{ELITE}" rel="nofollow sponsored" {A}>ELITE</a>')
    t = t.replace("code DAILY or ELITE",
                  f'code <a href="{DAILY}" rel="nofollow sponsored" {A}>DAILY</a> or <a href="{ELITE}" rel="nofollow sponsored" {A}>ELITE</a>')
    t = t.replace("DailyGambling live on Kick", f'<a href="{KICK}" rel="noopener" {A}>DailyGambling live on Kick</a>')
    t = t.replace("Slotessentials community", f'<a href="{DISCORD}" rel="noopener" {A}>DailyGambling community</a>')
    return t

faq_items = [(q, linkify(a)) for q, a in faq_items]
faq_schema = {
    "@context": "https://schema.org", "@type": "FAQPage",
    "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq_items],
}
faq_html = "".join(f'<details class="rv"><summary>{q}</summary><div class="a">{a}</div></details>' for q, a in faq_items)
reward_cards = "".join(f"""<a class="card rv d{i%3+1}" href="/{f[:-5]}"><div class="glow"></div><div class="ic">{ic}</div><h3>{t}</h3><p>{d}</p><span class="more">Explore {ARR}</span></a>"""
    for i, (f, ic, t, d) in enumerate([
        ("leaderboard.html", "🏆", "$50,000 Wager Leaderboard", "Wager under code ELITE or DAILY and race for your share of $50,000 in cash prizes — paid out every single month."),
        ("wager-milestones.html", "🎯", "Wager Milestones", "Hit wager targets and claim up to an extra $11,350 each month. Every milestone pays — no raffles, no luck required."),
        ("max-win-merch.html", "👕", "Max Win Merch", "Hit a max win on Pragmatic, Hacksaw or Nolimit slots and get an exclusive shirt shipped free. " + str(MERCH_LIVE) + " designs live, more dropping."),
        ("free-spins.html", "🎰", "Deposit Bonus & Free Spins", "A 20% deposit match up to $500, then 100 free spins at $10,000 wagered and 500 more at $50,000 — every spin worth $2."),
        ("vip-transfer.html", "💎", "VIP Status Transfer", "Already VIP somewhere else? Transfer your status straight to Roobet and keep everything you've earned."),
        ("elite-points.html", "⭐", "ELITE Points", "Earn points by watching streams, wagering and staying active — then redeem them for real prizes via Slotessentials."),
        ("slot-challenges.html", "🎮", "Slot Challenges", "Complete casino challenges while you play and stack extra prizes on top of your regular rewards."),
        ("giveaways.html", "🎁", GIVE_NAME, GIVE_LONG),
        ("roobet-rewards.html", "💰", "Roobet Rewards System", "Instant rakeback every 30 minutes, daily/weekly/monthly bonuses, the Vault and rakeboosts up to +20% — fully explained."),
    ]))

# Urgency strip in the hero — only while a promo is running.
# PROMO_DEADLINE is an ISO date the countdown ticks toward.
PROMO_DEADLINE = ACTIVE_PROMOS[0].get("deadline", "") if ACTIVE_PROMOS else ""
hero_urgency = (f"""<a class="hero-urg rv d2" href="/exclusive-promotions">
        <span class="hu-dot"></span>
        <span class="hu-t"><b>{ACTIVE_PROMOS[0]['title']}</b> &mdash; {ACTIVE_PROMOS[0]['prize']} {ACTIVE_PROMOS[0].get('unit','').lower()}</span>
        <span class="hu-cd">Ends in <b data-deadline-iso="{PROMO_DEADLINE}">&mdash;</b></span>
      </a>""" if ACTIVE_PROMOS else "")

HERO_BD = """<div class="hero-bd" aria-hidden="true">
  <i class="bd-wash"></i><i class="bd-cone"></i>
  <i class="bd-orb-a"></i><i class="bd-orb-b"></i><i class="bd-grid"></i><i class="bd-fade"></i>
</div>"""

import re as _re
HERO_BD_SHORT = _re.sub(r'\s*<img class="bd-chip"[^>]*>', '', HERO_BD).replace('class="hero-bd"', 'class="hero-bd short"')

promo_tick = (f'<span>&#127873; <b>{ACTIVE_PROMOS[0]["prize"]} {ACTIVE_PROMOS[0]["title"].replace("The ", "")}</b> &mdash; live now</span>'
              if ACTIVE_PROMOS else '')
raffle_tick = ('<span>&#127873; Free-to-enter <b>Community Raffle</b></span>'
               if RAFFLE["live"] else '')
TICKER = f"""<div class="ticker" aria-hidden="true"><div class="ticker-track">
  {promo_tick}<span>&#127942; <b>$50,000</b> wager leaderboard &mdash; live now</span><span>&#127920; <b>20% deposit match</b> + up to <b>500 free spins</b> at $2</span><span>&#127919; Claim up to <b>$11,350</b> in wager milestones</span><span>&#128085; Free <b>max win merch</b> &mdash; {MERCH_LIVE} exclusive designs</span><span>&#128142; <b>VIP transfer</b> from any casino</span>{raffle_tick}<span>&#128176; Rakeback every <b>30 minutes</b></span>
  {promo_tick}<span>&#127942; <b>$50,000</b> wager leaderboard &mdash; live now</span><span>&#127920; <b>20% deposit match</b> + up to <b>500 free spins</b> at $2</span><span>&#127919; Claim up to <b>$11,350</b> in wager milestones</span><span>&#128085; Free <b>max win merch</b> &mdash; {MERCH_LIVE} exclusive designs</span><span>&#128142; <b>VIP transfer</b> from any casino</span>{raffle_tick}<span>&#128176; Rakeback every <b>30 minutes</b></span>
</div></div>"""


#   given_away_base/rate/since: the headline rolls up in the browser from the
#   tallied base at `since`, at `rate` dollars per month. Re-tally: set a new
#   base + since date.
TRANSPARENCY = dict(
    given_away="$2,304,492",
    given_away_base=2304492,
    given_away_rate=105926,              # dollars per month
    given_away_since="2026-11-06T00:00:00Z",
    given_away_since_label="6 November 2026",
    given_away_note="Paid to players since launch &middot; rising with our ~$105,926 monthly average",
    milestones_paid="$131,640",          # "" falls back to showing the fixed pool
    milestones_exact="$131,640.50",
    milestones_note="Paid out in milestone bonuses",
    milestones_period="the last 8 months",   # stated in the methodology, not on the tile
    # shirts shipped before the on-site claim system existed. Claims verified
    # through the new form are added on top of this automatically.
    merch_baseline=27,
)

# ---- homepage hero: live data panel (replaces the stock render) ----
# Top 3 are seeded from the leaderboard snapshot at build time, then refreshed
# from /api/leaderboard in the browser. Shows prizes, never wager amounts.
HERO_POD_PRIZES = ["$12,500", "$7,000", "$5,000"]
def hero_live_panel():
    try:
        seed = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "leaderboard-data.json"), encoding="utf-8")).get("entries", [])
    except Exception:
        seed = []
    names = {e.get("rank"): e.get("username", "") for e in seed}
    rows = "".join(
        f'<li class="hl-row"><span class="hl-rank">{r}</span>'
        f'<span class="hl-name" data-hero-pod="{r}">{names.get(r) or "&mdash;"}</span>'
        f'<b class="hl-prize">{HERO_POD_PRIZES[r-1]}</b></li>'
        for r in (1, 2, 3))
    T = TRANSPARENCY
    return f"""<aside class="hero-live rv d2" aria-label="Roobet rewards on code DAILY">
      <div class="hl-sec">
        <div class="hl-top"><h2 class="hl-h">$50,000 Leaderboard</h2><span class="hl-cd">Ends in <b data-deadline="period16" aria-live="off">&mdash;</b></span></div>
        <ol class="hl-pod">{rows}</ol>
        <a class="hl-link" href="/leaderboard">Full standings &middot; top 100 paid</a>
      </div>
      <div class="hl-sec">
        <div class="hl-top"><h2 class="hl-h">Welcome Bonus</h2><span class="hl-tag">New players &middot; no wagering</span></div>
        <p class="hl-big">20% match <span>up to $500</span> + <span>up to 500 free spins</span></p>
        <ol class="hl-pod hl-spins">
          <li class="hl-row"><span class="hl-rank">&#10003;</span><span class="hl-name">20% deposit match, no wagering</span><b class="hl-prize">$500 max</b></li>
          <li class="hl-row"><span class="hl-rank">&#10003;</span><span class="hl-name">At $10,000 wagered</span><b class="hl-prize">100 spins</b></li>
          <li class="hl-row"><span class="hl-rank">&#10003;</span><span class="hl-name">At $50,000 wagered</span><b class="hl-prize">500 spins</b></li>
        </ol>
        <a class="hl-link" href="/free-spins">How the welcome bonus works</a>
      </div>
      <a class="hl-paid" href="/transparency"><span>Paid to players</span><b data-roll data-base="{T['given_away_base']}" data-rate="{T['given_away_rate']}" data-since="{T['given_away_since']}" aria-live="off">{T['given_away']}</b></a>
    </aside>"""

PAGES["index.html"] = dict(
    # Targets "roobet casino rewards" (exact-match domain, winnable) rather than the
    # bare head term "roobet rewards", which roobet.com/rewards owns outright.
    title="Roobet Casino Rewards \u2014 $100,000+ Monthly | Code DAILY",
    desc="Roobet casino rewards worth $100,000+ every month with code DAILY: a $50,000 wager leaderboard, $11,350 in wager milestones, exclusive free spins, free max win merch and VIP transfer.",
    kw="roobet casino rewards, roobet rewards, roobet code daily, roobet wager leaderboard, roobet max win merch, roobet vip transfer, roobet free spins",
    schema=faq_schema,
    body=f"""
<section class="hero hero-brand">
  {HERO_BD}
  <div class="hero-inner hb-inner">
    <img class="hb-mark rv" src="/assets/roobet-wordmark-trim.webp" alt="" width="369" height="96" fetchpriority="high" decoding="async">
    <h1 class="hb-h1 rv d1"><span class="hb-amt" data-count="100000" data-prefix="$" data-suffix="+" aria-live="off">$100,000+</span> in Roobet casino rewards, every month.</h1>
    <p class="hb-sub rv d2">Leaderboard cash, wager milestones and a welcome bonus with free spins &mdash; all under code <button class="hb-code" type="button" data-copy="DAILY" aria-label="Copy code DAILY">DAILY</button>.</p>
    <div class="hero-cta hb-cta rv d3">
      <a class="btn btn-gold btn-lg" href="{DAILY}" rel="nofollow sponsored" target="_blank">Claim Rewards</a>
      <a class="btn btn-ghost btn-lg" href="/leaderboard">Leaderboard</a>
    </div>
  </div>
  <div class="hb-panel-wrap">
  <div class="banners">
    <div class="banner rv">
      <div class="banner-art chip"><img src="/assets/roobet-chip-256.webp" alt="Roobet wager leaderboard" width="176" height="176" loading="lazy" decoding="async"></div>
      <div class="banner-veil"></div>
      <div class="banner-in">
        <div>
          <p class="fig" data-count="50000" data-prefix="$" aria-live="off">$50,000</p>
          <p class="ttl"><a href="/leaderboard">ROOBET WAGER LEADERBOARD</a></p>
        </div>
        <p>Join the leaderboard now!<br>Sign up using code <b style="color:var(--gold)">&ldquo;DAILY&rdquo;</b></p>
        <div class="row">
          <a class="btn btn-gold" href="{DAILY}" rel="nofollow sponsored" target="_blank">Join Leaderboard</a>
          <a class="btn btn-ghost" href="/leaderboard">View</a>
        </div>
      </div>
    </div>

    <div class="banner rv d1">
      <div class="banner-art"><img src="/assets/zeus-optimized.webp" alt="Roobet welcome bonus free spins" width="333" height="700" loading="lazy" decoding="async"></div>
      <div class="banner-veil"></div>
      <div class="banner-in">
        <div>
          <p class="fig fig-offer">20% Deposit Bonus</p>
          <p class="fig fig-offer fig-plus">+ 500 Free Spins</p>
          <p class="ttl"><a href="/free-spins">ROOBET WELCOME BONUS</a></p>
        </div>
        <p>Up to $500 with <b style="color:var(--text)">no wagering</b>.<br>100 spins at $10K wagered, 500 at $50K.</p>
        <div class="row">
          <a class="btn btn-gold" href="{DAILY}" rel="nofollow sponsored" target="_blank">Claim Bonus</a>
          <a class="btn btn-ghost" href="/free-spins">View</a>
        </div>
      </div>
    </div>
  </div>

  </div>
</section>

<section id="rewards" style="padding-top:6px"><div class="wrap">
  <div class="sec-head rv">
    <div><span class="eyebrow">Our Rewards</span><h2>Earn More</h2></div>
    <p class="lead">Guaranteed milestones, exclusive perks, and Roobet&rsquo;s own rewards stacked underneath &mdash; all on one code.</p>
  </div>

  <div class="perks">
    <article class="perk rv">
      <div class="perk-art"><img src="/assets/card-milestones.webp" alt="Roobet monthly wager milestone medals" width="464" height="280" loading="lazy" decoding="async"></div>
      <div class="perk-body">
        <span class="perk-tag">Guaranteed</span>
        <h3>Monthly Wager Milestones</h3>
        <p class="perk-lead">Hit a wager tier, claim the reward. No ranking needed.</p>
        <ul>
          <li>Up to <b>$11,350</b> claimable every month</li>
          <li>Paid at <b>every tier</b> you reach</li>
          <li>Resets on the <b>1st</b> of every month</li>
        </ul>
        <a class="perk-btn" href="/wager-milestones">See the milestone tiers {ARR}</a>
      </div>
    </article>

    <article class="perk rv d1">
      <div class="perk-art"><img src="/assets/card-merch.webp" alt="Exclusive Max Win Merch shirts" width="568" height="280" loading="lazy" decoding="async"></div>
      <div class="perk-body">
        <span class="perk-tag">Free</span>
        <h3>Max Win Merch</h3>
        <p class="perk-lead">Hit a max win, get the shirt. Shipped free.</p>
        <ul>
          <li>Exclusive designs for <b>Pragmatic Play, Hacksaw &amp; Nolimit City</b> slots</li>
          <li>On code <b>DAILY</b> or <b>ELITE</b></li>
          <li>Verified against your Roobet account</li>
          <li>Want gear now? Shop official merch at <a href="https://roobet.style" target="_blank" rel="noopener">roobet.style</a></li>
        </ul>
        <a class="perk-btn" href="/max-win-merch">View the merch {ARR}</a>
      </div>
    </article>

    <article class="perk rv d2">
      <div class="perk-art"><img src="/assets/card-vip.webp" alt="Roobet VIP team" width="295" height="280" loading="lazy" decoding="async"></div>
      <div class="perk-body">
        <span class="perk-tag">Real people</span>
        <h3>In-House VIP Team</h3>
        <p class="perk-lead">Not a call centre &mdash; a team that knows your account.</p>
        <ul>
          <li>Bonuses and promos <b>negotiated for you</b></li>
          <li>Help on <a href="{TELEGRAM}" target="_blank" rel="noopener">Telegram</a> &amp; <a href="{DISCORD}" target="_blank" rel="noopener">Discord</a> with claims, KYC and payouts</li>
          <li>VIP status <b>matched</b> from any other casino</li>
        </ul>
        <a class="perk-btn" href="/contact">Meet the VIP team {ARR}</a>
      </div>
    </article>
  </div>

  <p class="also rv">Also included:
    <a href="/giveaways">{GIVE_NAME}</a> &middot;
    <a href="/slot-challenges">Slot Challenges</a> &middot;
    <a href="/elite-points">ELITE Points</a> &middot;
    <a href="/roobet-rewards">Roobet Rewards System</a> &mdash; rakeback every 30 minutes, the Vault, and rakeboosts up to +20%.
  </p>
</div></section>

{home_promo}
{proof_block}

<section style="padding-top:6px"><div class="wrap">
  <div class="vip-band rv">
    <div class="col">
      <span class="eyebrow">VIP Status Transfer</span>
      <h2>Already VIP somewhere else? Bring it with you.</h2>
      <p class="lead">Transfer your status straight to Roobet under code DAILY and keep your level, rakeback rate and bonuses &mdash; our in-house VIP team handles the whole thing for you.</p>
    </div>
    <div class="col">
      <a class="btn btn-gold btn-lg" href="/vip-transfer#transfer">Start My Transfer {ARR}</a>
      <a class="btn btn-ghost btn-lg" href="{TELEGRAM}" target="_blank" rel="noopener">Message the VIP team on Telegram</a>
      <p class="cap">Two screenshots and your username &mdash; the VIP team verifies your current status and matches it. <a href="/vip-transfer" style="color:var(--gold)">How it works</a></p>
    </div>
  </div>
</div></section>

<section id="how-to-sign-up"><div class="wrap">
  <div class="sec-head rv">
    <div><span class="eyebrow">How It Works</span><h2>How to sign up on Roobet</h2></div>
    <p class="lead">From zero to claiming rewards in a few minutes &mdash; here&rsquo;s the exact path.</p>
  </div>
  <div class="steps-split">
    <div>
      <div class="steps">
        <div class="step rv"><span class="step-label">Step 1</span><div class="step-body">
          <h3>Join with DAILY or ELITE</h3>
          <p>Head to <a href="{DAILY}" rel="nofollow sponsored" target="_blank" style="color:var(--gold);font-weight:600">Roobet with the code applied</a> and create your account &mdash; takes under a minute.</p>
        </div></div>
        <div class="step rv d1"><span class="step-label">Step 2</span><div class="step-body">
          <h3>Verify your account</h3>
          <p>New to KYC? Our <a href="/how-to-kyc-on-roobet" style="color:var(--gold);font-weight:600">step-by-step guide</a> walks you through it &mdash; or message the <a href="{TELEGRAM}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:600">VIP team on Telegram</a>.</p>
        </div></div>
        <div class="step rv d2"><span class="step-label">Step 3</span><div class="step-body">
          <h3>Deposit &amp; grab your free spins</h3>
          <p>Take your <a href="/free-spins" style="color:var(--gold);font-weight:600">20% deposit match</a> &mdash; your rakeback and rakeboost start running straight away.</p>
        </div></div>
        <div class="step rv d3"><span class="step-label">Step 4</span><div class="step-body">
          <h3>Climb the $50K leaderboard</h3>
          <p>Already VIP elsewhere? <a href="/vip-transfer" style="color:var(--gold);font-weight:600">Transfer your status</a>, then start claiming <a href="/wager-milestones" style="color:var(--gold);font-weight:600">milestones</a> up to $11,350 a month.</p>
        </div></div>
      </div>
      <div class="hero-cta rv" style="justify-content:flex-start;margin-top:16px">
        <a class="btn btn-gold btn-lg" href="{DAILY}" rel="nofollow sponsored" target="_blank">Create my account</a>
        <a class="btn btn-ghost btn-lg" href="/how-to-kyc-on-roobet">KYC guide</a>
      </div>
    </div>
    <div class="rv d2"><div class="phone">
      <div class="vid-mask"><img src="/assets/roobet-chip-256.webp" alt="" width="18" height="18"><span><span class="b1">ROOBET</span>REWARDS</span></div>
      <div class="vid-wash"></div>
      <video data-lazy-video data-src="/assets/roo-signup.mp4" data-poster="/assets/og-image.png" muted loop playsinline preload="none" aria-label="Roobet sign-up walkthrough"></video>
    </div></div>
  </div>
</div></section>

<section id="faq"><div class="wrap">
  <div class="faq-split">
    <div class="rv">
      <span class="eyebrow">FAQ</span>
      <h2>Roobet Rewards &mdash; Answered</h2>
      <p class="lead" style="font-size:14px">Everything players ask before joining. Still stuck? The <a href="/contact" style="color:var(--gold);font-weight:600">VIP team</a> answers in minutes.</p>
      <div class="hero-cta" style="justify-content:flex-start;margin-top:16px">
        <a class="btn btn-gold" href="{DAILY}" rel="nofollow sponsored" target="_blank">Sign up on code DAILY</a>
      </div>
      <p class="mono" style="font-size:12px;letter-spacing:.1em;color:var(--text-faint);margin-top:14px">20% DEPOSIT MATCH &middot; UP TO 500 FREE SPINS</p>
    </div>
    <div class="faq rv d1">{faq_html}</div>
  </div>
</div></section>

{TICKER}
""")

# ================= LEADERBOARD =================
try:
    LB_DATA = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "leaderboard-data.json"), encoding="utf-8").read()
except FileNotFoundError:
    LB_DATA = '{"entries":[]}'

# ---- prize ladder: ONE source of truth, shared by the page and the JS renderer ----
def lb_cash(r):
    if r == 1: return "$12,500"
    if r == 2: return "$7,000"
    if r == 3: return "$5,000"
    if r == 4: return "$3,500"
    if r == 5: return "$2,500"
    if r == 6: return "$2,000"
    if r <= 10: return "$1,100"
    if r <= 20: return "$400"
    if r <= 30: return "$250"
    if r <= 40: return "$150"
    if r <= 50: return "$135"
    if r <= 75: return "100 x $1 Spins"
    return "50 x $1 Spins"

def lb_points(r):
    if r <= 15: return 15000
    if r <= 25: return 10000
    if r <= 35: return 9000
    if r <= 45: return 8000
    if r <= 65: return 7000
    if r <= 84: return 6000
    return 5000

LB_TIERS = []
for _r in range(1, 101):
    _row = (lb_cash(_r), lb_points(_r))
    if LB_TIERS and (LB_TIERS[-1]["prize"], LB_TIERS[-1]["points"]) == _row:
        LB_TIERS[-1]["to"] = _r
    else:
        LB_TIERS.append({"from": _r, "to": _r, "prize": _row[0], "points": _row[1]})

_tier_rows = []
for t in LB_TIERS:
    pos = "#%d" % t["from"] if t["from"] == t["to"] else "#%d-%d" % (t["from"], t["to"])
    cls = "lb-spins" if "Spins" in t["prize"] else "gold-td"
    _tier_rows.append('<tr><td>%s</td><td class="%s">%s</td><td>&#11088; %s</td></tr>'
                      % (pos, cls, t["prize"], format(t["points"], ",")))
tier_rows = "".join(_tier_rows)


# server-rendered top 10 (hydrated with live data by main.js)
_lb_seed = json.loads(LB_DATA).get("entries", [])[:10]
_medals = ["\U0001F947", "\U0001F948", "\U0001F949"]
_ssr = []
for e in _lb_seed:
    r = e["rank"]; t_prize = lb_cash(r); t_pts = lb_points(r)
    cls = ' class="lb-top"' if r <= 3 else ""
    rank_cell = _medals[r-1] if r <= 3 else str(r)
    pcls = "lb-spins" if "Spins" in t_prize else "gold-td"
    _ssr.append('<tr%s><td>%s</td><td>%s</td><td class="lb-wager">$%s</td><td class="%s">%s</td><td class="col-pts">&#11088; %s</td></tr>'
                % (cls, rank_cell, e["username"], format(e["wagered"], ",.2f"), pcls, t_prize, format(t_pts, ",")))
ssr_rows = "".join(_ssr)

LB_TABLE = f"""
<div style="margin-top:70px" id="standings">
  <div class="center rv"><span class="eyebrow">&#128202; Live Standings</span><h2>Current Top 100</h2>
  <p class="lead">Live from the Roobet API &mdash; all wagers weighted and in USD. Every player in the top 100 also earns <b style="color:var(--gold)">ELITE Points</b>.</p></div>

  <div class="lb-bar rv">
    <input id="lb-search" type="search" placeholder="Find your username..." aria-label="Search the leaderboard">
    <span class="lb-updated" id="lb-updated">Loading live standings...</span>
  </div>

  <div class="tbl-wrap rv lb-wrap" id="lb-wrap"><table class="tbl lb-tbl" id="lb-table">
    <thead><tr><th>#</th><th>Player</th><th>Wagered</th><th>Prize</th><th class="col-pts">ELITE Points</th></tr></thead>
    <tbody id="lb-body">{ssr_rows}</tbody>
  </table></div>
  <div class="center" style="margin-top:20px">
    <button class="btn btn-ghost" id="lb-toggle">Show Full Top 100</button>
  </div>

  <div style="margin-top:60px">
    <div class="center rv"><span class="eyebrow">&#128181; Prize Structure</span><h2>What Every Position Pays</h2>
    <p class="lead">The full ladder &mdash; cash down to #50, free spins to #100, ELITE Points for everyone on the board.</p></div>
    <div class="tbl-wrap rv" style="margin-top:30px;max-width:720px;margin-left:auto;margin-right:auto"><table class="tbl">
      <thead><tr><th>Position</th><th>Prize</th><th>ELITE Points</th></tr></thead>
      <tbody>{tier_rows}</tbody>
    </table></div>
  </div>
</div>
<script>window.LB_TIERS = {json.dumps(LB_TIERS)}; window.LB_DATA = {LB_DATA};</script>"""

PAGES["leaderboard.html"] = dict(
    title="$50,000 Roobet Wager Leaderboard — Monthly Cash Prizes",
    desc="Compete on the $50,000 monthly Roobet wager leaderboard. Wager under code ELITE or DAILY, climb the ranks and win cash prizes, free spins and redeemable points every month.",
    kw="roobet wager leaderboard, $50,000 leaderboard, roobet leaderboard, best roobet casino rewards, wager race",
    body=f"""
<section class="page-hero">{HERO_BD_SHORT}<div class="wrap">
  {crumb("$50K Wager Leaderboard")}
  <span class="eyebrow rv"><span class="live-dot"></span> Live Standings &middot; Updating Now</span>
  <h1 class="rv d1"><span class="grad" data-count="50000" data-prefix="$">$50,000</span> Roobet Wager Leaderboard</h1>
  <p class="lead rv d2">Every wager you place on Roobet under code <b style="color:var(--gold)">ELITE</b> or <b style="color:var(--gold)">DAILY</b> pushes you up the monthly leaderboard. Top spots split $50,000 — every single month.</p>
  <div class="hero-cta rv d3" style="justify-content:center">
    <a class="btn btn-gold btn-lg pulse" href="{SLOTS}" target="_blank" rel="noopener">Join the Race {ARR}</a>
  </div>
  <p class="hero-meta rv d4">Period 16th &rarr; 15th, midnight UTC &middot; Ends in <b data-deadline="period16" aria-live="off">&mdash;</b></p>
</div></section>

<section style="padding-top:20px"><div class="wrap">
  <div class="podium">
    <div class="pod rv"><span class="medal">🥈</span><p class="place">2nd Place</p><p class="pod-user" data-pod="2">—</p><p class="prize">$7,000</p><p style="color:var(--gold);font-weight:700;font-size:.95rem">+ 15,000 ELITE Points</p></div>
    <div class="pod first rv d1"><span class="medal">🥇</span><p class="place">1st Place</p><p class="pod-user" data-pod="1">—</p><p class="prize">$12,500</p><p style="color:var(--gold);font-weight:700;font-size:.95rem">+ 15,000 ELITE Points</p></div>
    <div class="pod rv d2"><span class="medal">🥉</span><p class="place">3rd Place</p><p class="pod-user" data-pod="3">—</p><p class="prize">$5,000</p><p style="color:var(--gold);font-weight:700;font-size:.95rem">+ 15,000 ELITE Points</p></div>
  </div>
  {LB_TABLE}
  <div class="hero-grid" style="margin-top:60px">
    <div>
      <h2 class="rv">How the Leaderboard Works</h2>
      <div style="display:grid;gap:14px;margin-top:20px">
        <div class="mile rv"><span class="amt">Step 1</span><p style="flex:1;color:var(--muted)">Sign up on Roobet with code <b style="color:var(--gold)">ELITE</b> or <b style="color:var(--gold)">DAILY</b>.</p></div>
        <div class="mile rv d1"><span class="amt">Step 2</span><p style="flex:1;color:var(--muted)">Play and climb — slots and similar gameplay count at the full rate. Weighted wagering applies (see below).</p></div>
        <div class="mile rv d2"><span class="amt">Step 3</span><p style="flex:1;color:var(--muted)">Track your rank all month long — payouts hit at the end of each month.</p></div>
        <div class="mile rv d3"><span class="amt">Step 4</span><p style="flex:1;color:var(--muted)">Stack your leaderboard prizes with <a href="/wager-milestones" style="color:var(--gold);font-weight:700">Wager Milestones</a> — the same wagers count twice.</p></div>
      </div>
    </div>
    <div class="rv d2"><div class="phone"><video autoplay muted loop playsinline src="/assets/wager.mp4" aria-label="Wager leaderboard in action"></video></div></div>
  </div>
  <div class="cards c3" style="margin-top:34px">
    <div class="card rv"><div class="ic">&#128176;</div><h3>All 100 places paid</h3><p>Cash down to #50, free spins to #100, and ELITE Points for everyone on the board &mdash; not just the podium.</p></div>
    <div class="card rv d1"><div class="ic">&#128260;</div><h3>Standings update live</h3><p>Wagers flow in from the Roobet API under both codes and re-rank the board continuously.</p></div>
    <div class="card rv d2"><div class="ic">&#9989;</div><h3>Paid after the period closes</h3><p>Prizes are distributed once the 16th&ndash;15th period ends. The VIP team handles payouts directly.</p></div>
  </div>
  {WEIGHTED}
</div></section>

{cta_banner("The Race Is Already Running","Every wager counts from the second you join. Get on the board and claim your share of $50,000.",funnel="Join via Slotessentials")}
""")

# ================= MILESTONES =================
miles = [
    ("$10,000", "$10", False), ("$25,000", "$30", False), ("$50,000", "$60", False),
    ("$100,000", "$100", False), ("$250,000", "$150", True), ("$500,000", "$250", True),
    ("$1,000,000", "$500", True), ("$2,500,000", "$1,000", True), ("$3,500,000", "$1,750", True),
    ("$5,000,000", "$2,500", True), ("$10,000,000", "$5,000", True),
]
_mile_rows = []
for _i, (_w, _r, _plus) in enumerate(miles):
    if _i == 0:
        _pill = '<a class="pill claim" href="%s" target="_blank" rel="noopener">Claim</a>' % SLOTS_MILES
    else:
        _pill = '<span class="pill locked">&#128274; Locked</span>'
    _perks = '<span class="perks">+ perks</span>' if _plus else ''
    _mile_rows.append(
        '<div class="mile rv"><span class="mw">Wager &mdash; %s</span>'
        '<span class="bar"><i data-w="%d"></i></span>'
        '<span class="mr">%s%s</span>%s</div>'
        % (_w, max(6, int(96 - _i * 9.4)), _r, _perks, _pill))
mile_html = "".join(_mile_rows)

PAGES["wager-milestones.html"] = dict(
    title="Roobet Wager Milestones — Claim Up to $11,350 Extra Monthly",
    desc="Claim up to $11,350 in extra monthly rewards with Roobet wager milestones. Hit wager targets under code ELITE or DAILY and every milestone pays out — guaranteed, no luck needed.",
    kw="roobet wager milestones, wager rewards, roobet bonus, best casino rewards, $11,350 milestones",
    body=f"""
<section class="page-hero">{HERO_BD_SHORT}<div class="wrap">
  {crumb("Wager Milestones")}
  <span class="eyebrow rv">Guaranteed &middot; No Luck Needed</span>
  <h1 class="rv d1">Claim up to <span class="grad" data-count="11350" data-prefix="$" aria-live="off">$11,350</span><br>every single month</h1>
  <p class="lead rv d2">No raffles. No luck. Hit a wager milestone under code <b style="color:var(--gold)">DAILY</b> or <b style="color:var(--gold)">ELITE</b> and the reward is yours &mdash; every month the track resets and you can claim it all again.</p>
  <div class="hero-cta rv d3">
    <a class="btn btn-gold btn-lg pulse" href="{SLOTS_MILES}" target="_blank" rel="noopener">Start claiming</a>
    <a class="btn btn-ghost btn-lg" href="#weighting">How weighting works</a>
  </div>
  <p class="hero-meta rv d4">Resets in <b data-deadline="monthly" aria-live="off">&mdash;</b></p>
</div></section>

<section style="padding-top:10px"><div class="wrap" style="max-width:860px">
  <h2 class="center rv" style="margin:8px 0 22px">Monthly Milestone Track</h2>
  {mile_html}
  <p class="rv" style="color:var(--text-faint);font-size:13px;margin-top:16px;text-align:center">Tiers marked <b style="color:var(--gold)">+ perks</b> can pay more than the cash figure. Milestones stack with the <a href="/leaderboard" style="color:var(--gold)">$50K leaderboard</a> &mdash; the same wagers count toward both.</p>
</div></section>

<section style="padding-top:6px"><div class="wrap">
  <div class="steps-split">
    <div class="rv">
      <h2>Your milestone journey</h2>
      <p class="lead" style="margin:12px 0 14px">Every month you start fresh and level up through the track. Claims run all month long &mdash; from instant cash bonuses on the early tiers to gameplay perks and full Slotessentials VIP treatment as the numbers climb.</p>
      <p class="lead">From <b style="color:var(--gold)">$250,000</b> upward, every tier adds gameplay bonuses on top of the cash: free spins, bonus buys and personal offers negotiated by the VIP team. Hit the number, message the team, claim it.</p>
      <div class="hero-cta" style="justify-content:flex-start;margin-top:18px">
        <a class="btn btn-gold btn-lg" href="{DAILY}" rel="nofollow sponsored" target="_blank">Start on code DAILY</a>
        <a class="btn btn-ghost btn-lg" href="{TELEGRAM}" target="_blank" rel="noopener">Ask the VIP team</a>
      </div>
    </div>
    <div class="rv d2"><div class="phone">
      <div class="vid-mask"><img src="/assets/roobet-chip-256.webp" alt="" width="18" height="18"><span><span class="b1">ROOBET</span>REWARDS</span></div>
      <div class="vid-wash"></div>
      <video src="/assets/wager.mp4" autoplay muted loop playsinline preload="none" poster="/assets/og-image.png" aria-label="Wager leaderboard preview"></video>
    </div></div>
  </div>
</div></section>

<section id="weighting" style="padding-top:6px"><div class="wrap" style="max-width:1000px">
  {WEIGHTED}
</div></section>

<section style="padding-top:0"><div class="wrap"><div class="cards c3">
  <div class="card rv"><div class="glow"></div><div class="ic">🔁</div><h3>Resets Monthly</h3><p>Every month is a fresh track. Claim the full $11,350 in extra rewards again and again.</p></div>
  <div class="card rv d1"><div class="glow"></div><div class="ic">➕</div><h3>Stacks with Everything</h3><p>Milestone wagers also count for the leaderboard, ELITE Points and Roobet's own rakeback.</p></div>
  <div class="card rv d2"><div class="glow"></div><div class="ic">💵</div><h3>Guaranteed Payouts</h3><p>Milestones aren't a lottery — hit the number, claim the reward. Simple as that.</p></div>
</div></div></section>

{cta_banner("Your Wagers Should Pay You Twice","Join under ELITE or DAILY and turn every session into leaderboard progress and milestone cash.")}
""")

# ================= FREE SPINS =================
PAGES["free-spins.html"] = dict(
    title="Roobet Deposit Bonus — 20% Match + 500 Free Spins",
    desc="Roobet sign-up bonus on code DAILY: a 20% deposit match up to $500, then 100 free spins at $10,000 wagered and 500 free spins at $50,000 — every spin worth $2.",
    kw="roobet free spins, roobet deposit bonus, roobet deposit match, roobet sign up bonus, free spins roobet, roobet code daily",
    schema={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
        {"@type":"Question","name":"How do I get Roobet free spins?","acceptedAnswer":{"@type":"Answer","text":"Sign up at Roobet with code DAILY. Free spins unlock as your all-time wager grows: 100 free spins once you reach $10,000 wagered and 500 free spins once you reach $50,000, each spin worth $2. It is cumulative, not tied to a single session."}},
        {"@type":"Question","name":"How does the Roobet deposit match work?","acceptedAnswer":{"@type":"Answer","text":"It is a one-time welcome offer for new players on code DAILY: a 20% match on your deposit, capped at $500, with no wagering requirement on the match. That cap is reached on a $2,500 deposit — anything above that still earns the maximum $500."}},
        {"@type":"Question","name":"Are there no deposit free spins on Roobet?","acceptedAnswer":{"@type":"Answer","text":"No. The deposit match needs a deposit and the free spins unlock through wagering. Active players can also pick up spins through stream giveaways and by redeeming ELITE Points."}}]},
    body=f"""
<section class="page-hero"><div class="wrap">
  {crumb("Deposit Bonus & Free Spins")}
  <span class="eyebrow rv">🎰 Exclusive Sign-Up Bonus</span>
  <h1 class="rv d1">Roobet Deposit Bonus — <span class="grad">20% Match</span> + Up to 500 Free Spins</h1>
  <p class="lead rv d2">Deposit match up front, free spins as you wager. Join with code <b style="color:var(--gold)">DAILY</b> — the match lands on your deposit, and spins unlock as your <b style="color:var(--text)">all-time</b> wager total climbs. Every spin is worth $2.</p>
  <div class="hero-cta rv d3" style="justify-content:center"><a class="btn btn-gold btn-lg pulse" href="{SLOTS}" target="_blank" rel="noopener">Claim the Bonus {ARR}</a></div>
</div></section>

<section style="padding-top:10px"><div class="wrap"><div class="cards c3">
  <div class="card rv center"><span class="tag">Welcome Offer</span><div class="glow"></div><p class="amount">20% Match</p><p style="font-weight:700;color:var(--text)">Up to $500 &middot; no wagering</p><p style="margin-top:10px">Maxes out on a <b style="color:var(--gold)">$2,500</b> deposit<br>$2,500 &times; 20% = $500</p></div>
  <div class="card rv d1 center"><div class="glow"></div><p class="amount">100 Spins</p><p style="font-weight:700;color:var(--text)">$2 per spin &mdash; $200 value</p><p style="margin-top:10px">Unlocks at <b style="color:var(--gold)">$10,000</b><br>wagered all-time</p></div>
  <div class="card rv d2 center" style="border-color:rgba(255,199,0,.5)"><span class="tag">Max Value</span><div class="glow"></div><p class="amount">500 Spins</p><p style="font-weight:700;color:var(--text)">$2 per spin &mdash; $1,000 value</p><p style="margin-top:10px">Unlocks at <b style="color:var(--gold)">$50,000</b><br>wagered all-time</p></div>
</div>
<p class="rv center" style="margin-top:24px;color:var(--muted);font-size:.92rem">Spin milestones track your <b style="color:var(--gold)">all-time</b> wager under code DAILY &mdash; not a single session, so every bet counts toward the next one.</p>
</div></section>

<section style="padding-top:0"><div class="wrap">
  <div class="cards c2">
    <div class="card rv"><div class="glow"></div><div class="ic">🎁</div><h3>More Ways to Win Spins</h3><p>Active players catch <a href="/giveaways" style="color:var(--gold);font-weight:700">stream giveaways</a> and collect <a href="/elite-points" style="color:var(--gold);font-weight:700">ELITE Points</a> by watching DailyGambling live on Kick — redeemable for prizes including spins.</p></div>
    <div class="card rv d1"><div class="glow"></div><div class="ic">⚡</div><h3>Stack Your Welcome Boost</h3><p>New sign-ups get a +10% welcome rakeboost for 24 hours. Your qualifying wagers also count toward the <a href="/leaderboard" style="color:var(--gold);font-weight:700">$50K Leaderboard</a> and <a href="/wager-milestones" style="color:var(--gold);font-weight:700">Wager Milestones</a> at the same time.</p></div>
  </div>
</div></section>

{cta_banner("20% Match and 500 Free Spins Are Waiting","Sign up with code DAILY, take the match on your deposit, and unlock spins as you play.",funnel="Claim the Bonus")}
""")

# ================= MAX WIN MERCH =================
merch_sets = [
    ("Pragmatic Play Collection", "🐟", "Max win a Pragmatic Play classic — Gates of Olympus, Sweet Bonanza, Big Bass and more — and claim the matching exclusive shirt."),
    ("Hacksaw Gaming Collection", "⛏️", "Wanted Dead or a Wild, Le Bandit and the rest of the Hacksaw hall of fame — every max win earns the shirt."),
    ("Nolimit City Collection", "🔥", "Survive a Nolimit max win — Mental, Tombstone, Fire in the Hole — and wear the proof."),
    ("Slotessentials General Collection", "⭐", "Exclusive Slotessentials designs for max wins across the rest of the casino."),
]
merch_html = "".join(f"""<div class="card rv d{i%2+1}"><div class="glow"></div><div class="ic">{ic}</div><h3>{t}</h3><p>{d}</p></div>""" for i, (t, ic, d) in enumerate(merch_sets))

shirt_cards = "".join(f"""<a class="card rv d{i%3+1}" href="/{slug}-max-win-shirt"><div class="glow"></div><img src="assets/{img}" alt="{name} Max Win Shirt — exclusive {prov} merch" loading="lazy" style="border-radius:12px;margin-bottom:16px;filter:drop-shadow(0 12px 30px rgba(0,0,0,.45))"><h3>{name} Max Win Shirt</h3><p>{prov}</p><span class="more">View shirt {ARR}</span></a>""" for i, (slug, name, prov, img) in enumerate(MERCH))
shirt_cards += f"""<div class="card rv center" style="display:flex;flex-direction:column;justify-content:center;align-items:center;min-height:280px"><div class="ic">🔒</div><h3>{MERCH_PLANNED - MERCH_LIVE} More Designs</h3><p>Revealed as they drop — keep hitting max wins.</p></div>"""
# ================= OFFICIAL ROOBET MERCH (roobet.style) =================
# Roobet's own Shopify store. Shown as a showcase only: products are bought and
# shipped there, not part of the free Max Win program. Images load from Shopify's
# CDN at display size. Prices checked Dec 2026 — refresh when they change.
ROOBET_STYLE = "https://roobet.style"
_RS_CDN = "https://cdn.shopify.com/s/files/1/0730/3476/0485/files/"
ROOBET_STYLE_ITEMS = [
    ("roo-drip-hoodie", "Roo Drip Hoodie", "$60", "DSC04119.jpg?v=1719013329"),
    ("roobet-varsity-jacket", "Roobet Varsity Jacket", "$195", "DSC04190.jpg?v=1719014786"),
    ("roobet-varsity", "Roobet Varsity Baseball Jersey", "$50", "DSC04229.jpg?v=1720071069"),
    ("roo-tee", "Roo Tee", "$30", "DSC04175_841bcc2c-8a2f-4303-aab0-715bcc3b62e8.jpg?v=1720631075"),
    ("the-roobet-cap", "Roobet Caps", "$19.99", "DSC043202_1.jpg?v=1720804133"),
    ("roobet-mousepads", "Roobet Mousepads", "$25", "MP_MOCK_09.jpg?v=1748467238"),
]
def roobet_style_section():
    items = "".join(
        f'<a class="rs-item rv" href="{ROOBET_STYLE}/products/{h}" target="_blank" rel="noopener">'
        f'<span class="rs-img"><img src="{_RS_CDN}{img}&amp;width=600" alt="{t} from the official Roobet merch store" '
        f'width="600" height="600" loading="lazy" decoding="async"></span>'
        f'<span class="rs-t">{t}</span><span class="rs-p">{price}</span></a>'
        for h, t, price, img in ROOBET_STYLE_ITEMS)
    return f"""<section class="rs-sec"><div class="wrap">
  <div class="rs-head rv">
    <div><span class="eyebrow">Official Roobet Store</span><h2>Want Roobet gear now? Shop roobet.style</h2>
    <p class="lead">Hoodies, varsity jackets, tees and caps from Roobet&rsquo;s own merch store. These are <b>bought and shipped by Roobet</b> &mdash; separate from the free Max Win shirts above, which you can only win.</p></div>
    <a class="btn btn-gold" href="{ROOBET_STYLE}/collections/all" target="_blank" rel="noopener">Shop all at roobet.style {ARR}</a>
  </div>
  <div class="rs-grid">{items}</div>
  <p class="rs-note rv">Prices shown in USD as listed on roobet.style and may change. Orders, sizing, shipping and returns are handled by Roobet&rsquo;s store, not RoobetHub.</p>
</div></section>"""

PAGES["max-win-merch.html"] = dict(
    title="Roobet Max Win Merch — Free Shirts for Every Max Win",
    desc="Hit a max win on Pragmatic Play, Hacksaw or Nolimit City slots under code ELITE or DAILY and get exclusive Max Win Merch shipped free. " + str(MERCH_LIVE) + " exclusive shirt designs live now, more on the way.",
    kw="roobet max win merch, max win shirt, pragmatic play max win, hacksaw max win, nolimit max win, free merch casino",
    body=f"""
<section class="page-hero"><div class="wrap">
  {crumb("Max Win Merch")}
  <span class="eyebrow rv">👕 {MERCH_LIVE} Exclusive Designs</span>
  <h1 class="rv d1">Hit a Max Win.<br><span class="grad">Get the Shirt.</span></h1>
  <p class="lead rv d2">Every max win you hit on Roobet under code <b style="color:var(--gold)">ELITE</b> or <b style="color:var(--gold)">DAILY</b> earns you an exclusive Max Win shirt — shipped free, anywhere. {MERCH_LIVE} designs are live and more drop as they&rsquo;re revealed.</p>
  <div class="hero-cta rv d3" style="justify-content:center"><a class="btn btn-gold btn-lg pulse" href="{ELITE}" rel="nofollow sponsored" target="_blank">Start Hunting Max Wins {ARR}</a></div>
</div></section>

<section style="padding-top:10px"><div class="wrap">
  <div class="center rv"><span class="eyebrow">👕 The Shirts</span><h2>Available Now</h2></div>
  <div class="cards c3" style="margin-top:36px">{shirt_cards}</div>
  <div class="cards c2" style="margin-top:50px">{merch_html}</div>
  <div class="steps" style="margin-top:50px">
    <div class="step rv"><h3>Play Under Our Codes</h3><p>Max wins only count while playing under ELITE or DAILY on Roobet.</p></div>
    <div class="step rv d1"><h3>Hit the Max Win</h3><p>Land the maximum win on any qualifying Pragmatic, Hacksaw or Nolimit slot.</p></div>
    <div class="step rv d2"><h3>Send Us Proof</h3><p>Share your max win screenshot with the <a href="{TELEGRAM}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">VIP team on Telegram</a>.</p></div>
    <div class="step rv d3"><h3>Get Your Shirt</h3><p>We ship the exclusive design for that game — completely free.</p></div>
  </div>
</div></section>

{roobet_style_section()}

{cta_banner("The Rarest Merch in Gambling","You can't buy these shirts. You can only win them. Join with ELITE or DAILY and start hunting.")}
""")

# ================= VIP TRANSFER =================
PAGES["vip-transfer.html"] = dict(
    title="Roobet VIP Transfer — Keep Your Level & Rakeback",
    desc="Transfer your VIP status from any casino directly to Roobet. Keep your level, rakeback and bonuses — no starting over. Join with code ELITE or DAILY for the full rewards package.",
    kw="roobet vip transfer, transfer vip status, roobet vip, casino vip transfer, roobet rewards",
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / VIP Transfer</p>
  <span class="eyebrow rv">💎 Skip the Grind</span>
  <h1 class="rv d1">Transfer Your <span class="grad">VIP Status</span> to Roobet</h1>
  <p class="lead rv d2">Grinding a VIP level somewhere else? Don't start from zero. Roobet matches your status from any casino — level, rakeback and bonuses intact. <b style="color:var(--text)">Three steps, about a minute.</b></p>
  <div class="hero-cta rv d3" style="justify-content:center">
    <button class="btn btn-gold btn-lg pulse" type="button" data-vt-open>Start My Transfer {ARR}</button>
    <a class="btn btn-ghost btn-lg" href="{TELEGRAM}" target="_blank" rel="noopener">Message the VIP Team</a>
  </div>
</div></section>

<section style="padding-top:6px"><div class="wrap">
  <div class="vt-steps">
    <div class="vt-step rv">
      <span class="vt-n">1</span>
      <h3>Sign Up</h3>
      <p>Create your Roobet account under code <b>DAILY</b> or <b>ELITE</b>. Already have one under our code? Skip straight to step 2.</p>
      <a class="btn btn-gold vt-act" href="{DAILY}" rel="nofollow sponsored" target="_blank">Sign Up with DAILY</a>
      <a class="vt-alt" href="{ELITE}" rel="nofollow sponsored" target="_blank">or use code ELITE {ARR}</a>
    </div>
    <div class="vt-step rv d1 is-main">
      <span class="vt-n">2</span>
      <h3>Complete the Form</h3>
      <p>Two screenshots and your username — that's the whole thing. We handle the rest with Roobet directly.</p>
      <button class="btn btn-gold vt-act" type="button" data-vt-open>Open the Transfer Form</button>
      <span class="vt-alt vt-alt-plain">Takes about a minute</span>
    </div>
    <div class="vt-step rv d2">
      <span class="vt-n">3</span>
      <h3>Any Questions?</h3>
      <p>That's it — we'll be in touch once your status is matched. Stuck on anything, reach the VIP team directly.</p>
      <a class="btn btn-ghost vt-act" href="{TELEGRAM}" target="_blank" rel="noopener">VIP Team on Telegram</a>
      <a class="vt-alt" href="{DISCORD}" target="_blank" rel="noopener">or open a Discord ticket {ARR}</a>
    </div>
  </div>

  <p class="rwbar-cap rv d3">Everything your transferred status unlocks</p>
  <div class="rwbar rv d3">
    <a class="rwb" href="/leaderboard">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 4h10v5a5 5 0 0 1-10 0V4Z"/><path d="M7 6H4v1a3 3 0 0 0 3 3"/><path d="M17 6h3v1a3 3 0 0 1-3 3"/><path d="M12 14v3"/><path d="M9 20h6"/><path d="M10 20a2 2 0 0 1 4 0"/></svg>
      <span><b>$50,000</b>Leaderboard</span>
    </a>
    <a class="rwb" href="/wager-milestones">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4"/><circle cx="12" cy="12" r="1" fill="currentColor"/></svg>
      <span><b>Wager</b>Milestones</span>
    </a>
    <a class="rwb" href="/free-spins">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20.5 12a8.5 8.5 0 1 1-2.5-6"/><path d="M20.5 3.5v5h-5"/></svg>
      <span><b>Exclusive</b>Free Spins</span>
    </a>
    <a class="rwb" href="/max-win-merch">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3 3.5 5.5 5.5 10 8 8.8V21h8V8.8L18.5 10l2-4.5L16 3a4 4 0 0 1-8 0Z"/></svg>
      <span><b>Max Win</b>Merch</span>
    </a>
    <a class="rwb" href="/giveaways">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="9.5" width="18" height="11.5" rx="1.6"/><path d="M2.5 13.5h19"/><path d="M12 9.5V21"/><path d="M12 9.5S10.6 5.5 8.6 5.5a2 2 0 0 0 0 4Z"/><path d="M12 9.5s1.4-4 3.4-4a2 2 0 0 1 0 4Z"/></svg>
      <span>{"<b>Community</b>Raffle" if RAFFLE["live"] else "<b>Stream</b>Giveaways"}</span>
    </a>
    <a class="rwb" href="/roobet-rewards">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m12 3 2.1 5.4 5.4 2.1-5.4 2.1L12 18l-2.1-5.4L4.5 10.5l5.4-2.1L12 3Z"/><path d="M19 17.5 19.7 19.3 21.5 20 19.7 20.7 19 22.5 18.3 20.7 16.5 20 18.3 19.3Z"/></svg>
      <span><b>Exclusive</b>Promos</span>
    </a>
  </div>
</div></section>

<div class="vt-back" id="vt-modal" hidden>
  <div class="vt-card" role="dialog" aria-modal="true" aria-labelledby="vt-title">
    <button class="vt-x" type="button" data-vt-close aria-label="Close">&times;</button>
    <h2 id="vt-title">Complete Your VIP Transfer</h2>
    <p class="vt-sub">Upload the proof below and we'll match your status. Your Roobet account must be registered under code <b>DAILY</b> or <b>ELITE</b>.</p>

    <form id="vt-form" novalidate>
      <div class="vt-field">
        <label>Roobet Username <i>*</i></label>
        <input name="roobet" type="text" autocomplete="off" placeholder="Your Roobet username" required>
      </div>

      <div class="vt-field">
        <label>Previous Casino <i>*</i></label>
        <input name="prevCasino" type="text" autocomplete="off" placeholder="Stake, BetFury, Duelbits…" required>
      </div>

      <div class="vt-drop-wrap">
        <label>Roobet Account &amp; Code Proof <i>*</i></label>
        <div class="vt-drop" data-vt-drop="proof" tabindex="0" role="button">
          <input type="file" accept="image/*" multiple hidden>
          <b>Drop screenshots or click to upload</b>
          <span>Your Roobet username + the DAILY or ELITE code on your account</span>
        </div>
        <div class="vt-thumbs" data-vt-thumbs="proof"></div>
      </div>

      <div class="vt-drop-wrap">
        <label>Previous Casino Stats <i>*</i></label>
        <div class="vt-drop" data-vt-drop="stats" tabindex="0" role="button">
          <input type="file" accept="image/*" multiple hidden>
          <b>Drop screenshots or click to upload</b>
          <span>Lifetime wager and 30-day stats from your old account</span>
        </div>
        <div class="vt-thumbs" data-vt-thumbs="stats"></div>
      </div>

      <div class="vt-row">
        <div class="vt-field">
          <label>Discord</label>
          <input name="discord" type="text" autocomplete="off" placeholder="username">
        </div>
        <div class="vt-field">
          <label>Telegram</label>
          <input name="telegram" type="text" autocomplete="off" placeholder="@username">
        </div>
      </div>
      <p class="vt-hint">One of the two is enough — it's how we reach you.</p>

      <div class="vt-field">
        <label>Anything Else?</label>
        <textarea name="notes" rows="2" placeholder="Optional — VIP level, rakeback rate, anything useful"></textarea>
      </div>

      <input type="text" name="website" tabindex="-1" autocomplete="off" class="vt-hp" aria-hidden="true">

      <p class="vt-err" id="vt-err" hidden></p>
      <button class="btn btn-gold btn-lg vt-submit" type="submit" id="vt-submit">Submit Transfer Request</button>
      <p class="vt-fine">By submitting you confirm the screenshots are from your own accounts. We only use them to verify your transfer.</p>
    </form>

    <div class="vt-done" id="vt-done" hidden>
      <div class="vt-tick">✓</div>
      <h3>Request Received</h3>
      <p>Your reference is <b id="vt-ref"></b>. The VIP team reviews transfers daily — we'll reach out on Discord or Telegram once Roobet has matched your status.</p>
      <div class="hero-cta" style="justify-content:center;margin-top:6px">
        <a class="btn btn-gold" href="{TELEGRAM}" target="_blank" rel="noopener">Message the VIP Team</a>
        <a class="btn btn-ghost" href="{DISCORD}" target="_blank" rel="noopener">Open a Discord Ticket</a>
      </div>
    </div>
  </div>
</div>

<section><div class="wrap"><div class="cta-banner rv">
  <span class="coins" style="top:14%;left:8%">🪙</span><span class="coins" style="bottom:18%;right:10%;animation-delay:-2s">💰</span>
  <h2>Your Status Travels With You</h2>
  <p class="lead">Transfer your VIP level and every reward on this site unlocks with it. Two screenshots is all we need.</p>
  <div class="hero-cta" style="justify-content:center">
    <button class="btn btn-gold btn-lg pulse" type="button" data-vt-open>Start My Transfer {ARR}</button>
    <a class="btn btn-ghost btn-lg" href="{DAILY}" rel="nofollow sponsored" target="_blank">Or join Roobet with DAILY</a>
  </div>
  <p style="margin-top:22px;color:var(--muted)"><a href="{TELEGRAM}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">VIP Team on Telegram</a> &nbsp;·&nbsp; <a href="{DISCORD}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">Open a Discord Ticket</a></p>
</div></div></section>
""")

# ================= ELITE POINTS =================
SHOP = [
    ("$10 Free Balance", "$10", "$5,000", "6,000", "$10 will be credited to your Roobet account."),
    ("$20 Free Balance", "$20", "$7,000", "11,000", "$20 CAD will be credited to your Roobet account."),
    ("$50 Free Balance", "$50", "$10,000", "28,000", "$50 will be credited to your Roobet account."),
    ("$100 Free Balance", "$100", "$15,000", "55,000", "$100 will be credited to your Roobet account."),
    ("$250 Free Balance", "$250", "$20,000", "140,000", "$250 will be credited to your Roobet account."),
    ("$500 Free Balance", "$500", "$50,000", "275,000", "$500 will be credited to your Roobet account."),
    ("$100 Bonus Buy", "$100", "$15,000", "60,000", "$100 Bonus Buy — keep 100% of the return."),
    ("$300 Bonus Buy", "$300", "$30,000", "180,000", "$300 Bonus Buy — keep 100% of the return."),
    ("$500 Bonus Buy", "$500", "$50,000", "300,000", "$500 Bonus Buy — keep 100% of the return."),
    ("$1000 Bonus Buy", "$1,000", "$80,000", "600,000", "$1,000 Bonus Buy — keep 100% of the return."),
]
shop_html = "".join(f"""<div class="flip rv d{i%3+1}"><div class="flip-inner">
<div class="face front"><p class="amount" style="margin:0">{amt}</p><h3 style="font-size:1.05rem">{name}</h3><p style="color:var(--muted);font-size:.88rem">{wag} wagered<br>{pts} points</p><a class="pill claim" href="{SLOTS_HOME}" target="_blank" rel="noopener">Claim</a><span style="font-size:.74rem;color:var(--muted)">Tap card for requirements</span></div>
<div class="face back"><h3 style="font-size:.95rem;color:var(--gold)">Claim Requirements</h3><p style="color:var(--muted);font-size:.83rem">{req} This offer is exclusively available to code ELITE &amp; DAILY affiliates.</p><p style="font-size:.85rem">Minimum Wagered: <b style="color:var(--gold)">{wag}</b></p><p style="font-size:.85rem">Points Required: <b style="color:var(--gold)">{pts} points</b></p><a class="pill claim" href="{SLOTS_HOME}" target="_blank" rel="noopener">Claim</a></div>
</div></div>""" for i, (name, amt, wag, pts, req) in enumerate(SHOP))

PAGES["elite-points.html"] = dict(
    title="ELITE Points — Earn & Redeem for Real Prizes",
    desc="Earn ELITE Points by watching DailyGambling on Kick, wagering under code ELITE or DAILY on Roobet, placing on the leaderboard and staying active on Slotessentials. Redeem for real prizes.",
    kw="elite points, slotessentials points, roobet points, redeem points prizes, dailygambling kick",
    body=f"""
<section class="page-hero"><div class="wrap">
  {crumb("ELITE Points")}
  <span class="eyebrow rv">⭐ Loyalty That Pays</span>
  <h1 class="rv d1">Earn <span class="grad">ELITE Points</span>.<br>Redeem Real Prizes.</h1>
  <p class="lead rv d2">Every stream you watch, every wager you place, every leaderboard finish — it all earns ELITE Points via Slotessentials, redeemable for real prizes.</p>
  <div class="hero-cta rv d3" style="justify-content:center">
    <a class="btn btn-gold btn-lg pulse" href="{ELITE}" rel="nofollow sponsored" target="_blank">Start Earning {ARR}</a>
    <a class="btn btn-ghost btn-lg" href="{KICK}" target="_blank" rel="noopener">Watch DailyGambling Live</a>
  </div>
</div></section>

<section style="padding-top:10px"><div class="wrap">
<div id="point-shop">
  <div class="center rv"><span class="eyebrow">🛍️ ELITE Point Shop</span><h2>Redeem Your Points</h2><p class="lead">Free balance and bonus buys — tap any card to see its claim requirements.</p></div>
  <div class="shop" style="margin-top:36px">{shop_html}</div>
</div>

<div style="margin-top:70px" id="how-to-earn">
  <div class="center rv"><span class="eyebrow">⭐ Four Ways In</span><h2>How To Earn</h2><p class="lead">Every one of these adds ELITE Points to your balance — stack them all.</p></div>
  <div class="cards c4" style="margin-top:36px">
    <div class="card rv"><div class="glow"></div><div class="ic">📺</div><h3>Watch Streams</h3><p>Earn points live during <a href="{KICK}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">Kick.com/DailyGambling</a> streams — activity is all it takes.</p></div>
    <div class="card rv d1"><div class="glow"></div><div class="ic">🎲</div><h3>Wager on Roobet</h3><p>Active wagering under code ELITE or DAILY earns points automatically.</p></div>
    <div class="card rv d2"><div class="glow"></div><div class="ic">🏆</div><h3>Place on the Leaderboard</h3><p>Leaderboard finishes come with point bonuses on top of cash prizes.</p></div>
    <div class="card rv d3"><div class="glow"></div><div class="ic">💬</div><h3>Stay Active</h3><p>Activity across Slotessentials keeps the points flowing.</p></div>
  </div>
</div>

<div style="margin-top:70px">
  <div class="center rv"><span class="eyebrow">⚡ More Ways to Earn</span><h2>Stack Points Every Day</h2></div>
  <div class="cards c2" style="margin-top:36px">
    <div class="card rv"><div class="glow"></div><div class="ic">📦</div><h3>Daily Case</h3><p>Log into your Slotessentials account and open the Daily Case at the top of the main menu every day. Rewards increase with your level — higher levels earn more points daily.</p></div>
    <div class="card rv d1"><div class="glow"></div><div class="ic">📺</div><h3>Kick Stream — 50 Points / 15 Min</h3><p>Watch <a href="{KICK}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">DailyGambling live on Kick</a> every day — every 15 minutes of activity earns you 50 points.</p></div>
    <div class="card rv d2"><div class="glow"></div><div class="ic">🏆</div><h3>Top 100 Leaderboard</h3><p>Place in the top 100 of the <a href="/leaderboard" style="color:var(--gold);font-weight:700">monthly wager leaderboard</a> each month to earn points.</p></div>
    <div class="card rv d3"><div class="glow"></div><div class="ic">📸</div><h3>Record Win Submissions</h3><p>Submit your record wins on Slotessentials for points. One record win entry per day counts toward your balance.</p></div>
  </div>
</div>

<div style="margin-top:70px">
  <div class="center rv"><span class="eyebrow">📋 How to Claim</span><h2>Claiming Is Simple</h2></div>
  <div class="steps" style="margin-top:36px">
    <div class="step rv"><h3>Press Claim</h3><p>Find the item you want in the shop and press Claim, then fill in the required information.</p></div>
    <div class="step rv d1"><h3>Open a Discord Ticket</h3><p>You'll be prompted to join the <a href="{DISCORD}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:600">DailyGambling Discord</a> and open a ticket.</p></div>
    <div class="step rv d2"><h3>Points Deducted</h3><p>Your ELITE Points are automatically deducted from your account.</p></div>
    <div class="step rv d3"><h3>Protected Refunds</h3><p>If the wager requirement isn't met or any issue arises, your points are automatically returned.</p></div>
  </div>
</div>

<div class="cta-banner rv" style="margin-top:70px;text-align:left">
  <h2 style="text-align:center">Point Shop Requirements</h2>
  <ul style="max-width:720px;margin:20px auto 0;color:var(--muted);line-height:2;padding-left:20px">
    <li>You must open a ticket in <a href="{DISCORD}" target="_blank" rel="noopener" style="color:var(--gold)">our Discord</a> to claim prizes.</li>
    <li>All redemptions are location specific and have a minimum wager requirement in USD on Roobet — read the disclaimer and terms &amp; conditions upon redemption.</li>
    <li>Redemptions that do not meet the wager requirement will be rejected and points refunded.</li>
    <li>No transfer of points among users.</li>
  </ul>
</div>

<div class="cta-banner rv" style="margin-top:26px">
  <h2>Bonus: +20% Rakeboost</h2>
  <p class="lead">Redeeming an affiliate code triggers a <b style="color:var(--gold)">+20% rakeboost for 72 hours</b> — the biggest boost in the game. Pair it with your points grind.</p>
  <div class="hero-cta" style="justify-content:center"><a class="btn btn-gold btn-lg" href="{DAILY}" rel="nofollow sponsored" target="_blank">Redeem Code DAILY {ARR}</a></div>
</div>
</div></section>
""")

# ================= SLOT CHALLENGES =================
PAGES["slot-challenges.html"] = dict(
    title="Roobet Slot Challenges — Extra Prizes While You Play",
    desc="Complete Roobet slot challenges while you play and claim extra prizes on top of your regular rewards. Active challenges for players under code ELITE or DAILY.",
    kw="roobet slot challenges, casino challenges, slot challenge prizes, roobet rewards",
    body=f"""
<section class="page-hero"><div class="wrap">
  {crumb("Slot Challenges")}
  <span class="eyebrow rv">🎮 Play With a Mission</span>
  <h1 class="rv d1"><span class="grad">Slot Challenges</span> — Extra Prizes While You Play</h1>
  <p class="lead rv d2">Hit a target multiplier, bonus-hunt a specific slot, land a feature — complete challenges and claim prizes on top of everything else you're earning.</p>
  <div class="hero-cta rv d3" style="justify-content:center"><a class="btn btn-gold btn-lg pulse" href="{ELITE}" rel="nofollow sponsored" target="_blank">Join the Challenges {ARR}</a></div>
</div></section>

<section style="padding-top:10px"><div class="wrap"><div class="cards c3">
  <div class="card rv"><div class="glow"></div><div class="ic">✖️</div><h3>Multiplier Hunts</h3><p>Hit a target multiplier on a featured slot and claim the challenge prize.</p></div>
  <div class="card rv d1"><div class="glow"></div><div class="ic">🎰</div><h3>Featured Slots</h3><p>New challenge slots rotate regularly — fresh targets, fresh prizes.</p></div>
  <div class="card rv d2"><div class="glow"></div><div class="ic">🥇</div><h3>First to Finish</h3><p>Some challenges pay the first player to hit the target — speed matters.</p></div>
</div>
<p class="rv center" style="margin-top:34px;color:var(--muted)">Active challenges are posted in the Slotessentials community and announced live on <a href="{KICK}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">DailyGambling</a> streams.</p>
</div></section>

{cta_banner("A New Challenge Is Always Live","Play with a mission — and get paid extra for it. Join with ELITE or DAILY.")}
""")

# ================= GIVEAWAYS =================
PAGES["giveaways.html"] = dict(
    title="Community Raffle — Free to Enter for Active Players",
    desc="Our Community Raffle is free to enter for active players. Sign in with Kick, enter in one click, and winners are drawn live on stream. Plus giveaways and drops for players under code DAILY or ELITE.",
    kw="community raffle, casino raffle, roobet giveaway, slotessentials giveaway, kick raffle",
    body=f"""
<section class="page-hero"><div class="wrap">
  {crumb(RAFFLE["name"])}
  <span class="eyebrow rv">🎁 Earned by Active Players</span>
  <h1 class="rv d1"><span class="grad">{RAFFLE["name"]}</span></h1>
  <p class="lead rv d2">{RAFFLE["blurb"]}</p>
  <div class="hero-cta rv d3" style="justify-content:center">
    <a class="btn btn-gold btn-lg pulse" href="#raffle">{"Enter the Raffle" if RAFFLE["live"] else "See the raffle status"} {ARR}</a>
    <a class="btn btn-ghost btn-lg" href="{KICK}" target="_blank" rel="noopener">Watch the Draw on Kick</a>
  </div>
</div></section>

<section class="bn-wrap" id="raffle"><div class="wrap">
  <div class="bn has-right rv" data-c="pink" id="raffle-widget">
    <div class="bn-left">
      <span class="bn-eyebrow">{icon('gift', 14)}Live Raffle</span>
      <h2 class="bn-title" id="rf-title">Checking for a live raffle&hellip;</h2>
      <p class="bn-text" id="rf-info">One moment.</p>
      <div class="bn-btns" id="rf-actions"></div>
      <p class="bn-note" id="rf-meta"></p>
    </div>
    <div class="bn-right">
      <div class="bn-art" aria-hidden="true">
        <img class="a-main" src="/assets/fox-vip.png" alt="" width="458" height="700" loading="lazy">
        <img class="a-left" src="/assets/roobet-chip-256.webp" alt="" width="256" height="256" loading="lazy" decoding="async">
      </div>
      <div class="bn-stat">
        <div class="bs-top"><span class="bs-label">Entry cost</span><span class="bs-badge">&#10003; Kick verified</span></div>
        <p class="bs-value">Free</p>
        <div class="bs-rows">
          <span><i>&#127903;</i>One entry per account</span>
          <span><i>&#128250;</i>Drawn live on stream</span>
          <span><i>&#9889;</i>Active players only</span>
        </div>
      </div>
    </div>
  </div>
</div></section>

<section style="padding-top:0"><div class="wrap"><div class="cards c3">
  <div class="card rv"><div class="glow"></div><div class="ic">📺</div><h3>Live Stream Giveaways</h3><p>Drops happen live on <a href="{KICK}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">Kick.com/DailyGambling</a> — show up, enter, win.</p></div>
  <div class="card rv d1"><div class="glow"></div><div class="ic">💬</div><h3>Community Drops</h3><p>Extra giveaways across the Slotessentials community all month long — <a href="{DISCORD}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">join the Discord</a> so you never miss one.</p></div>
  <div class="card rv d2"><div class="glow"></div><div class="ic">🚀</div><h3>Bigger for Members</h3><p>Players under code ELITE or DAILY get access to boosted, members-only giveaways.</p></div>
</div></div></section>

{cta_banner("Show Up. Stay Active. Get Paid.","The raffle and every drop are earned by the players who are present — be active and you're in.")}
""")

# ================= ROOBET REWARDS (native) =================
boosts = [
    ("On Signup", "+10%", "24 hours", "Welcome boost the moment you join"),
    ("On Rank Up", "+10%", "60 minutes", "Every level-up triggers a boost"),
    ("Daily Claim", "+10%", "60 minutes", "Claim your daily bonus, get boosted"),
    ("Weekly Claim", "+10%", "60 minutes", "Weekly bonus claim boost"),
    ("Monthly Claim", "+10%", "60 minutes", "Monthly bonus claim boost"),
    ("Vault Calendar", "+15%", "60 minutes", "Vault calendar claims boost harder"),
    ("Affiliate Code Redemption", "+20%", "72 hours", "The biggest boost — redeem code ELITE or DAILY"),
]
boost_rows = "".join(f'<tr><td>{n}</td><td class="gold-td">{b}</td><td>{d}</td><td style="color:var(--muted)">{note}</td></tr>' for n, b, d, note in boosts)
PAGES["roobet-rewards.html"] = dict(
    title="Roobet Rewards Explained — Rakeback, Vault & Bonuses",
    desc="The complete guide to Roobet rewards: instant rakeback every 30 minutes, daily, weekly and monthly bonuses, the Vault system, level-up bonuses and rakeboosts up to +20%.",
    kw="roobet rewards, roobet rakeback, roobet vault, roobet daily bonus, roobet weekly bonus, roobet monthly bonus, rakeboost",
    schema={"@context":"https://schema.org","@type":"Article","headline":"Roobet Rewards Explained — Rakeback, Vault & Bonuses","datePublished":"2026-07-21","dateModified":"2026-11-12","image":SITE + "/assets/og-image.png","author":{"@type":"Organization","name":"RoobetHub"},"publisher":{"@type":"Organization","name":"RoobetHub"}},
    body=f"""
<section class="page-hero"><div class="wrap">
  {crumb("Roobet Rewards")}
  <span class="eyebrow rv">💰 The Complete Guide</span>
  <h1 class="rv d1">Roobet Rewards, <span class="grad">Fully Explained</span></h1>
  <p class="lead rv d2">Roobet is giving out more money than ever. As long as you're active, you'll have something to claim <b style="color:var(--gold)">every 30 minutes</b>. Here's exactly how every piece works.</p>
  <div class="hero-cta rv d3" style="justify-content:center"><a class="btn btn-gold btn-lg pulse" href="{ELITE}" rel="nofollow sponsored" target="_blank">Unlock All Rewards {ARR}</a></div>
</div></section>

<section style="padding-top:10px"><div class="wrap"><div class="cards c2">
  <div class="card rv"><div class="glow"></div><div class="ic">⚡</div><h3>Instant Rakeback — Every 30 Minutes</h3><p>A percentage of your wagered amount, claimable every 30 minutes — and it <b style="color:var(--text)">never expires</b>. Part lands instantly in your balance; part flows into your Vault for your 3 daily vault claims.</p></div>
  <div class="card rv d1"><div class="glow"></div><div class="ic">🌅</div><h3>Daily Bonus — Midnight UTC</h3><p>Accumulates for up to 72 hours, claimable every 24 hours at midnight UTC. A level-based percentage hits your balance instantly; the rest fills your 7-day vault calendar.</p></div>
  <div class="card rv d2"><div class="glow"></div><div class="ic">📅</div><h3>Weekly Bonus — Saturdays</h3><p>Released every Saturday at 7 PM EST / midnight UTC. Instant percentage to balance based on your level, plus a 14-day vault calendar allocation.</p></div>
  <div class="card rv d3"><div class="glow"></div><div class="ic">🗓️</div><h3>Monthly Bonus — The 1st</h3><p>Drops the 1st of every month at midnight UTC. Instant balance boost by level, plus a 14-day vault calendar allocation. Countdown: <b style="color:var(--gold);font-variant-numeric:tabular-nums" data-deadline="monthly">—</b></p></div>
</div>

<div class="cta-banner rv" style="margin-top:26px">
  <h2>🔐 The Vault — 3 Claims Per Day</h2>
  <p class="lead">The Vault unlocks every 8 hours starting 12:00 AM UTC — three claims a day, and it can't be claimed all at once. Rewards expire 24 hours after collection unlocks, so claim on schedule. Miss a window before your next reward lands and it's gone.</p>
</div>

<h2 class="rv" style="margin-top:60px">Rakeboosts — Stack the Multiplier</h2>
<p class="lead rv" style="margin-bottom:24px">Rakeboosts supercharge your Instant Rakeback claim. They don't stack or queue — you always run on the single highest active boost.</p>
<div class="tbl-wrap rv"><table class="tbl">
<thead><tr><th>Trigger</th><th>Boost</th><th>Duration</th><th>Note</th></tr></thead>
<tbody>{boost_rows}</tbody>
</table></div>

<div class="cards c2" style="margin-top:40px">
  <div class="card rv"><div class="glow"></div><div class="ic">📈</div><h3>Level-Up Bonuses</h3><p>Wagering levels up your account, and every level-up pays a bonus — the higher the level, the bigger the bonus. <a href="/vip-transfer" style="color:var(--gold);font-weight:700">Transfer your VIP status</a> to start high.</p></div>
  <div class="card rv d1"><div class="glow"></div><div class="ic">⏰</div><h3>Claim on Time</h3><p>Unclaimed rewards expire when your next reward becomes available. Active players who claim on schedule extract every dollar the system offers.</p></div>
</div>

<div class="card rv" style="margin-top:34px">
  <span class="eyebrow">Source &amp; verification</span>
  <h2 style="margin-top:10px">Checked Against Roobet's Current Rewards Rules</h2>
  <p style="color:var(--muted);margin-top:10px">The timings, Vault rules and Rakeboost triggers on this page were reviewed on 12 November 2026 against Roobet's official <a href="{ROOBET_REWARDS_SOURCE}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">Rewards Explained</a> documentation. Roobet states that active Rakeboosts do not stack or queue: if more than one is running, only the highest percentage applies. Reward amounts can vary by account activity, game category and performance.</p>
  <p style="color:var(--muted);margin-top:10px">Our $50,000 leaderboard, wager milestones, merch and community rewards are separate RoobetHub programs. Their current rules and live status are published on their own pages and in our <a href="/transparency" style="color:var(--gold);font-weight:700">transparency report</a>. Our <a href="/roobet-rewards-vs-rakeback-vip" style="color:var(--gold);font-weight:700">rewards vs rakeback vs VIP comparison</a> maps which team operates and claims each layer.</p>
</div>
</div></section>

{cta_banner("Every 30 Minutes, Something to Claim","Join with code ELITE or DAILY — the +20% code-redemption rakeboost alone runs for 72 hours.")}
""")

# ================= MERCH SHIRT PAGES =================
# Gallery: the base image, plus any extra shots you drop into assets/ named
#   <slug>-2.png, <slug>-3.png, …   (jpg / webp work too)
# They appear in the thumbnail strip automatically — no code change needed.
ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

def merch_gallery(slug, img):
    shots = [img]
    try:
        for f in sorted(os.listdir(ASSET_DIR)):
            if re.match(rf"^{re.escape(slug)}-\d+\.(png|jpe?g|webp)$", f, re.I):
                shots.append(f)
    except OSError:
        pass
    return shots

MERCH_SIZES = ["XXS", "XS", "S", "M", "L", "XL", "2XL", "3XL", "4XL", "5XL"]
MERCH_COLORWAYS = [("Black", "#1b1b1f"), ("Sand", "#d9cfba"), ("White", "#f2f2f2")]

MERCH_TRUST = [
    ("&#128666;", "Free Shipping", "On every Elite drop, worldwide"),
    ("&#128081;", "Max Win Merch Club", "Members-only exclusive designs"),
    ("&#11088;", "Verified Drops", "100% authentic, never resold"),
]
merch_trust_html = "".join(
    f'<div class="pd-trust-i"><i>{e}</i><b>{t}</b><span>{d}</span></div>'
    for e, t, d in MERCH_TRUST)

MERCH_STEPS = [
    ("Hit a Max Win", "Land a max win on the slot while playing on Roobet under code "
                      "<b>DAILY</b> or <b>ELITE</b>."),
    ("Screenshot It", "Capture the win screen showing the multiplier and your username &mdash; "
                      "that is your proof."),
    ("Submit the Claim", "Send it through the claim form with your size and colorway. "
                         "The VIP team verifies and ships it free."),
]
merch_steps_html = "".join(
    f'<div class="pd-step"><span class="ps-n">0{i+1}</span><b>{t}</b><p>{d}</p></div>'
    for i, (t, d) in enumerate(MERCH_STEPS))

# claim modal — one per merch page, prefilled from the pickers on that page
merch_modal = f"""
<div class="vt-back" id="mc-modal" hidden>
  <div class="vt-card" role="dialog" aria-modal="true" aria-labelledby="mc-title">
    <button class="vt-x" type="button" data-mc-close aria-label="Close">&times;</button>
    <h2 id="mc-title">Claim Your Max Win Merch</h2>
    <p class="vt-sub">Send the proof and we'll ship it free. Your Roobet account must be registered
      under code <b>DAILY</b> or <b>ELITE</b>.</p>

    <form id="mc-form" novalidate>
      <div class="mc-pick">
        <span><i>Shirt</i><b id="mc-shirt">&mdash;</b></span>
        <span><i>Size</i><b id="mc-size">&mdash;</b></span>
        <span><i>Colorway</i><b id="mc-color">&mdash;</b></span>
      </div>

      <div class="vt-field">
        <label>Roobet Username <i>*</i></label>
        <input name="roobet" type="text" autocomplete="off" placeholder="Your Roobet username" required>
      </div>

      <div class="vt-drop-wrap">
        <label>Max Win Screenshot <i>*</i></label>
        <div class="vt-drop" data-mc-drop tabindex="0" role="button">
          <input type="file" accept="image/*" multiple hidden>
          <b>Drop your win screenshot or click to upload</b>
          <span>Must clearly show the max win multiplier and your Roobet username</span>
        </div>
        <div class="vt-thumbs" data-mc-thumbs></div>
      </div>

      <div class="vt-row">
        <div class="vt-field">
          <label>Discord</label>
          <input name="discord" type="text" autocomplete="off" placeholder="username">
        </div>
        <div class="vt-field">
          <label>Telegram</label>
          <input name="telegram" type="text" autocomplete="off" placeholder="@username">
        </div>
      </div>
      <p class="vt-hint">One of the two is enough &mdash; it's how we arrange shipping.</p>

      <div class="vt-field">
        <label>Shipping Notes</label>
        <textarea name="notes" rows="2" placeholder="Optional &mdash; country, anything we should know"></textarea>
      </div>

      <input type="text" name="website" tabindex="-1" autocomplete="off" class="vt-hp" aria-hidden="true">

      <p class="vt-err" id="mc-err" hidden></p>
      <button class="btn btn-gold btn-lg vt-submit" type="submit" id="mc-submit">Submit Claim</button>
      <p class="vt-fine">Shipping address is collected privately once your win is verified.</p>
    </form>

    <div class="vt-done" id="mc-done" hidden>
      <div class="vt-tick">&#10003;</div>
      <h3>Claim Received</h3>
      <p>Your reference is <b id="mc-ref"></b>. The VIP team verifies max wins daily &mdash; we'll reach
        out on Discord or Telegram to confirm your shirt and shipping details.</p>
      <div class="hero-cta" style="justify-content:center;margin-top:6px">
        <a class="btn btn-ghost" href="/max-win-merch">Browse all designs</a>
      </div>
    </div>
  </div>
</div>"""

for slug, name, prov, img in MERCH:
    PAGES[f"{slug}-max-win-shirt.html"] = dict(
        # kept under ~60 chars; the two longest slot names get the shorter form
        title=(f"{name} Max Win Shirt — Free Roobet Merch"
               if len(name) > 13 else
               f"{name} Max Win Shirt — Free Roobet Merch | Code DAILY"),
        desc=f"Hit a max win on {name} by {prov} while playing on Roobet under code DAILY or ELITE and get this exclusive {name} Max Win shirt shipped to you free. One of {MERCH_LIVE} designs live now.",
        kw=f"{name.lower()} max win shirt, {name.lower()} max win, {prov.lower()} max win merch, roobet max win merch, free casino merch",
        # Earned rewards are not sale products; retain WebPage, breadcrumbs and FAQ schema.
        body=(lambda shots: f"""
<section class="page-hero" style="padding-bottom:12px"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / <a href="/max-win-merch">Max Win Merch</a> / {name}</p>
</div></section>

<section style="padding-top:0"><div class="wrap">
  <div class="pd">
    <div class="pd-gallery rv" data-gallery>
      <div class="pg-main">
        <img class="pg-img" src="assets/{shots[0]}" alt="{name} Max Win Shirt &mdash; exclusive {prov} merch">
        <button class="pg-nav pg-prev" type="button" aria-label="Previous image">&#8249;</button>
        <button class="pg-nav pg-next" type="button" aria-label="Next image">&#8250;</button>
        <button class="pg-zoom" type="button" aria-label="View full size">&#10530;</button>
      </div>
      <div class="pg-thumbs">{"".join(
        f'<button class="pg-thumb{" is-on" if k == 0 else ""}" type="button" data-src="assets/{s}" aria-label="View image {k+1}"><img src="assets/{s}" alt="" loading="lazy"></button>'
        for k, s in enumerate(shots))}</div>
    </div>

    <div class="pd-info rv d1">
      <span class="pd-prov">&#128085; {prov}</span>
      <h1>{name} <span class="grad">&mdash; Elite Max Win Merch</span></h1>
      <p class="pd-desc">Hit a Max Win on <b>{name}</b> while playing on Roobet under code
        <b class="g">DAILY</b> or <b class="g">ELITE</b> and unlock this shirt from the Elite Max Win Merch
        collection. You can't buy it &mdash; every drop is earned, verified and shipped free.</p>

      <div class="pd-opt">
        <span class="pd-lbl">Colorways available</span>
        <div class="pd-sw" data-colorways>{"".join(
          f'<button class="pd-swatch{" is-on" if k == 0 else ""}" type="button" data-name="{cn}" style="--sw:{hexv}" aria-label="{cn}"><i></i></button>'
          for k, (cn, hexv) in enumerate(MERCH_COLORWAYS))}</div>
        <span class="pd-chosen" data-color-out>{MERCH_COLORWAYS[0][0]}</span>
      </div>

      <div class="pd-opt">
        <span class="pd-lbl">Select your size</span>
        <div class="pd-sizes" data-sizes>{"".join(
          f'<button class="pd-size{" is-on" if s == "L" else ""}" type="button">{s}</button>'
          for s in MERCH_SIZES)}</div>
      </div>

      <button class="btn btn-gold pd-claim" type="button" data-mc-open
              data-shirt="{name} Max Win Shirt">Claim Max Win Merch</button>

      <div class="pd-trust">{merch_trust_html}</div>
    </div>
  </div>

  <div class="pd-how rv">
    <h2>How to Claim</h2>
    <div class="pd-steps">{merch_steps_html}</div>
  </div>

  <div class="pd-more rv">
    <a class="btn btn-gold btn-lg pulse" href="{DAILY}" rel="nofollow sponsored" target="_blank">Play {name} on Roobet {ARR}</a>
    <a class="btn btn-ghost btn-lg" href="/max-win-merch">All {MERCH_LIVE} Designs</a>
  </div>
</div></section>
{merch_modal}
""")(merch_gallery(slug, img)))

# ================= CONTACT =================
DISCORD_GAMBA = "https://discord.gg/dailygamba"

PAGES["exclusive-promotions.html"] = dict(
    title="Roobet Promotions: Current Offers, Eligibility & Past Events",
    desc="Check current RoobetHub community promotions, code eligibility, offer dates and claim steps. Archived offers are closed and are not available to new entrants.",
    kw="roobet promotions, exclusive roobet promo, roobet wager race, roobet cash drop, code daily promotion",
    body=f"""
<div class="promo-page">
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / Exclusive Promotions</p>
  <span class="eyebrow rv">Community promotions · Updated 25 November 2026</span>
  <h1 class="rv d1"><span class="grad">Roobet Promotions</span>: Current Offers &amp; Rules</h1>
  <p class="lead rv d2">Short-run promos on top of everything else we give away &mdash; wager races, raw cash drops and bonus buys, only for players under code <b style="color:var(--text)">DAILY</b> or <b style="color:var(--text)">ELITE</b>.</p>
</div></section>

<section><div class="wrap">
  <div class="center rv promo-head"><span class="eyebrow">Current Status</span><h2>Active Promotions</h2></div>
</div></section>
{active_block}
<section><div class="wrap" style="max-width:880px">
  <h2>Before You Enter a Promotion</h2>
  <p>These are community offers for eligible accounts using the code specified on each promotion. An offer may accept DAILY, ELITE or only one of them. This page is an independent RoobetHub listing, not a complete list of Roobet's own promotions.</p>
  <ol style="color:var(--muted);line-height:1.9;padding-left:24px">
    <li><b>Check the status and dates.</b> Only an active offer's published window applies. Do not use an archived reward amount or an old social post as evidence that an offer is open.</li>
    <li><b>Confirm the eligible code.</b> Check your account attribution and the offer's terms before participating. If you are unsure, ask the community team before depositing.</li>
    <li><b>Read how qualification is measured.</b> Check whether the reward depends on qualifying wagering, a ranking or another condition. Do not assume thresholds or rewards carry between promotions.</li>
    <li><b>Check the claim method and deadline.</b> Use the instructions attached to that specific offer. If either is missing, contact the team through the linked community channels before taking part.</li>
    <li><b>Keep the relevant details.</b> Retain the offer name, dates and account username for a claim query. Never send passwords, two-factor codes or identity documents to community chat.</li>
  </ol>
  <p>No reward is guaranteed merely by registering or depositing. Do not increase your gambling spend to reach an offer threshold.</p>
  <h2>Community Offers and Roobet Account Rules</h2>
  <p>Community promotion eligibility is separate from <a href="/roobet-restricted-countries">regional availability</a>, <a href="/how-to-kyc-on-roobet">identity verification</a> and <a href="/roobet-wagering-requirements">account wagering requirements</a>. A successful claim does not override those requirements or guarantee a withdrawal.</p>
  <p>For ongoing benefits rather than temporary offers, see the <a href="/roobet-rewards-vs-rakeback-vip">community rewards, rakeback and VIP comparison</a>. Questions about a listed offer can go to the <a href="{TELEGRAM}" target="_blank" rel="noopener">community VIP team</a>; account verification and payment restrictions must be resolved with official Roobet support.</p>
</div></section>

<section><div class="wrap">
  <div class="center rv promo-head"><span class="eyebrow">The Archive</span><h2>Past Promotions</h2><p class="lead">Closed community promotions retained for reference. Archived amounts describe those past events, not an offer available today.</p></div>
  <div class="promo-grid" data-promo-slot="past">{past_html}</div>
</div></section>
</div>

""")

# ================= TRANSPARENCY REPORT =================
# Proof of payment. Community wager totals and player counts are deliberately NOT
# published — they hand competitors the size of our affiliate deal. Everything
# shown here is either a fixed commitment or something already paid out.
#   given_away        : headline all-time figure
#   milestones_monthly: set once you have the number, e.g. "$8,400" ("" hides the tile)
payout_ledger = "".join(payout_row(p) for p in PAYOUTS)

_tr_milestone_tile = (f"""
    <div class="tr-stat" data-tile="milestones"><span class="trs-l">Milestones paid</span><b class="trs-v">{TRANSPARENCY['milestones_paid']}</b><span class="trs-n">{TRANSPARENCY['milestones_note']}</span></div>"""
    if TRANSPARENCY["milestones_paid"] else f"""
    <div class="tr-stat" data-tile="milestones"><span class="trs-l">Milestone pool</span><b class="trs-v">$11,350</b><span class="trs-n">Guaranteed, claimable every month</span></div>""")

PAGES["transparency.html"] = dict(
    title="Roobet Rewards Transparency: Records & Estimates",
    desc="RoobetHub community reward records, published prize pools and payout estimates. See the last reported tally, estimate method and limits of the figures.",
    kw="roobet rewards transparency, roobet payout proof, roobet rewards paid out, roobet casino rewards proof, roobet affiliate payouts",
    schema={"@context": "https://schema.org", "@type": "Dataset",
            "name": "RoobetHub — Payout and Wager Transparency Report",
            "description": "Community reward records and published prize pools. The headline total is projected from a reported historical tally and monthly average; it is not a live payout ledger.",
            "url": SITE + "/transparency",
            "license": "https://creativecommons.org/licenses/by/4.0/",
            "creator": {"@type": "Organization", "name": "RoobetHub"},
            "isAccessibleForFree": True,
            "keywords": ["Roobet", "casino rewards", "affiliate data", "payouts", "wager leaderboard"]},
    body=f"""
<section class="page-hero"><div class="wrap">
  {crumb("Transparency Report")}
  <span class="eyebrow rv">Community records · Updated 25 November 2026</span>
  <h1 class="rv d1">Roobet Rewards <span class="grad">Transparency Report</span></h1>
  <p class="lead rv d2">This page separates reported reward records, published prize pools and estimates. The headline counter is projected from a historical tally and an average monthly rate; it is not a live total of confirmed payments. Community wager totals are not published here.</p>
</div></section>

<section style="padding-top:6px"><div class="wrap">
  <div class="tr-hero rv">
    <span class="trh-l">Estimated community rewards total</span>
    <b class="trh-v" id="tr-given" data-roll data-base="{TRANSPARENCY['given_away_base']}" data-rate="{TRANSPARENCY['given_away_rate']}" data-since="{TRANSPARENCY['given_away_since']}">{TRANSPARENCY['given_away']}</b>
    <span class="trh-n">Last reported tally: {TRANSPARENCY['given_away']} on {TRANSPARENCY['given_away_since_label']}. Growth since then is estimated, not confirmed payout data.</span>
  </div>
  <div class="tr-grid rv" id="tr-stats">
    <div class="tr-stat"><span class="trs-l">Leaderboard pool</span><b class="trs-v">$50,000</b><span class="trs-n">Paid every period, fixed commitment</span></div>{_tr_milestone_tile}
    <div class="tr-stat"><span class="trs-l">Merch shipped</span><b class="trs-v" id="tr-merch" data-base="{TRANSPARENCY['merch_baseline']}">{TRANSPARENCY['merch_baseline']}</b><span class="trs-n">Verified max wins, shipped free</span></div>
  </div>
  <p class="tr-updated rv" id="tr-updated">Loading shipped-claim count&hellip;</p>
</div></section>

<section style="padding-top:20px"><div class="wrap">
  <div class="center rv promo-head">
    <span class="eyebrow">&#10003; The Ledger</span>
    <h2>Published Payout Records</h2>
    <p class="lead">Selected community payout records, newest first. This list is not a complete ledger reconciling the estimated headline total. Usernames are masked.</p>
  </div>
  <div class="pay-list rv">{payout_ledger}</div>
</div></section>

<section style="padding-top:26px"><div class="wrap">
  <div class="center rv promo-head"><span class="eyebrow">&#128300; Methodology</span><h2>How These Numbers Are Calculated</h2></div>
  <div class="cards c2" style="margin-top:6px">
    <div class="card rv"><div class="glow"></div><div class="ic">&#128176;</div><h3>The headline figure</h3><p>What has gone back to players across every reward program we run since launch &mdash; leaderboard cash, wager milestones, free spins, promo payouts, merch and VIP perks. Last tallied at <b>{TRANSPARENCY['given_away']}</b> on {TRANSPARENCY['given_away_since_label']}. Between tallies the counter rolls forward at our average payout rate of <b>${TRANSPARENCY['given_away_rate']:,}</b> a month, and it is reset to the real total whenever we re-tally.</p></div>
    <div class="card rv d1"><div class="glow"></div><div class="ic">&#127942;</div><h3>Prize pools and milestones</h3><p>The $50,000 leaderboard and $11,350 milestone pools are fixed commitments, not estimates &mdash; the ladder pays 1st through 100th place, and the milestone track pays at every tier reached. Both are published in full on their own pages. The <b>{TRANSPARENCY['milestones_exact']}</b> figure is what players have actually claimed in milestone bonuses over {TRANSPARENCY['milestones_period']}.</p></div>
    <div class="card rv d2"><div class="glow"></div><div class="ic">&#128085;</div><h3>Merch shipped</h3><p>{TRANSPARENCY['merch_baseline']} shirts have gone out to players who hit a max win, counted only once the win was verified against their Roobet account and the shirt actually shipped. Claims submitted through the form on this site are added on top automatically; pending and rejected claims are excluded.</p></div>
    <div class="card rv d3"><div class="glow"></div><div class="ic">&#9888;&#65039;</div><h3>What this does not include</h3><p>Roobet's own rakeback, daily, weekly and monthly bonuses are paid by Roobet directly and are not counted here &mdash; they sit on top. We also don't publish community wager totals or player counts, for competitive reasons.</p></div>
  </div>
  <p class="tr-note rv">The shipped-claim count is fetched separately. Refreshing it does not verify or reconcile the estimated headline total. If a number looks wrong,
    <a href="/contact">tell us</a> &mdash; we would rather correct it than defend it.</p>
</div></section>
""")

PAGES["contact.html"] = dict(
    title="Contact Us — VIP Team on Telegram & Discord",
    desc="Questions about our Roobet rewards? Contact our VIP Team on Telegram or join us on Discord — reward claims, VIP transfers, merch shipping and KYC help, handled personally.",
    kw="contact roobet casino rewards, slotessentials vip team, roobet rewards support, telegram vip, discord",
    schema={"@context": "https://schema.org", "@type": "ContactPage", "name": "Contact RoobetHub", "url": SITE + "/contact"},
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / Contact Us</p>
  <span class="eyebrow rv">💬 We Reply Fast</span>
  <h1 class="rv d1">Questions? <span class="grad">One Message Away.</span></h1>
  <p class="lead rv d2">Have any questions about our rewards? Our VIP team handles every message personally — claims, transfers, merch, KYC, anything.</p>
</div></section>

<section style="padding-top:10px"><div class="wrap">
  <div class="cards c2">
    <div class="card rv center" style="padding:44px 32px"><div class="glow"></div><div class="ic" style="margin:0 auto 18px">✈️</div>
      <h3>VIP Team on Telegram</h3>
      <p style="margin:10px 0 24px">The fastest way to reach us — direct line to the VIP team for rewards, claims and VIP transfers.</p>
      <a class="btn btn-gold btn-lg pulse" href="{TELEGRAM}" target="_blank" rel="noopener">Message on Telegram {ARR}</a>
      <p style="margin-top:14px;color:var(--muted);font-size:.85rem">t.me/casinoperks</p>
    </div>
    <div class="card rv d1 center" style="padding:44px 32px"><div class="glow"></div><div class="ic" style="margin:0 auto 18px">🎮</div>
      <h3>Prefer Discord?</h3>
      <p style="margin:10px 0 24px">Join the community — open a ticket for claims, or just hang out with the players.</p>
      <a class="btn btn-gold btn-lg" href="{DISCORD_GAMBA}" target="_blank" rel="noopener">Join the Discord {ARR}</a>
      <p style="margin-top:14px;color:var(--muted);font-size:.85rem">discord.gg/dailygamba</p>
    </div>
  </div>
  <div class="cards c4" style="margin-top:40px">
    <div class="card rv"><div class="glow"></div><div class="ic">🎁</div><h3>Reward Claims</h3><p>Milestones, giveaways, points — we verify and pay out.</p></div>
    <div class="card rv d1"><div class="glow"></div><div class="ic">💎</div><h3>VIP Transfers</h3><p>Handled personally, start to finish.</p></div>
    <div class="card rv d2"><div class="glow"></div><div class="ic">👕</div><h3>Merch Shipping</h3><p>Max win proof, sizes and delivery.</p></div>
    <div class="card rv d3"><div class="glow"></div><div class="ic">🪪</div><h3>KYC Help</h3><p>Stuck on verification? We deal with it daily.</p></div>
  </div>
  <p class="rv center" style="margin-top:34px;color:var(--muted)">Quick answers might already be in our <a href="/#faq" style="color:var(--gold);font-weight:700">FAQ</a> or the <a href="/blog" style="color:var(--gold);font-weight:700">guides</a>.</p>
</div></section>

{cta_banner("While You Wait for a Reply…","The $100K monthly rewards don't pause. Join with code DAILY and start claiming.")}
""")

# ================= BLOG =================
BLOG_POSTS = [
    ("roobet-game-history", "How to Read Roobet Game and Bet History", "Read a Roobet game history entry by round, stake, payout, currency and status. Learn which details help when asking official support to review a result.", "2026-12-31", "3 min read", "📖"),
    ("roobet-account-limits", "Roobet Account Limits and Responsible Gaming Tools", "Compare Roobet deposit, wager and loss limits, choose a time window and find the operator’s time-out and self-exclusion options.", "2026-12-31", "3 min read", "📖"),
    ("roobet-chat-requirements", "Roobet Chat Requirements: Why Chat Is Locked", "Roobet's public on-site chat and Live Support are different. Learn the current 2FA and wagering requirements, plus the correct route for account help.", "2026-12-14", "6 min read", "💬"),
    ("roobet-account-security-checklist", "Roobet Account Security Checklist: 2FA, KYC & Withdrawals", "A practical security checklist for protecting login access, preparing for verification and confirming wallet details before a Roobet withdrawal.", "2026-12-14", "9 min read", "🛡️"),
    ("roobet-rewards-not-showing", "Roobet Rewards Not Showing? Rakeback & Vault Checks", "A practical troubleshooting guide for missing Instant Rakeback, Vault claims, daily or weekly bonuses and separate code DAILY community rewards.", "2026-12-10", "8 min read", "🔎"),
    ("roobet-vault-instant-rakeback-guide", "Roobet Vault & Instant Rakeback Explained", "How Roobet's Instant Rakeback, Vault claims, daily, weekly and monthly rewards fit together — including claim windows, expiry rules and rakeboosts.", "2026-12-07", "9 min read", "🔓"),
    ("roobet-deposit-withdrawal-limits-fees-times", "Roobet Deposit & Withdrawal Limits, Fees and Times", "A source-checked guide to Roobet cashier limits, crypto network fees, deposit confirmations, wagering requirements and realistic withdrawal timing.", "2026-12-07", "10 min read", "↔️"),
    ("roobet-vs-stake-rewards-kyc-withdrawals", "Roobet vs Stake: Rewards, KYC & Withdrawals", "Roobet and Stake compared using their current help-centre information: rewards, VIP access, verification, crypto withdrawals, fees and account requirements.", "2026-12-07", "11 min read", "⚖️"),
    ("roobet-rewards-vs-rakeback-vip", "Roobet Rewards vs Rakeback vs VIP", "Roobet rewards, rakeback, VIP status and creator-code perks are separate layers. Learn where each appears and which terms to verify live.", "2026-11-24", "8 min read", "🧭"),
    ("roobet-promo-codes-vs-referral-codes", "Roobet Promo Codes vs Referral & Affiliate Codes", "Promo codes, referral codes and affiliate codes do different jobs. Learn when each code can be entered, what it unlocks and why an expired promo is not the same as a referral.", "2026-11-16", "7 min read", "🎟️"),
    ("roobet-wagering-requirements", "Roobet Wagering Requirements Explained", "Understand deposit wagering, withdrawal eligibility, sportsbook settlement, tips and instant-raffle access under Roobet's current AML rules.", "2026-10-07", "8 min read", "📊", "/assets/roobet-wagering-requirements.webp"),
    ("how-to-enable-roobet-2fa", "How to Enable Roobet 2FA", "Set up an authenticator app, protect the recovery key, troubleshoot changing codes and understand the separate Roobet chat requirements.", "2026-10-07", "7 min read", "🔐", "/assets/roobet-2fa-guide.webp"),
    ("roobet-restricted-countries", "Roobet Restricted Countries & Provider Rules", "The difference between Roobet account restrictions and game-provider availability, with a current eligibility checklist and safe next steps.", "2026-10-07", "9 min read", "🌍", "/assets/roobet-restricted-countries.webp"),
    ("roobet-vip-program-rank-system", "Roobet VIP Program & Rank System Explained", "How Roobet VIP ranks work, how players level up, what rewards unlock, and how to transfer VIP status from another casino.", "2026-08-18", "6 min read", "💎"),
    ("roobet-rakeback-cashback-bonus-schedule", "Roobet Rakeback, Cashback & Bonus Schedule", "When Roobet rakeback, daily, weekly and monthly bonuses become available — plus Vault timing, expiry rules and rakeboosts.", "2026-08-18", "7 min read", "💰"),
    ("roobet-deposit-bonus-free-spins", "Roobet Deposit Bonus & Free Spins Guide", "How the Roobet sign-up bonus works under code DAILY: the 20% deposit match up to $500, and the free spins that unlock at $10,000 and $50,000 wagered.", "2026-08-18", "5 min read", "🎁"),
    ("when-can-you-receive-tips-roobet", "When Can You Receive Tips on Roobet?", "A practical guide to receiving Roobet tips, account eligibility, verification, common restrictions and what to check when a tip does not arrive.", "2026-08-18", "4 min read", "💸"),
    ("how-to-deposit-on-roobet", "How to Deposit on Roobet", "Step-by-step guide to making your first Roobet deposit — crypto options, buying with card, confirmation times, and how to unlock your free spins bonus.", "2026-07-21", "5 min read", "💳"),
    ("how-to-kyc-on-roobet", "Does Roobet Require ID? Roobet KYC Explained", "Which ID Roobet accepts, when it asks you to verify, how long review takes, and how to prepare your documents.", "2026-11-05", "6 min read", "🪪"),
    ("roobet-rewards-guide", "Roobet Rewards: The Complete Guide", "Every Roobet reward explained — rakeback & cashback, deposit bonus, daily/weekly/monthly bonus release times, the VIP program and rank system, plus the $100K monthly extras.", "2026-08-07", "7 min read", "💰"),
    ("best-roobet-slots", "Best Roobet Slots to Play", "The best slots on Roobet right now — RTP, max win potential, and which ones earn you free Max Win Merch under code DAILY or ELITE.", "2026-08-07", "6 min read", "🎰"),
    ("como-retirar-en-roobet", "Cómo Retirar en Roobet (Español)", "The withdrawal guide in Spanish: the 100% wager rule, confirmations, minimums and what to check when a withdrawal is stuck.", "2026-12-10", "7 min de lectura", "💸"),
    ("how-to-withdraw-on-roobet", "Roobet Withdrawal Guide: Times, Minimums & Rules", "Crypto withdrawal requirements, minimums, fees and how to troubleshoot pending or uncredited transfers.", "2026-11-06", "7 min read", "💸"),
]
def blog_card(post, i):
    slug, title, description, date, read, ic = post[:6]
    image = post[6] if len(post) > 6 else None
    thumbnail = (f'<img src="{image}" alt="{title}" width="1200" height="630" loading="lazy" '
                 f'style="width:100%;height:auto;aspect-ratio:1200/630;object-fit:cover;border-radius:12px;margin-bottom:18px">') if image else ""
    return f"""<a class="card rv d{i%3+1}" href="/{slug}"><div class="glow"></div>{thumbnail}<div class="ic">{ic}</div><p style="font-size:.8rem;color:var(--muted);margin-bottom:8px">{date} · {read}</p><h3>{title}</h3><p>{description}</p><span class="more">Read guide {ARR}</span></a>"""

blog_cards = "".join(blog_card(post, i) for i, post in enumerate(BLOG_POSTS))

PAGES["blog.html"] = dict(
    title="Roobet Guides & Blog — Deposits, Rewards, Free Spins",
    desc="Guides for getting the most out of Roobet: how to deposit, claim rewards, earn free spins and climb the $50K leaderboard. By the team behind the $100,000 monthly rewards.",
    kw="roobet guides, roobet blog, how to deposit on roobet, roobet tutorials, roobet rewards guide",
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / Blog</p>
  <span class="eyebrow rv">📚 Guides &amp; Blog</span>
  <h1 class="rv d1">Roobet, <span class="grad">Explained</span></h1>
  <p class="lead rv d2">Practical guides from the team behind the $100,000 monthly rewards — deposits, bonuses, leaderboards and everything in between.</p>
</div></section>
<section style="padding-top:10px"><div class="wrap">
  <div class="cards c3">{blog_cards}
  <div class="card rv center" style="display:flex;flex-direction:column;justify-content:center;align-items:center;min-height:240px"><div class="ic">✍️</div><h3>More Guides Coming</h3><p>New guides drop regularly — follow the <a href="{DISCORD}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">Discord</a> to catch them first.</p></div>
  </div>
</div></section>
{cta_banner("While You're Here","The $100K monthly rewards package is live right now — join with code DAILY and start claiming.")}
""")

# ================= BLOG: ACCOUNT SECURITY CHECKLIST =================
security_faq = [
    ("Should I enable 2FA before depositing on Roobet?", "Yes. Enabling two-factor authentication before funding the account reduces the risk that a stolen password alone can be used to access it."),
    ("Does enabling Roobet 2FA complete KYC?", "No. Two-factor authentication protects login access. KYC is a separate identity-verification process and may require documents or information through Roobet's official secure flow."),
    ("Should I share a Roobet recovery key with support?", "No. Never send a password, current authenticator code, recovery key or wallet seed phrase to an affiliate, streamer, moderator or unsolicited support account."),
    ("What should I check before a crypto withdrawal?", "Confirm the asset, blockchain network and full destination address. A valid address on the wrong network can still result in funds being lost."),
    ("Can RoobetHub access or secure my Roobet account?", "No. RoobetHub cannot see passwords, balances, verification documents or security settings. Account-specific security and KYC issues must go through Roobet's official authenticated support."),
]
security_faq_html = "".join(f'<details class="rv"><summary>{q}</summary><div class="a">{a}</div></details>' for q, a in security_faq)

PAGES["roobet-account-security-checklist.html"] = dict(
    title="Roobet Account Security Checklist: 2FA, KYC & Withdrawals",
    desc="Secure a Roobet account with this practical checklist for 2FA, recovery keys, KYC documents, wallet networks, withdrawals and support scams.",
    kw="roobet account security, roobet security checklist, roobet 2fa, roobet kyc safety, secure roobet withdrawal",
    schema=[
        {"@context": "https://schema.org", "@type": "Article",
         "headline": "Roobet Account Security Checklist: 2FA, KYC and Withdrawals",
         "description": "A practical checklist for protecting Roobet login access, identity verification and crypto withdrawal details.",
         "datePublished": "2026-12-14", "dateModified": "2026-12-14",
         "image": SITE + "/assets/og-image.png",
         "author": {"@type": "Organization", "name": "RoobetHub Editorial Team"},
         "publisher": {"@type": "Organization", "name": "RoobetHub", "url": SITE + "/"}},
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in security_faq]},
    ],
    og_type="article",
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / <a href="/blog">Blog</a> / Account Security</p>
  <span class="eyebrow rv">🛡️ Security Guide · Published 14 December 2026</span>
  <h1 class="rv d1">Roobet Account <span class="grad">Security Checklist</span></h1>
  <p class="lead rv d2">Good account security is not one switch. It is a chain: secure the email, enable 2FA, keep recovery details private, prepare for KYC and verify every wallet field before a withdrawal.</p>
</div></section>

<section style="padding-top:10px"><article class="wrap" style="max-width:900px">
  <div class="card rv" style="border-color:rgba(255,199,0,.35)"><h2 style="font-size:1.25rem;margin-bottom:10px">The five-minute version</h2><p>Use a unique password, enable authenticator-based 2FA, save the recovery key somewhere private, complete verification only through Roobet's official secure flow and compare the crypto network as carefully as the destination address. RoobetHub never needs your password, 2FA code, identity documents or wallet seed phrase.</p></div>

  <h2 class="rv" style="margin-top:48px">1. Secure the Email Account First</h2>
  <p class="rv" style="color:var(--muted)">The email connected to a casino account can be used for login alerts and recovery. A strong casino password does not help if the email inbox is already compromised. Give the email its own unique password and enable the email provider's two-factor authentication before changing anything on Roobet.</p>
  <ul class="rv" style="color:var(--muted);line-height:1.9;padding-left:24px"><li>Do not reuse a password from another casino, forum or streaming account.</li><li>Review active email sessions and remove devices you do not recognize.</li><li>Keep recovery email and phone details current.</li><li>Do not approve an unexpected password-reset message.</li></ul>

  <h2 class="rv" style="margin-top:48px">2. Enable Roobet Two-Factor Authentication</h2>
  <p class="rv" style="color:var(--muted)">Authenticator-based 2FA adds a rotating code after the password. Open the security settings through the official Roobet domain, scan the QR code with a compatible authenticator and save the recovery key before confirming setup.</p>
  <p class="rv" style="color:var(--muted)">The recovery key can be as sensitive as the password because it may help remove or restore 2FA. Do not leave it in a public screenshot, chat log or unencrypted notes file. Our <a href="/how-to-enable-roobet-2fa" style="color:var(--gold);font-weight:700">Roobet 2FA guide</a> walks through the official setup and common clock-sync errors.</p>

  <h2 class="rv" style="margin-top:48px">3. Treat KYC as a Separate Security Process</h2>
  <p class="rv" style="color:var(--muted)">2FA proves that a login has the current authenticator code; it does not verify identity. KYC can separately require personal information and documents. Follow the request shown inside the authenticated Roobet account and upload documents only through the official secure flow.</p>
  <p class="rv" style="color:var(--muted)">Make sure the legal name, birth date and address are accurate and consistent. Do not edit a document, borrow another person's identity or open a duplicate account to avoid verification. Those steps create larger compliance and withdrawal problems.</p>
  <p class="rv" style="color:var(--muted)">Use the <a href="/how-to-kyc-on-roobet" style="color:var(--gold);font-weight:700">Roobet KYC guide</a> to prepare readable files without sending them to an affiliate or community moderator.</p>

  <h2 class="rv" style="margin-top:48px">4. Verify the Asset, Network and Address</h2>
  <p class="rv" style="color:var(--muted)">A crypto withdrawal has at least three separate fields: the asset, the blockchain network and the destination address. Checking only the first and last few address characters is not enough if the selected network is wrong.</p>
  <ol class="rv" style="color:var(--muted);line-height:1.9;padding-left:24px"><li>Select the intended asset in the Roobet cashier.</li><li>Confirm the receiving wallet supports the exact blockchain network.</li><li>Copy the address from the receiving wallet instead of typing it.</li><li>Compare the entire address after pasting.</li><li>Review the network fee and minimum displayed before confirming.</li><li>Use a small test transfer first when the destination or network is unfamiliar.</li></ol>
  <p class="rv" style="color:var(--muted)">Read the <a href="/roobet-deposit-withdrawal-limits-fees-times" style="color:var(--gold);font-weight:700">deposit and withdrawal guide</a> for confirmations, network fees and account requirements.</p>

  <h2 class="rv" style="margin-top:48px">5. Recognize Fake Support and Reward Messages</h2>
  <p class="rv" style="color:var(--muted)">A message that creates urgency—“verify in ten minutes,” “send the recovery key,” “connect a wallet to release a bonus”—should be treated as hostile until proven otherwise. Open Roobet directly rather than following the message link.</p>
  <div class="cards c2 rv"><div class="card"><div class="ic">✅</div><h3>Safe checks</h3><p>Use the official domain, authenticated support and the status inside your own account. Confirm community claims through the page that operates the program.</p></div><div class="card" style="border-color:rgba(255,90,90,.28)"><div class="ic">⛔</div><h3>Never share</h3><p>Your password, current 2FA code, recovery key, wallet seed phrase or identity documents in Telegram, Discord, email replies or direct messages.</p></div></div>

<p>When a message claims a withdrawal must be unlocked, open a new tab and reach <a href="https://help.roobet.com/en/">Roobet support</a> from its own site. Ask whether there is a request tied to your account. End the unsolicited conversation and preserve a redacted copy of the message. If you already shared a credential, secure the associated email and casino login and contact the operator directly. A moderator or community rewards account cannot complete those steps for you.</p>

  <h2 class="rv" style="margin-top:48px">6. Separate Roobet Support From RoobetHub Help</h2>
  <p class="rv" style="color:var(--muted)">Roobet controls accounts, KYC, balances, cashier activity and platform rewards. RoobetHub operates separate community pages and cannot change an account setting or approve a withdrawal. Contact the team shown on the exact program page for a leaderboard, milestone or merch claim; use official Roobet support for account access or verification.</p>

  <h2 class="rv" style="margin-top:48px">7. Review Security After Any Warning Sign</h2>
  <p class="rv" style="color:var(--muted)">Change credentials and contact official support if a login alert is unfamiliar, an authenticator entry disappears, an address changes after pasting or a withdrawal appears that you did not initiate. Do not wait for a second suspicious event.</p>
  <ul class="rv" style="color:var(--muted);line-height:1.9;padding-left:24px"><li>Secure the connected email first.</li><li>Change the Roobet password from a trusted device.</li><li>Review active sessions and security settings.</li><li>Preserve transaction IDs and non-sensitive screenshots.</li><li>Contact official authenticated support.</li></ul>

  <h2 class="rv" style="margin-top:48px">Official References and Review Date</h2>
  <p class="rv" style="color:var(--muted)">Reviewed 14 December 2026 against Roobet's official <a href="https://help.roobet.com/en/articles/5017812-2fa-guide" target="_blank" rel="noopener noreferrer" style="color:var(--gold)">2FA Guide</a> and Help Center. Security screens and verification requirements can change; the authenticated account and official support control account-specific instructions.</p>

  <h2 class="rv" style="margin-top:48px">Roobet Account Security FAQ</h2>
  <div class="faq rv" style="max-width:none">{security_faq_html}</div>
</article></section>
{cta_banner("Secure the Account Before the Rewards","Protect the login, verify every cashier field and use the correct support channel before handling rewards or withdrawals.")}
""")

# ================= BLOG: CHAT REQUIREMENTS =================
chat_faq = [
    ("Why can I not type in Roobet chat?", "Roobet's current Help Center says the public on-site chat requires two-factor authentication and at least $500 in total wagering. Check the authenticated account because requirements can change."),
    ("Do I need to wager $500 to contact Roobet Live Support?", "Roobet documents Live Support separately from the public on-site chat. Use the Live Support option in the authenticated account for account help; do not wager simply to unlock community chat."),
    ("Does completing KYC unlock Roobet chat?", "KYC and chat access are separate. The current public-chat article specifically lists 2FA and the wagering threshold."),
    ("Can RoobetHub unlock my chat?", "No. RoobetHub cannot change Roobet account permissions, chat access, verification or security settings."),
]
chat_faq_html = "".join(f'<details class="rv"><summary>{q}</summary><div class="a">{a}</div></details>' for q, a in chat_faq)

PAGES["roobet-chat-requirements.html"] = dict(
    title="Roobet Chat Requirements: Why Chat Is Locked",
    desc="Roobet chat locked? Learn the current 2FA and wagering requirements for public chat, how Live Support differs, and what to check without risking account security.",
    kw="roobet chat requirements, roobet chat locked, how to unlock roobet chat, roobet live support, roobet chat 2fa",
    schema=[
        {"@context": "https://schema.org", "@type": "Article",
         "headline": "Roobet Chat Requirements: Why Chat Is Locked",
         "description": "A source-checked guide to Roobet public chat requirements and the separate Live Support route.",
         "datePublished": "2026-12-14", "dateModified": "2026-12-14",
         "image": SITE + "/assets/og-image.png",
         "author": {"@type": "Organization", "name": "RoobetHub Editorial Team"},
         "publisher": {"@type": "Organization", "name": "RoobetHub", "url": SITE + "/"}},
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in chat_faq]},
    ],
    og_type="article",
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / <a href="/blog">Blog</a> / Chat Requirements</p>
  <span class="eyebrow rv">💬 Account Guide · Published 14 December 2026</span>
  <h1 class="rv d1">Roobet Chat <span class="grad">Requirements</span></h1>
  <p class="lead rv d2">A locked public chat does not mean Live Support is unavailable. Roobet documents the community chat and account-support channel separately, and they serve different purposes.</p>
</div></section>

<section style="padding-top:10px"><article class="wrap" style="max-width:900px">
  <div class="card rv" style="border-color:rgba(255,199,0,.35)"><h2 style="font-size:1.25rem;margin-bottom:10px">The short answer</h2><p>Roobet's current Help Center says sending messages in the public on-site chat requires two-factor authentication and at least $500 in total wagering. Those are chat-access rules, not a reason to wager. If you need help with an account, use Roobet's separate Live Support route.</p></div>

  <h2 class="rv" style="margin-top:48px">Public Chat and Live Support Are Not the Same</h2>
  <p class="rv" style="color:var(--muted)">The public on-site chat is a community feature. Live Support is the account-help channel. A public-chat lock should not be treated as a support lock, and community chat should never be used to publish verification documents, wallet details or account credentials.</p>
  <div class="cards c2 rv"><div class="card"><div class="ic">💬</div><h3>Public on-site chat</h3><p>Community conversation. Roobet's current article lists 2FA and $500 in total wagering as requirements to send messages.</p></div><div class="card"><div class="ic">🛟</div><h3>Live Support</h3><p>Account assistance reached through the authenticated Live Support option. Use this route for security, KYC, cashier or access questions.</p></div></div>

  <h2 class="rv" style="margin-top:48px">Requirement 1: Enable Two-Factor Authentication</h2>
  <p class="rv" style="color:var(--muted)">Roobet's official 2FA guide describes authenticator-based codes that refresh every 30 seconds. Enabling 2FA protects the account and is one of the current requirements for posting in public chat.</p>
  <ol class="rv" style="color:var(--muted);line-height:1.9;padding-left:24px"><li>Open security settings through the official Roobet account.</li><li>Use a compatible authenticator app to scan the QR code or enter the setup key.</li><li>Save the recovery key somewhere private.</li><li>Enter the current authenticator code to complete setup.</li></ol>
  <p class="rv" style="color:var(--muted)">Never send a current authenticator code or recovery key to somebody in public chat, Telegram, Discord or a direct message. Read our full <a href="/how-to-enable-roobet-2fa" style="color:var(--gold);font-weight:700">Roobet 2FA guide</a> before changing the setting.</p>

  <h2 class="rv" style="margin-top:48px">Requirement 2: The Current Wager Threshold</h2>
  <p class="rv" style="color:var(--muted)">Roobet's Chat Requirements article currently says an account must have wagered at least $500 in total before it can send messages in the public chat.</p>
  <div class="card rv" style="border-color:rgba(255,90,90,.28)"><h3 style="margin-bottom:8px">Do not wager to obtain support</h3><p>The chat threshold does not improve account eligibility, KYC, withdrawals or support priority. If the only goal is help with an account, go to Live Support. Never increase spending simply to unlock a community feature.</p></div>

  <h2 class="rv" style="margin-top:48px">How to Contact Roobet Live Support</h2>
  <p class="rv" style="color:var(--muted)">Roobet's current support article instructs signed-in users to open the menu beside the account name, choose Live Support and select “Send us a Message.” The article describes Live Support as available 24/7.</p>
  <p class="rv" style="color:var(--muted)">Open the official site yourself rather than using a support link from an unsolicited message. RoobetHub cannot see account balances, change chat access, approve KYC or escalate a withdrawal.</p>

  <h2 class="rv" style="margin-top:48px">What to Check If Chat Still Looks Locked</h2>
  <ul class="rv" style="color:var(--muted);line-height:1.9;padding-left:24px"><li>Confirm 2FA is enabled in the authenticated security page.</li><li>Refresh the session after completing 2FA.</li><li>Check the current public-chat article for changed requirements.</li><li>Do not assume deposited funds equal the listed wager total.</li><li>Use Live Support if the account appears to meet the current requirements but access does not update.</li></ul>

  <h2 class="rv" style="margin-top:48px">What Public Chat Cannot Do</h2>
  <p class="rv" style="color:var(--muted)">Public-chat users and community moderators cannot safely review identity documents, recovery keys or private account records. Do not post transaction IDs, wallet addresses linked to your identity, email addresses, passwords or screenshots containing KYC details.</p>
  <p class="rv" style="color:var(--muted)">For verification, use the <a href="/how-to-kyc-on-roobet" style="color:var(--gold);font-weight:700">Roobet KYC guide</a>. For login and withdrawal safety, follow the <a href="/roobet-account-security-checklist" style="color:var(--gold);font-weight:700">account-security checklist</a>.</p>

  <h2 class="rv" style="margin-top:48px">Official Sources and Review Date</h2>
  <p class="rv" style="color:var(--muted)">Reviewed 14 December 2026 against Roobet's official <a href="https://help.roobet.com/en/articles/6840930-chat-requirements" target="_blank" rel="noopener noreferrer" style="color:var(--gold)">Chat Requirements</a>, <a href="https://help.roobet.com/en/articles/5017812-2fa-guide" target="_blank" rel="noopener noreferrer" style="color:var(--gold)">2FA Guide</a> and <a href="https://help.roobet.com/en/articles/12355685-how-to-contact-an-agent-via-live-support" target="_blank" rel="noopener noreferrer" style="color:var(--gold)">Live Support guide</a>. Requirements can change; the current Help Center and authenticated account control.</p>

  <h2 class="rv" style="margin-top:48px">Roobet Chat FAQ</h2>
  <div class="faq rv" style="max-width:none">{chat_faq_html}</div>
</article></section>
{cta_banner("Need Account Help?","Use Roobet's authenticated Live Support for account-specific questions. Community chat is not a replacement for support.")}
""")

# ================= BLOG: VAULT & INSTANT RAKEBACK =================
vault_faq = [
    ("How often can I claim Roobet Instant Rakeback?", "Roobet's current Rewards guide says Instant Rakeback can be claimed every 30 minutes and does not expire. A portion is credited immediately and a portion is placed into the Vault."),
    ("How many times per day can I claim the Roobet Vault?", "The current Vault schedule provides three claim windows per day, opening every eight hours from 00:00 UTC. Each unlocked Vault reward expires 24 hours after it becomes available."),
    ("Can I claim the entire Roobet Vault at once?", "No. Roobet states that the Vault cannot be claimed all at once. It releases through its scheduled claim windows."),
    ("Do Roobet rakeboosts stack?", "No. If more than one rakeboost is active, they run in parallel but only the highest percentage applies to the Instant Rakeback claim."),
    ("Are Roobet reward amounts the same for every player?", "No. Roobet says factors such as wagering activity, game category and performance since the previous bonus can affect rank-up bonuses. The authenticated Rewards page is the authority for an individual account."),
]
vault_faq_html = "".join(f'<details class="rv"><summary>{q}</summary><div class="a">{a}</div></details>' for q, a in vault_faq)

PAGES["roobet-vault-instant-rakeback-guide.html"] = dict(
    title="Roobet Vault & Instant Rakeback Explained (2026)",
    desc="How the Roobet Vault and Instant Rakeback work in 2026: claim times, expiry rules, daily, weekly and monthly rewards, plus rakeboosts.",
    kw="roobet vault, roobet instant rakeback, roobet vault claim times, roobet rewards, roobet rakeboost",
    schema=[
        {"@context": "https://schema.org", "@type": "Article",
         "headline": "Roobet Vault and Instant Rakeback Explained",
         "description": "A source-checked guide to Roobet Instant Rakeback, Vault claim windows, recurring rewards and rakeboost rules.",
         "datePublished": "2026-12-07", "dateModified": "2026-12-07",
         "image": SITE + "/assets/og-image.png"},
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in vault_faq]},
    ],
    og_type="article",
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / <a href="/blog">Blog</a> / Vault &amp; Instant Rakeback</p>
  <span class="eyebrow rv">🔓 Rewards Guide · Published 7 December 2026</span>
  <h1 class="rv d1">Roobet Vault &amp; <span class="grad">Instant Rakeback</span></h1>
  <p class="lead rv d2">Roobet's rewards screen separates money available now from rewards released through the Vault. This guide maps the claim windows, expiry rules and boosts without treating every balance as the same thing.</p>
</div></section>

<section style="padding-top:10px"><article class="wrap" style="max-width:900px">
  <div class="card rv" style="border-color:rgba(255,199,0,.35)"><h2 style="font-size:1.25rem;margin-bottom:10px">Quick answer</h2><p>Instant Rakeback can currently be claimed every 30 minutes. Part reaches the cash balance and part goes into the Vault. The Vault opens three claim windows per day, every eight hours from 00:00 UTC, and each unlocked Vault reward expires after 24 hours. Always use the timer in your own account because Roobet can change the program.</p></div>

  <h2 class="rv" style="margin-top:48px">The Five Parts of Roobet's Reward Screen</h2>
  <div class="table-wrap rv"><table class="tbl"><thead><tr><th>Reward</th><th>Current release pattern</th><th>What happens after a claim</th></tr></thead><tbody>
    <tr><td><b>Instant Rakeback</b></td><td>Claimable every 30 minutes; Roobet says it does not expire.</td><td>One portion is credited immediately and another portion enters the Vault.</td></tr>
    <tr><td><b>Daily Bonus</b></td><td>Available every 24 hours at 00:00 UTC and can accumulate for up to 72 hours.</td><td>A level-based portion is immediate; another portion enters a seven-day Vault calendar.</td></tr>
    <tr><td><b>Weekly Bonus</b></td><td>Released Saturday at 00:00 UTC under the current schedule.</td><td>A portion is immediate and a portion enters a 14-day Vault calendar.</td></tr>
    <tr><td><b>Monthly Bonus</b></td><td>Released on the first day of the month at 00:00 UTC.</td><td>A portion is immediate and a portion enters a 14-day Vault calendar.</td></tr>
    <tr><td><b>Vault</b></td><td>Three unlocks per day, every eight hours from 00:00 UTC.</td><td>Each unlocked reward must be claimed within 24 hours and cannot all be taken at once.</td></tr>
  </tbody></table></div>
  <p class="rv" style="color:var(--muted);margin-top:14px">This schedule was checked against Roobet's official Rewards guide on 7 December 2026. Your account can show different amounts because calculations are account-specific.</p>

  <h2 class="rv" style="margin-top:48px">How Instant Rakeback Actually Moves</h2>
  <p class="rv" style="color:var(--muted)">Instant Rakeback is linked to eligible wagering, not to whether the last spin won or lost. When a claim is available, Roobet divides it between an immediate credit and the Vault. That split is why a player can claim rakeback and still see value waiting on the calendar.</p>
  <p class="rv" style="color:var(--muted)">Rakeback lowers part of the cost associated with eligible play; it does not remove the house edge, predict the next result or make a losing session profitable. Compare the actual amount shown in the account rather than multiplying a headline percentage by total wagering.</p>

  <h2 class="rv" style="margin-top:48px">Why the Vault Has Three Daily Windows</h2>
  <p class="rv" style="color:var(--muted)">The Vault is a release schedule, not a second casino balance. Its current windows open every eight hours beginning at midnight UTC. Roobet also states that a Vault reward expires 24 hours after its collection window unlocks. A missed window can therefore mean losing that scheduled claim.</p>
  <ol class="rv" style="color:var(--muted);line-height:1.9;padding-left:24px"><li>Open the authenticated Rewards page.</li><li>Check the countdown on the Vault calendar.</li><li>Claim only through the account interface; RoobetHub never needs your password or identity documents.</li><li>Confirm which part reached the balance and which future calendar entries remain.</li></ol>

  <h2 class="rv" style="margin-top:48px">Rakeboosts: Triggers, Timing and Stacking</h2>
  <p class="rv" style="color:var(--muted)">Roobet's current program lists rakeboost triggers for signup, rank-ups, recurring reward claims, Vault Calendar claims and affiliate-code redemption. The published boost sizes and durations differ by trigger. Most importantly, boosts do not stack or queue: if several are active, only the highest percentage affects the Instant Rakeback claim.</p>
  <p class="rv" style="color:var(--muted)">That makes timing visible but not predictable. The account screen controls which boost is active and when it expires. Do not delay a necessary account action or wager solely to chase a temporary boost.</p>

  <h2 class="rv" style="margin-top:48px">Roobet Rewards vs RoobetHub Community Rewards</h2>
  <p class="rv" style="color:var(--muted)">The Vault, Instant Rakeback and recurring bonuses are Roobet-operated account rewards. The <a href="/leaderboard" style="color:var(--gold);font-weight:700">$50,000 leaderboard</a>, <a href="/wager-milestones" style="color:var(--gold);font-weight:700">wager milestones</a> and eligible merch claims described on RoobetHub are separate community programs. One does not replace the other.</p>
  <p class="rv" style="color:var(--muted)">Use our <a href="/roobet-rewards-vs-rakeback-vip" style="color:var(--gold);font-weight:700">rewards vs rakeback vs VIP comparison</a> if you are unsure which team operates a claim.</p>

  <h2 class="rv" style="margin-top:48px">Official Source and Review Date</h2>
  <p class="rv" style="color:var(--muted)">Reviewed 7 December 2026 against Roobet's official <a href="https://help.roobet.com/en/articles/9546773-rewards-explained" target="_blank" rel="noopener noreferrer" style="color:var(--gold)">Rewards Explained</a> article. Reward formulas, timings and availability can change. If the authenticated account conflicts with this guide, follow the live account screen and official support.</p>

  <h2 class="rv" style="margin-top:48px">Roobet Vault FAQ</h2>
  <div class="faq rv" style="max-width:none">{vault_faq_html}</div>
</article></section>
{cta_banner("Check Every Reward Layer","Compare Roobet's account rewards with the separate leaderboard, milestones and community benefits available under code DAILY.")}
""")

# ================= BLOG: REWARDS NOT SHOWING =================
missing_rewards_faq = [
    ("Why is my Roobet Instant Rakeback not showing?", "Open the authenticated Rewards page and check whether the current claim window has completed. Instant Rakeback depends on eligible account activity and the live account screen controls the amount available."),
    ("Why did a Roobet Vault reward disappear?", "Roobet's current Rewards guide says each unlocked Vault reward expires 24 hours after it becomes available. Check the Vault calendar and countdown in your own account."),
    ("Why is my weekly or monthly bonus different from another player's?", "Roobet describes reward calculations as account-specific. Activity, game category, rank and account performance can affect values, so another player's screenshot is not a reliable estimate for your account."),
    ("Do RoobetHub leaderboard rewards appear in the Roobet Vault?", "No. RoobetHub community rewards such as the leaderboard and wager milestones are separate programs. Use the relevant RoobetHub page and terms rather than expecting them inside Roobet's Vault."),
    ("Can RoobetHub support fix a missing Roobet reward?", "No. RoobetHub cannot access accounts, balances or reward calculations. Use Roobet's official support through the authenticated site for account-specific help."),
]
missing_rewards_faq_html = "".join(f'<details class="rv"><summary>{q}</summary><div class="a">{a}</div></details>' for q, a in missing_rewards_faq)

PAGES["roobet-rewards-not-showing.html"] = dict(
    title="Roobet Rewards Not Showing? Rakeback & Vault Checks",
    desc="Roobet rewards not showing? Check Instant Rakeback timing, Vault expiry, daily and weekly bonus windows, rakeboosts and separate community rewards.",
    kw="roobet rewards not showing, roobet rakeback not showing, roobet vault missing, roobet bonus not showing, roobet rewards pending",
    schema=[
        {"@context": "https://schema.org", "@type": "Article",
         "headline": "Roobet Rewards Not Showing? Rakeback and Vault Checks",
         "description": "A source-checked troubleshooting guide for missing Roobet Instant Rakeback, Vault claims and recurring rewards.",
         "datePublished": "2026-12-10", "dateModified": "2026-12-10",
         "image": SITE + "/assets/og-image.png"},
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in missing_rewards_faq]},
    ],
    og_type="article",
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / <a href="/blog">Blog</a> / Rewards Not Showing</p>
  <span class="eyebrow rv">🔎 Troubleshooting Guide · Published 10 December 2026</span>
  <h1 class="rv d1">Roobet Rewards <span class="grad">Not Showing?</span></h1>
  <p class="lead rv d2">A missing reward can mean the claim window has not opened, a Vault entry expired, the activity did not qualify or the reward belongs to a separate program. Start with the screen that actually operates the claim.</p>
</div></section>

<section style="padding-top:10px"><article class="wrap" style="max-width:900px">
  <div class="card rv" style="border-color:rgba(255,199,0,.35)"><h2 style="font-size:1.25rem;margin-bottom:10px">Start here</h2><p>Open Roobet's authenticated Rewards page and read the status beside the exact reward. Do not compare your account with a streamer screenshot, a different rank or an expired promotion. RoobetHub cannot see or alter the account calculation.</p></div>

  <h2 class="rv" style="margin-top:48px">1. Confirm Which Reward Is Missing</h2>
  <p class="rv" style="color:var(--muted)">Roobet's own reward screen can contain Instant Rakeback, Vault entries and recurring daily, weekly or monthly rewards. RoobetHub separately operates community programs such as the <a href="/leaderboard" style="color:var(--gold);font-weight:700">$50,000 leaderboard</a>, <a href="/wager-milestones" style="color:var(--gold);font-weight:700">wager milestones</a> and eligible <a href="/max-win-merch" style="color:var(--gold);font-weight:700">Max Win Merch</a>.</p>
  <p class="rv" style="color:var(--muted)">A community reward will not appear in the Roobet Vault simply because both programs use the same account. Check the page and terms belonging to the reward you are trying to claim.</p>

  <h2 class="rv" style="margin-top:48px">2. Check the Claim Window and Countdown</h2>
  <p class="rv" style="color:var(--muted)">Roobet's current Rewards guide says Instant Rakeback can be claimed every 30 minutes. The Vault uses three daily unlocks, opening every eight hours from 00:00 UTC. Daily, weekly and monthly rewards follow their own release schedules.</p>
  <p class="rv" style="color:var(--muted)">A countdown still running usually means the reward is not ready. A blank or changed value after the window can mean the claim was credited, moved into the Vault or expired. Use the transaction and reward history available in the account before assuming the balance was lost.</p>

  <h2 class="rv" style="margin-top:48px">3. Check Whether a Vault Entry Expired</h2>
  <p class="rv" style="color:var(--muted)">Under Roobet's published schedule, each unlocked Vault reward expires 24 hours after it becomes available. The Vault cannot be claimed all at once, so later calendar entries can remain locked even after an earlier claim is taken.</p>
  <ol class="rv" style="color:var(--muted);line-height:1.9;padding-left:24px"><li>Open the Vault calendar in the authenticated account.</li><li>Check the status and timer on the exact entry.</li><li>Confirm whether the entry says locked, available, claimed or expired.</li><li>Save the non-sensitive status and time if official support needs to investigate.</li></ol>

  <h2 class="rv" style="margin-top:48px">4. Separate Rakeback From Rakeboosts</h2>
  <p class="rv" style="color:var(--muted)">A rakeboost changes the percentage applied to eligible Instant Rakeback during its active period. It is not a separate cash reward. Roobet also says multiple boosts do not stack or queue; when several are active, only the highest percentage applies.</p>
  <p class="rv" style="color:var(--muted)">If a boost is visible but the available claim seems lower than expected, do not estimate the balance from total wagering alone. The authenticated calculation controls, and eligibility can differ by activity and game category.</p>

  <h2 class="rv" style="margin-top:48px">5. Check Activity and Account Eligibility</h2>
  <p class="rv" style="color:var(--muted)">A deposit does not automatically create every reward. The calculation can depend on eligible wagering, rank, game category and the terms active on the account. Pending game rounds, unsettled sportsbook bets, verification checks or a restricted feature can also affect what is currently available.</p>
  <p class="rv" style="color:var(--muted)">Do not create another account, alter identity details or increase wagering to force a reward to appear. Those actions can create additional compliance problems without resolving the original status.</p>

  <h2 class="rv" style="margin-top:48px">6. Contact the Correct Support Team</h2>
  <p class="rv" style="color:var(--muted)">For a Roobet-operated Vault, rakeback or recurring bonus, use Roobet's official support through the authenticated site. For a RoobetHub leaderboard, milestone or merch claim, use the contact route published on the relevant RoobetHub page.</p>
  <p class="rv" style="color:var(--muted)">Never send a password, authentication code, wallet recovery phrase or identity document to an affiliate, streamer, Discord moderator or Telegram user. RoobetHub cannot approve KYC or change a Roobet balance.</p>

  <h2 class="rv" style="margin-top:48px">What to Include in a Support Request</h2>
  <ul class="rv" style="color:var(--muted);line-height:1.9;padding-left:24px"><li>The reward name and the status shown in the account.</li><li>The date, time and timezone when the issue appeared.</li><li>Whether the timer was locked, available, claimed or expired.</li><li>A transaction or claim reference when one exists.</li><li>A screenshot with balances, email, wallet addresses and personal details hidden unless official support specifically requests them through a secure channel.</li></ul>

  <h2 class="rv" style="margin-top:48px">Official Source and Review Date</h2>
  <p class="rv" style="color:var(--muted)">Reviewed 10 December 2026 against Roobet's official <a href="{ROOBET_REWARDS_SOURCE}" target="_blank" rel="noopener noreferrer" style="color:var(--gold)">Rewards Explained</a> article. Reward calculations, timings and availability can change. Your authenticated account and official support control account-specific outcomes.</p>

  <h2 class="rv" style="margin-top:48px">Missing Roobet Rewards FAQ</h2>
  <div class="faq rv" style="max-width:none">{missing_rewards_faq_html}</div>

  <p class="rv" style="color:var(--muted);margin-top:36px">For the complete timing map, read the <a href="/roobet-vault-instant-rakeback-guide" style="color:var(--gold);font-weight:700">Vault and Instant Rakeback guide</a>. To separate platform rewards from creator-code benefits, use <a href="/roobet-rewards-vs-rakeback-vip" style="color:var(--gold);font-weight:700">Roobet rewards vs rakeback vs VIP</a>.</p>
</article></section>
{cta_banner("Compare the Reward Layers","Check the live Roobet reward screen first, then use the separate RoobetHub pages for leaderboard, milestone and community claims.")}
""")

# ================= BLOG: DEPOSIT & WITHDRAWAL LIMITS =================
cashier_faq = [
    ("Does Roobet charge a crypto withdrawal fee?", "Roobet says it does not add a platform withdrawal fee to supported crypto withdrawals, but a blockchain network fee applies and is shown in the cashier before confirmation."),
    ("What is the minimum Roobet withdrawal?", "There is no single minimum for every currency and method. Open the cashier and select the exact asset and network to see the current account-specific minimum and fee."),
    ("Why can I not withdraw after depositing?", "Roobet's current crypto guide requires the deposited amount to be wagered once and the deposit to receive the required network confirmations before a withdrawal or tip can be sent. Verification or security checks may also apply."),
    ("How long does a Roobet crypto withdrawal take?", "Roobet provides a transaction ID after a crypto withdrawal is sent. Delivery then depends on the selected blockchain, network congestion and the receiving wallet's confirmation requirement; there is no reliable universal time."),
    ("Are card or bank withdrawal fees the same everywhere?", "No. Roobet says fees and availability can vary by payment method, issuing bank, card provider and region. Any applicable fee should appear in the cashier before confirmation."),
]
cashier_faq_html = "".join(f'<details class="rv"><summary>{q}</summary><div class="a">{a}</div></details>' for q, a in cashier_faq)

PAGES["roobet-deposit-withdrawal-limits-fees-times.html"] = dict(
    title="Roobet Deposit & Withdrawal Limits, Fees and Times (2026)",
    desc="Roobet deposit and withdrawal limits, fees and processing times explained: crypto confirmations, network fees, wagering rules and cashier checks.",
    kw="roobet withdrawal limit, roobet deposit limit, roobet withdrawal fee, roobet withdrawal time, roobet minimum withdrawal",
    schema=[
        {"@context": "https://schema.org", "@type": "Article",
         "headline": "Roobet Deposit and Withdrawal Limits, Fees and Processing Times",
         "description": "A source-checked guide to Roobet cashier limits, crypto network fees, confirmations and withdrawal requirements.",
         "datePublished": "2026-12-07", "dateModified": "2026-12-07",
         "image": SITE + "/assets/og-image.png"},
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in cashier_faq]},
    ],
    og_type="article",
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / <a href="/blog">Blog</a> / Deposit &amp; Withdrawal Limits</p>
  <span class="eyebrow rv">↔️ Cashier Guide · Published 7 December 2026</span>
  <h1 class="rv d1">Roobet Limits, Fees &amp; <span class="grad">Processing Times</span></h1>
  <p class="lead rv d2">There is no trustworthy universal table for every Roobet account. Limits and availability change by asset, network, payment method and region. Here is what can be verified before money moves.</p>
</div></section>

<section style="padding-top:10px"><article class="wrap" style="max-width:900px">
  <div class="card rv" style="border-color:rgba(255,199,0,.35)"><h2 style="font-size:1.25rem;margin-bottom:10px">The safest short answer</h2><p>Open the cashier, select the exact currency, network and payment method, and read the minimum, fee and amount received before confirming. Screenshots and third-party tables become stale because network fees and payment availability change.</p></div>

  <h2 class="rv" style="margin-top:48px">What Changes the Limit or Fee?</h2>
  <div class="table-wrap rv"><table class="tbl"><thead><tr><th>Variable</th><th>Why it matters</th><th>Where to check</th></tr></thead><tbody>
    <tr><td><b>Currency</b></td><td>Each crypto or fiat method can have a different minimum.</td><td>The deposit or withdrawal screen for that balance.</td></tr>
    <tr><td><b>Network</b></td><td>The same token can move on different chains with different fees and address formats.</td><td>The network selector and final confirmation screen.</td></tr>
    <tr><td><b>Region</b></td><td>Bank, card and local payment options are not available everywhere.</td><td>The methods displayed to the signed-in account.</td></tr>
    <tr><td><b>Account status</b></td><td>Verification, security and compliance reviews can affect access.</td><td>Account notifications and official Roobet support.</td></tr>
    <tr><td><b>Recent deposit</b></td><td>Crypto deposits need confirmations and current wagering requirements must be met.</td><td>Cashier history and the withdrawal error message.</td></tr>
  </tbody></table></div>

  <h2 class="rv" style="margin-top:48px">Roobet Crypto Deposit Requirements</h2>
  <p class="rv" style="color:var(--muted)">A crypto deposit can appear before the blockchain has reached the confirmation threshold needed for withdrawal. Roobet's current guide lists one confirmation for BTC, LTC, XRP, TRX and DOGE, and three for ETH, USDT and USDC. Other supported assets and networks should be checked in the live cashier.</p>
  <p class="rv" style="color:var(--muted)">Always match both the asset and the network. Sending a token to an address on the wrong chain can make recovery difficult or impossible. Send a small test amount when using a new wallet or network.</p>

  <h2 class="rv" style="margin-top:48px">Wagering Before a Crypto Withdrawal</h2>
  <p class="rv" style="color:var(--muted)">Roobet's current cryptocurrency withdrawal instructions require at least 100% of the deposited crypto amount to be wagered before that balance can be withdrawn or tipped. That is an account and anti-money-laundering requirement; it is separate from the terms attached to any bonus or promotion.</p>
  <p class="rv" style="color:var(--muted)">If a deposit bonus is active, its own terms may impose additional conditions. Read the live bonus status instead of assuming the one-time deposit turnover is the only requirement.</p>

  <h2 class="rv" style="margin-top:48px">Withdrawal Fees: Platform Fee vs Network Fee</h2>
  <p class="rv" style="color:var(--muted)">For supported cryptocurrencies, Roobet says it does not add a withdrawal fee of its own. The blockchain still charges a network fee, and Roobet displays it at the bottom of the cashier withdrawal screen. That amount moves with the network and should be checked immediately before submission.</p>
  <p class="rv" style="color:var(--muted)">Card and cash methods are different. Roobet says a fee may apply depending on the method, issuing bank, provider and region. The cashier should show the withdrawal amount, applicable fee and total received before confirmation.</p>

  <h2 class="rv" style="margin-top:48px">How Long a Withdrawal Really Takes</h2>
  <p class="rv" style="color:var(--muted)">There are two separate stages: Roobet sending the transaction and the receiving wallet or bank crediting it. After a crypto withdrawal is sent, the account history provides a transaction ID. Use that ID in the correct blockchain explorer to see whether the transaction is pending or confirmed.</p>
  <ul class="rv" style="color:var(--muted);line-height:1.9"><li><b>No transaction ID:</b> the request may still be under account review or processing.</li><li><b>Transaction ID but no confirmations:</b> wait for the blockchain; support cannot force a block confirmation.</li><li><b>Confirmed on-chain but missing in the wallet:</b> check the receiving platform's confirmation requirement and selected network.</li><li><b>Fiat or bank method:</b> use the method-specific estimate shown during the transaction. Some methods can take business days.</li></ul>

  <h2 class="rv" style="margin-top:48px">Before You Press Withdraw</h2>
  <ol class="rv" style="color:var(--muted);line-height:1.9;padding-left:24px"><li>Confirm the destination supports the selected asset and network.</li><li>Check the full address; clipboard malware can replace it.</li><li>Read the current minimum, network fee and final amount received.</li><li>Confirm deposits have the required blockchain confirmations.</li><li>Complete any account verification request through Roobet itself.</li><li>Save the transaction ID and use the <a href="/how-to-withdraw-on-roobet" style="color:var(--gold);font-weight:700">full withdrawal troubleshooting guide</a> if the transfer stalls.</li></ol>

  <h2 class="rv" style="margin-top:48px">Official Sources and Review Date</h2>
  <p class="rv" style="color:var(--muted)">Reviewed 7 December 2026 against Roobet's official guides for <a href="https://help.roobet.com/en/articles/7046316-how-to-withdraw-via-cryptocurrency" target="_blank" rel="noopener noreferrer" style="color:var(--gold)">crypto withdrawals</a>, <a href="https://help.roobet.com/en/articles/4797515-does-roobet-charge-withdrawal-fees" target="_blank" rel="noopener noreferrer" style="color:var(--gold)">crypto withdrawal fees</a> and <a href="https://help.roobet.com/en/articles/8688816-card-withdrawal-fees-faq" target="_blank" rel="noopener noreferrer" style="color:var(--gold)">card withdrawal fees</a>. The live cashier controls if its figures differ.</p>

  <h2 class="rv" style="margin-top:48px">Limits and Fees FAQ</h2>
  <div class="faq rv" style="max-width:none">{cashier_faq_html}</div>
</article></section>
{cta_banner("Set Up the Account Before the Transfer","Use code DAILY only where eligible, enable 2FA and verify every cashier detail before sending funds.")}
""")

# ================= BLOG: ROOBET VS STAKE =================
comparison_faq = [
    ("Is Roobet or Stake better for rewards?", "They structure rewards differently. Roobet currently provides Instant Rakeback plus daily, weekly, monthly and Vault claims. Stake combines VIP progression, rakeback, weekly and monthly bonuses, reloads and promotions. The better fit depends on eligibility and the benefits visible in the actual account."),
    ("Which has faster crypto withdrawals, Roobet or Stake?", "Neither operator publishes one guaranteed speed for every asset and account. Both rely on blockchain settlement after their account and security checks. Compare the fee, network and status shown in each cashier."),
    ("Do Roobet and Stake require KYC?", "Both can require identity verification and additional documents. Roobet publishes Level 2 verification requirements, while Stake states that its compliance team can request documents at any time. Eligibility also varies by jurisdiction."),
    ("Does Stake charge crypto withdrawal fees?", "Stake publishes a currency-specific minimum and fee in its withdrawal interface and Help Center. Roobet says it does not add a platform fee to supported crypto withdrawals, but a blockchain network fee still applies."),
    ("Can I use Roobet or Stake in the United States?", "Do not assume so. Roobet lists the United States as a restricted region, and Stake.com eligibility is jurisdiction-specific. Check the operator's current terms for your physical location and do not use tools to bypass restrictions."),
]
comparison_faq_html = "".join(f'<details class="rv"><summary>{q}</summary><div class="a">{a}</div></details>' for q, a in comparison_faq)

PAGES["roobet-vs-stake-rewards-kyc-withdrawals.html"] = dict(
    title="Roobet vs Stake: Rewards, KYC & Withdrawals (2026)",
    desc="Roobet vs Stake compared in 2026: rewards, VIP programs, rakeback, KYC documents, crypto withdrawal requirements, minimums and fees.",
    kw="roobet vs stake, stake vs roobet, roobet rewards vs stake rewards, roobet kyc vs stake kyc, roobet withdrawal vs stake",
    schema=[
        {"@context": "https://schema.org", "@type": "Article",
         "headline": "Roobet vs Stake: Rewards, KYC and Withdrawals Compared",
         "description": "A neutral, source-checked comparison of Roobet and Stake account rewards, verification and crypto withdrawal processes.",
         "datePublished": "2026-12-07", "dateModified": "2026-12-07",
         "image": SITE + "/assets/og-image.png"},
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in comparison_faq]},
    ],
    og_type="article",
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / <a href="/blog">Blog</a> / Roobet vs Stake</p>
  <span class="eyebrow rv">⚖️ Casino Comparison · Published 7 December 2026</span>
  <h1 class="rv d1">Roobet vs Stake: <span class="grad">Rewards, KYC &amp; Withdrawals</span></h1>
  <p class="lead rv d2">Both are crypto-first casino platforms, but their reward schedules, verification flows and withdrawal fees are not identical. This comparison uses the operators' current help-centre documentation rather than promotional slogans.</p>
</div></section>

<section style="padding-top:10px"><article class="wrap" style="max-width:900px">
  <div class="card rv" style="border-color:rgba(255,199,0,.35)"><h2 style="font-size:1.25rem;margin-bottom:10px">Before comparing</h2><p>Availability, products and payment methods depend on physical location. Check each operator's current terms before creating an account. Do not use a VPN or false information to bypass regional or identity rules.</p></div>

  <h2 class="rv" style="margin-top:48px">Roobet vs Stake at a Glance</h2>
  <div class="table-wrap rv"><table class="tbl"><thead><tr><th>Area</th><th>Roobet</th><th>Stake</th></tr></thead><tbody>
    <tr><td><b>Reward structure</b></td><td>Instant Rakeback, daily, weekly and monthly rewards, Vault calendar, level-up bonuses and rakeboosts.</td><td>VIP progression, rakeback, weekly and monthly bonuses, reloads, level-up rewards and recurring promotions.</td></tr>
    <tr><td><b>Rakeback access</b></td><td>Current rewards page says active players can have Instant Rakeback available every 30 minutes.</td><td>Stake says rakeback can begin through an affiliate path or after reaching Bronze at $10,000 wagered.</td></tr>
    <tr><td><b>Identity documents</b></td><td>Level 2 accepts a passport, driver's licence or government-issued ID.</td><td>Accepts passport, national ID or driving licence and may request documents at any time.</td></tr>
    <tr><td><b>Crypto fee model</b></td><td>No added Roobet withdrawal fee for supported crypto; blockchain network fee is displayed.</td><td>Currency-specific minimum and withdrawal fee are displayed and published.</td></tr>
    <tr><td><b>Withdrawal security</b></td><td>Deposit confirmations, wagering eligibility and account checks apply.</td><td>Verified email plus 2FA, email or OAuth confirmation; account checks can apply.</td></tr>
  </tbody></table></div>

  <h2 class="rv" style="margin-top:48px">Rewards: Frequent Claims vs VIP Ladder</h2>
  <p class="rv" style="color:var(--muted)">Roobet's current system emphasizes frequent claim windows. Instant Rakeback is available every 30 minutes when earned, while daily, weekly and monthly rewards split between an immediate credit and a Vault calendar. Rakeboosts can temporarily increase Instant Rakeback, but only the highest active boost applies.</p>
  <p class="rv" style="color:var(--muted)">Stake's published structure is more visibly tied to its VIP ladder. Bronze begins at $10,000 wagered, with weekly boosts, rakeback, monthly offers and higher-level reloads or host service appearing through progression and eligibility. Stake currently describes casino rakeback as 3.5% of the game's house edge, not 3.5% of the amount wagered.</p>
  <p class="rv" style="color:var(--muted)">Neither structure guarantees that two players receive the same bonus. Recent wagering, game house edge, profit or loss, rank and current eligibility can affect offers. Compare the value actually displayed, not the longest feature list.</p>

  <h2 class="rv" style="margin-top:48px">KYC and Account Verification</h2>
  <p class="rv" style="color:var(--muted)">Roobet's Level 2 process accepts a passport, driver's licence or government-issued identity document and uses manual compliance review where necessary. Stake accepts an international passport, national ID or driving licence and explicitly reserves the right to request documentation at any time.</p>
  <p class="rv" style="color:var(--muted)">Verification can also be tied to specific features. For example, Roobet requires Level 2 to send or receive tips, while Stake lists identity requirements for certain bonuses and fiat withdrawal routes. Completing a basic check does not prevent either operator from requesting proof of address or source information later.</p>

  <h2 class="rv" style="margin-top:48px">Crypto Withdrawals, Minimums and Fees</h2>
  <p class="rv" style="color:var(--muted)">Roobet requires its current deposit wagering and network-confirmation conditions to be satisfied before supported crypto can be withdrawn or tipped. Roobet says it does not add its own supported-crypto withdrawal fee, although the network fee appears in the cashier.</p>
  <p class="rv" style="color:var(--muted)">Stake requires a verified email before withdrawal and asks for 2FA, an email code or OAuth confirmation. Stake publishes different minimums and fees for each currency and tells players to verify the current figure at the bottom of the withdrawal screen.</p>
  <p class="rv" style="color:var(--muted)">In both cases, the blockchain controls the final settlement after a transaction is broadcast. A platform marking a withdrawal “sent” does not mean the receiving wallet has reached its own confirmation threshold.</p>

  <h2 class="rv" style="margin-top:48px">Which Platform Fits Which Priority?</h2>
  <div class="table-wrap rv"><table class="tbl"><thead><tr><th>If you care most about…</th><th>Compare this first</th></tr></thead><tbody>
    <tr><td>Frequent reward claims</td><td>Roobet's current Instant Rakeback and Vault timers against Stake's rakeback access and VIP level.</td></tr>
    <tr><td>Published VIP progression</td><td>Stake's wager thresholds against the rewards and service shown in the Roobet account.</td></tr>
    <tr><td>Crypto withdrawal cost</td><td>The exact asset, network, minimum and final fee in each live cashier.</td></tr>
    <tr><td>Privacy</td><td>The current identity requirements and restricted-region terms — neither platform should be treated as “no KYC guaranteed.”</td></tr>
    <tr><td>Community rewards</td><td>RoobetHub's separate code DAILY leaderboard and milestones against any current Stake affiliate offer.</td></tr>
  </tbody></table></div>

  <h2 class="rv" style="margin-top:48px">Our Conclusion</h2>
  <p class="rv" style="color:var(--muted)">Roobet is the natural fit for players who value frequent reward visibility and the separate DailyGambling community programs available under code DAILY. Stake offers a clearly published VIP ladder and a broad set of recurring VIP promotions. Neither is “better” for every player, and neither reward system changes the underlying house edge of a casino game.</p>
  <p class="rv" style="color:var(--muted)">Choose only after confirming legal access, current KYC requirements, the games you actually want and the real cashier cost for your preferred asset. If Roobet fits those checks, review the <a href="/roobet-vault-instant-rakeback-guide" style="color:var(--gold);font-weight:700">Vault and Instant Rakeback guide</a> before deciding whether code <a href="{DAILY}" rel="nofollow sponsored" target="_blank" style="color:var(--gold);font-weight:700">DAILY</a> is relevant to you.</p>

  <h2 class="rv" style="margin-top:48px">Sources and Review Date</h2>
  <p class="rv" style="color:var(--muted)">Reviewed 7 December 2026 using the operators' official help centres: Roobet's <a href="https://help.roobet.com/en/articles/9546773-rewards-explained" target="_blank" rel="noopener noreferrer" style="color:var(--gold)">Rewards Explained</a>, <a href="https://help.roobet.com/en/articles/14709132-level-2-verification" target="_blank" rel="noopener noreferrer" style="color:var(--gold)">Level 2 Verification</a> and <a href="https://help.roobet.com/en/articles/7046316-how-to-withdraw-via-cryptocurrency" target="_blank" rel="noopener noreferrer" style="color:var(--gold)">crypto withdrawal guide</a>; plus Stake's <a href="https://help.stake.com/en/articles/4793501-what-is-the-stake-vip-program" target="_blank" rel="noopener noreferrer" style="color:var(--gold)">VIP program</a>, <a href="https://help.stake.com/en/articles/5886574-proof-of-identity-acceptable-documentation" target="_blank" rel="noopener noreferrer" style="color:var(--gold)">identity documents</a> and <a href="https://help.stake.com/en/articles/5091165-crypto-how-to-make-a-withdrawal" target="_blank" rel="noopener noreferrer" style="color:var(--gold)">withdrawal guide</a>.</p>

  <h2 class="rv" style="margin-top:48px">Roobet vs Stake FAQ</h2>
  <div class="faq rv" style="max-width:none">{comparison_faq_html}</div>
</article></section>
{cta_banner("Compare the Live Terms First","If Roobet is available in your region, review the current account rewards and the separate code DAILY community programs before depositing.")}
""")

# ================= BLOG: REWARDS VS RAKEBACK VS VIP =================
reward_layers_faq = [
    ("Are Roobet rewards and rakeback the same thing?", "Rakeback can be one part of the wider Roobet rewards system. The rewards area can also include Vault activity, boosts or time-based claims depending on the account and current program."),
    ("Does VIP rank guarantee the same reward for every player?", "No. Rank is one input, but current account activity, product use, eligibility and the live program terms can affect what appears. Check the authenticated rewards area."),
    ("Are creator-code rewards paid by Roobet?", "Some offers are platform benefits and others are separate community or affiliate promotions. Read the page for the specific offer and do not assume one program's rules apply to another."),
    ("Where should I check my current Roobet rewards?", "Use the authenticated Rewards area in your Roobet account for platform rewards and the official page for any separate creator or community promotion."),
]
reward_layers_faq_html = "".join(f'<details class="rv"><summary>{q}</summary><div class="a">{a}</div></details>' for q, a in reward_layers_faq)

PAGES["roobet-rewards-vs-rakeback-vip.html"] = dict(
    title="Roobet Rewards vs Rakeback vs VIP: Key Differences",
    desc="Roobet rewards, rakeback and VIP explained: what each layer does, where it appears, how creator-code perks differ and which terms to verify live.",
    kw="roobet rewards vs rakeback, roobet vip rewards, roobet rakeback explained, roobet rewards system",
    schema=[
        {"@context": "https://schema.org", "@type": "Article",
         "headline": "Roobet Rewards vs Rakeback vs VIP",
         "description": "A practical comparison of Roobet platform rewards, rakeback, VIP status and separate creator-code promotions.",
         "datePublished": "2026-11-24", "dateModified": "2026-11-24",
         "author": {"@type": "Organization", "name": "RoobetHub Editorial Team"},
         "publisher": {"@type": "Organization", "name": "RoobetHub", "url": SITE + "/"},
         "image": SITE + "/assets/og-image.png"},
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in reward_layers_faq]},
    ],
    og_type="article",
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / <a href="/blog">Blog</a> / Rewards vs Rakeback vs VIP</p>
  <span class="eyebrow rv">🧭 Rewards Guide · Published 24 November 2026</span>
  <h1 class="rv d1">Roobet Rewards vs <span class="grad">Rakeback vs VIP</span></h1>
  <p class="lead rv d2">These labels overlap in conversation, but they are not interchangeable. Here is how the platform reward system, VIP status and separate creator-code promotions fit together.</p>
</div></section>

<section style="padding-top:10px"><article class="wrap" style="max-width:900px">
  <div class="table-wrap rv"><table class="tbl"><thead><tr><th>Layer</th><th>What it describes</th><th>Where to verify it</th></tr></thead><tbody>
    <tr><td><b>Roobet rewards</b></td><td>The wider account reward area, which can include rakeback-related claims, Vault activity, boosts or other current benefits.</td><td>Your authenticated Roobet Rewards page.</td></tr>
    <tr><td><b>Rakeback</b></td><td>A return linked to eligible wagering and the current platform formula. It is one reward type, not the name of every benefit.</td><td>The live account reward details and current official terms.</td></tr>
    <tr><td><b>VIP rank</b></td><td>Account progression or status based on the current VIP system. Rank can affect access or reward calculations.</td><td>Your account profile, VIP area and official program rules.</td></tr>
    <tr><td><b>Creator-code perks</b></td><td>Separate partner-funded rewards such as community races, milestones, merchandise or promotions.</td><td>The specific creator or affiliate offer page.</td></tr>
  </tbody></table></div>

  <h2 class="rv" style="margin-top:48px">Roobet Rewards Is the Umbrella</h2>
  <p class="rv" style="color:var(--muted)">“Rewards” is the broadest label. It can refer to the benefits surfaced inside the account reward area, not one fixed payment with one universal schedule. The exact mix visible to a player can change with the current program, eligibility, activity and operator settings.</p>
  <p class="rv" style="color:var(--muted)">That is why an old screenshot is weak evidence. A guide can explain what a reward type means, but the authenticated account is the authority for whether a claim is available now, how it is calculated and when it expires.</p>

  <h2 class="rv" style="margin-top:48px">Rakeback Is One Reward Type</h2>
  <p class="rv" style="color:var(--muted)">Rakeback is generally tied to eligible wagering and the platform's current calculation. It returns part of the value generated by play; it does not remove the house edge or make the next wager positive expectation. A visible percentage should never be copied from another account or assumed to apply forever.</p>
  <p class="rv" style="color:var(--muted)">Roobet's reward presentation has used terms including rakeback, cashback, the Vault and boosts. These can describe connected parts of a system, but they do not all mean the same thing. Our <a href="/roobet-rakeback-cashback-bonus-schedule" style="color:var(--gold);font-weight:700">rakeback and bonus guide</a> explains the recurring schedule, while the <a href="/roobet-vault-instant-rakeback-guide" style="color:var(--gold);font-weight:700">Vault and Instant Rakeback guide</a> maps the current claim windows and expiry rules.</p>

  <h2 class="rv" style="margin-top:48px">VIP Rank Is Status, Not a Single Bonus</h2>
  <p class="rv" style="color:var(--muted)">VIP rank tracks progression under the platform's current program. A higher rank may influence access, calculations or service, but the rank badge itself is not a cash balance and does not guarantee the same payment to every account.</p>
  <p class="rv" style="color:var(--muted)">Two players with the same visible rank can still have different recent activity or eligibility. Use the <a href="/roobet-vip-program-rank-system" style="color:var(--gold);font-weight:700">VIP rank guide</a> to understand the structure, then check the live account for the actual reward.</p>

  <h2 class="rv" style="margin-top:48px">Creator-Code Rewards Are a Separate Layer</h2>
  <p class="rv" style="color:var(--muted)">RoobetHub's community rewards under code <b>DAILY</b> are partner promotions. They can include leaderboards, wager milestones, merchandise, free-spin offers or short-run events described on this site. Those offers sit beside the platform's own rewards; they do not replace Roobet's Vault, change a casino game's RTP or override account eligibility.</p>
  <p class="rv" style="color:var(--muted)">Each promotion needs its own rules: eligible code, dates, qualifying activity, verification method and claim process. A player can qualify for a platform reward but not a community offer, or the reverse. Never combine two sets of terms into one promised payout.</p>

  <h2 class="rv" style="margin-top:48px">A Practical Example</h2>
  <div class="table-wrap rv"><table class="tbl"><thead><tr><th>What appears</th><th>Which layer is it?</th><th>Best next step</th></tr></thead><tbody>
    <tr><td>A claim inside the Roobet Rewards page</td><td>Platform reward</td><td>Read the amount, timer and terms inside the account.</td></tr>
    <tr><td>A VIP rank increase</td><td>Status progression</td><td>Open the VIP area to see what the rank currently changes.</td></tr>
    <tr><td>A DAILY wager leaderboard prize</td><td>Creator-code promotion</td><td>Check the live leaderboard rules and claim instructions on RoobetHub.</td></tr>
    <tr><td>A temporary public promo code</td><td>Campaign claim</td><td>Read its eligibility and claim limit; do not confuse it with the affiliate code.</td></tr>
  </tbody></table></div>

  <h2 class="rv" style="margin-top:48px">What to Check Before Counting a Reward</h2>
  <ol class="rv" style="color:var(--muted);line-height:1.8">
    <li>Which program is paying it: Roobet, a public campaign or a creator partner?</li>
    <li>Is the account eligible under the live terms?</li>
    <li>Is the reward automatic, manually claimed or subject to verification?</li>
    <li>Does it expire or depend on a current promotion window?</li>
    <li>Is the displayed value cash, bonus balance, free spins, merchandise or leaderboard credit?</li>
  </ol>
  <p class="rv" style="color:var(--muted)">If any answer is unclear, use the authenticated account or official support for platform rewards and the <a href="/contact" style="color:var(--gold);font-weight:700">RoobetHub contact page</a> for a community offer. Do not send identity documents through community chat.</p>

  <h2 class="rv" style="margin-top:48px">Rewards FAQ</h2>
  <div class="faq">{reward_layers_faq_html}</div>

  <div class="cta-banner rv" style="margin-top:48px"><h2>Compare the Current Reward Pages</h2><p class="lead">Start with the platform explanation, then read the separate community terms for code DAILY.</p><div class="hero-cta" style="justify-content:center"><a class="btn btn-gold btn-lg" href="/roobet-rewards">Roobet rewards system {ARR}</a><a class="btn btn-ghost btn-lg" href="/roobet-rewards-guide">Complete rewards guide</a></div></div>
</article></section>
""")

# ================= BLOG: PROMO CODES VS REFERRAL / AFFILIATE CODES =================
promo_code_faq = [
    ("What is the difference between a Roobet promo code and a referral code?", "A promo code is a limited claim that can award a small balance or free spins when eligible. A referral code identifies the person who referred a new account and must be set within the first 24 hours. Roobet treats them as different code types even though both are entered through the promo area."),
    ("Can I use more than one Roobet referral code?", "No. Roobet's current referral guidance says a referral can only be set once and cannot be changed after submission."),
    ("Why does my Roobet promo code say it does not exist?", "The code may be mistyped, expired, removed after its claim limit was reached, or restricted to depositors who met recent activity requirements. Check the exact characters and the original promotion terms."),
    ("Does code DAILY count as a promo code?", "DAILY is our affiliate code. It identifies the referring partner and connects eligible players to the RoobetHub community rewards described on this site. It is not a promise that every temporary public promo code will also be available."),
    ("When must I enter a Roobet referral code?", "Roobet's current Help Center says a referrer must be set within the first 24 hours after account creation. After that window the referral code will not work."),
]
promo_code_faq_html = "".join(f'<details class="rv"><summary>{q}</summary><div class="a">{a}</div></details>' for q, a in promo_code_faq)

PAGES["roobet-promo-codes-vs-referral-codes.html"] = dict(
    title="Roobet Promo Codes vs Referral & Affiliate Codes (2026)",
    desc="Roobet promo codes, referral codes and affiliate codes explained: what each code does, when it must be entered, claim limits and common error messages.",
    kw="roobet promo code, roobet referral code, roobet affiliate code, roobet code daily, roobet promo code not working",
    schema=[
        {"@context": "https://schema.org", "@type": "Article",
         "headline": "Roobet Promo Codes vs Referral and Affiliate Codes",
         "description": "The practical differences between Roobet promo, referral and affiliate codes, based on Roobet's current Help Center guidance.",
         "datePublished": "2026-11-16", "dateModified": "2026-11-16",
         "author": {"@type": "Organization", "name": "RoobetHub Editorial Team"},
         "publisher": {"@type": "Organization", "name": "RoobetHub", "url": SITE + "/"},
         "image": SITE + "/assets/og-image.png"},
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in promo_code_faq]},
    ],
    og_type="article",
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / <a href="/blog">Blog</a> / Promo Codes vs Referral Codes</p>
  <span class="eyebrow rv">🎟️ Code Guide · Published 16 November 2026</span>
  <h1 class="rv d1">Roobet Promo Codes vs <span class="grad">Referral &amp; Affiliate Codes</span></h1>
  <p class="lead rv d2">They share one redemption box, but they do not do the same job. Here is what each Roobet code changes, when it must be entered and why a rejected code may not be broken.</p>
</div></section>

<section style="padding-top:10px"><article class="wrap" style="max-width:900px">
  <div class="table-wrap rv"><table class="tbl"><thead><tr><th>Code type</th><th>What it does</th><th>Main limitation</th></tr></thead><tbody>
    <tr><td><b>Promo code</b></td><td>Temporary claim for an eligible balance reward or free spins.</td><td>Can expire, reach a claim limit or require recent depositing or wagering.</td></tr>
    <tr><td><b>Referral code</b></td><td>Connects a new account to the player who referred it.</td><td>Must currently be set within 24 hours and cannot later be changed.</td></tr>
    <tr><td><b>Affiliate code</b></td><td>Connects an account to a professional partner and that partner's eligible offers.</td><td>Offer terms still apply; the code does not override account or regional eligibility.</td></tr>
  </tbody></table></div>

  <h2 class="rv" style="margin-top:48px">How Roobet Promo Codes Work</h2>
  <p class="rv" style="color:var(--muted)">Roobet describes promo codes as limited claims that usually award free spins or a small balance. Some are open to non-depositors; others require a deposit or a specified amount of recent activity. Because campaigns can have a fixed number of claims, a real code can stop working after the allocation is gone.</p>
  <p class="rv" style="color:var(--muted)">A message that the code does not exist can therefore mean more than a typo: the code may have expired or been removed. Return to the original source of the offer rather than trying random variations or third-party “generator” pages.</p>

  <h2 class="rv" style="margin-top:48px">How Referral Codes Differ</h2>
  <p class="rv" style="color:var(--muted)">A referral code is not a one-off giveaway. It identifies the account that introduced you to Roobet. Roobet's current referral article says it must be set within the first 24 hours after account creation, can only be submitted once and cannot be changed afterwards.</p>
  <p class="rv" style="color:var(--muted)">That permanence is why the code should be checked before submission. Do not open a second account to correct a referral: multiple accounts can create a larger compliance problem.</p>

  <h2 class="rv" style="margin-top:48px">Where Affiliate Code DAILY Fits</h2>
  <p class="rv" style="color:var(--muted)"><a href="{DAILY}" rel="nofollow sponsored" target="_blank" style="color:var(--gold);font-weight:700">DAILY</a> is the RoobetHub affiliate code. Using it connects eligible players to the partner relationship behind this site and to the separate community benefits published here, including the <a href="/leaderboard" style="color:var(--gold)">$50,000 leaderboard</a>, <a href="/wager-milestones" style="color:var(--gold)">wager milestones</a> and supported reward claims.</p>
  <div class="card rv" style="border-color:rgba(255,199,0,.35)"><h3>What DAILY does not do</h3><p>It does not bypass KYC, regional rules, deposit or wagering requirements. It does not guarantee a temporary public promo, a particular reward amount or a withdrawal outcome. Current offer terms and the authenticated Roobet account screen remain decisive.</p></div>

  <h2 class="rv" style="margin-top:48px">Troubleshooting a Code That Will Not Work</h2>
  <ol class="rv" style="color:var(--muted);line-height:1.9;padding-left:24px"><li>Copy the code from its original source and check every character.</li><li>Confirm whether it is a promo, referral or affiliate code.</li><li>Check the claim deadline, deposit requirement and recent-activity requirement.</li><li>For a referral, confirm the account is still inside Roobet's current 24-hour window.</li><li>Do not create a duplicate account. Use Roobet's official Help Center if the account state is unclear.</li></ol>

  <h2 class="rv" style="margin-top:48px">Sources and Review Standard</h2>
  <p class="rv" style="color:var(--muted)">This guide was checked on 16 November 2026 against Roobet's official <a href="{ROOBET_PROMO_SOURCE}" target="_blank" rel="noopener noreferrer" style="color:var(--gold)">Promo Codes Explained</a> and <a href="{ROOBET_REFERRALS_SOURCE}" target="_blank" rel="noopener noreferrer" style="color:var(--gold)">Referrals Explained</a> articles. Roobet can change eligibility and redemption flows; use the current terms shown in your account.</p>

  <h2 class="rv" style="margin-top:48px">Promo and Referral Code FAQ</h2>
  <div class="faq rv" style="max-width:none">{promo_code_faq_html}</div>
  <p class="rv" style="color:var(--muted);margin-top:30px">Next, read the <a href="/roobet-rakeback-cashback-bonus-schedule" style="color:var(--gold);font-weight:700">Roobet Vault and bonus schedule</a> or the <a href="/roobet-rewards-guide" style="color:var(--gold);font-weight:700">complete Roobet rewards guide</a>.</p>
</article></section>
{cta_banner("Use the Right Code Once","Join with code DAILY only if it fits your account and region, then review every current offer term before depositing.")}
""")

deposit_faq = [
    ("How long do Roobet deposits take?", "Crypto deposits are credited after network confirmation — usually within a few minutes. Bitcoin can take longer during network congestion; coins like Litecoin and Solana are typically near-instant."),
    ("Do I need to verify my account before depositing?", "You can deposit quickly after signing up, but verification (KYC) is required to withdraw — it's smart to complete it upfront. Our step-by-step guide at HowToKYC.com walks you through the whole process."),
    ("What is the minimum deposit on Roobet?", "Minimums are small and vary by cryptocurrency. New players on code DAILY get a 20% welcome match on their deposit, up to $500 in bonus — the cap is reached on a $2,500 deposit."),
    ("How many confirmations does an ETH deposit need on Roobet?", "Three. Roobet's Help Center credits ETH, USDT and USDC deposits after 3 blockchain confirmations, and Bitcoin and XRP after 1. Send on the network Roobet shows for your deposit address, and only send supported coins — other tokens sent to the address are lost."),
    ("Can I deposit on Roobet without crypto?", "Yes — Roobet lets you buy crypto directly in the deposit window with a card via third-party on-ramp providers, which then credits your balance."),
]
deposit_faq_html = "".join(f'<details class="rv"><summary>{q}</summary><div class="a">{a}</div></details>' for q, a in deposit_faq)

PAGES["how-to-deposit-on-roobet.html"] = dict(
    title="How to Deposit on Roobet — Step-by-Step Guide (2026)",
    desc="How to deposit on Roobet in 2026: create your account with code DAILY, pick a crypto or buy with card, send your deposit and get a 20% match plus up to 500 free spins. Full step-by-step guide.",
    kw="how to deposit on roobet, roobet deposit, roobet deposit methods, roobet crypto deposit, roobet minimum deposit, roobet buy crypto with card",
    schema=[
        {"@context": "https://schema.org", "@type": "Article",
         "headline": "How to Deposit on Roobet — Step-by-Step Guide",
         "datePublished": "2026-07-21", "dateModified": "2026-12-10",
         "author": {"@type": "Organization", "name": "RoobetHub"},
         "publisher": {"@type": "Organization", "name": "RoobetHub", "logo": {"@type": "ImageObject", "url": SITE + "/assets/rh-logo-512.png"}},
         "image": SITE + "/assets/og-image.png"},
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in deposit_faq]},
    ],
    og_type="article",
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / <a href="/blog">Blog</a> / How to Deposit on Roobet</p>
  <span class="eyebrow rv">💳 Guide · 5 min read</span>
  <h1 class="rv d1">How to Deposit on <span class="grad">Roobet</span></h1>
  <p class="lead rv d2">Everything you need to make your first deposit — from creating your account to the 20% deposit match and up to 500 free spins on top of it. Updated December 2026.</p>
</div></section>

<section style="padding-top:10px"><div class="wrap" style="max-width:860px">
  <h2 class="rv">Step 1 — Create Your Account</h2>
  <p class="rv" style="color:var(--muted);margin:12px 0 30px">Head to Roobet using code <a href="{DAILY}" rel="nofollow sponsored" target="_blank" style="color:var(--gold);font-weight:700">DAILY</a> and create your account — it takes under a minute. Signing up under our code activates your +10% welcome rakeboost for 24 hours and makes every deposit count toward the <a href="/free-spins" style="color:var(--gold);font-weight:700">exclusive free spins bonus</a>, the <a href="/leaderboard" style="color:var(--gold);font-weight:700">$50K leaderboard</a> and <a href="/wager-milestones" style="color:var(--gold);font-weight:700">wager milestones</a>.</p>

  <h2 class="rv">Step 2 — Verify Your Account (KYC)</h2>
  <p class="rv" style="color:var(--muted);margin:12px 0 30px">You'll need to verify your identity to withdraw, so it's smartest to do it before your first deposit. It's a one-time process — ID plus a few details. Our sister site <a href="{KYC}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">HowToKYC.com</a> has the full step-by-step walkthrough. Stuck? Message our <a href="{TELEGRAM}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">VIP team on Telegram</a>.</p>

  <h2 class="rv">Step 3 — Choose Your Deposit Method</h2>
  <p class="rv" style="color:var(--muted);margin:12px 0 20px">Open your wallet (top of the screen) and hit Deposit. Roobet is crypto-first, and you have two routes:</p>
  <div class="cards c2 rv" style="margin-bottom:30px">
    <div class="card"><div class="glow"></div><div class="ic">🪙</div><h3>Already Have Crypto</h3><p>Pick your coin — Bitcoin, Ethereum, Litecoin, USDT and other major cryptocurrencies are supported. Roobet shows you a deposit address and QR code for that coin.</p></div>
    <div class="card"><div class="glow"></div><div class="ic">💳</div><h3>Buy With Card</h3><p>No crypto? Use the buy-crypto option in the deposit window — a third-party on-ramp lets you purchase with a card, and it credits straight to your balance.</p></div>
  </div>

  <h2 class="rv">Step 4 — Send Your Deposit</h2>
  <div style="display:grid;gap:12px;margin:20px 0 30px">
    <div class="mile rv"><span class="amt">4.1</span><p style="flex:1;color:var(--muted)">Copy the deposit address (or scan the QR) for your chosen coin.</p></div>
    <div class="mile rv d1"><span class="amt">4.2</span><p style="flex:1;color:var(--muted)"><b style="color:var(--text)">Double-check the network.</b> Sending on the wrong network (e.g. USDT on the wrong chain) can lose your funds — match the network Roobet shows exactly.</p></div>
    <div class="mile rv d2"><span class="amt">4.3</span><p style="flex:1;color:var(--muted)">Send from your wallet or exchange. Account for the network fee so the full amount you intend arrives.</p></div>
    <div class="mile rv d3"><span class="amt">4.4</span><p style="flex:1;color:var(--muted)">Wait for confirmation — usually minutes. Your balance updates automatically.</p></div>
  </div>

  <h2 class="rv" id="eth">Depositing Ethereum (ETH)</h2>
  <p class="rv" style="color:var(--muted);margin:12px 0 20px">Roobet's Help Center lists Ethereum as <b style="color:var(--text)">ETH/Base/Arbitrum</b>, so you can fund your account with ETH as well as the USDT and USDC stablecoins. The flow is the same as any coin, with a few ETH-specific points:</p>
  <div style="display:grid;gap:12px;margin:0 0 20px">
    <div class="mile rv"><span class="amt">1</span><p style="flex:1;color:var(--muted)">Open <b style="color:var(--text)">Cashier &rarr; Deposit</b>, choose Ethereum and copy your Roobet deposit address.</p></div>
    <div class="mile rv d1"><span class="amt">2</span><p style="flex:1;color:var(--muted)"><b style="color:var(--text)">Send on the network Roobet shows for that address.</b> Base and Arbitrum are separate networks from Ethereum mainnet &mdash; send from the same one, not just to the same-looking address.</p></div>
    <div class="mile rv d2"><span class="amt">3</span><p style="flex:1;color:var(--muted)">Paste the address into your wallet's send field, enter the amount and send. Gas is paid by the sending wallet, and a higher fee confirms faster.</p></div>
    <div class="mile rv d3"><span class="amt">4</span><p style="flex:1;color:var(--muted)">Your balance is credited after <b style="color:var(--text)">3 confirmations</b> &mdash; the same as USDT and USDC. Track the transaction on Etherscan with its transaction hash.</p></div>
  </div>
  <p class="rv" style="color:var(--muted);margin:0 0 14px"><b style="color:var(--text)">Only send supported coins.</b> Roobet accepts BTC, USDT, USDC, ETH, SOL, SUI, BNB, XRP, TRX, LTC and DOGE. Any other token sent to your ETH address is lost and isn't credited &mdash; so no other ERC-20 tokens, NFTs or wrapped coins.</p>
  <p class="rv" style="color:var(--muted);margin:0 0 14px">Before you can withdraw or tip, you need to wager 100% of the crypto deposit. See the <a href="/roobet-wagering-requirements" style="color:var(--gold);font-weight:700">wagering requirements guide</a>, and the <a href="/roobet-deposit-withdrawal-limits-fees-times" style="color:var(--gold);font-weight:700">limits, fees and times guide</a> for the withdrawal side.</p>
  <p class="rv" style="color:var(--muted);font-size:.9rem;margin:0 0 30px">Sources reviewed 10 December 2026: <a href="https://help.roobet.com/en/articles/4665363-depositing-to-roobet-using-cryptocurrency" target="_blank" rel="noopener">depositing with cryptocurrency</a>, <a href="https://help.roobet.com/en/articles/4694060-i-have-not-received-my-crypto-deposit" target="_blank" rel="noopener">crypto deposit not received</a>, <a href="https://help.roobet.com/en/articles/7046316-how-to-withdraw-via-cryptocurrency" target="_blank" rel="noopener">crypto withdrawals</a>.</p>

  <h2 class="rv">Step 5 — Make Your Deposit Work Harder</h2>
  <p class="rv" style="color:var(--muted);margin:12px 0 20px">This is where playing under code DAILY pays off. Your deposit gets a match straight away, and free spins unlock as your <b style="color:var(--text)">all-time</b> wager grows:</p>
  <div class="cards c3 rv" style="margin-bottom:30px">
    <div class="card center" style="border-color:rgba(255,199,0,.5)"><p class="amount">20% Match</p><p style="color:var(--muted)">Up to $500 &middot; no wagering &middot; maxes out on a $2,500 deposit</p></div>
    <div class="card center"><p class="amount">100 Spins</p><p style="color:var(--muted)">$10,000 wagered all-time &middot; $2 each</p></div>
    <div class="card center"><p class="amount">500 Spins</p><p style="color:var(--muted)">$50,000 wagered all-time &middot; $2 each</p></div>
  </div>
  <p class="rv" style="color:var(--muted);margin-bottom:30px">Every dollar you then wager counts toward the <a href="/leaderboard" style="color:var(--gold);font-weight:700">$50,000 monthly leaderboard</a>, <a href="/wager-milestones" style="color:var(--gold);font-weight:700">$11,350 in wager milestones</a> and <a href="/elite-points" style="color:var(--gold);font-weight:700">ELITE Points</a> — all at the same time.</p>

  <h2 class="rv" style="margin-bottom:20px">Deposit FAQ</h2>
  <div class="faq rv" style="max-width:none">{deposit_faq_html}</div>
</div></section>

{cta_banner("Ready for Your First Deposit?","Join with code DAILY, take the 20% match, and unlock up to 500 free spins as you play.")}
""")

kyc_faq = [
    ("Does Roobet require ID?", "Yes, for full account access. Roobet's Level 2 verification asks for a passport, driving licence or other government-issued ID, uploaded as a front-and-back image in your account settings. Follow the verification requirements shown in your account before relying on access to deposits, play or withdrawals."),
    ("At what amount does Roobet make you verify?", "The official Level 2 guide does not provide a universal monetary threshold. Follow the request in your own account; completing verification early does not guarantee that later reviews will not be needed."),
    ("Can you use Roobet without verifying your identity?", "Do not assume an unverified account has unrestricted access. Check the current requirements in your account settings and contact official support if a feature or withdrawal is blocked."),
    ("Which ID documents does Roobet accept?", "Roobet's official Level 2 article lists three: a passport, a driving licence, or a government-issued identification document. Upload a clear front-and-back image of the original — not a photocopy — through roobet.com account settings."),
    ("How long does Roobet verification take?", "There is no guaranteed time. Roobet says its compliance team reviews documents daily and will contact you after manual review if anything else is needed. Clear photos and matching account details help reviewers assess your documents, but do not guarantee a turnaround."),
    ("My Roobet KYC got rejected — what now?", "Re-upload a sharp, glare-free image of the original document with all four corners visible, and make sure your account name and date of birth match it exactly. If it is still rejected, contact Roobet's official Help Center. Never send ID images to anyone over Telegram, Discord or email."),
]
kyc_faq_html = "".join(f'<details class="rv"><summary>{q}</summary><div class="a">{a}</div></details>' for q, a in kyc_faq)

PAGES["how-to-kyc-on-roobet.html"] = dict(
    title="Does Roobet Require ID? Roobet KYC Guide (2026)",
    desc="Does Roobet require ID? Yes — here's which documents Roobet accepts, when it asks you to verify, how long review takes and how to fix a rejected KYC.",
    kw="does roobet require id, roobet kyc, roobet verification, roobet identity verification, do you need id for roobet, roobet level 2 verification, roobet kyc rejected",
    schema=[
        {"@context": "https://schema.org", "@type": "Article",
         "headline": "Does Roobet Require ID? Roobet KYC & Verification Guide",
         "datePublished": "2026-07-21", "dateModified": "2026-11-25",
         "author": {"@type": "Organization", "name": "RoobetHub"},
         "publisher": {"@type": "Organization", "name": "RoobetHub", "logo": {"@type": "ImageObject", "url": SITE + "/assets/rh-logo-512.png"}},
         "image": SITE + "/assets/og-image.png"},
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in kyc_faq]},
    ],
    og_type="article",
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / <a href="/blog">Blog</a> / How to KYC on Roobet</p>
  <span class="eyebrow rv">🪪 Guide · 6 min read · Updated 25 November 2026</span>
  <h1 class="rv d1">Does Roobet Require ID? <span class="grad">Roobet KYC</span> Explained</h1>
  <p class="lead rv d2">What Roobet asks for, when it asks, how long review takes and how to prepare a clear document submission &mdash; checked against Roobet's official Help Center.</p>
</div></section>

<section style="padding-top:10px"><div class="wrap" style="max-width:860px">
  <h2 class="rv">Does Roobet Require ID?</h2>
  <p class="rv" style="color:var(--text);margin:12px 0 14px;font-size:17px"><b>Yes.</b> Roobet's Level 2 verification requires a <b>passport, driving licence or other government-issued ID</b>, uploaded as a front-and-back image in your account settings. Follow the requirements displayed in your account before assuming that deposits, play or withdrawals are available.</p>
  <p class="rv" style="color:var(--muted);margin:0 0 30px">KYC (&ldquo;Know Your Customer&rdquo;) is the identity check licensed casinos run to prevent fraud and protect accounts. Source: Roobet's official <a href="https://help.roobet.com/en/articles/14709132-level-2-verification" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">Level 2 Verification</a> article. For a full illustrated walkthrough, our sister site <a href="{KYC}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">HowToKYC.com</a> covers every screen.</p>

  <h2 class="rv">When Does Roobet Make You Verify?</h2>
  <p class="rv" style="color:var(--muted);margin:12px 0 14px">The official Level 2 guide <b>does not state a universal monetary threshold</b>. Check your account settings and any official compliance request. Review verification requirements:</p>
  <ul class="rv" style="color:var(--muted);margin:0 0 14px 20px;line-height:1.8">
    <li>When you request a <a href="/how-to-withdraw-on-roobet" style="color:var(--gold)">withdrawal</a>, if your account shows a verification requirement</li>
    <li>When you want to use features that need Level 2, such as <a href="/when-can-you-receive-tips-roobet" style="color:var(--gold)">receiving tips</a></li>
    <li>During a routine or manual account review</li>
  </ul>
  <p class="rv" style="color:var(--muted);margin:0 0 30px">Do not rely on an unofficial dollar threshold to decide whether you need KYC. Verification and withdrawal approval are separate checks; more information may be requested later.</p>

  <h2 class="rv">Documents Roobet Accepts</h2>
  <div class="cards c3 rv" style="margin:20px 0 14px">
    <div class="card center"><div class="glow"></div><div class="ic">🛂</div><h3>Passport</h3><p>Valid, undamaged, photo page clearly readable.</p></div>
    <div class="card center"><div class="glow"></div><div class="ic">🚗</div><h3>Driving Licence</h3><p>Front and back, all four corners in frame.</p></div>
    <div class="card center"><div class="glow"></div><div class="ic">🪪</div><h3>Government ID</h3><p>A national ID card or other government-issued document.</p></div>
  </div>
  <p class="rv" style="color:var(--muted);margin:0 0 30px">Roobet asks for a <b>front-and-back image</b> of the document. Depending on your account, compliance may request more information after manual review. Full checklist with examples: <a href="https://www.howtokyc.com/roobet-verification-documents" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">Roobet verification documents</a>.</p>

  <h2 class="rv">How to Verify on Roobet, Step by Step</h2>
  <div style="display:grid;gap:12px;margin:20px 0 30px">
    <div class="mile rv"><span class="amt">Step 1</span><p style="flex:1;color:var(--muted)">Check that Roobet is available where you live &mdash; see our <a href="/roobet-restricted-countries" style="color:var(--gold);font-weight:700">restricted countries guide</a>. Never use a VPN or false details; it will fail KYC and can lock the account.</p></div>
    <div class="mile rv d1"><span class="amt">Step 2</span><p style="flex:1;color:var(--muted)">Sign up with your real legal name, date of birth and address &mdash; join with code <a href="{DAILY}" rel="nofollow sponsored" target="_blank" style="color:var(--gold);font-weight:700">DAILY</a> to stack the rewards.</p></div>
    <div class="mile rv d2"><span class="amt">Step 3</span><p style="flex:1;color:var(--muted)">Go to <b>Account Settings &rarr; Verification</b> on roobet.com and upload a clear front-and-back image of your ID. Good light, no glare, nothing cropped.</p></div>
    <div class="mile rv d3"><span class="amt">Step 4</span><p style="flex:1;color:var(--muted)">Wait for review. Roobet's compliance team reviews documents daily and will contact you if anything else is needed.</p></div>
  </div>

  <h2 class="rv">How Long Does Roobet Verification Take?</h2>
  <p class="rv" style="color:var(--muted);margin:12px 0 30px">There is no guaranteed turnaround. Submit readable documents and matching details; the official guide does not promise a fixed review deadline. What slows it down and when to chase support: <a href="https://www.howtokyc.com/roobet-kyc-verification-time" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">Roobet KYC verification time</a>.</p>

  <h2 class="rv">Pass It First Try</h2>
  <p class="rv" style="color:var(--muted);margin:12px 0 14px">Check for blurry or cropped photos, expired documents, and differences between your account details and ID. Correcting those issues can make a submission easier to assess, but compliance may still request more information.</p>
  <p class="rv" style="color:var(--muted);margin:0 0 30px">Still stuck? Work through <a href="https://www.howtokyc.com/roobet-verification-problems" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">Roobet verification problems</a>, then contact <a href="https://help.roobet.com/en/" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">Roobet's Help Center</a>. Our <a href="{TELEGRAM}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">VIP team on Telegram</a> can point you in the right direction, but no affiliate can approve KYC &mdash; and <b>never send ID images to anyone in chat</b>. Lock the account down too: <a href="/how-to-enable-roobet-2fa" style="color:var(--gold);font-weight:700">enable Roobet 2FA</a>.</p>

  <h2 class="rv" style="margin-bottom:20px">Roobet KYC FAQ</h2>
  <div class="faq rv" style="max-width:none">{kyc_faq_html}</div>

  <p class="rv" style="color:var(--muted);margin-top:30px">Verified and ready? Next up: <a href="/how-to-deposit-on-roobet" style="color:var(--gold);font-weight:700">how to make your first deposit</a> — and how to turn it into a 20% match plus free spins.</p>
</div></section>

{cta_banner("Verified? Time to Get Rewarded.","Join with code DAILY — your wagers count toward the $50K leaderboard from the very first spin.")}
""")

# ================= BLOG: ROOBET REWARDS GUIDE =================
rw_faq = [
    ("Is there a Roobet deposit bonus?", "Yes — under code DAILY you get a 20% deposit match up to $500, reached on a $2,500 deposit. Free spins then unlock with your all-time wager: 100 spins at $10,000 and 500 spins at $50,000, each worth $2. New sign-ups also get a +10% welcome rakeboost for 24 hours."),
    ("Does Roobet have cashback?", "Yes — Roobet's cashback is called Instant Rakeback: a percentage of every wager comes back to you, claimable every 30 minutes, and it never expires. Part credits instantly and part flows to your Vault, which unlocks 3 claims per day. Rakeboosts of up to +20% multiply it."),
    ("When does Roobet release the monthly bonus?", "The monthly bonus is released on the 1st of every month at midnight UTC. The weekly bonus drops every Saturday at 7 PM EST / midnight UTC, and the daily bonus can be claimed every 24 hours at midnight UTC."),
    ("How does the Roobet VIP program and rank system work?", "Wagering levels up your account, and every rank-up pays a level-up bonus plus a +10% rakeboost for 60 minutes — the higher your level, the bigger your daily, weekly and monthly bonus percentages. Already VIP at another casino? You can transfer your status directly to Roobet under code DAILY or ELITE."),
    ("What extra rewards do DAILY and ELITE players get?", "On top of Roobet's own system: the $50,000 monthly wager leaderboard, up to $11,350 in wager milestones, exclusive free spins, Max Win Merch, ELITE Points redeemable for real prizes, slot challenges and " + RAFFLE_IN_LIST.rstrip(", ") + " — about $100,000 in total monthly rewards."),
]
rw_faq_html = "".join(f'<details class="rv"><summary>{q}</summary><div class="a">{a}</div></details>' for q, a in rw_faq)

PAGES["roobet-rewards-guide.html"] = dict(
    title="Roobet Rewards Guide 2026 — Rakeback, Cashback & VIP",
    desc="Every Roobet reward explained: rakeback and cashback every 30 minutes, the deposit bonus, daily/weekly/monthly bonus release times, the VIP program and rank system, and $100,000 in extra monthly rewards with code DAILY or ELITE.",
    kw="roobet rewards, roobet deposit bonus, roobet cashback, roobet rakeback, roobet vip program, roobet vip, roobet rank system, when does roobet release monthly bonus",
    schema=[
        {"@context": "https://schema.org", "@type": "Article",
         "headline": "Roobet Rewards: The Complete 2026 Guide",
         "datePublished": "2026-08-07", "dateModified": "2026-11-12",
         "author": {"@type": "Organization", "name": "RoobetHub"},
         "publisher": {"@type": "Organization", "name": "RoobetHub", "logo": {"@type": "ImageObject", "url": SITE + "/assets/rh-logo-512.png"}},
         "image": SITE + "/assets/og-image.png"},
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in rw_faq]},
    ],
    og_type="article",
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / <a href="/blog">Blog</a> / Roobet Rewards Guide</p>
  <span class="eyebrow rv">💰 Guide · 8 min read · Reviewed 12 November 2026</span>
  <h1 class="rv d1">Roobet Rewards: <span class="grad">The Complete Guide</span></h1>
  <p class="lead rv d2">Rakeback, cashback, deposit bonuses, the VIP program — and the $100,000 monthly package on top. Everything Roobet pays you, in one place, checked against Roobet's current help documentation.</p>
</div></section>

<section style="padding-top:10px"><div class="wrap" style="max-width:860px">
<h2 class="rv">What to check for 2027</h2><p>Use the current <a href="/roobet-rewards">Roobet rewards overview</a> to find the applicable program and confirm the dates on its own page. Operator rewards appear through the casino account and follow its terms. Community rewards can have a separate cycle, code and claim step. For current standings, open the <a href="/leaderboard">leaderboard</a>. If an offer is missing, use the <a href="/roobet-rewards-not-showing">reward troubleshooting guide</a> before relying on a previous promotion or payout date.</p>
  <h2 class="rv">Rakeback &amp; Cashback — Every 30 Minutes</h2>
  <p class="rv" style="color:var(--muted);margin:12px 0 12px">Roobet's cashback system is <b style="color:var(--text)">Instant Rakeback</b>: a slice of every wager comes back to you, claimable every 30 minutes, and it never expires. Part hits your balance instantly; part fills your Vault (3 claims a day, every 8 hours). Rakeboosts push it further — +10% on signup and rank-ups, +15% on vault calendar claims, and the big one: <b style="color:var(--gold)">+20% for 72 hours</b> when you redeem code <a href="{DAILY}" rel="nofollow sponsored" target="_blank" style="color:var(--gold);font-weight:700">DAILY</a> or <a href="{ELITE}" rel="nofollow sponsored" target="_blank" style="color:var(--gold);font-weight:700">ELITE</a>. Full mechanics on our <a href="/roobet-rewards" style="color:var(--gold);font-weight:700">Roobet rewards system page</a>.</p>
  <p class="rv" style="color:var(--muted);margin:0 0 30px"><b style="color:var(--text)">Important:</b> active Rakeboosts do not stack or queue. Roobet says only the highest active percentage applies. Source: <a href="{ROOBET_REWARDS_SOURCE}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">Roobet Rewards Explained</a>, reviewed 12 November 2026.</p>
  <p class="rv" style="color:var(--muted);margin:0 0 30px">To compare Roobet-operated rewards with creator-code programs without mixing up the claim paths, use our <a href="/roobet-rewards-vs-rakeback-vip" style="color:var(--gold);font-weight:700">Roobet rewards vs rakeback vs VIP guide</a>.</p>

  <h2 class="rv">The Roobet Deposit Bonus</h2>
  <p class="rv" style="color:var(--muted);margin:12px 0 20px">Under code DAILY the <a href="/free-spins" style="color:var(--gold);font-weight:700">Roobet deposit bonus</a> comes in two parts: a match on your deposit, then free spins that unlock as your all-time wager climbs:</p>
  <div class="cards c3 rv" style="margin-bottom:30px">
    <div class="card center" style="border-color:rgba(255,199,0,.5)"><p class="amount">20% Match</p><p style="color:var(--muted)">Up to $500 &middot; on a $2,500 deposit</p></div>
    <div class="card center"><p class="amount">100 Spins</p><p style="color:var(--muted)">$10,000 wagered &middot; $2 each</p></div>
    <div class="card center"><p class="amount">500 Spins</p><p style="color:var(--muted)">$50,000 wagered &middot; $2 each</p></div>
  </div>

  <h2 class="rv">Daily, Weekly &amp; Monthly Bonuses — Release Times</h2>
  <div style="display:grid;gap:12px;margin:20px 0 30px">
    <div class="mile rv"><span class="amt">Daily</span><p style="flex:1;color:var(--muted)">Claimable every 24 hours at <b style="color:var(--text)">midnight UTC</b> — accumulates up to 72 hours if you miss a day.</p></div>
    <div class="mile rv d1"><span class="amt">Weekly</span><p style="flex:1;color:var(--muted)">Released every <b style="color:var(--text)">Saturday at 7 PM EST / midnight UTC</b>, with a 14-day vault calendar.</p></div>
    <div class="mile rv d2"><span class="amt">Monthly</span><p style="flex:1;color:var(--muted)">Released on the <b style="color:var(--text)">1st of every month at midnight UTC</b>. Percentages scale with your level. Next drop: <b style="color:var(--gold);font-variant-numeric:tabular-nums" data-deadline="monthly">—</b></p></div>
  </div>

  <h2 class="rv">The VIP Program &amp; Rank System</h2>
  <p class="rv" style="color:var(--muted);margin:12px 0 30px">Wagering levels up your account. Every rank-up pays a <b style="color:var(--text)">level-up bonus</b> and triggers a +10% rakeboost for 60 minutes — and your level sets the instant percentage of every daily, weekly and monthly bonus. The shortcut: if you're already VIP somewhere else, <a href="/vip-transfer" style="color:var(--gold);font-weight:700">transfer your VIP status to Roobet</a> and start at the top instead of grinding from zero. Our VIP team handles it personally.</p>

  <h2 class="rv">The Extra $100,000 — DAILY &amp; ELITE Only</h2>
  <p class="rv" style="color:var(--muted);margin:12px 0 20px">Everything above is Roobet's own system. Playing under our codes stacks a second layer on top:</p>
  <div class="cards c2 rv" style="margin-bottom:30px">
    <a class="card" href="/leaderboard"><div class="glow"></div><div class="ic">🏆</div><h3>$50K Wager Leaderboard</h3><p>Monthly race — $12,500 top prize + 15,000 ELITE Points for the podium.</p><span class="more">Explore {ARR}</span></a>
    <a class="card" href="/wager-milestones"><div class="glow"></div><div class="ic">🎯</div><h3>$11,350 Wager Milestones</h3><p>Guaranteed payouts at every tier, resets monthly.</p><span class="more">Explore {ARR}</span></a>
    <a class="card" href="/elite-points"><div class="glow"></div><div class="ic">⭐</div><h3>ELITE Points Shop</h3><p>Earn daily, redeem free balance and bonus buys.</p><span class="more">Explore {ARR}</span></a>
    <a class="card" href="/max-win-merch"><div class="glow"></div><div class="ic">👕</div><h3>Max Win Merch</h3><p>Free exclusive shirts for every max win you hit.</p><span class="more">Explore {ARR}</span></a>
  </div>

  <h2 class="rv" style="margin-bottom:20px">Roobet Rewards FAQ</h2>
  <div class="faq rv" style="max-width:none">{rw_faq_html}</div>
</div></section>

{cta_banner("Claim the Whole Stack","One code unlocks both layers — Roobet's rewards plus our $100K monthly package. Join with DAILY.")}
""")

# ================= BLOG: BEST ROOBET SLOTS =================
slots_data = [
    ("Gates of Olympus", "Pragmatic Play", "96.5% RTP · 5,000x max win", "Zeus, tumbling wins and random multipliers — the eternal crowd favourite and a leaderboard grinder's staple.", "/gates-of-olympus-max-win-shirt"),
    ("Sweet Bonanza", "Pragmatic Play", "96.5% RTP · 21,100x max win", "Candy-cluster chaos with 100x bomb multipliers in free spins. Huge win ceiling for a sweet theme.", "/sweet-bonanza-max-win-shirt"),
    ("Sugar Rush", "Pragmatic Play", "96.5% RTP · 25,000x max win", "Position-based multiplier spots that snowball — one of the biggest max wins in the Pragmatic lineup.", "/sugar-rush-max-win-shirt"),
    ("Big Bass", "Pragmatic Play", "Fisherman free spins & money collects", "The most famous bonus round in slots. Retrigger the fisherman and the collects stack fast.", "/big-bass-max-win-shirt"),
    ("Le Bandit", "Hacksaw Gaming", "96.34% RTP · 10,000x max win", "Cluster pays, golden squares and rainbow symbols — Hacksaw at its most explosive.", "/le-bandit-max-win-shirt"),
    ("Wanted Dead or a Wild", "Hacksaw Gaming", "96.38% RTP · 12,500x max win", "The wild-west volatility monster. Duel and Dead Man's Hand bonuses produce legendary clips.", None),
    ("Mental", "Nolimit City", "96.08% RTP · 66,666x max win", "Nolimit's darkest and most extreme math — for players who want the biggest possible ceiling.", "/mental-max-win-shirt"),
    ("Six Six Six", "Hacksaw Gaming", "Devilish multipliers & bonus modes", "Hacksaw's occult grid slot — sticky multiplier respins that can turn a bonus into a monster.", "/six-six-six-max-win-shirt"),
]
slots_cards = "".join(f"""<div class="card rv d{i%2+1}"><div class="glow"></div><span class="tag">{prov}</span><h3>{name}</h3><p style="color:var(--gold);font-weight:700;font-size:.9rem;margin-bottom:8px">{stats}</p><p>{desc}</p>{f'<a class="more" href="{merch}">Max Win Merch available {ARR}</a>' if merch else ''}</div>""" for i, (name, prov, stats, desc, merch) in enumerate(slots_data))

sl_faq = [
    ("What are the best slots on Roobet?", "Player favourites on Roobet include Gates of Olympus, Sweet Bonanza and Sugar Rush from Pragmatic Play, Le Bandit and Wanted Dead or a Wild from Hacksaw Gaming, and Mental from Nolimit City — a mix of high max win potential and bonus-round quality. The best slot for you depends on how much volatility you want."),
    ("Do slots count fully toward the leaderboard and milestones?", "Yes — slots and similar gameplay at 97% RTP or lower contribute at the full 100% rate to weighted wagering, which drives the $50,000 leaderboard and wager milestones. Games above 97% RTP contribute 50%, and 98%+ (mostly house games) contribute 10%."),
    ("Which Roobet slots earn Max Win Merch?", "Hitting the max win on featured Pragmatic Play, Hacksaw Gaming or Nolimit City slots under code DAILY or ELITE earns you an exclusive free shirt for that game — " + str(MERCH_LIVE) + " designs are live, including Gates of Olympus, Sweet Bonanza, Sugar Rush, Big Bass, Le Bandit, Six Six Six and Mental."),
    ("Are slot RTPs the same on Roobet as other casinos?", "Providers publish a default RTP for each game, and casinos may license certain RTP configurations. The figures listed here are the providers' standard published values — always check the in-game info panel for the exact RTP of the version you're playing."),
]
sl_faq_html = "".join(f'<details class="rv"><summary>{q}</summary><div class="a">{a}</div></details>' for q, a in sl_faq)

PAGES["best-roobet-slots.html"] = dict(
    title="Best Roobet Slots 2026 — Top Picks by Max Win & RTP",
    desc="The best slots on Roobet in 2026: Gates of Olympus, Sweet Bonanza, Sugar Rush, Le Bandit, Mental and more — RTP, max win potential, and which slots earn free Max Win Merch under code DAILY or ELITE.",
    kw="best roobet slots, roobet best slots, roobet slots, best slots on roobet, roobet slot picks, roobet max win slots",
    schema=[
        {"@context": "https://schema.org", "@type": "Article",
         "headline": "Best Roobet Slots in 2026 — Top Picks",
         "datePublished": "2026-08-07", "dateModified": "2026-08-07",
         "author": {"@type": "Organization", "name": "RoobetHub"},
         "publisher": {"@type": "Organization", "name": "RoobetHub", "logo": {"@type": "ImageObject", "url": SITE + "/assets/rh-logo-512.png"}},
         "image": SITE + "/assets/og-image.png"},
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in sl_faq]},
    ],
    og_type="article",
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / <a href="/blog">Blog</a> / Best Roobet Slots</p>
  <span class="eyebrow rv">🎰 Guide · 6 min read</span>
  <h1 class="rv d1">Best <span class="grad">Roobet Slots</span> to Play in 2026</h1>
  <p class="lead rv d2">The slots our community actually grinds — ranked by max win potential, bonus quality and clip-ability. Every one counts 100% toward the <a href="/leaderboard" style="color:var(--gold);font-weight:700">$50K leaderboard</a>. Updated August 2026.</p>
</div></section>

<section style="padding-top:10px"><div class="wrap" style="max-width:1000px">
  <div class="cards c2">{slots_cards}</div>

  <div class="cta-banner rv" style="margin-top:40px">
    <h2>Why Slots Are the Smart Grind</h2>
    <p class="lead">Weighted wagering means slots at 97% RTP or lower count at the <b style="color:var(--gold)">full 100% rate</b> toward the leaderboard and milestones — house games above 98% RTP only count 10%. Same bankroll, ten times the progress.</p>
    <div class="hero-cta" style="justify-content:center">
      <a class="btn btn-gold btn-lg pulse" href="{DAILY}" rel="nofollow sponsored" target="_blank">Play on Roobet with DAILY {ARR}</a>
      <a class="btn btn-ghost btn-lg" href="/wager-milestones">See Milestone Payouts</a>
    </div>
  </div>

  <h2 class="rv" style="margin-top:60px;margin-bottom:20px">Roobet Slots FAQ</h2>
  <div class="faq rv" style="max-width:none">{sl_faq_html}</div>

  <p class="rv" style="color:var(--muted);margin-top:30px">Deep slot stats, hot &amp; cold data and record win tracking live on our sister site <a href="https://slotessentials.com/slot-database" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">Slotessentials Slot Database</a>.</p>
</div></section>

{cta_banner("Hit a Max Win, Wear the Proof","Every max win on a featured slot under DAILY or ELITE earns exclusive free merch. Start with the list above.")}
""")

# ================= BLOG: HOW TO WITHDRAW =================
wd_faq = [
    ("How long do Roobet withdrawals take?", "There is no guaranteed arrival time. First check whether the withdrawal has a transaction ID. Once broadcast, network confirmations and the receiving wallet's crediting policy determine when funds appear. If no transaction ID is available or the account shows a restriction, contact official Roobet support."),
    ("What is the minimum wager to withdraw crypto on Roobet?", "100% of your deposit. Under Roobet's AML policy you must wager the full amount of a crypto deposit before you can withdraw, tip or use instant raffles. Deposit $200 and you need $200 in wagers first. Only settled sportsbook bets count."),
    ("What is the minimum withdrawal on Roobet?", "It depends on the coin. Roobet does not publish one fixed minimum; the current minimum and network fee for each currency are shown on the Withdraw tab of the Cashier before you confirm. If your balance is below it, ask official support which options are available. Do not gamble or deposit more just to reach a withdrawal minimum."),
    ("Can you cash out on Roobet?", "Yes. Roobet pays out in crypto to your own external wallet: BTC, ETH, LTC, USDT, USDC, XRP, TRX, DOGE, SUI, SOL and BNB. Copy the receive address from your wallet, paste it into the Cashier's Withdraw tab, enter the amount and select Withdraw Funds."),
    ("Why can't I withdraw from Roobet?", "Usually one of five things: you haven't wagered 100% of your deposit yet, the deposit hasn't reached its required confirmations, the amount is below that coin's minimum, the address is a smart contract (Roobet doesn't support those), or your account has a verification or compliance request open. Check each in that order before contacting support."),
    ("Does Roobet verify you before a withdrawal?", "Verification may be required. Follow the request in your account settings. Completing KYC does not guarantee withdrawal approval or remove separate wagering and compliance checks."),
    ("Can I withdraw a tip someone sent me on Roobet?", "Yes, once it is wagered. Roobet's AML guidance says a received tip must be wagered at 30% of its value before it can be withdrawn — a $100 tip needs $30 in wagers. Our tips guide covers when tipping unlocks on an account."),
    ("Are there withdrawal fees on Roobet?", "Check the current fee shown in the Cashier for the selected currency and network before confirming. This guide covers crypto withdrawals; fiat payment methods can have separate conditions."),
]
wd_faq_html = "".join(f'<details class="rv"><summary>{q}</summary><div class="a">{a}</div></details>' for q, a in wd_faq)

PAGES["how-to-withdraw-on-roobet.html"] = dict(
    title="Roobet Withdrawal Guide: Times, Minimums & Rules (2026)",
    desc="How to withdraw from Roobet in 2026: the 100% wager rule, network fees, withdrawal tracking, confirmation requirements and what to fix when a cash-out won't go through.",
    kw="roobet withdrawal, how to withdraw from roobet, roobet withdrawal time, roobet minimum withdrawal, roobet minimum wager to withdraw crypto, can you cash out on roobet, roobet withdrawal verification",
    schema=[
        {"@context": "https://schema.org", "@type": "Article",
         "headline": "Roobet Withdrawal Guide: Times, Minimums & Rules",
         "datePublished": "2026-08-07", "dateModified": "2026-11-25",
         "author": {"@type": "Organization", "name": "RoobetHub"},
         "publisher": {"@type": "Organization", "name": "RoobetHub", "logo": {"@type": "ImageObject", "url": SITE + "/assets/rh-logo-512.png"}},
         "image": SITE + "/assets/og-image.png"},
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in wd_faq]},
    ],
    og_type="article",
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / <a href="/blog">Blog</a> / How to Withdraw on Roobet</p>
  <span class="eyebrow rv">💸 Guide · 7 min read · Updated 25 November 2026</span>
  <h1 class="rv d1">Roobet <span class="grad">Withdrawal</span> Guide: Times, Minimums &amp; Rules</h1>
  <p class="lead rv d2">You hit the win &mdash; now get it out clean. The exact rules Roobet applies before a cash-out, how long each coin takes, and what to fix when a withdrawal won't go through. Checked against Roobet's official Help Center.</p>
  <p class="rv d2" style="font-size:.9rem;margin-top:10px"><a href="/como-retirar-en-roobet" hreflang="es" lang="es" style="color:var(--gold)">Lee esta guía en español</a></p>
</div></section>

<section style="padding-top:10px"><div class="wrap" style="max-width:860px">
  <h2 class="rv">How to Withdraw from Roobet (Quick Answer)</h2>
  <p class="rv" style="color:var(--text);margin:12px 0 30px;font-size:17px">Wager <b>100% of your deposit</b>, wait for the deposit's blockchain confirmations, then open <b>Cashier &rarr; Withdraw</b>, pick your coin, paste your own wallet's receive address, enter the amount and select <b>Withdraw Funds</b>. Check all fees shown before you confirm. This walkthrough covers cryptocurrency withdrawals; our separate <a href="/roobet-deposit-withdrawal-limits-fees-times" style="color:var(--gold);font-weight:700">limits, fees and processing-time guide</a> compares the variables across crypto, card and regional methods.</p>

  <h2 class="rv">Roobet Withdrawal Requirements</h2>
  <div class="cards c3 rv" style="margin:20px 0 14px">
    <div class="card"><div class="glow"></div><div class="ic">🔁</div><h3>Wager 100% of Your Deposit</h3><p>Roobet's AML rule: a crypto or cash deposit must be wagered in full before withdrawal. Deposit $200, wager $200. Only settled sports bets count.</p></div>
    <div class="card"><div class="glow"></div><div class="ic">⛓️</div><h3>Deposit Confirmed</h3><p>Your deposit needs 1 confirmation (BTC, LTC, XRP) or 3 (ETH, USDT, USDC) before those funds can be withdrawn or tipped.</p></div>
    <div class="card"><div class="glow"></div><div class="ic">🪪</div><h3>Account in Good Standing</h3><p>Compliance can request <a href="/how-to-kyc-on-roobet" style="color:var(--gold)">ID verification</a> at any time &mdash; follow any verification request shown in your account.</p></div>
  </div>
  <p class="rv" style="color:var(--muted);margin:0 0 30px">The full breakdown, including the 30% rule on received tips, is in our <a href="/roobet-wagering-requirements" style="color:var(--gold);font-weight:700">Roobet wagering requirements guide</a>. Verify early with our <a href="/how-to-kyc-on-roobet" style="color:var(--gold);font-weight:700">KYC guide</a> or <a href="{KYC}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">HowToKYC.com</a> to understand the document requirements. Verification does not guarantee a processing time.</p>

  <h2 class="rv">Withdrawing, Step by Step</h2>
  <div style="display:grid;gap:12px;margin:20px 0 30px">
    <div class="mile rv"><span class="amt">Step 1</span><p style="flex:1;color:var(--muted)">In your external wallet, open the coin you want to receive and copy its <b style="color:var(--text)">Receive / Deposit</b> address.</p></div>
    <div class="mile rv d1"><span class="amt">Step 2</span><p style="flex:1;color:var(--muted)">On Roobet, open <b style="color:var(--text)">Cashier &rarr; Withdraw</b> and pick the same coin. Litecoin and Solana are fast with small network fees; Bitcoin is slower and pricier.</p></div>
    <div class="mile rv d2"><span class="amt">Step 3</span><p style="flex:1;color:var(--muted)"><b style="color:var(--text)">Paste the address and triple-check the network.</b> Sending to the wrong chain can permanently lose funds, and Roobet does not process withdrawals to smart-contract addresses.</p></div>
    <div class="mile rv d3"><span class="amt">Step 4</span><p style="flex:1;color:var(--muted)">Enter the amount (at or above that coin's minimum), check the network fee, and select <b style="color:var(--text)">Withdraw Funds</b>.</p></div>
  </div>

  <h2 class="rv">How Long Do Roobet Withdrawals Take?</h2>
  <p class="rv" style="color:var(--muted);margin:12px 0 18px">First distinguish a pending request from a broadcast transaction. Once sent, network confirmation time and your receiving wallet determine when funds are credited. Roobet's Help Center lists these confirmation requirements before your wallet receives the funds &mdash; some wallets ask for more:</p>
  <div class="rv" style="overflow-x:auto;margin:0 0 14px">
    <table class="tbl">
      <thead><tr><th>Coin</th><th>Confirmations</th><th>Typical speed</th></tr></thead>
      <tbody>
        <tr><td>Litecoin (LTC), XRP, TRON (TRX), Dogecoin (DOGE)</td><td>1</td><td>Fast</td></tr>
        <tr><td>Bitcoin (BTC)</td><td>1</td><td>Slower when the network is congested</td></tr>
        <tr><td>Ethereum (ETH), Tether (USDT), USDC</td><td>3</td><td>Moderate; gas fees vary</td></tr>
      </tbody>
    </table>
  </div>
  <p class="rv" style="color:var(--muted);margin:0 0 30px">To track a withdrawal, grab the transaction ID from your Roobet notifications or withdrawal history and paste it into that coin's block explorer.</p>

  <h2 class="rv">Find the Stage Where a Withdrawal Is Stuck</h2>
  <ul class="rv" style="color:var(--muted);line-height:1.8;padding-left:24px">
    <li><b>No transaction ID:</b> check withdrawal history and any account message, then contact official support. A block explorer cannot track a transfer that has not been broadcast.</li>
    <li><b>Transaction ID, awaiting confirmations:</b> check the correct network explorer. Do not submit another withdrawal just because the first has not arrived.</li>
    <li><b>Confirmed but not credited:</b> verify the destination and network, then ask the receiving wallet or exchange about its confirmation and deposit requirements. Never share a seed phrase or private key.</li>
  </ul>
  <p class="rv" style="color:var(--muted)">Sources reviewed 25 November 2026: <a href="https://help.roobet.com/en/articles/7046316-how-to-withdraw-via-cryptocurrency">official crypto withdrawal instructions</a>, <a href="https://help.roobet.com/en/articles/4733940-i-have-not-received-my-withdrawal">missing withdrawal guidance</a> and <a href="https://help.roobet.com/en/articles/13239839-wagering-requirements">wagering requirements</a>.</p>

  <h2 class="rv">Minimum Withdrawal &amp; Fees</h2>
  <p class="rv" style="color:var(--muted);margin:12px 0 30px">Roobet doesn't publish one fixed minimum withdrawal &mdash; it varies by coin, and the live minimum and network fee are shown on the Withdraw tab before you confirm. Review the network fee and any other charges displayed for your selected withdrawal method before confirming. If your balance is below the minimum, ask official support about available options. Do not increase spending to unlock a withdrawal.</p>

  <h2 class="rv">If Your Withdrawal Won't Go Through</h2>
  <div class="cards c3 rv" style="margin:20px 0 30px">
    <div class="card"><div class="glow"></div><div class="ic">🔁</div><h3>Wager Not Met</h3><p>You haven't wagered 100% of the deposit yet. Check your remaining requirement in the Cashier.</p></div>
    <div class="card"><div class="glow"></div><div class="ic">⏳</div><h3>Deposit Unconfirmed</h3><p>The deposit is still waiting on its 1 or 3 blockchain confirmations.</p></div>
    <div class="card"><div class="glow"></div><div class="ic">📉</div><h3>Below Minimum</h3><p>Each coin has its own minimum &mdash; ask official support about available options; do not deposit or gamble more to reach it.</p></div>
    <div class="card"><div class="glow"></div><div class="ic">📄</div><h3>Contract Address</h3><p>Roobet can't send to smart-contract addresses. Use a standard wallet address.</p></div>
    <div class="card"><div class="glow"></div><div class="ic">🪪</div><h3>Verification Open</h3><p>Compliance has requested documents. Complete <a href="/how-to-kyc-on-roobet" style="color:var(--gold)">KYC</a> and resubmit.</p></div>
    <div class="card"><div class="glow"></div><div class="ic">🌍</div><h3>Region Restricted</h3><p>Roobet doesn't serve every country &mdash; see the <a href="/roobet-restricted-countries" style="color:var(--gold)">restricted countries list</a>.</p></div>
  </div>
  <p class="rv" style="color:var(--muted);margin-bottom:30px">Still stuck? Contact <a href="https://help.roobet.com/en/" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">Roobet's Help Center</a>, or message our <a href="{TELEGRAM}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">VIP team on Telegram</a> or the <a href="{DISCORD}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">Discord</a> and we'll point you the right way. Received a tip? Here's <a href="/when-can-you-receive-tips-roobet" style="color:var(--gold);font-weight:700">when you can receive and withdraw tips</a>.</p>

  <h2 class="rv" style="margin-bottom:20px">Roobet Withdrawal FAQ</h2>
  <div class="faq rv" style="max-width:none">{wd_faq_html}</div>

  <p class="rv" style="color:var(--muted);margin-top:30px">Full circle: <a href="/how-to-deposit-on-roobet" style="color:var(--gold);font-weight:700">how to deposit</a> → <a href="/how-to-kyc-on-roobet" style="color:var(--gold);font-weight:700">how to KYC</a> → withdraw. And everything you wager in between counts toward the <a href="/roobet-rewards-guide" style="color:var(--gold);font-weight:700">full rewards stack</a>.</p>
</div></section>

{cta_banner("Win It, Then Withdraw It Clean","Join with code DAILY — and when the big one hits, you'll know exactly how to cash it out.")}
""")

# ================= BLOG: HOW TO WITHDRAW (SPANISH) =================
# Spanish edition of how-to-withdraw-on-roobet. Keep the facts in step with the
# English page: when one changes, change both. Linked pages are English, so links
# carry "(en inglés)".
WD_ALTERNATES = [
    ("en", SITE + "/how-to-withdraw-on-roobet"),
    ("es", SITE + "/como-retirar-en-roobet"),
    ("x-default", SITE + "/how-to-withdraw-on-roobet"),
]
PAGES["how-to-withdraw-on-roobet.html"]["alternates"] = WD_ALTERNATES

wd_es_faq = [
    ("¿Cuánto tarda un retiro en Roobet?", "No hay un tiempo de llegada garantizado. Primero comprueba si el retiro tiene un ID de transacción. Una vez emitido, las confirmaciones de la red y la política de acreditación de la billetera que recibe determinan cuándo aparecen los fondos. Si no hay ID de transacción o la cuenta muestra una restricción, contacta con el soporte oficial de Roobet."),
    ("¿Cuánto hay que apostar para retirar cripto en Roobet?", "El 100% de tu depósito. Según la política AML de Roobet, debes apostar el importe completo de un depósito en cripto antes de poder retirarlo, enviar propinas o usar las rifas instantáneas. Si depositas $200, necesitas $200 en apuestas primero. Solo cuentan las apuestas deportivas ya liquidadas."),
    ("¿Cuál es el retiro mínimo en Roobet?", "Depende de la moneda. Roobet no publica un mínimo fijo: el mínimo vigente y la comisión de red de cada moneda aparecen en la pestaña Withdraw del Cashier antes de confirmar. Si tu saldo está por debajo, pregunta al soporte oficial qué opciones tienes. No apuestes ni deposites más solo para alcanzar un mínimo de retiro."),
    ("¿Se puede retirar dinero de Roobet?", "Sí. Roobet paga en cripto a tu propia billetera externa: BTC, ETH, LTC, USDT, USDC, XRP, TRX, DOGE, SUI, SOL y BNB. Copia la dirección de recepción de tu billetera, pégala en la pestaña Withdraw del Cashier, indica el importe y pulsa Withdraw Funds."),
    ("¿Por qué no puedo retirar de Roobet?", "Normalmente es una de cinco cosas: aún no has apostado el 100% de tu depósito, el depósito no tiene todavía sus confirmaciones, el importe está por debajo del mínimo de esa moneda, la dirección es un contrato inteligente (Roobet no los admite) o tu cuenta tiene abierta una solicitud de verificación o cumplimiento. Revísalas en ese orden antes de contactar con el soporte."),
    ("¿Roobet te verifica antes de un retiro?", "Puede pedirse verificación. Sigue la solicitud que aparezca en la configuración de tu cuenta. Completar el KYC no garantiza la aprobación del retiro ni elimina los controles de apuesta y cumplimiento, que son independientes."),
    ("¿Puedo retirar una propina que me enviaron en Roobet?", "Sí, una vez apostada. Según la guía AML de Roobet, una propina recibida debe apostarse al 30% de su valor antes de poder retirarla: una propina de $100 necesita $30 en apuestas."),
    ("¿Roobet cobra comisiones por retirar?", "Roobet no cobra comisión de retiro, pero toda transacción en blockchain paga una comisión de red. Revisa la comisión que muestra el Cashier para la moneda y red elegidas antes de confirmar. Esta guía trata los retiros en cripto; los métodos fiat pueden tener condiciones distintas."),
]
wd_es_faq_html = "".join(f'<details class="rv"><summary>{q}</summary><div class="a">{a}</div></details>' for q, a in wd_es_faq)
EN = ' <span style="font-weight:400">(en inglés)</span>'

PAGES["como-retirar-en-roobet.html"] = dict(
    title="Cómo Retirar en Roobet: Tiempos, Mínimos y Reglas (2026)",
    desc="Cómo retirar dinero de Roobet en 2026: la regla de apostar el 100% del depósito, comisiones de red, confirmaciones, seguimiento del retiro y qué hacer si un retiro no sale.",
    kw="como retirar en roobet, retirar dinero de roobet, retiro roobet, cuanto tarda un retiro en roobet, retiro minimo roobet, roobet retiros cripto",
    lang="es",
    alternates=WD_ALTERNATES,
    schema=[
        {"@context": "https://schema.org", "@type": "Article",
         "headline": "Cómo Retirar en Roobet: Tiempos, Mínimos y Reglas",
         "datePublished": "2026-12-10", "dateModified": "2026-12-10",
         "author": {"@type": "Organization", "name": "RoobetHub"},
         "publisher": {"@type": "Organization", "name": "RoobetHub", "logo": {"@type": "ImageObject", "url": SITE + "/assets/rh-logo-512.png"}},
         "image": SITE + "/assets/og-image.png"},
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in wd_es_faq]},
    ],
    og_type="article",
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Inicio</a> / <a href="/blog">Blog</a> / Cómo retirar en Roobet</p>
  <span class="eyebrow rv">💸 Guía · 7 min de lectura · Actualizada el 10 de diciembre de 2026</span>
  <h1 class="rv d1">Cómo <span class="grad">Retirar</span> en Roobet: Tiempos, Mínimos y Reglas</h1>
  <p class="lead rv d2">Ganaste &mdash; ahora sácalo sin problemas. Las reglas exactas que Roobet aplica antes de un retiro, cuánto tarda cada moneda y qué revisar cuando un retiro no sale. Contrastado con el Centro de Ayuda oficial de Roobet.</p>
  <p class="rv d2" style="font-size:.9rem;margin-top:10px"><a href="/how-to-withdraw-on-roobet" hreflang="en" lang="en" style="color:var(--gold)">Read this guide in English</a></p>
</div></section>

<section style="padding-top:10px"><div class="wrap" style="max-width:860px">
  <h2 class="rv">Cómo retirar de Roobet (respuesta rápida)</h2>
  <p class="rv" style="color:var(--text);margin:12px 0 30px;font-size:17px">Apuesta el <b>100% de tu depósito</b>, espera las confirmaciones en blockchain del depósito y luego abre <b>Cashier &rarr; Withdraw</b>, elige tu moneda, pega la dirección de recepción de tu propia billetera, indica el importe y pulsa <b>Withdraw Funds</b>. Revisa todas las comisiones antes de confirmar. Esta guía cubre los retiros en criptomonedas; nuestra <a href="/roobet-deposit-withdrawal-limits-fees-times" style="color:var(--gold);font-weight:700">guía de límites, comisiones y tiempos</a>{EN} compara cripto, tarjeta y métodos regionales.</p>

  <h2 class="rv">Requisitos para retirar en Roobet</h2>
  <div class="cards c3 rv" style="margin:20px 0 14px">
    <div class="card"><div class="glow"></div><div class="ic">🔁</div><h3>Apuesta el 100% del depósito</h3><p>Regla AML de Roobet: un depósito en cripto o en efectivo debe apostarse por completo antes de retirarlo. Depositas $200, apuestas $200. Solo cuentan las apuestas deportivas liquidadas.</p></div>
    <div class="card"><div class="glow"></div><div class="ic">⛓️</div><h3>Depósito confirmado</h3><p>Tu depósito necesita 1 confirmación (BTC, LTC, XRP) o 3 (ETH, USDT, USDC) antes de poder retirar o enviar esos fondos como propina.</p></div>
    <div class="card"><div class="glow"></div><div class="ic">🪪</div><h3>Cuenta en regla</h3><p>El equipo de cumplimiento puede pedir <a href="/how-to-kyc-on-roobet" style="color:var(--gold)">verificación de identidad</a>{EN} en cualquier momento &mdash; atiende cualquier solicitud que aparezca en tu cuenta.</p></div>
  </div>
  <p class="rv" style="color:var(--muted);margin:0 0 30px">El desglose completo, incluida la regla del 30% para propinas recibidas, está en nuestra <a href="/roobet-wagering-requirements" style="color:var(--gold);font-weight:700">guía de requisitos de apuesta</a>{EN}. Verifícate pronto con nuestra <a href="/how-to-kyc-on-roobet" style="color:var(--gold);font-weight:700">guía de KYC</a>{EN} o <a href="{KYC}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">HowToKYC.com</a> para conocer los documentos necesarios. Verificarte no garantiza un tiempo de procesamiento.</p>

  <h2 class="rv">Retirar, paso a paso</h2>
  <div style="display:grid;gap:12px;margin:20px 0 30px">
    <div class="mile rv"><span class="amt">Paso 1</span><p style="flex:1;color:var(--muted)">En tu billetera externa, abre la moneda que quieres recibir y copia su dirección de <b style="color:var(--text)">Recibir / Depósito</b>.</p></div>
    <div class="mile rv d1"><span class="amt">Paso 2</span><p style="flex:1;color:var(--muted)">En Roobet, abre <b style="color:var(--text)">Cashier &rarr; Withdraw</b> y elige la misma moneda. Litecoin y Solana son rápidas y con comisiones de red bajas; Bitcoin es más lenta y cara.</p></div>
    <div class="mile rv d2"><span class="amt">Paso 3</span><p style="flex:1;color:var(--muted)"><b style="color:var(--text)">Pega la dirección y revisa la red tres veces.</b> Enviar por la cadena equivocada puede hacer que pierdas los fondos para siempre, y Roobet no procesa retiros a direcciones de contratos inteligentes.</p></div>
    <div class="mile rv d3"><span class="amt">Paso 4</span><p style="flex:1;color:var(--muted)">Indica el importe (igual o superior al mínimo de esa moneda), revisa la comisión de red y pulsa <b style="color:var(--text)">Withdraw Funds</b>.</p></div>
  </div>

  <h2 class="rv">¿Cuánto tarda un retiro en Roobet?</h2>
  <p class="rv" style="color:var(--muted);margin:12px 0 18px">Primero distingue una solicitud pendiente de una transacción ya emitida. Una vez enviada, el tiempo de confirmación de la red y tu billetera de destino determinan cuándo se acreditan los fondos. El Centro de Ayuda de Roobet indica estas confirmaciones antes de que tu billetera reciba los fondos &mdash; algunas billeteras piden más:</p>
  <div class="rv" style="overflow-x:auto;margin:0 0 14px">
    <table class="tbl">
      <thead><tr><th>Moneda</th><th>Confirmaciones</th><th>Velocidad habitual</th></tr></thead>
      <tbody>
        <tr><td>Litecoin (LTC), XRP, TRON (TRX), Dogecoin (DOGE)</td><td>1</td><td>Rápida</td></tr>
        <tr><td>Bitcoin (BTC)</td><td>1</td><td>Más lenta cuando la red está congestionada</td></tr>
        <tr><td>Ethereum (ETH), Tether (USDT), USDC</td><td>3</td><td>Moderada; el gas varía</td></tr>
      </tbody>
    </table>
  </div>
  <p class="rv" style="color:var(--muted);margin:0 0 30px">Para seguir un retiro, copia el ID de transacción de tus notificaciones de Roobet o del historial de retiros y pégalo en el explorador de bloques de esa moneda.</p>

  <h2 class="rv">En qué punto está atascado tu retiro</h2>
  <ul class="rv" style="color:var(--muted);line-height:1.8;padding-left:24px">
    <li><b>Sin ID de transacción:</b> revisa el historial de retiros y cualquier mensaje en tu cuenta, y luego contacta con el soporte oficial. Un explorador de bloques no puede rastrear una transferencia que aún no se ha emitido.</li>
    <li><b>Con ID de transacción, esperando confirmaciones:</b> consulta el explorador de la red correcta. No envíes otro retiro solo porque el primero aún no ha llegado.</li>
    <li><b>Confirmado pero no acreditado:</b> comprueba la dirección y la red de destino, y pregunta a la billetera o exchange que recibe por sus requisitos de confirmación y depósito. Nunca compartas tu frase semilla ni tu clave privada.</li>
  </ul>
  <p class="rv" style="color:var(--muted)">Fuentes revisadas el 10 de diciembre de 2026 (en inglés): <a href="https://help.roobet.com/en/articles/7046316-how-to-withdraw-via-cryptocurrency">instrucciones oficiales de retiro en cripto</a>, <a href="https://help.roobet.com/en/articles/4733940-i-have-not-received-my-withdrawal">retiro no recibido</a>, <a href="https://help.roobet.com/en/articles/4797515-does-roobet-charge-withdrawal-fees">comisiones de retiro</a> y <a href="https://help.roobet.com/en/articles/13239839-wagering-requirements">requisitos de apuesta</a>.</p>

  <h2 class="rv">Retiro mínimo y comisiones</h2>
  <p class="rv" style="color:var(--muted);margin:12px 0 30px">Roobet no publica un retiro mínimo fijo &mdash; varía según la moneda, y el mínimo y la comisión de red vigentes aparecen en la pestaña Withdraw antes de confirmar. Roobet no cobra comisión de retiro, pero cada transacción paga la comisión de la red blockchain. Si tu saldo está por debajo del mínimo, pregunta al soporte oficial por las opciones disponibles. No aumentes tu gasto para desbloquear un retiro.</p>

  <h2 class="rv">Si tu retiro no sale</h2>
  <div class="cards c3 rv" style="margin:20px 0 30px">
    <div class="card"><div class="glow"></div><div class="ic">🔁</div><h3>Apuesta pendiente</h3><p>Aún no has apostado el 100% del depósito. Revisa lo que te falta en el Cashier.</p></div>
    <div class="card"><div class="glow"></div><div class="ic">⏳</div><h3>Depósito sin confirmar</h3><p>El depósito todavía espera sus 1 o 3 confirmaciones en blockchain.</p></div>
    <div class="card"><div class="glow"></div><div class="ic">📉</div><h3>Por debajo del mínimo</h3><p>Cada moneda tiene su propio mínimo &mdash; pregunta al soporte oficial por las opciones; no deposites ni apuestes más para alcanzarlo.</p></div>
    <div class="card"><div class="glow"></div><div class="ic">📄</div><h3>Dirección de contrato</h3><p>Roobet no envía a direcciones de contratos inteligentes. Usa una dirección de billetera estándar.</p></div>
    <div class="card"><div class="glow"></div><div class="ic">🪪</div><h3>Verificación abierta</h3><p>Cumplimiento ha pedido documentos. Completa el <a href="/how-to-kyc-on-roobet" style="color:var(--gold)">KYC</a>{EN} y vuelve a enviar.</p></div>
    <div class="card"><div class="glow"></div><div class="ic">🌍</div><h3>Región restringida</h3><p>Roobet no opera en todos los países &mdash; consulta la <a href="/roobet-restricted-countries" style="color:var(--gold)">lista de países restringidos</a>{EN}.</p></div>
  </div>
  <p class="rv" style="color:var(--muted);margin-bottom:30px">¿Sigues atascado? Contacta con el <a href="https://help.roobet.com/en/" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">Centro de Ayuda de Roobet</a>, o escribe a nuestro <a href="{TELEGRAM}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">equipo VIP en Telegram</a> o en <a href="{DISCORD}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">Discord</a> y te orientamos.</p>

  <h2 class="rv" style="margin-bottom:20px">Preguntas frecuentes sobre retiros en Roobet</h2>
  <div class="faq rv" style="max-width:none">{wd_es_faq_html}</div>

  <p class="rv" style="color:var(--muted);margin-top:30px">El ciclo completo: <a href="/how-to-deposit-on-roobet" style="color:var(--gold);font-weight:700">cómo depositar</a> &rarr; <a href="/how-to-kyc-on-roobet" style="color:var(--gold);font-weight:700">cómo hacer el KYC</a> &rarr; retirar (guías en inglés). Y todo lo que apuestes entre medias cuenta para el <a href="/roobet-rewards-guide" style="color:var(--gold);font-weight:700">paquete completo de recompensas</a>{EN}.</p>
</div></section>

<section><div class="wrap"><div class="cta-banner rv">
  <span class="coins" style="top:14%;left:8%">🪙</span><span class="coins" style="bottom:18%;right:10%;animation-delay:-2s">💰</span>
  <h2>Gánalo y retíralo sin problemas</h2><p class="lead">Únete con el código DAILY &mdash; y cuando llegue el gran premio, sabrás exactamente cómo cobrarlo.</p>
  <div class="hero-cta" style="justify-content:center">
    <a class="btn btn-gold btn-lg pulse" href="{DAILY}" rel="nofollow sponsored" target="_blank">Regístrate con el código DAILY {ARR}</a>
    <a class="btn btn-ghost btn-lg" href="{KYC}" target="_blank" rel="noopener">Cómo hacer el KYC en Roobet</a>
  </div>
</div></div></section>
""")

# ================= BLOG: VIP PROGRAM & RANK SYSTEM =================
vip_faq = [
    ("How does the Roobet VIP program work?", "Players progress through account ranks by wagering. Higher ranks can unlock larger level-up rewards and access to more valuable ongoing rewards. Exact benefits can depend on account activity and current terms."),
    ("How do I increase my Roobet rank?", "Wager eligible games on your account. Weighted wagering can apply, so some game categories contribute less than slots and similar gameplay."),
    ("Can I transfer VIP status to Roobet?", "Eligible players can request a VIP transfer from another casino. Use the SlotEssentials VIP form, then contact the VIP team on Telegram or open a Discord ticket for help."),
    ("Does ranking up activate a rakeboost?", "Under the current rewards structure, ranking up activates a 10% rakeboost for 60 minutes. Rakeboosts run in parallel rather than stacking; the highest active percentage applies."),
]
PAGES["roobet-vip-program-rank-system.html"] = dict(
    title="Roobet VIP Program & Rank System Explained (2026)",
    desc="Roobet VIP program and rank system explained: how to level up, rank rewards, rakeboosts, VIP transfers and how to access the complete rewards package.",
    kw="roobet vip program, roobet vip, roobet rank system, roobet vip transfer, roobet levels",
    schema=[
        {"@context":"https://schema.org","@type":"Article","headline":"Roobet VIP Program & Rank System Explained","datePublished":"2026-08-18","dateModified":"2026-08-18","author":{"@type":"Organization","name":"RoobetHub"},"publisher":{"@type":"Organization","name":"RoobetHub"}},
        {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in vip_faq]},
    ],
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / <a href="/blog">Blog</a> / Roobet VIP Program</p>
  <span class="eyebrow rv">💎 VIP Guide · Updated August 2026</span>
  <h1 class="rv d1">Roobet VIP Program &amp; <span class="grad">Rank System</span></h1>
  <p class="lead rv d2">Roobet rewards active players as they progress through account ranks. Here is how ranking, level-up bonuses, rakeboosts and VIP transfers fit together.</p>
</div></section>
<section style="padding-top:10px"><div class="wrap" style="max-width:900px">
  <h2 class="rv">How Roobet VIP Ranks Work</h2>
  <p class="rv" style="color:var(--muted);margin:12px 0 28px">Your account rank progresses through eligible wagering. The higher your level, the larger your potential level-up bonus. Because wagering can be weighted by game type, the amount displayed as progress may differ from your raw bet total.</p>
  <div class="cards c3 rv">
    <div class="card"><div class="ic">📈</div><h3>Wager &amp; Progress</h3><p>Eligible wagering moves your rank forward. Slots and similar games generally provide the strongest contribution.</p></div>
    <div class="card"><div class="ic">🎉</div><h3>Level-Up Rewards</h3><p>Advancing to a new rank can trigger a level-up bonus and a temporary rakeboost.</p></div>
    <div class="card"><div class="ic">💰</div><h3>Ongoing Rewards</h3><p>Rakeback, daily, weekly, monthly and Vault rewards continue alongside rank progression.</p></div>
  </div>
  <h2 class="rv" style="margin-top:46px">Rank-Up Rakeboost</h2>
  <p class="rv" style="color:var(--muted);margin:12px 0 28px">Ranking up currently activates a <b style="color:var(--text)">10% boost for 60 minutes</b> on Instant Rakeback. Rakeboosts do not stack or queue; if several are active, only the highest percentage applies.</p>
  <h2 class="rv">Transfer Your Existing VIP Status</h2>
  <p class="rv" style="color:var(--muted);margin:12px 0 22px">Already VIP somewhere else? You may be able to transfer that status directly to Roobet and unlock access to our full rewards ecosystem: the $50K leaderboard, wager milestones, free spins, ELITE Points, slot challenges, giveaways, Max Win Merch and VIP support.</p>
  <div class="hero-cta rv"><a class="btn btn-gold btn-lg" href="{SLOTS}" target="_blank" rel="noopener">Start VIP Transfer {ARR}</a><a class="btn btn-ghost btn-lg" href="{TELEGRAM}" target="_blank" rel="noopener">Message VIP Team</a></div>
  <h2 class="rv" style="margin-top:46px">Roobet VIP FAQ</h2>
  <div class="faq rv" style="max-width:none">{"".join(f'<div class="faq-item"><button>{q}<span>+</span></button><div class="answer"><p>{a}</p></div></div>' for q,a in vip_faq)}</div>
  <p class="rv" style="color:var(--muted);margin-top:30px">Next: read the <a href="/roobet-rakeback-cashback-bonus-schedule" style="color:var(--gold);font-weight:700">Roobet bonus schedule</a> or explore our <a href="/roobet-rewards-guide" style="color:var(--gold);font-weight:700">complete rewards guide</a>.</p>
</div></section>
{cta_banner("Bring Your VIP Status With You","Join with code DAILY, submit the VIP form and let our team handle the transfer.")}
""")

# ================= BLOG: RAKEBACK / CASHBACK / BONUS SCHEDULE =================
bonus_faq = [
    ("Is part of my Roobet monthly bonus held in the Vault?", "The monthly bonus is currently released on the first day of each month at 00:00 UTC. A portion may be credited immediately and a portion placed into the Vault calendar, subject to level and current terms."),
    ("When does Roobet release the weekly bonus?", "The weekly bonus is currently released every Saturday at 00:00 UTC, equivalent to 7:00 PM EST during standard time."),
    ("How often can I claim Roobet rakeback?", "Instant Rakeback can currently be claimed every 30 minutes. Part may go directly to your balance and part to the Vault."),
    ("Is Roobet cashback the same as rakeback?", "Players often use cashback as a general term for money returned from wagering. Roobet's named recurring feature is Instant Rakeback, alongside daily, weekly, monthly and Vault rewards."),
]
PAGES["roobet-rakeback-cashback-bonus-schedule.html"] = dict(
    title="Roobet Rakeback, Cashback & Bonus Schedule (2026)",
    desc="Roobet rakeback and cashback guide with daily, weekly and monthly bonus release times, Vault claims, expiry rules and every rakeboost percentage.",
    kw="roobet cashback, roobet rakeback, when does roobet release monthly bonus, roobet monthly bonus, roobet weekly bonus",
    schema=[
        {"@context":"https://schema.org","@type":"Article","headline":"Roobet Rakeback, Cashback & Bonus Schedule","datePublished":"2026-08-18","dateModified":"2026-11-16","author":{"@type":"Organization","name":"RoobetHub"},"publisher":{"@type":"Organization","name":"RoobetHub"}},
        {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in bonus_faq]},
    ],
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / <a href="/blog">Blog</a> / Rakeback &amp; Bonus Schedule</p>
  <span class="eyebrow rv">💰 Reward Calendar · Reviewed 16 November 2026</span>
  <h1 class="rv d1">Roobet Rakeback, Cashback &amp; <span class="grad">Bonus Schedule</span></h1>
  <p class="lead rv d2">What players call Roobet cashback is a stack of recurring rewards. Here is when each one becomes claimable and how long you have before it expires.</p>
</div></section>
<section style="padding-top:10px"><div class="wrap" style="max-width:920px">
  <div class="table-wrap rv"><table class="tbl"><thead><tr><th>Reward</th><th>Release / claim time</th><th>Important detail</th></tr></thead><tbody>
    <tr><td><b>Instant Rakeback</b></td><td>Every 30 minutes</td><td>Never expires before being claimed; a portion may enter the Vault.</td></tr>
    <tr><td><b>Daily Bonus</b></td><td>Every 24 hours at 00:00 UTC</td><td>Can accumulate for up to 72 hours.</td></tr>
    <tr><td><b>Weekly Bonus</b></td><td>Saturday at 00:00 UTC</td><td>Vault-calendar portion can be claimable over 14 days.</td></tr>
    <tr><td><b>Monthly Bonus</b></td><td>1st of each month at 00:00 UTC</td><td>Vault-calendar portion can be claimable over 14 days.</td></tr>
    <tr><td><b>The Vault</b></td><td>Up to 3 claims daily, every 8 hours</td><td>Unlocked collections expire after 24 hours and cannot be taken all at once.</td></tr>
  </tbody></table></div>
  <h2 class="rv" style="margin-top:48px">Rakeboost Percentages</h2>
  <div class="cards c3 rv" style="margin-top:20px">
    <div class="card"><h3>+10%</h3><p>Welcome boost for 24 hours; rank-up, daily, weekly and monthly claims for 60 minutes.</p></div>
    <div class="card"><h3>+15%</h3><p>Vault Calendar claim boost for 60 minutes.</p></div>
    <div class="card"><h3>+20%</h3><p>Affiliate-code redemption boost for 72 hours.</p></div>
  </div>
  <p class="rv" style="color:var(--muted);margin:24px 0 14px">Boosts run in parallel but do not stack: the highest active boost is the one that applies. Reward availability and calculations remain subject to Roobet's current account terms.</p>
  <p class="rv" style="color:var(--muted);margin:0 0 40px">Source: Roobet's official <a href="{ROOBET_REWARDS_SOURCE}" target="_blank" rel="noopener noreferrer" style="color:var(--gold);font-weight:700">Rewards Explained</a>, reviewed 16 November 2026.</p>
  <h2 class="rv">Bonus Schedule FAQ</h2>
  <div class="faq rv" style="max-width:none">{"".join(f'<div class="faq-item"><button>{q}<span>+</span></button><div class="answer"><p>{a}</p></div></div>' for q,a in bonus_faq)}</div>
  <p class="rv" style="color:var(--muted);margin-top:30px">See the full <a href="/roobet-rewards" style="color:var(--gold);font-weight:700">Roobet rewards breakdown</a>, then add our <a href="/wager-milestones" style="color:var(--gold);font-weight:700">$11,350 wager milestones</a> and <a href="/leaderboard" style="color:var(--gold);font-weight:700">$50K leaderboard</a>.</p>
</div></section>
{cta_banner("Something to Claim Every 30 Minutes","Join with code DAILY and activate the full rewards stack.")}
""")

# ================= BLOG: DEPOSIT BONUS / FREE SPINS =================
deposit_bonus_faq = [
    ("What is the Roobet deposit match on code DAILY?", "A one-time welcome offer for new players: a 20% match on your deposit, capped at $500, with no wagering requirement on the match. The cap is reached on a $2,500 deposit; deposits above that still earn the $500 maximum."),
    ("When do the free spins unlock?", "Free spins are tied to your all-time wager under code DAILY: 100 free spins once you reach $10,000 wagered and 500 free spins once you reach $50,000 wagered. Each spin is worth $2."),
    ("Does the wager have to happen in one session?", "No. Spin milestones track your cumulative all-time wager under the eligible affiliate code, so every eligible bet counts toward the next one."),
    ("Is this a no-deposit bonus?", "No. The match requires a deposit and the spins require wagering. Always review the current offer terms before participating."),
]
PAGES["roobet-deposit-bonus-free-spins.html"] = dict(
    title="Roobet Deposit Bonus & Free Spins — Code DAILY (2026)",
    desc="Roobet deposit bonus on code DAILY: a 20% match up to $500, then 100 free spins at $10,000 wagered and 500 free spins at $50,000 — $2 per spin.",
    kw="roobet deposit bonus, roobet welcome bonus, roobet free spins, free spins roobet, roobet bonus code daily",
    schema=[
        {"@context":"https://schema.org","@type":"Article","headline":"Roobet Deposit Bonus & Free Spins Guide","datePublished":"2026-08-18","dateModified":"2026-11-05","author":{"@type":"Organization","name":"RoobetHub"},"publisher":{"@type":"Organization","name":"RoobetHub"}},
        {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in deposit_bonus_faq]},
    ],
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / <a href="/blog">Blog</a> / Deposit Bonus</p>
  <span class="eyebrow rv">🎁 Code DAILY Offer · Updated 5 November 2026</span>
  <h1 class="rv d1">Roobet Deposit Bonus &amp; <span class="grad">Free Spins</span></h1>
  <p class="lead rv d2">Two parts: a 20% match on your deposit up to $500, then free spins that unlock as your all-time wager climbs. The wager milestones are cumulative, not one session.</p>
</div></section>
<section style="padding-top:10px"><div class="wrap" style="max-width:940px">
  <div class="cards c3 rv">
    <div class="card center"><span class="eyebrow">Welcome offer</span><h2>20% Match</h2><p>Up to <b>$500</b>, no wagering<br>Maxes out on a <b>$2,500</b> deposit<br>$2,500 &times; 20% = $500</p></div>
    <div class="card center"><span class="eyebrow">Milestone 1</span><h2>100 Spins</h2><p><b>$10,000</b> cumulative wager<br>$2 per spin<br>$200 value</p></div>
    <div class="card center"><span class="eyebrow">Milestone 2</span><h2>500 Spins</h2><p><b>$50,000</b> cumulative wager<br>$2 per spin<br>$1,000 value</p></div>
  </div>
  <h2 class="rv" style="margin-top:48px">Codes, Claim Limits &amp; Withdrawal Rules</h2>
  <p class="rv" style="color:var(--muted)">DAILY and ELITE are both our affiliate codes and qualify for the same deposit bonus and community leaderboard benefits. This equivalence was confirmed by our team on 17 September 2026; it is not a separate Roobet-wide promotion. Existing players should not create another account or assume they can switch referral codes.</p>
  <p class="rv" style="color:var(--muted)"><b>How claiming works.</b> The 20% match applies to your deposit, capped at $500 in bonus. The 100- and 500-spin rewards unlock at the $10,000 and $50,000 all-time wager milestones. Confirm your account's eligibility and qualifying totals with the team before claiming. A displayed spin value is not a guaranteed cash payout.</p>
  <p class="rv" style="color:var(--muted)">The offer's deposit and weighted-wager targets are separate from Roobet's withdrawal requirements. Roobet's <a href="https://help.roobet.com/en/articles/13239839-wagering-requirements" target="_blank" rel="noopener" style="color:var(--gold)">official wagering guidance</a> requires wagering the full deposit amount before withdrawal. Meeting that requirement does not by itself qualify you for this offer, and meeting an offer tier does not guarantee a withdrawal will be approved.</p>
  <p class="rv" style="color:var(--muted)">Read the <a href="/how-to-kyc-on-roobet" style="color:var(--gold)">verification guide</a> and <a href="/how-to-withdraw-on-roobet" style="color:var(--gold)">withdrawal guide</a>, or our <a href="/roobet-rakeback-cashback-bonus-schedule" style="color:var(--gold)">recurring reward schedule</a> for a different type of reward. Do not deposit or increase wagering just to chase a bonus; only play where legal and within a limit you can afford to lose.</p>
  <h2 class="rv" style="margin-top:48px">How to Qualify</h2>
  <div style="display:grid;gap:12px;margin:20px 0 38px">
    <div class="mile rv"><span class="amt">1</span><p style="flex:1;color:var(--muted)">Create your Roobet account using code <a href="{DAILY}" target="_blank" rel="nofollow sponsored" style="color:var(--gold);font-weight:700">DAILY</a>.</p></div>
    <div class="mile rv d1"><span class="amt">2</span><p style="flex:1;color:var(--muted)">Complete KYC and make eligible deposits over time.</p></div>
    <div class="mile rv d2"><span class="amt">3</span><p style="flex:1;color:var(--muted)">Build cumulative wagering toward the $10,000 and $50,000 spin milestones.</p></div>
    <div class="mile rv d3"><span class="amt">4</span><p style="flex:1;color:var(--muted)">Follow the claim process on SlotEssentials or contact the VIP team if you need help.</p></div>
  </div>
  <div class="hero-cta rv"><a class="btn btn-gold btn-lg" href="{SLOTS}" target="_blank" rel="noopener">View Offer &amp; Claim {ARR}</a><a class="btn btn-ghost btn-lg" href="/how-to-deposit-on-roobet">Deposit Guide</a></div>
  <h2 class="rv" style="margin-top:48px">Deposit Bonus FAQ</h2>
  <div class="faq rv" style="max-width:none">{"".join(f'<div class="faq-item"><button>{q}<span>+</span></button><div class="answer"><p>{a}</p></div></div>' for q,a in deposit_bonus_faq)}</div>
</div></section>
{cta_banner("Start Building Toward Your Free Spins","Join Roobet with code DAILY. Your qualifying totals build over time.")}
""")

# ================= BLOG: RECEIVING TIPS =================
tips_faq = [
    ("When can you receive tips on Roobet?", "There is no single public threshold that guarantees tip eligibility for every account. Availability can depend on account standing, verification, feature access and Roobet's current rules. Check whether the feature appears on your account or ask official support."),
    ("Do I need KYC to receive a Roobet tip?", "Verification may be required for account and wallet features. Completing KYC early reduces the chance that a payment, tip or withdrawal is delayed."),
    ("Why did my Roobet tip not arrive?", "Confirm the sender used the correct username, check account notifications and wallet history, and verify that both accounts are eligible. If it remains missing, contact official Roobet support."),
    ("Can the VIP team send or recover Roobet tips?", "Our VIP team can help you understand reward claims, but it cannot access Roobet accounts or override platform restrictions. Account-specific tip issues should be handled by official Roobet support."),
]
PAGES["when-can-you-receive-tips-roobet.html"] = dict(
    title="When Can You Receive Tips on Roobet? (2026 Guide)",
    desc="When can you receive tips on Roobet? Learn about account eligibility, verification, common restrictions, missing tips and the safest steps to troubleshoot.",
    kw="when can you receive tips roobet, roobet tips, receive tips on roobet, roobet tip eligibility",
    schema=[
        {"@context":"https://schema.org","@type":"Article","headline":"When Can You Receive Tips on Roobet?","datePublished":"2026-08-18","dateModified":"2026-08-18","author":{"@type":"Organization","name":"RoobetHub"},"publisher":{"@type":"Organization","name":"RoobetHub"}},
        {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in tips_faq]},
    ],
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / <a href="/blog">Blog</a> / Roobet Tips</p>
  <span class="eyebrow rv">💸 Account Guide · Updated August 2026</span>
  <h1 class="rv d1">When Can You Receive <span class="grad">Tips on Roobet?</span></h1>
  <p class="lead rv d2">Tip access is account-specific. There is no responsible way to promise one universal wager or account-age threshold, but these checks cover the most common eligibility issues.</p>
</div></section>
<section style="padding-top:10px"><div class="wrap" style="max-width:880px">
  <h2 class="rv">Tip Eligibility Checklist</h2>
  <div class="cards c3 rv" style="margin-top:20px">
    <div class="card"><div class="ic">🪪</div><h3>Account Standing</h3><p>Keep your account verified where required and free of unresolved restrictions.</p></div>
    <div class="card"><div class="ic">👤</div><h3>Correct Username</h3><p>The sender must use the exact account username. A typo can send funds to the wrong user.</p></div>
    <div class="card"><div class="ic">🔔</div><h3>Wallet &amp; Notices</h3><p>Check wallet history and notifications before assuming the transfer failed.</p></div>
  </div>
  <h2 class="rv" style="margin-top:48px">What to Do if a Tip Is Missing</h2>
  <ol class="rv" style="color:var(--muted);line-height:2;padding-left:24px;margin:16px 0 34px"><li>Confirm the exact username and amount with the sender.</li><li>Check your wallet history and account notifications.</li><li>Complete any pending verification request.</li><li>Contact official Roobet support with the transaction details; never share your password or seed phrase.</li></ol>
  <div class="card rv" style="border-color:rgba(255,199,0,.35)"><h3>Important distinction</h3><p>Our VIP team can help with our leaderboard, milestones, merch, points and promotional claims. It cannot enter your Roobet account, release platform-held funds or override Roobet's account rules.</p></div>
  <h2 class="rv" style="margin-top:48px">Roobet Tips FAQ</h2>
  <div class="faq rv" style="max-width:none">{"".join(f'<div class="faq-item"><button>{q}<span>+</span></button><div class="answer"><p>{a}</p></div></div>' for q,a in tips_faq)}</div>
  <p class="rv" style="color:var(--muted);margin-top:30px">For wallet fundamentals, see <a href="/how-to-deposit-on-roobet" style="color:var(--gold);font-weight:700">how to deposit</a> and <a href="/how-to-withdraw-on-roobet" style="color:var(--gold);font-weight:700">how to withdraw on Roobet</a>.</p>
</div></section>
{cta_banner("Questions About Our Rewards?","Contact the VIP team for help with DAILY rewards, claims and promotions.")}
""")

# ================= BLOG: WAGERING REQUIREMENTS =================
wagering_faq = [
    ("How much of a crypto deposit must be wagered before withdrawal?", "Roobet's current Help Center says 100% of a cryptocurrency deposit must be wagered before the funds can be withdrawn, used for tips or used for instant raffles."),
    ("Do sportsbook bets count toward Roobet wagering requirements?", "Only settled sportsbook bets count. Open, pending, voided or cancelled wagers should not be treated as completed wagering."),
    ("How much of a received tip must be wagered?", "Roobet's current AML guidance says a received tip must be wagered at 30% of the tip amount before withdrawal."),
    ("Does completing KYC remove the wagering requirement?", "No. Identity verification and wagering eligibility are separate checks. Completing KYC does not erase a deposit or tip wagering requirement."),
]
PAGES["roobet-wagering-requirements.html"] = dict(
    title="Roobet Wagering Requirements: Deposits, Withdrawals & Tips",
    desc="Roobet wagering requirements explained for crypto deposits, cash deposits, withdrawals, tips, sportsbook bets and instant raffles using current official guidance.",
    kw="roobet wagering requirements, roobet withdrawal wagering, roobet deposit wagering, roobet tip wagering requirement",
    og_image="/assets/roobet-wagering-requirements.webp",
    og_type="article",
    schema=[
        {"@context":"https://schema.org","@type":"Article","headline":"Roobet Wagering Requirements: Deposits, Withdrawals and Tips","description":"A current guide to Roobet deposit, withdrawal and tip wagering requirements.","image":SITE + "/assets/roobet-wagering-requirements.webp","datePublished":"2026-10-07","dateModified":"2026-10-07","author":{"@type":"Organization","name":"RoobetHub Editorial Team"},"publisher":{"@type":"Organization","name":"RoobetHub","url":SITE + "/"}},
        {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in wagering_faq]},
    ],
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / <a href="/blog">Blog</a> / Wagering Requirements</p>
  <span class="eyebrow rv">📊 Account Guide · Published 7 October 2026</span>
  <h1 class="rv d1">Roobet Wagering <span class="grad">Requirements Explained</span></h1>
  <p class="lead rv d2">Depositing, completing KYC and becoming eligible to withdraw are separate steps. This guide explains the current wagering rules for deposits, tips, sportsbook bets and instant raffles.</p>
</div></section>
<section style="padding-top:10px"><article class="wrap" style="max-width:880px">
  <img class="rv" src="/assets/roobet-wagering-requirements.webp" alt="Roobet wagering requirements for deposits, withdrawals and tips" width="1200" height="630" style="width:100%;height:auto;border-radius:18px;border:1px solid var(--border);margin-bottom:34px">
  <p class="rv" style="color:var(--muted);font-size:.88rem">By <a href="/transparency" style="color:var(--gold)">RoobetHub Editorial Team</a> · Reviewed 7 October 2026 · 8 min read</p>
  <div class="card rv" style="border-color:rgba(255,199,0,.38);margin-top:24px"><h2 style="font-size:1.25rem">The short answer</h2><p>Roobet's current AML guidance says cryptocurrency and cash deposits must be wagered at <b>100% of the deposited amount</b> before withdrawal. Received tips carry a separate <b>30% wagering requirement</b>. Only settled sportsbook bets count.</p></div>

  <h2 class="rv" style="margin-top:48px">Current Roobet Wagering Rules</h2>
  <div class="cards c2 rv" style="margin-top:20px">
    <div class="card"><div class="ic">₿</div><h3>Cryptocurrency deposits</h3><p>Wager 100% of the deposit before withdrawing, sending tips or using instant raffles.</p></div>
    <div class="card"><div class="ic">💵</div><h3>Cash deposits</h3><p>Wager 100% before withdrawal. Roobet's guidance says tipping is not available from cash deposits.</p></div>
    <div class="card"><div class="ic">⚽</div><h3>Sportsbook wagers</h3><p>Only settled bets count toward the requirement. A pending bet has not completed the wagering step.</p></div>
    <div class="card"><div class="ic">💸</div><h3>Received tips</h3><p>Wager 30% of the received tip amount before it becomes eligible for withdrawal.</p></div>
  </div>

  <h2 class="rv" style="margin-top:48px">What “Wager 100%” Means</h2>
  <p class="rv" style="color:var(--muted)">If you deposit the equivalent of $100 in cryptocurrency, the published rule requires $100 in qualifying wagers before withdrawal eligibility. It does not mean you must lose $100, and it does not promise that every type of wager contributes identically. Check the progress and account messages shown by Roobet rather than estimating from your balance alone.</p>
  <p class="rv" style="color:var(--muted)">A wagering requirement is an anti-money-laundering control, not a bonus multiplier. It is also different from the qualification terms for our <a href="/roobet-deposit-bonus-free-spins" style="color:var(--gold)">free-spins offer</a>, leaderboard or wager milestones.</p>

  <h2 class="rv" style="margin-top:48px">KYC and Wagering Are Different Checks</h2>
  <p class="rv" style="color:var(--muted)">Completing identity verification does not automatically clear a deposit or tip wagering requirement. Likewise, finishing the wagering amount does not guarantee that an account with an unresolved verification or compliance request can withdraw. Complete the <a href="/how-to-kyc-on-roobet" style="color:var(--gold)">KYC process</a>, check the exact account status and follow any official request shown in your account.</p>
  <div class="card rv" style="border-color:rgba(255,90,90,.3)"><h3>Avoid workarounds</h3><p>Do not open another account, send funds through another person, use offsetting bets or attempt to disguise fund movement. Those actions can create additional compliance problems. If the displayed progress looks wrong, contact official support.</p></div>

  <h2 class="rv" style="margin-top:48px">Why a Withdrawal May Still Be Unavailable</h2>
  <ul class="rv" style="color:var(--muted);line-height:1.9;padding-left:24px"><li>The deposit wagering meter has not reached the required amount.</li><li>A sportsbook wager is still open and therefore does not count as settled.</li><li>A received tip still has part of its 30% requirement outstanding.</li><li>Identity verification or another compliance review is incomplete.</li><li>The selected asset, network or withdrawal details need correction.</li></ul>
  <p class="rv" style="color:var(--muted)">Work through the account message first, then use our <a href="/how-to-withdraw-on-roobet" style="color:var(--gold)">Roobet withdrawal guide</a>. Never post wallet credentials, authentication codes or identity documents in community chat.</p>

  <h2 class="rv" style="margin-top:48px">Primary Source and Review Method</h2>
  <p class="rv" style="color:var(--muted)">The percentages and eligibility statements above were checked against Roobet's official <a href="https://help.roobet.com/en/articles/13239839-wagering-requirements" target="_blank" rel="noopener noreferrer" style="color:var(--gold)">Wagering Requirements</a> article on 7 October 2026. Requirements can change, so the authenticated account screen and official Help Center take priority over this independent guide.</p>

  <h2 class="rv" style="margin-top:48px">Wagering Requirements FAQ</h2>
  <div class="faq rv" style="max-width:none">{"".join(f'<div class="faq-item"><button>{q}<span>+</span></button><div class="answer"><p>{a}</p></div></div>' for q,a in wagering_faq)}</div>
</article></section>
{cta_banner("Understand the Rules Before You Play","Complete verification early, set a firm budget and read the current account terms before depositing.")}
""")

# ================= BLOG: TWO-FACTOR AUTHENTICATION =================
twofa_faq = [
    ("What app can I use for Roobet 2FA?", "Roobet's current guide recommends Authy and also describes using Google Authenticator. A compatible time-based authenticator app can generate the required rotating code."),
    ("How often does a Roobet 2FA code change?", "The official guide says a new authenticator code is generated every 30 seconds."),
    ("Should I share my Roobet 2FA recovery key with support?", "No. Roobet warns that the recovery key can be used to remove 2FA. Store it privately and never send it through chat, email, Telegram or Discord."),
    ("Is 2FA enough to use Roobet chat?", "No. Roobet's current chat requirements also say the account must have wagered at least $500. These requirements can change."),
]
PAGES["how-to-enable-roobet-2fa.html"] = dict(
    title="How to Enable Roobet 2FA: Setup & Recovery Key Safety",
    desc="Set up Roobet two-factor authentication safely, store the recovery key, understand rotating codes and troubleshoot common authenticator problems.",
    kw="roobet 2fa, how to enable roobet 2fa, roobet authenticator, roobet recovery key, roobet security",
    og_image="/assets/roobet-2fa-guide.webp",
    og_type="article",
    schema=[
        {"@context":"https://schema.org","@type":"Article","headline":"How to Enable Roobet 2FA","description":"A step-by-step guide to Roobet authenticator setup and recovery-key safety.","image":SITE + "/assets/roobet-2fa-guide.webp","datePublished":"2026-10-07","dateModified":"2026-10-07","author":{"@type":"Organization","name":"RoobetHub Editorial Team"},"publisher":{"@type":"Organization","name":"RoobetHub","url":SITE + "/"}},
        {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in twofa_faq]},
    ],
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / <a href="/blog">Blog</a> / Account Security</p>
  <span class="eyebrow rv">🔐 Security Guide · Published 7 October 2026</span>
  <h1 class="rv d1">How to Enable <span class="grad">Roobet 2FA</span></h1>
  <p class="lead rv d2">Two-factor authentication adds a rotating code to the login process. The setup is quick, but the recovery key must be treated like a password.</p>
</div></section>
<section style="padding-top:10px"><article class="wrap" style="max-width:880px">
  <img class="rv" src="/assets/roobet-2fa-guide.webp" alt="How to enable Roobet two-factor authentication safely" width="1200" height="630" style="width:100%;height:auto;border-radius:18px;border:1px solid var(--border);margin-bottom:34px">
  <p class="rv" style="color:var(--muted);font-size:.88rem">By <a href="/transparency" style="color:var(--gold)">RoobetHub Editorial Team</a> · Reviewed 7 October 2026 · 7 min read</p>
  <div class="card rv" style="border-color:rgba(255,199,0,.38);margin-top:24px"><h2 style="font-size:1.25rem">Before you start</h2><p>Install a reputable authenticator app, open Roobet's Account Security page and prepare a private place to store the recovery key. Never save the key in a public screenshot or send it to someone offering account help.</p></div>

  <h2 class="rv" style="margin-top:48px">Roobet 2FA Setup: Step by Step</h2>
  <div style="display:grid;gap:12px;margin:20px 0 38px">
    <div class="mile rv"><span class="amt">1</span><p style="flex:1;color:var(--muted)"><b>Install an authenticator.</b> Roobet's guide recommends Authy and also explains setup using Google Authenticator.</p></div>
    <div class="mile rv d1"><span class="amt">2</span><p style="flex:1;color:var(--muted)"><b>Open Account Security.</b> Sign in through the official Roobet domain and navigate to the security settings.</p></div>
    <div class="mile rv d2"><span class="amt">3</span><p style="flex:1;color:var(--muted)"><b>Enable Two-Factor Authentication.</b> Use the switch at the bottom of the security page.</p></div>
    <div class="mile rv d3"><span class="amt">4</span><p style="flex:1;color:var(--muted)"><b>Scan the QR code or enter the setup key.</b> The authenticator app will create a Roobet entry.</p></div>
    <div class="mile rv"><span class="amt">5</span><p style="flex:1;color:var(--muted)"><b>Store the recovery key privately.</b> Anyone with it may be able to remove 2FA from the account.</p></div>
    <div class="mile rv d1"><span class="amt">6</span><p style="flex:1;color:var(--muted)"><b>Enter the current six-digit code.</b> Codes rotate every 30 seconds, so use the newest value shown in the app.</p></div>
  </div>

  <h2 class="rv" style="margin-top:48px">How to Protect the Recovery Key</h2>
  <p class="rv" style="color:var(--muted)">The recovery key is not an ordinary verification code. Roobet's official instructions warn that it can be used to remove two-factor authentication. Keep it separate from your everyday login credentials, preferably in a secure password manager or offline location only you control.</p>
  <div class="cards c2 rv"><div class="card"><div class="ic">✅</div><h3>Do</h3><p>Keep one private backup, secure the email connected to the account and review active sessions from the official security page.</p></div><div class="card" style="border-color:rgba(255,90,90,.28)"><div class="ic">⛔</div><h3>Never</h3><p>Share the recovery key, QR code, password or current authenticator code with an affiliate, moderator or unsolicited “support” account.</p></div></div>

  <h2 class="rv" style="margin-top:48px">If the 2FA Code Is Rejected</h2>
  <ul class="rv" style="color:var(--muted);line-height:1.9;padding-left:24px"><li>Wait for a fresh code and enter it before the 30-second timer expires.</li><li>Set the phone or computer clock to automatic time synchronization.</li><li>Confirm that you selected the Roobet entry rather than another account in the authenticator.</li><li>Use only the official recovery and support process if access is lost.</li></ul>
  <p class="rv" style="color:var(--muted)">Do not disable security because of a temporary code error, and do not pay a third party to “recover” the account.</p>

  <h2 class="rv" style="margin-top:48px">2FA and Roobet Chat Access</h2>
  <p class="rv" style="color:var(--muted)">Roobet's current chat-requirements article lists two separate conditions: 2FA must be enabled and the account must have wagered at least $500. Enabling 2FA therefore improves security but does not, by itself, guarantee chat access.</p>

  <h2 class="rv" style="margin-top:48px">Primary Sources</h2>
  <p class="rv" style="color:var(--muted)">The setup steps were checked against Roobet's official <a href="https://help.roobet.com/en/articles/5017812-2fa-guide" target="_blank" rel="noopener noreferrer" style="color:var(--gold)">2FA Guide</a> and <a href="https://help.roobet.com/en/articles/6840930-chat-requirements" target="_blank" rel="noopener noreferrer" style="color:var(--gold)">Chat Requirements</a> on 7 October 2026.</p>

  <h2 class="rv" style="margin-top:48px">Roobet 2FA FAQ</h2>
  <div class="faq rv" style="max-width:none">{"".join(f'<div class="faq-item"><button>{q}<span>+</span></button><div class="answer"><p>{a}</p></div></div>' for q,a in twofa_faq)}</div>
</article></section>
{cta_banner("Secure Your Account First","Enable 2FA, protect your recovery key and complete verification before handling deposits or rewards.")}
""")

# ================= BLOG: RESTRICTED COUNTRIES =================
regions_faq = [
    ("In which countries is Roobet legal?", "Roobet does not publish a list of countries where it is legal. It publishes a list of restricted regions whose residents may not access the website or register an account: Aruba, Australia, Bonaire, Cuba, Curaçao, Cyprus, Gibraltar, Haiti, Iran, Iraq, Malta, Myanmar, the Netherlands, Nicaragua, North Korea, Saba, Saint Maarten, Saint Martin, South Sudan, Statia, Syria, the United States, the United Kingdom, Yemen and Zimbabwe. A country missing from that list does not make online gambling legal there; the law where you live decides that."),
    ("Can residents of the United States use Roobet?", "Roobet's restricted-regions article reviewed on 25 November 2026 lists the United States among jurisdictions whose residents may not access the website or register an account."),
    ("Why can an available Roobet account still be missing a game?", "Third-party game providers apply their own regional restrictions. A provider or individual game may be unavailable even where the Roobet account itself is permitted."),
    ("Can I use a VPN to use Roobet?", "No. Do not use a VPN, a false address or someone else's details to get around a Roobet regional restriction. It breaks platform rules, causes KYC mismatches at verification and puts any deposited funds at risk. If you are in a restricted region, do not register."),
    ("Where should I verify current regional availability?", "Check Roobet's current Restricted Regions and Regional Restrictions by Game Provider Help Center articles, the Terms of Service and the availability shown in your authenticated account."),
]
PAGES["roobet-restricted-countries.html"] = dict(
    title="Roobet Restricted Countries & Game Provider Rules (2026)",
    desc="Roobet restricted countries explained: account-level eligibility, separate game-provider restrictions, VPN risks and how to verify current availability safely.",
    kw="roobet restricted countries, where is roobet restricted, roobet countries, roobet game provider restrictions",
    og_image="/assets/roobet-restricted-countries.webp",
    og_type="article",
    schema=[
        {"@context":"https://schema.org","@type":"Article","headline":"Roobet Restricted Countries and Game Provider Rules","description":"A current guide to Roobet account restrictions and separate third-party game-provider rules.","image":SITE + "/assets/roobet-restricted-countries.webp","datePublished":"2026-10-07","dateModified":"2026-12-10","author":{"@type":"Organization","name":"RoobetHub Editorial Team"},"publisher":{"@type":"Organization","name":"RoobetHub","url":SITE + "/"}},
        {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in regions_faq]},
    ],
    body=f"""
<section class="page-hero"><div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / <a href="/blog">Blog</a> / Regional Eligibility</p>
  <span class="eyebrow rv">🌍 Eligibility Guide · Updated 25 November 2026</span>
  <h1 class="rv d1">Roobet Restricted Countries <span class="grad">&amp; Provider Rules</span></h1>
  <p class="lead rv d2">Roobet account access and individual casino-game availability are controlled by different restriction lists. Understanding that distinction prevents many registration and KYC problems.</p>
</div></section>
<section style="padding-top:10px"><article class="wrap" style="max-width:880px">
  <img class="rv" src="/assets/roobet-restricted-countries.webp" alt="Roobet restricted countries and game provider availability" width="1200" height="630" style="width:100%;height:auto;border-radius:18px;border:1px solid var(--border);margin-bottom:34px">
  <p class="rv" style="color:var(--muted);font-size:.88rem">By <a href="/transparency" style="color:var(--gold)">RoobetHub Editorial Team</a> · Reviewed 25 November 2026 · 9 min read</p>
  <div class="card rv" style="border-color:rgba(255,199,0,.38);margin-top:24px"><h2 style="font-size:1.25rem">Two different questions</h2><p><b>Account eligibility:</b> may a resident access Roobet or register an account? <b>Provider availability:</b> if the account is allowed, may a particular studio supply its games in that location? Passing the first test does not guarantee every game will appear.</p></div>

  <p class="rv" style="color:var(--muted)"><b>Quick answer:</b> the United States, United Kingdom and Australia are on Roobet's restricted-resident list. A country being absent from this list does not establish local legality or guarantee access. Check the current terms and official support before registering or depositing.</p>
  <h2 class="rv" style="margin-top:48px">Roobet's Current Account-Level Restricted List</h2>
  <p class="rv" style="color:var(--muted)">Roobet's official Restricted Regions article, dated 25 August 2026 and checked again on 25 November 2026, lists residents of the following jurisdictions and territories as unable to access the website or register an account:</p>
  <div class="card rv"><p style="color:var(--muted);line-height:1.9;margin:0">Aruba, Australia, Bonaire, Cuba, Curaçao, Cyprus, Gibraltar, Haiti, Iran, Iraq, Malta, Myanmar, Netherlands, Nicaragua, North Korea, Saba, Saint Maarten, Saint Martin, South Sudan, Statia, Syria, United States, United Kingdom, Yemen and Zimbabwe.</p></div>
  <p class="rv" style="color:var(--muted)">This list is time-sensitive. Do not treat a copied list as permanent legal advice. Roobet's current Help Center, Terms of Service and the laws applying where you are located control eligibility.</p>

  <h2 class="rv" style="margin-top:48px">Why Some Games Can Still Be Missing</h2>
  <p class="rv" style="color:var(--muted)">Roobet publishes a separate provider-restrictions article because third-party studios make their own distribution decisions. A provider may block an entire country, restrict only selected regulated regions or apply extra rules to premium content and individual titles.</p>
  <div class="cards c2 rv"><div class="card"><div class="ic">👤</div><h3>Account-level rule</h3><p>Determines whether a resident may use the Roobet website or register an account.</p></div><div class="card"><div class="ic">🎮</div><h3>Provider-level rule</h3><p>Determines whether a studio's games are supplied in a particular location after account access is established.</p></div></div>
  <p class="rv" style="color:var(--muted)">That is why a friend in another permitted region may see a slot that does not appear in your lobby. It does not necessarily mean the account is broken or the game has been removed globally.</p>

  <h2 class="rv" style="margin-top:48px">Do Not Use a VPN or False Details</h2>
  <div class="card rv" style="border-color:rgba(255,90,90,.32)"><h3>Stop if your location is restricted</h3><p>Do not use a VPN, false address, borrowed identity document or another person's account to bypass a restriction. Those actions can violate platform rules, create KYC mismatches and put deposited funds at risk.</p></div>
  <p class="rv" style="color:var(--muted)">If you travel or relocate, ask official support how the change affects the account before depositing or playing. An affiliate cannot authorize access, override a provider block or guarantee that a withdrawal will be approved.</p>

  <h2 class="rv" style="margin-top:48px">Eligibility Checklist Before Registration</h2>
  <ol class="rv" style="color:var(--muted);line-height:2;padding-left:24px"><li>Read the current Roobet Restricted Regions article.</li><li>Check the Terms of Service and the law applicable in your location.</li><li>Review provider restrictions if a particular studio or game matters to you.</li><li>Use your real location and identity information during registration and KYC.</li><li>Confirm any uncertainty with official support before depositing.</li></ol>
  <p class="rv" style="color:var(--muted)">If you are eligible and proceed, our <a href="/how-to-kyc-on-roobet" style="color:var(--gold)">KYC guide</a> explains verification, while the <a href="/how-to-enable-roobet-2fa" style="color:var(--gold)">2FA guide</a> covers account security.</p>

  <h2 class="rv" style="margin-top:48px">Primary Sources</h2>
  <p class="rv" style="color:var(--muted)">This guide was checked against Roobet's official <a href="https://help.roobet.com/en/articles/13686927-roobet-restricted-regions" target="_blank" rel="noopener noreferrer" style="color:var(--gold)">Restricted Regions</a> and <a href="https://help.roobet.com/en/articles/6610575-regional-restrictions-by-game-provider" target="_blank" rel="noopener noreferrer" style="color:var(--gold)">Regional Restrictions by Game Provider</a> articles on 25 November 2026.</p>

  <h2 class="rv" style="margin-top:48px">Restricted Countries FAQ</h2>
  <div class="faq rv" style="max-width:none">{"".join(f'<div class="faq-item"><button>{q}<span>+</span></button><div class="answer"><p>{a}</p></div></div>' for q,a in regions_faq)}</div>
</article></section>
{cta_banner("Check Eligibility Before Depositing","Use accurate location details, complete KYC honestly and never bypass a regional restriction.")}
""")


# ================= WATCH LIVE =================
watch_faq = [
    ("How do I know when DailyGambling is live?",
     "A green LIVE badge appears in the navigation of every page on this site the moment the stream goes live, and this page switches to LIVE NOW with the player ready to watch. You can also follow DailyGambling on Kick to get notified directly."),
    ("How do I enter the stream giveaways?",
     "Giveaways are announced and dropped live on stream, so being present is how you enter. When a raffle is running between streams, sign in with your Kick account on the giveaways page and you are entered with one click, one entry per account."),
    ("Do I earn rewards for watching the stream?",
     "Yes. Watch time on DailyGambling's Kick stream earns ELITE Points \u2014 50 points for every 15 minutes of activity \u2014 which you redeem in the ELITE Points Shop for free balance and bonus buys."),
]
watch_faq_html = "".join('<details class="rv"><summary>%s</summary><div class="a">%s</div></details>' % (q, a) for q, a in watch_faq)

PAGES["watch.html"] = dict(
    title="Watch DailyGambling Live on Kick \u2014 Roobet Code DAILY",
    desc="Watch DailyGambling live on Kick right here. Earn ELITE Points for your watch time, catch live giveaways and slot challenges, and play along on Roobet with code DAILY.",
    kw="dailygambling live, watch dailygambling, dailygambling kick, roobet live stream, live slots stream, kick gambling stream",
    schema=[
        {"@context": "https://schema.org", "@type": "VideoObject",
         "name": "DailyGambling Live on Kick",
         "description": "Live Roobet slots stream from DailyGambling with live giveaways, slot challenges and ELITE Points for watch time.",
         "thumbnailUrl": SITE + "/assets/og-image.png",
         "uploadDate": "2026-08-07",
         "embedUrl": "https://player.kick.com/dailygambling",
         "publisher": {"@type": "Organization", "name": "RoobetHub"}},
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in watch_faq]},
    ],
    body=f"""
<section class="page-hero watch-hero" style="padding:18px 0 14px">{HERO_BD_SHORT}<div class="wrap watch-wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / Watch Live</p>
  <div class="watch-top">
   <div class="watch-copy">
    <span class="eyebrow rv" id="watch-status">Checking stream status&hellip;</span>
    <h1 class="rv d1">Watch <span class="grad">DailyGambling</span> live on Kick</h1>
    <p class="lead rv d2">Bonus buys, the $50K leaderboard grind and live giveaways &mdash; all under code <b style="color:var(--gold)">DAILY</b>.</p>
   </div>
   <div class="live-stats rv d3">
    <div class="ls-item" id="ls-watching" hidden><span>Watching</span><b>&mdash;</b></div>
    <div class="ls-item" id="ls-uptime" hidden><span>Uptime</span><b>&mdash;</b></div>
    {'<div class="ls-item"><span>Community Raffle</span><b>Free entry</b></div>' if RAFFLE["live"] else ''}
    <div class="ls-item"><span>Code</span><b class="gold">DAILY</b></div>
    <a class="btn btn-gold" href="{KICK}" target="_blank" rel="noopener">Follow on Kick</a>
   </div>
  </div>
</div></section>

<section class="watch-sec"><div class="wrap watch-wrap">
  <div class="stream-grid rv">
    <div>
      <div class="stream-frame" id="stream-frame">
        <iframe src="https://player.kick.com/dailygambling?autoplay=true&amp;muted=true"
                title="DailyGambling live stream" allowfullscreen loading="lazy"
                allow="autoplay; fullscreen; picture-in-picture; encrypted-media"></iframe>
        <span class="stream-rule"></span>
      </div>
      <div class="stream-tools">
        <a class="btn btn-ghost" href="{KICK}" target="_blank" rel="noopener">Open on Kick &#8599;</a>
        <p class="stream-tip">Scroll down and the player docks to the top of the screen so you never lose the stream.</p>
      </div>
      <p class="chat-note" style="text-align:left;margin-top:8px">Video not playing? Kick&rsquo;s embedded player can fail to start &mdash; <a href="{KICK}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:600">watch on Kick</a>. Chat and stats above stay live either way.</p>
      <div class="streamer-row">
        <img class="streamer-av" src="/assets/roobet-logo.png" alt="DailyGambling" width="52" height="52" loading="lazy">
        <div class="streamer-meta">
          <b>DailyGambling</b>
          <span id="stream-title">Bonus buys, $50K leaderboard grind, live giveaways.</span>
        </div>
        <div class="streamer-cta">
          <a class="btn btn-ghost" href="{KICK}" target="_blank" rel="noopener">Follow on Kick</a>
          <a class="btn btn-ghost" href="{DISCORD}" target="_blank" rel="noopener">Discord</a>
        </div>
      </div>
    </div>
    <div>
      <div class="chat-card">
        <div class="chat-head"><span>Stream chat</span><span class="chat-live" id="chat-live" hidden><span class="live-dot"></span>live</span></div>
        <div class="stream-frame chat" id="chat-frame">
          <iframe src="https://kick.com/popout/dailygambling/chat" title="DailyGambling chat" loading="lazy"></iframe>
        </div>
      </div>
      <p class="chat-note">Chat not loading? <a href="{KICK}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:600">Open the stream on Kick</a> &mdash; some browsers block embedded chat.</p>
    </div>
  </div>
</div></section>

<section class="watch-sec"><div class="wrap watch-wrap">
  <div class="earn-panel rv">
    <div class="earn-copy">
      <span class="eyebrow">Watch-time &middot; ELITE Points</span>
      <h2>Every minute watched is points in the shop</h2>
      <p class="lead">Watch DailyGambling live on Kick under code DAILY and rack up ELITE Points &mdash; redeemable for real prizes via Slotessentials. Type <b style="color:var(--gold)">!points</b> in the stream chat to check your balance instantly.</p>
      <div class="hero-cta" style="justify-content:flex-start;margin-top:16px">
        <a class="btn btn-gold" href="{KICK}" target="_blank" rel="noopener">Watch &amp; earn</a>
        <a class="btn btn-ghost" href="/elite-points">Points shop</a>
      </div>
    </div>
    <div class="earn-rate">
      <div class="er-row">
        <div class="er-cell"><span class="earn-label" id="er-l-label">Earn rate</span><b class="er-fig" id="er-l-fig">50<i>pts / 15 min</i></b></div>
        <div class="er-cell right" id="er-r" hidden><span class="earn-label">Earned (est.)</span><b class="er-fig plain" id="sess-pts">0</b></div>
      </div>
      <div class="earn-bar" id="sess-barwrap" hidden><i id="sess-bar"></i></div>
      <div class="earn-tiers">
        <div><b>30 min</b><span>100 pts</span></div>
        <div><b>2 hrs</b><span>400 pts</span></div>
        <div><b>4 hrs</b><span>800 pts</span></div>
      </div>
      <p class="earn-note">Type <b style="color:var(--gold)">!points</b> in the Kick chat for your real balance. Session figures are an estimate at the standard rate.</p>
    </div>
  </div>
</div></section>

{schedule_block()}

<section class="watch-sec"><div class="wrap watch-wrap">
  <div class="cards c4">
    <a class="card rv" href="/giveaways#raffle"><div class="ic">&#127881;</div><h3>Live giveaways</h3><p>Drops happen during stream{" &mdash; and our Kick-verified raffle runs on the site between them" if RAFFLE["live"] else ", and a Kick-verified raffle runs on the site when one is open"}.</p><span class="more">{"Enter the raffle" if RAFFLE["live"] else "See the raffle"} {ARR}</span></a>
    <a class="card rv d1" href="/slot-challenges"><div class="ic">&#127918;</div><h3>Slot challenges</h3><p>Challenges get announced live. Complete them and claim extra prizes on top of your rewards.</p><span class="more">See challenges {ARR}</span></a>
    <a class="card rv d2" href="/leaderboard"><div class="ic">&#127942;</div><h3>Play the leaderboard</h3><p>Wager along under code DAILY and climb the $50,000 monthly board while you watch.</p><span class="more">Standings {ARR}</span></a>
    <a class="card rv d3" href="/youtube"><div class="ic">&#127909;</div><h3>Missed the stream?</h3><p>Recent uploads and full sessions land on the DailyGambling YouTube channel.</p><span class="more">Watch recent videos {ARR}</span></a>
  </div>
</div></section>

<section class="watch-sec"><div class="wrap watch-wrap">
  <div class="faq-split">
    <div class="rv">
      <span class="eyebrow">FAQ</span>
      <h2>Watching &amp; earning</h2>
      <p class="lead" style="font-size:14px">Three quick answers about the stream, giveaways and points.</p>
      <div class="hero-cta" style="justify-content:flex-start;margin-top:16px">
        <a class="btn btn-gold" href="{DAILY}" rel="nofollow sponsored" target="_blank">Play along on code DAILY</a>
      </div>
    </div>
    <div class="faq rv d1">{watch_faq_html}</div>
  </div>
</div></section>

{TICKER}

""")


# ================= YOUTUBE =================
yt_faq = [
    ("Where can I watch DailyGamba's videos?",
     "Full sessions, bonus hunts and highlights are uploaded to the DailyGambling YouTube channel. Live streams run on Kick \u2014 the two are separate, so subscribe on YouTube for the uploads and follow on Kick to catch streams live."),
    ("Do YouTube views earn ELITE Points?",
     "ELITE Points are earned for watch time on the live Kick stream \u2014 50 points per 15 minutes \u2014 along with the Slotessentials daily case, leaderboard finishes and record win submissions. YouTube uploads are for catching up on sessions you missed."),
]
yt_faq_html = "".join('<details class="rv"><summary>%s</summary><div class="a">%s</div></details>' % (q, a) for q, a in yt_faq)

PAGES["youtube.html"] = dict(
    title="DailyGambling on YouTube — Slot Sessions & Bonus Hunts",
    desc="Watch DailyGambling's latest YouTube uploads \u2014 full slot sessions, bonus hunts and max win highlights. Play along on Roobet with code DAILY and claim the $100,000 monthly rewards.",
    kw="dailygambling youtube, dailygambling youtube, slot session videos, bonus hunt videos, roobet slots youtube",
    body=f"""
<section class="page-hero">{HERO_BD_SHORT}<div class="wrap">
  <p class="breadcrumb rv"><a href="/">Home</a> / YouTube</p>
  <span class="eyebrow rv">Uploads &middot; Full Sessions</span>
  <h1 class="rv d1">DailyGambling on <span class="grad">YouTube</span></h1>
  <p class="lead rv d2">Full slot sessions, bonus hunts and max win highlights. Live streams run on <a href="/watch" style="color:var(--gold);font-weight:600">Kick</a> &mdash; the uploads live here.</p>
  <div class="hero-cta rv d3">
    <a class="btn btn-gold btn-lg pulse" href="{YOUTUBE}" target="_blank" rel="noopener">Subscribe on YouTube</a>
    <a class="btn btn-ghost btn-lg" href="/watch">Watch live on Kick</a>
  </div>
</div></section>

<section style="padding-top:0"><div class="wrap">
  <div class="sec-head rv">
    <div><span class="eyebrow">Latest Uploads</span><h2>Recent videos</h2></div>
    <p class="lead">Straight from the channel &mdash; refreshed automatically.</p>
  </div>
  <div class="vid-grid" id="yt-grid">
    <p style="color:var(--text-dim);font-size:14px">Loading latest videos&hellip;</p>
  </div>
</div></section>

<section style="padding-top:8px"><div class="wrap">
  <div class="cards c3">
    <a class="card rv" href="/watch"><div class="ic">&#128250;</div><h3>Catch it live</h3><p>Streams run on Kick with live giveaways and ELITE Points for watch time.</p><span class="more">Watch live {ARR}</span></a>
    <a class="card rv d1" href="/leaderboard"><div class="ic">&#127942;</div><h3>Play along</h3><p>Wager under code DAILY and climb the $50,000 monthly leaderboard.</p><span class="more">Standings {ARR}</span></a>
    <a class="card rv d2" href="/max-win-merch"><div class="ic">&#128085;</div><h3>Max win merch</h3><p>Land a max win on a featured slot under our code and the shirt ships free.</p><span class="more">View merch {ARR}</span></a>
  </div>
</div></section>

<section style="padding-top:8px"><div class="wrap">
  <div class="faq-split">
    <div class="rv">
      <span class="eyebrow">FAQ</span>
      <h2>YouTube &amp; Kick</h2>
      <p class="lead" style="font-size:14px">Where to watch what.</p>
    </div>
    <div class="faq rv d1">{yt_faq_html}</div>
  </div>
</div></section>

{cta_banner("Play the Same Slots", "Join Roobet with code DAILY and every spin counts toward the $50K leaderboard and your milestones.")}
""")

# ================= TRUST & PUBLISHER PAGES =================
PAGES["about.html"] = dict(
    title="About RoobetHub — Who We Are & How Our Rewards Work",
    desc="Meet the DailyGambling team behind RoobetHub, learn how our Roobet rewards are funded and tracked, and see how we verify guides before publishing.",
    kw="about roobethub, dailygambling roobet, roobet rewards team, roobet code daily",
    schema={"@context":"https://schema.org","@type":"AboutPage"},
    body=f"""
<section class="page-hero"><div class="wrap">
  {crumb("About RoobetHub")}
  <span class="eyebrow rv">Independent rewards hub &middot; Built by players</span>
  <h1 class="rv d1">About <span class="grad">RoobetHub</span></h1>
  <p class="lead rv d2">RoobetHub is the DailyGambling team's independent home for Roobet reward guides, live community programs and practical account help.</p>
</div></section>

<section style="padding-top:18px"><div class="wrap" style="max-width:960px">
  <div class="cards c2">
    <div class="card rv"><div class="glow"></div><div class="ic">&#127942;</div><h2 style="font-size:1.35rem">What we operate</h2><p>We publish the live $50,000 wager leaderboard, monthly wager milestones, ELITE Points, Max Win Merch, slot challenges, community giveaways and limited promotions available to eligible players using code DAILY or ELITE.</p></div>
    <div class="card rv d1"><div class="glow"></div><div class="ic">&#128214;</div><h2 style="font-size:1.35rem">What we explain</h2><p>Our guides cover Roobet's own rewards system, deposits, withdrawals, verification, account security, restricted regions and the practical questions players ask before risking money.</p></div>
  </div>

  <h2 class="rv" style="margin-top:56px">RoobetHub Is Independent</h2>
  <p class="rv" style="color:var(--muted);margin-top:12px">RoobetHub is not Roobet and does not operate the Roobet casino. We are an independent affiliate publisher and rewards community. Roobet controls casino accounts, identity checks, deposits, withdrawals, game availability and its native reward system. Our team controls only the additional RoobetHub programs described on this site.</p>

  <h2 class="rv" style="margin-top:42px">Roobet vs. RoobetHub: where to go for help</h2><p>Roobet runs the casino account, cashier, verification and account limits. RoobetHub is an independent guide and affiliate community site. For a missing transaction or account decision, go through the <a href="https://help.roobet.com/en/">official Roobet Help Center</a>. For independent guidance, start with our <a href="/roobet-rewards-guide">rewards guide</a> or our explanation of <a href="/roobet-game-history">game history references</a>.</p>
  <h2 class="rv" style="margin-top:42px">Why This Site Exists</h2>
  <p class="rv" style="color:var(--muted);margin-top:12px">Players should be able to see the actual reward ladder, current standings, claim instructions and important limitations before joining a code. That is why the leaderboard is pulled from the affiliate data feed, why payout totals are documented in our <a href="/transparency" style="color:var(--gold);font-weight:700">transparency report</a>, and why important Roobet facts link back to official documentation.</p>

  <h2 class="rv" style="margin-top:42px">The Team Behind RoobetHub</h2>
  <p class="rv" style="color:var(--muted);margin-top:12px">The RoobetHub Editorial Team works with DailyGambling's streaming and VIP teams. The editorial side checks sources and maintains guides; the community side runs the leaderboard, promotions and reward claims; and the VIP team helps eligible members through Telegram and Discord. DailyGambling's sessions and reward activity can be followed on <a href="{KICK}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">Kick</a> and <a href="{YOUTUBE}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">YouTube</a>.</p>

  <div class="card rv" style="margin-top:42px"><span class="eyebrow">Questions or corrections?</span><h2 style="margin-top:10px">Talk to a real person</h2><p style="color:var(--muted);margin-top:10px">Use our <a href="/contact" style="color:var(--gold);font-weight:700">contact page</a> for reward help, a correction, or a question about how a claim is handled. For casino-account decisions such as KYC approval or a withdrawal review, contact Roobet's official support directly.</p></div>
</div></section>
""")

PAGES["editorial-policy.html"] = dict(
    title="RoobetHub Editorial Policy — Sources, Reviews & Corrections",
    desc="How RoobetHub verifies casino information, separates Roobet facts from community offers, dates updates, handles corrections and protects editorial accuracy.",
    kw="roobethub editorial policy, roobet guide sources, roobet rewards verification",
    body=f"""
<section class="page-hero"><div class="wrap">
  {crumb("Editorial Policy")}
  <span class="eyebrow rv">Last reviewed 12 November 2026</span>
  <h1 class="rv d1">Our <span class="grad">Editorial Policy</span></h1>
  <p class="lead rv d2">Every important claim should tell you what is official, what is first-party RoobetHub data, and when it was last checked.</p>
</div></section>

<section style="padding-top:18px"><div class="wrap" style="max-width:900px">
  <h2 class="rv">Our Source Order</h2>
  <div class="cards c2" style="margin-top:20px">
    <div class="card rv"><div class="ic">1</div><h3>Official Roobet documentation</h3><p>Roobet's Help Center and account interface are the primary sources for native rewards, KYC, security, deposits, withdrawals and regional access.</p></div>
    <div class="card rv d1"><div class="ic">2</div><h3>Live first-party data</h3><p>Leaderboard standings come from our Roobet affiliate feed. RoobetHub payout and promotion records come from the team operating those programs.</p></div>
    <div class="card rv"><div class="ic">3</div><h3>Provider documentation</h3><p>Game rules, RTP configurations and maximum wins should come from the developer or the in-game information panel, not copied affiliate claims.</p></div>
    <div class="card rv d1"><div class="ic">4</div><h3>Hands-on verification</h3><p>We use current screens and team experience to clarify steps, but never present an observation as a universal casino rule.</p></div>
  </div>

  <h2 class="rv" style="margin-top:52px">How Reviews and Updates Work</h2>
  <p class="rv" style="color:var(--muted);margin-top:12px">The editor checks time-sensitive facts against a current primary source, adds a visible review date to guide pages, and updates structured data and the sitemap only when the page materially changes. We do not change a date merely to make an old page appear fresh. Reward amounts, promotion windows and casino rules can change; a live account or official support always controls if it conflicts with an older article.</p>

  <h2 class="rv" style="margin-top:42px">Official Rewards vs. RoobetHub Rewards</h2>
  <p class="rv" style="color:var(--muted);margin-top:12px">Roobet's Instant Rakeback, Vault, daily, weekly and monthly rewards are native casino features. The RoobetHub leaderboard, wager milestones, merchandise, ELITE Points and community promotions are separate affiliate-community programs. We label and source them separately so readers are not led to think an affiliate offer is guaranteed by the casino.</p>

  <h2 class="rv" style="margin-top:42px">Affiliate Relationships Do Not Buy Conclusions</h2>
  <p class="rv" style="color:var(--muted);margin-top:12px">RoobetHub can earn commission when an eligible player uses one of our tracked links or codes. That relationship funds the site and community rewards, but it does not change the source hierarchy above. Limitations, eligibility conditions and risks belong beside the benefit, not hidden after the call to action. Read the complete <a href="/affiliate-disclosure" style="color:var(--gold);font-weight:700">affiliate disclosure</a>.</p>

  <h2 class="rv" style="margin-top:42px">Corrections</h2>
  <p class="rv" style="color:var(--muted);margin-top:12px">If a fact is wrong or outdated, send the page URL and supporting source through our <a href="/contact" style="color:var(--gold);font-weight:700">contact page</a>. Material errors are corrected in the page copy, visible review date, structured data and sitemap. We do not silently leave a known error in place because it ranks.</p>

  <div class="card rv" style="margin-top:42px"><span class="eyebrow">Current primary references</span><p style="color:var(--muted);margin-top:10px"><a href="{ROOBET_REWARDS_SOURCE}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">Roobet: Rewards Explained</a> &middot; <a href="{ROOBET_PROMO_SOURCE}" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">Roobet: Promo Codes Explained</a> &middot; <a href="https://help.roobet.com/en/" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">Roobet Help Center</a></p></div>
</div></section>
""")

PAGES["affiliate-disclosure.html"] = dict(
    title="RoobetHub Affiliate Disclosure — How Codes DAILY & ELITE Work",
    desc="RoobetHub is an independent affiliate site. Learn how tracked links and codes DAILY and ELITE support the site and which rewards are separate from Roobet.",
    kw="roobethub affiliate disclosure, roobet code daily, roobet code elite",
    body=f"""
<section class="page-hero"><div class="wrap">
  {crumb("Affiliate Disclosure")}
  <span class="eyebrow rv">Plain-language disclosure</span>
  <h1 class="rv d1">Affiliate <span class="grad">Disclosure</span></h1>
  <p class="lead rv d2">RoobetHub is independent from Roobet and can earn commission when eligible users join or play through our tracked links and codes.</p>
</div></section>

<section style="padding-top:18px"><div class="wrap" style="max-width:860px">
  <h2 class="rv">How RoobetHub Is Funded</h2>
  <p class="rv" style="color:var(--muted);margin-top:12px">Links marked with code DAILY or ELITE are affiliate links. If an eligible player uses one, Roobet can attribute that account's activity to our community and pay us a commission. There is no separate charge added to the player's deposit or wager for using the tracked link.</p>

  <h2 class="rv" style="margin-top:42px">What the Relationship Means</h2>
  <div class="cards c2" style="margin-top:20px">
    <div class="card rv"><div class="ic">&#10003;</div><h3>We run the extra programs</h3><p>Leaderboard prizes, wager milestones, ELITE Points, merch and community promotions are funded and administered through the RoobetHub/DailyGambling affiliate community unless a page explicitly says otherwise.</p></div>
    <div class="card rv d1"><div class="ic">&#10007;</div><h3>We do not control accounts</h3><p>Roobet alone handles balances, game results, KYC decisions, restrictions, deposits and withdrawals. Our team cannot approve or override those decisions.</p></div>
  </div>

  <h2 class="rv" style="margin-top:42px">Offers and Eligibility Can Change</h2>
  <p class="rv" style="color:var(--muted);margin-top:12px">A reward is not guaranteed merely because a link appears on this site. Age, country, account status, code attribution, wagering, promotion dates and other terms can affect eligibility. Read the current page terms and confirm the offer in your account before depositing or playing.</p>

  <h2 class="rv" style="margin-top:42px">Our Linking Standard</h2>
  <p class="rv" style="color:var(--muted);margin-top:12px">Commercial outbound links are marked <code>rel=&quot;sponsored nofollow&quot;</code> in the page code. Editorial source links point to the relevant documentation without affiliate tracking. Our <a href="/editorial-policy" style="color:var(--gold);font-weight:700">editorial policy</a> explains how facts and corrections are handled independently of conversion value.</p>

  <div class="card rv" style="margin-top:42px"><h2>Play only if it stays entertainment</h2><p style="color:var(--muted);margin-top:10px">An affiliate reward never improves the house edge or makes gambling a source of income. Set a hard budget, do not chase losses, and use our <a href="/responsible-gambling" style="color:var(--gold);font-weight:700">responsible gambling resources</a> if play stops feeling controlled.</p></div>
</div></section>
""")

PAGES["responsible-gambling.html"] = dict(
    title="Responsible Gambling Help & Safer Play Resources | RoobetHub",
    desc="Practical safer-gambling steps, warning signs and independent support resources for RoobetHub visitors. Gambling is 18+ and never a way to make money.",
    kw="responsible gambling help, safer gambling resources, problem gambling support",
    body=f"""
<section class="page-hero"><div class="wrap">
  {crumb("Responsible Gambling")}
  <span class="eyebrow rv">18+ &middot; Support is available</span>
  <h1 class="rv d1">Keep Gambling <span class="grad">Controlled</span></h1>
  <p class="lead rv d2">Gambling is paid entertainment with a real risk of loss. Rewards, rakeback and leaderboards do not remove the house edge.</p>
</div></section>

<section style="padding-top:18px"><div class="wrap" style="max-width:900px">
  <div class="cards c3">
    <div class="card rv"><div class="ic">&#128176;</div><h3>Set the loss limit first</h3><p>Choose an amount you can afford to lose before starting. Do not increase it because a session is going badly.</p></div>
    <div class="card rv d1"><div class="ic">&#9201;</div><h3>Set a time limit</h3><p>Take breaks and stop at the planned time. Long sessions make it harder to judge risk clearly.</p></div>
    <div class="card rv d2"><div class="ic">&#128683;</div><h3>Never chase losses</h3><p>A larger bet does not make a previous loss more likely to return. Every wager carries new risk.</p></div>
  </div>

  <h2 class="rv" style="margin-top:52px">Signs It Is Time to Stop</h2>
  <ul class="rv" style="color:var(--muted);margin:16px 0 0 22px;line-height:1.9">
    <li>Borrowing money, using bill money or hiding spending</li>
    <li>Trying to win losses back by increasing bets or session length</li>
    <li>Feeling anxious, angry or unable to stop when planned</li>
    <li>Gambling interfering with sleep, work, relationships or health</li>
    <li>Seeing rewards or leaderboard position as a reason to exceed your budget</li>
  </ul>
  <p class="rv" style="color:var(--muted);margin-top:18px">If any of these feel familiar, stop gambling now, contact the operator to ask about limits or self-exclusion, and talk to an independent support service. Our affiliate or VIP team cannot provide treatment or override casino safeguards.</p>

  <h2 class="rv" style="margin-top:42px">Independent Help</h2>
  <div class="cards c2" style="margin-top:20px">
    <a class="card rv" href="https://www.ncpgambling.org/help-treatment/" target="_blank" rel="noopener"><div class="ic">&#127482;&#127480;</div><h3>United States</h3><p>The National Problem Gambling Helpline connects people to support across every state and U.S. territory. Call or text 1-800-MY-RESET, or use its online chat.</p><span class="more">NCPG help and treatment {ARR}</span></a>
    <a class="card rv d1" href="https://www.gamcare.org.uk/get-support/" target="_blank" rel="noopener"><div class="ic">&#127468;&#127463;</div><h3>United Kingdom</h3><p>GamCare provides information and support services for people affected by gambling harms in Great Britain.</p><span class="more">Find GamCare support {ARR}</span></a>
    <a class="card rv" href="https://gamblingtherapy.org/" target="_blank" rel="noopener"><div class="ic">&#127758;</div><h3>International support</h3><p>Gambling Therapy offers online information and support for people affected by gambling-related harm around the world.</p><span class="more">Visit Gambling Therapy {ARR}</span></a>
    <a class="card rv d1" href="https://help.roobet.com/en/" target="_blank" rel="noopener"><div class="ic">&#128274;</div><h3>Account controls</h3><p>Contact Roobet's official Help Center for the limits, breaks or self-exclusion options available on your account.</p><span class="more">Roobet Help Center {ARR}</span></a>
  </div>

  <div class="card rv" style="margin-top:42px;border-color:rgba(255,199,0,.5)"><h2>If there is immediate danger</h2><p style="color:var(--muted);margin-top:10px">Problem-gambling services are not emergency responders. If you or someone else is in immediate danger, contact local emergency services or a crisis service in your country now.</p></div>
</div></section>
""")

# ================= WRITE FILES =================
import re
def post(s):
    # DAILY is the lead code everywhere
    s = s.replace('<b style="color:var(--gold)">ELITE</b> or <b style="color:var(--gold)">DAILY</b>',
                  '<b style="color:var(--gold)">DAILY</b> or <b style="color:var(--gold)">ELITE</b>')
    s = s.replace("ELITE or DAILY", "DAILY or ELITE")
    s = s.replace("Code ELITE & DAILY", "Code DAILY & ELITE")
    s = s.replace("code ELITE or DAILY", "code DAILY or ELITE")
    # hyperlink every standalone gold-bold code mention (never appears in meta tags)
    s = s.replace('<b style="color:var(--gold)">DAILY</b>',
                  f'<a href="{DAILY}" rel="nofollow sponsored" target="_blank" style="color:var(--gold);font-weight:700">DAILY</a>')
    s = s.replace('<b style="color:var(--gold)">ELITE</b>',
                  f'<a href="{ELITE}" rel="nofollow sponsored" target="_blank" style="color:var(--gold);font-weight:700">ELITE</a>')
    # Static assets stay relative so they resolve from disk too.
    s = s.replace('href="/css/', 'href="css/').replace('src="/js/', 'src="js/')
    s = s.replace('src="/assets/', 'src="assets/').replace('href="/assets/', 'href="assets/')
    # Page links stay EXTENSIONLESS and root-relative, matching the canonical tags
    # and sitemap. Rewriting them to "foo.html" (as this used to) made every internal
    # link route through Vercel's cleanUrls 308, which split indexing between
    # /foo and /foo.html in Search Console and diluted link equity.
    # Trade-off: opening the files straight from disk no longer navigates. Preview
    # with `python3 -m http.server` or on the deployed site instead.
    return s

# ================= PAGE FAQ SCHEMA =================
# Every page carries FAQPage structured data. Questions must be UNIQUE sitewide —
# Google discounts repeats — so nothing here may duplicate a question already used
# in faq_schema, the guides, or another page below.
PAGE_FAQS = {
"leaderboard.html": [
 ("How is the Roobet wager leaderboard calculated?",
  "Every wager you place on Roobet under code DAILY or ELITE counts toward your total for the period, which runs from the 16th of one month to the 15th of the next at midnight UTC. Standings are pulled live from the Roobet affiliate API and refresh every few minutes."),
 ("When do leaderboard prizes get paid out?",
  "Prizes are paid after the period closes on the 15th at midnight UTC. The VIP team contacts winners directly on Telegram or Discord to arrange payment, and cash prizes land in your Roobet balance."),
 ("Why is my username masked on the leaderboard?",
  "Usernames are partially masked so players cannot be identified or targeted from public standings. You can still find your own position using the search box on the leaderboard page."),
],
"wager-milestones.html": [
 ("Do wager milestones reset every month?",
  "Yes. The milestone track resets at the start of each month, so you begin fresh and climb the tiers again. Claims can be made at any point during the month once you hit a tier."),
 ("Can I claim wager milestones and the leaderboard at the same time?",
  "Yes. The same wagers count toward both, so hitting a milestone tier does not reduce your leaderboard total. They stack on top of each other."),
 ("What are the gameplay perks on higher milestone tiers?",
  "From $250,000 wagered upward, each tier adds gameplay bonuses on top of the cash: free spins, bonus buys and personal offers negotiated by the VIP team."),
],
"max-win-merch.html": [
 ("How do I prove I hit a max win?",
  "Take a screenshot of the win screen showing the multiplier and your Roobet username, then submit it through the claim form on the shirt page. The VIP team verifies it against your account."),
 ("Does Max Win Merch cost anything to ship?",
  "No. Shipping is free worldwide on every verified Max Win Merch drop. You cannot buy these shirts anywhere — they are only earned."),
 ("How many Max Win Merch designs are there?",
  f"{MERCH_LIVE} exclusive designs are live now across Pragmatic Play, Hacksaw Gaming and Nolimit City titles, with {MERCH_PLANNED - MERCH_LIVE} more planned and released as they drop."),
],
"vip-transfer.html": [
 ("What do I need to transfer my VIP status to Roobet?",
  "Two screenshots: one showing your Roobet username with code DAILY or ELITE on the account, and one showing your lifetime wager and 30-day stats from the casino you are transferring from. Submit both through the transfer form."),
 ("How long does a Roobet VIP transfer take?",
  "The VIP team reviews transfer requests daily. Once your previous status is verified, Roobet matches your level, rakeback rate and bonuses, and the team confirms on Discord or Telegram."),
 ("Which casinos can I transfer VIP status from?",
  "Any casino. Stake, BetFury, Duelbits, Roobet competitors and smaller sites all qualify as long as you can evidence your level and wager history."),
],
"elite-points.html": [
 ("How many ELITE Points do I earn for watching the stream?",
  "Every 15 minutes of activity while DailyGambling is live on Kick earns 50 points. Points also come from wagering under code DAILY or ELITE, leaderboard finishes, the daily case and record win submissions."),
 ("What can I redeem ELITE Points for?",
  "Free balance from $10 to $500 and bonus buys from $100 to $1,000, redeemed through the Point Shop. Each item has a minimum wager requirement shown on the card."),
 ("What happens if my ELITE Points redemption is rejected?",
  "If the wager requirement is not met or any issue arises, your points are automatically returned to your balance — nothing is lost."),
],
"slot-challenges.html": [
 ("How do Roobet slot challenges work?",
  "Challenges are set targets on specific slots — hit the target while playing under code DAILY or ELITE and claim the prize on top of your regular rewards. They run alongside the leaderboard and milestones."),
 ("Do slot challenges cost anything to enter?",
  "No. Challenges are free for any player using code DAILY or ELITE. You only need to be playing the featured slot when the challenge is live."),
 ("Where are new slot challenges announced?",
  "New challenges are announced live on the Kick stream and in the DailyGambling Discord, usually with the target and prize posted before the session starts."),
],
"giveaways.html": [
 ("Is the Community Raffle really free to enter?",
  "Yes. There is no deposit and no purchase. Sign in with your Kick account on the raffle page and you are entered in one click, one entry per account."),
 ("How are Community Raffle winners chosen?",
  "Winners are drawn at random from all valid entries using a cryptographically secure draw, and the draw happens live on stream so everyone can see it."),
 ("Why do I need to sign in with Kick to enter the raffle?",
  "Kick sign-in is how we enforce one entry per person and confirm you are an active member of the community rather than a duplicate account."),
],
"roobet-rewards.html": [
 ("How often can you claim rakeback on Roobet?",
  "Instant rakeback is claimable every 30 minutes and never expires. Part is credited to your balance immediately and part goes to your vault, which unlocks three claims per day."),
 ("What is the Roobet Vault?",
  "The Vault is where a portion of your instant rakeback accumulates instead of going straight to your balance. It unlocks three claims per day, so checking in regularly is worth more than letting it build."),
  ("Do Roobet rakeboosts stack with each other?",
   "No. Roobet says Rakeboosts do not stack or queue. If several are active at the same time, they run in parallel but only the highest percentage applies to your Instant Rakeback claim."),
 ("How does the Roobet rank system work?",
  "Ranks rise with your total wagered amount, and each rank-up increases your rakeback percentage and bonus sizes. Every rank-up also triggers a +10% rakeboost for 60 minutes."),
],
"exclusive-promotions.html": [
 ("Is a Roobet promotion running right now?",
  "Check the Active Promotions section on this page. If it says no promotion is running, the archived offers are closed. There is no fixed schedule or guaranteed next offer."),
 ("Which referral code qualifies for a promotion?",
  "Use the code specified in that offer's terms. Some community offers accept DAILY or ELITE; others apply only to DAILY. Confirm your account attribution before participating."),
 ("How do I claim a community promotion reward?",
  "Follow that offer's claim instructions and deadline. Keep the promotion name, dates and account username available. If the instructions are missing or unclear, ask the linked community team before depositing or wagering."),
 ("Can I still enter a promotion shown in the archive?",
  "No. Past Promotions lists closed events for reference. Its dates, thresholds and reward amounts do not apply to a new promotion and do not create a current claim entitlement."),
 ("Does a community reward remove Roobet withdrawal requirements?",
  "No. Account eligibility, verification, payment checks and applicable wagering requirements are separate. Read the offer terms and the linked account guides before relying on a reward being withdrawable."),
],
"blog.html": [
 ("What do the Roobet guides cover?",
  "Step-by-step walkthroughs for depositing, verifying your account, withdrawing, claiming rewards and choosing slots on Roobet, all written for players using code DAILY or ELITE."),
 ("Are the Roobet guides kept up to date?",
  "Yes. Guides are reviewed as Roobet changes its payment methods, verification requirements and rewards structure, so the steps match what you will actually see."),
 ("Which Roobet guide should I read first?",
  "Start with regional eligibility and the KYC guide before depositing. Follow the verification requests in your own account; verification does not guarantee a withdrawal deadline."),
],
"transparency.html": [
 ("Is the headline rewards counter a confirmed payout total?",
  "No. It projects community rewards from the reported tally of $2,304,492 on 6 November 2026, using an average rate of $105,926 per month. Growth after that tally is an estimate, not confirmation of individual payments. Published payout records and prize pools are shown separately."),
 ("Why don't you publish community wager totals?",
  "Wager volume and player counts would tell competing affiliates the size of our Roobet deal, so we keep them private. This report distinguishes reported historical payouts, published reward pools and the estimated headline counter."),
 ("Does the transparency report include Roobet's own bonuses?",
  "No. Roobet's rakeback, daily, weekly and monthly bonuses are paid by Roobet directly and sit on top of everything counted here. The report covers only rewards paid through codes DAILY and ELITE."),
],
"contact.html": [
 ("How fast does the VIP team reply?",
  "Messages on Telegram and Discord tickets are handled personally by the VIP team, usually the same day. Reward claims, VIP transfers and merch shipping all go through the same channels."),
 ("What can the VIP team help with?",
  "Reward claims, VIP status transfers, Max Win Merch shipping, KYC questions, leaderboard payouts and anything about your account under code DAILY or ELITE."),
 ("Should I use Telegram or Discord to reach the team?",
  "Either works. Telegram is fastest for quick questions; Discord tickets are better when you need to attach screenshots or track a claim over several days."),
],
"youtube.html": [
 ("What does DailyGambling post on YouTube?",
  "Full slot sessions, bonus hunts and highlight uploads from the Kick streams, so you can catch what you missed without watching live."),
 ("Is the YouTube channel different from the Kick stream?",
  "Yes. Live streaming happens on Kick, while YouTube carries the uploads and edited sessions. Watch time for ELITE Points is earned on the Kick stream only."),
 ("Do YouTube uploads count toward ELITE Points?",
  "No. ELITE Points for watch time are earned during live Kick streams, where activity can be verified through your Kick account."),
],
}

# One FAQ set per merch shirt, unique because each names its own slot and provider
for _slug, _name, _prov, _img in MERCH:
    PAGE_FAQS[f"{_slug}-max-win-shirt.html"] = [
        (f"How do I earn the {_name} Max Win Shirt?",
         f"Hit the max win on {_name} by {_prov} while playing on Roobet under code DAILY or ELITE, screenshot the win showing the multiplier and your username, then submit it through the claim form. The shirt ships free."),
        (f"Can I buy the {_name} Max Win Shirt instead?",
         f"No. The {_name} shirt is not for sale anywhere — it is only released to players who actually hit the max win on the slot under code DAILY or ELITE."),
        (f"What counts as a max win on {_name}?",
         f"The maximum payout multiplier {_prov} publishes for {_name}. The win screen showing that multiplier on your own account is what the VIP team verifies against."),
    ]

def faq_page(pairs):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pairs]}

for _fn, _pairs in PAGE_FAQS.items():
    if _fn not in PAGES:
        continue
    _existing = PAGES[_fn].get("schema")
    _list = ([] if _existing is None else
             (list(_existing) if isinstance(_existing, list) else [_existing]))
    if not any((s or {}).get("@type") == "FAQPage" for s in _list):
        _list.append(faq_page(_pairs))
        PAGES[_fn]["schema"] = _list

out = os.path.dirname(os.path.abspath(__file__))
for fname, p in PAGES.items():
    html = post(shell(
        fname,
        p["title"],
        p["desc"],
        p["kw"],
        p["body"],
        schema=p.get("schema"),
        og_type=p.get("og_type", "website"),
        og_image=p.get("og_image"),
        lang=p.get("lang", "en"),
        alternates=p.get("alternates"),
    ))
    html = "\n".join(line.rstrip() for line in html.splitlines()) + "\n"
    with open(os.path.join(out, fname), "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print("wrote", fname, len(html))

# sitemap
urls = [SITE + "/"] + [SITE + "/" + f[:-5] for f in PAGES if f != "index.html"]
# bump a page's date ONLY when its content really changed
lastmods = {
    f"{SITE}/": "2026-12-10",
    f"{SITE}/blog": "2026-12-31",
    f"{SITE}/roobet-account-security-checklist": "2026-12-31",
    f"{SITE}/roobet-chat-requirements": "2026-12-14",
    f"{SITE}/how-to-withdraw-on-roobet": "2026-12-10",
    f"{SITE}/como-retirar-en-roobet": "2026-12-10",
    f"{SITE}/how-to-kyc-on-roobet": "2026-11-25",
    f"{SITE}/transparency": "2026-11-25",
    f"{SITE}/free-spins": "2026-11-05",
    f"{SITE}/roobet-deposit-bonus-free-spins": "2026-11-05",
    f"{SITE}/how-to-deposit-on-roobet": "2026-12-10",
    f"{SITE}/exclusive-promotions": "2026-12-01",
    f"{SITE}/roobet-wagering-requirements": "2026-10-07",
    f"{SITE}/how-to-enable-roobet-2fa": "2026-10-07",
    f"{SITE}/roobet-restricted-countries": "2026-12-10",
    f"{SITE}/leaderboard": "2026-11-12",
    f"{SITE}/roobet-rewards": "2026-11-29",
    f"{SITE}/roobet-rewards-guide": "2026-12-31",
    f"{SITE}/roobet-promo-codes-vs-referral-codes": "2026-11-16",
    f"{SITE}/roobet-rewards-vs-rakeback-vip": "2026-11-24",
    f"{SITE}/roobet-vault-instant-rakeback-guide": "2026-12-07",
    f"{SITE}/roobet-rewards-not-showing": "2026-12-10",
    f"{SITE}/roobet-deposit-withdrawal-limits-fees-times": "2026-12-07",
    f"{SITE}/roobet-vs-stake-rewards-kyc-withdrawals": "2026-12-07",
    f"{SITE}/roobet-rakeback-cashback-bonus-schedule": "2026-11-16",
    f"{SITE}/about": "2026-12-31",
    f"{SITE}/editorial-policy": "2026-11-12",
    f"{SITE}/affiliate-disclosure": "2026-11-12",
    f"{SITE}/responsible-gambling": "2026-11-12",
}
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
for u in urls:
    lastmod = f"<lastmod>{lastmods[u]}</lastmod>" if u in lastmods else ""
    sm += f"  <url><loc>{u}</loc>{lastmod}<changefreq>weekly</changefreq><priority>{'1.0' if u.endswith('.com/') else '0.8'}</priority></url>\n"
# Hand-written pages that live as static .html files, outside PAGES
for _u, _d in (("roobet-game-history", "2026-12-31"), ("roobet-account-limits", "2026-12-31")):
    sm += f"  <url><loc>{SITE}/{_u}</loc><lastmod>{_d}</lastmod><changefreq>monthly</changefreq><priority>0.7</priority></url>\n"
sm += "</urlset>\n"
open(os.path.join(out, "sitemap.xml"), "w", newline="\n").write(sm)

open(os.path.join(out, "robots.txt"), "w", newline="\n").write(
    "User-agent: *\nAllow: /\n"
    "Disallow: /admin.html\nDisallow: /api/\n"
    f"\nSitemap: {SITE}/sitemap.xml\n")

open(os.path.join(out, "vercel.json"), "w", newline="\n").write(json.dumps({
    "cleanUrls": True, "trailingSlash": False,
    "headers": [{"source": "/assets/(.*)", "headers": [{"key": "Cache-Control", "value": "public, max-age=31536000, immutable"}]}]
}, indent=2))

# RoobetHub mark: navy disc, "RH" monogram (R gold, H white) like the ROOBET/HUB wordmark.
# The PNG sizes and /favicon.ico are drawn from the same geometry (see git history).
open(os.path.join(out, "assets", "rh-icon.svg"), "w", newline="\n").write(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">'
    '<circle cx="24" cy="24" r="24" fill="#11183a"/>'
    '<path fill="#ffc700" fill-rule="evenodd" d="M7.5 13H18A6 6 0 0 1 18 25H12.5V35H7.5Z'
    'M12.5 17.5V20.5H18A1.5 1.5 0 0 0 18 17.5Z"/>'
    '<path fill="#ffc700" d="M14.5 24.6L19.6 23.4L24.6 35H19.2Z"/>'
    '<path fill="#fff" d="M27 13H32V21.75H35.5V13H40.5V35H35.5V26.25H32V35H27Z"/></svg>')

print("done:", len(PAGES), "pages + sitemap + robots + vercel.json + favicon")
