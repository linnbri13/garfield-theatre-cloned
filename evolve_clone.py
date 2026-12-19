#!/usr/bin/env python3
"""Data-driven builder for garfieldstage.org (debbri is source of truth).
Reads site-data.json in the same directory and regenerates:
  - /index.html & /shows/index.html
  - /calendar/index.html
  - /cast-list/index.html (hidden, noindex)
  - nav + cache-busted polish.css across all pages
"""
import hashlib
import html
import json
import re
import urllib.request
from datetime import datetime
from pathlib import Path

CLONE = Path(__file__).resolve().parent
DATA_FILE = CLONE / "site-data.json"
ICS_URL = "https://outlook.office365.com/owa/calendar/d8f858e473e84afaaf379754d468580f@garfieldstage.org/b46fe92880774a75ba31feab68eb0ec81605346851348215131/calendar.ics"
BOOKTIX_URL = "https://gstage.booktix.com/"

NAV_ITEMS = [
    ("shows", "Shows", "/"),
    ("about-stage", "About STaGe", "/about-stage/"),
    ("garfield-thespians", "Garfield Thespians", "/garfield-thespians/"),
    ("calendar", "Calendar", "/calendar/"),
    ("donate", "Donate", "/donate/"),
    ("volunteer-1", "Volunteer", "/volunteer-1/"),
    ("playbill-ads", "Playbill Ads", "/playbill-ads/"),
]


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def render_shows_body(data: dict) -> str:
    blocks = []
    for yr in data.get("school_years", []):
        grid_cls = "gt-grid-featured" if yr.get("kind") == "featured" else "gt-grid-archive"
        cards = []
        for s in yr.get("shows", []):
            src = s.get("img_url", "")
            mode = s.get("mode", "is-art")
            gallery = [g for g in (s.get("gallery") or []) if g and g != src]
            if src:
                slides = [{"src": src, "mode": mode}] + [{"src": g, "mode": "is-photo"} for g in gallery]
                if len(slides) > 1:
                    slides_attr = esc(json.dumps(slides, separators=(",", ":")))
                    media = (
                        f'<div class="gt-card-media {esc(mode)} has-gallery" data-slides="{slides_attr}" data-idx="0">'
                        f'<img src="{esc(src)}" alt="{esc(s["title"])}" loading="lazy" title="Click for next photo">'
                        f'<button type="button" class="gt-carousel-btn gt-carousel-prev" aria-label="Previous photo">&#8249;</button>'
                        f'<button type="button" class="gt-carousel-btn gt-carousel-next" aria-label="Next photo">&#8250;</button>'
                        f'<span class="gt-carousel-count">1 / {len(slides)}</span>'
                        f'</div>'
                    )
                else:
                    media = (f'<div class="gt-card-media {esc(mode)}">'
                             f'<img src="{esc(src)}" alt="{esc(s["title"])}" loading="lazy">'
                             f'</div>')
            else:
                media = (f'<div class="gt-card-media"><div class="gt-card-plate">'
                         f'<span class="gt-card-plate-type">{esc(s.get("kicker", ""))}</span>'
                         f'<span class="gt-card-plate-title">{esc(s["title"])}</span>'
                         f'</div></div>')
            btns = []
            if s.get("buy_tickets"):
                btns.append(f'<a class="gt-btn gt-btn-gold" href="{BOOKTIX_URL}" target="_blank" rel="noopener">Buy Tickets</a>')
            if s.get("schedule_anchor"):
                lbl = s.get("schedule_label") or "Show Times"
                btns.append(f'<a class="gt-btn gt-btn-outline" href="/calendar/#{esc(s["schedule_anchor"])}">{esc(lbl)}</a>')
            actions_html = f'<div class="gt-card-actions">{"".join(btns)}</div>' if btns else ""
            date_cls = "gt-card-date is-upcoming" if s.get("upcoming") else "gt-card-date"
            cards.append(f"""<article class="gt-show-card">
{media}
<div class="gt-card-body">
<p class="gt-card-kicker">{esc(s.get("kicker", ""))}</p>
<h3>{esc(s["title"])}</h3>
<span class="{date_cls}">{esc(s.get("date", ""))}</span>
<p class="gt-card-desc">{esc(s.get("desc", ""))}</p>
<p class="gt-card-meta">{esc(s.get("meta", ""))}</p>
{actions_html}
</div>
</article>""")
        blocks.append(f"""<div class="gt-year-block">
<div class="gt-year-head">
<h2>{esc(yr["year_title"])}</h2>
<span class="gt-year-sub">{esc(yr.get("sub", ""))}</span>
</div>
<div class="{grid_cls}">{''.join(cards)}</div>
</div>""")

    intro = data.get("shows_intro", {})
    sub = esc(intro.get("subtitle", "")).replace(
        "gstage.booktix.com",
        f'<a href="{BOOKTIX_URL}" target="_blank" rel="noopener" style="font-weight:700;">gstage.booktix.com</a>',
    )
    return f"""<!-- GT-EVOLVED-START -->
<div class="gt-purple-canvas">
<div class="gt-framed-panel">
<div class="gt-page-intro">
<div class="gt-wrap">
<h1>{esc(intro.get("title", "Garfield High School Theatre — Shows"))}</h1>
<p>{sub}</p>
</div>
</div>
<div class="gt-band">
<div class="gt-wrap">
{''.join(blocks)}
</div>
</div>
</div>
</div>
""" + """<script>
(function(){
  function step(box, delta){
    var slides;
    try { slides = JSON.parse(box.getAttribute('data-slides') || '[]'); } catch(e) { return; }
    if (slides.length < 2) return;
    var idx = (parseInt(box.getAttribute('data-idx') || '0', 10) + delta + slides.length) % slides.length;
    box.setAttribute('data-idx', String(idx));
    var s = slides[idx];
    var img = box.querySelector('img');
    if (img) img.src = s.src;
    box.classList.remove('is-art', 'is-photo');
    if (s.mode) box.classList.add(s.mode);
    var cnt = box.querySelector('.gt-carousel-count');
    if (cnt) cnt.textContent = (idx + 1) + ' / ' + slides.length;
  }
  document.addEventListener('click', function(ev){
    var prev = ev.target.closest('.gt-carousel-prev');
    if (prev) { ev.preventDefault(); step(prev.closest('.gt-card-media'), -1); return; }
    var next = ev.target.closest('.gt-carousel-next');
    if (next) { ev.preventDefault(); step(next.closest('.gt-card-media'), 1); return; }
    var media = ev.target.closest('.gt-card-media.has-gallery');
    if (media && ev.target.tagName === 'IMG') { step(media, 1); }
  });
})();
</script>
<!-- GT-EVOLVED-END -->"""


def fetch_outlook_events() -> list[tuple[str, str, str, str, str]]:
    try:
        req = urllib.request.Request(ICS_URL, headers={"User-Agent": "Mozilla/5.0"})
        txt = urllib.request.urlopen(req, timeout=8).read().decode("utf-8", errors="ignore")
    except Exception:
        return []
    unfolded = re.sub(r"\r?\n[ \t]", "", txt)
    out = []
    for block in unfolded.split("BEGIN:VEVENT")[1:]:
        block = block.split("END:VEVENT")[0]
        m_sum = re.search(r"^SUMMARY(?:;[^:]*)?:(.*)$", block, re.M)
        m_dt = re.search(r"^DTSTART(?:;[^:]*)?:(.*)$", block, re.M)
        m_loc = re.search(r"^LOCATION(?:;[^:]*)?:(.*)$", block, re.M)
        if not m_dt or not m_sum:
            continue
        raw_dt = m_dt.group(1).strip()
        if raw_dt < "20260901":
            continue
        summary = m_sum.group(1).strip().replace("\\,", ",").replace("\\;", ";")
        loc = (m_loc.group(1).strip().replace("\\,", ",").replace("\\;", ";") if m_loc else "")
        loc = re.sub(r"\s*\([^)]*United States\)", "", loc).strip()
        try:
            if "T" in raw_dt:
                dt = datetime.strptime(raw_dt[:15], "%Y%m%dT%H%M%S")
                date_lbl = dt.strftime("%a, %b %-d, %Y")
                time_lbl = dt.strftime("%-I:%M %p")
            else:
                dt = datetime.strptime(raw_dt[:8], "%Y%m%d")
                date_lbl = dt.strftime("%a, %b %-d, %Y")
                time_lbl = "All day"
        except Exception:
            date_lbl, time_lbl = raw_dt, ""
        out.append((raw_dt, date_lbl, time_lbl, summary, loc))
    out.sort(key=lambda x: x[0])
    return out


def _event_badge(badge: str, upcoming: bool = False) -> str:
    if not badge:
        return ""
    cls = "gt-ev-badge is-upcoming" if upcoming else "gt-ev-badge"
    return f'<span class="{cls}">{esc(badge)}</span>'


def _render_event_row(d_lbl: str, t_lbl: str, title: str, detail: str, badge_html: str) -> str:
    return f"""<li class="gt-event-item">
<div class="gt-ev-date">{esc(d_lbl)}<span class="gt-ev-time">{esc(t_lbl)}</span></div>
<div><p class="gt-ev-title">{esc(title)}</p>{f'<p class="gt-ev-detail">{esc(detail)}</p>' if detail else ''}</div>
<div>{badge_html}</div>
</li>"""


def render_calendar_body(data: dict) -> str:
    schedule_blocks = []
    for sc in data.get("schedules", []):
        rows = "".join(
            _render_event_row(
                ev.get("date", ""),
                ev.get("time", ""),
                ev.get("title", ""),
                ev.get("detail", ""),
                _event_badge(ev.get("badge", ""), upcoming=True),
            )
            for ev in sc.get("events", [])
        )
        tix_btn = (f'<a class="gt-btn gt-btn-gold" href="{BOOKTIX_URL}" target="_blank" rel="noopener">Buy Tickets</a>'
                   if sc.get("buy_tickets") else "")
        schedule_blocks.append(f"""<div class="gt-show-schedule" id="{esc(sc.get('id', ''))}">
<div class="gt-show-schedule-head">
<div>
<h3>{esc(sc.get("title", ""))}</h3>
<p class="gt-show-schedule-meta">{esc(sc.get("meta", ""))}</p>
</div>
{tix_btn}
</div>
<ul class="gt-event-list">{rows}</ul>
</div>""")

    ics_events = fetch_outlook_events()
    cyclone_events = [e for e in ics_events if "ride the cyclone" in e[3].lower()]
    other_events = [
        e for e in ics_events
        if e not in cyclone_events and "evergreen" not in e[3].lower() and "mis" not in e[3].lower()
    ]

    def auto_badge(s: str) -> str:
        low = s.lower()
        if "opening" in low: return _event_badge("Opening Night")
        if "closing" in low: return _event_badge("Closing")
        if "pay what you can" in low: return _event_badge("Pay What You Can")
        if "matin" in low: return _event_badge("Matinée")
        if "hogan cup" in low: return _event_badge("Improv")
        return ""

    cyclone_rows = "".join(
        _render_event_row(d_lbl, t_lbl, summary, loc, auto_badge(summary))
        for _, d_lbl, t_lbl, summary, loc in cyclone_events
    )
    other_rows = "".join(
        _render_event_row(d_lbl, t_lbl, summary, loc, auto_badge(summary))
        for _, d_lbl, t_lbl, summary, loc in other_events
    )

    cyclone_block = ""
    if cyclone_rows:
        cyclone_block = f"""<div class="gt-show-schedule" id="ride-the-cyclone">
<div class="gt-show-schedule-head">
<div>
<h3>Ride the Cyclone — Fall Musical</h3>
<p class="gt-show-schedule-meta">October 23–31, 2026 · 6 Performances · Quincy Jones Performing Arts Center</p>
</div>
</div>
<ul class="gt-event-list">{cyclone_rows}</ul>
</div>"""

    return f"""<!-- GT-EVOLVED-START -->
<div class="gt-purple-canvas">
<div class="gt-framed-panel">
<div class="gt-page-intro">
<div class="gt-wrap">
<h1>Events &amp; Show Dates</h1>
<p>Specific performance dates for each Garfield High School Theatre production, plus club and festival dates — synced from the Garfield Theatre Outlook calendar.</p>
<div class="gt-events-actions">
<a class="gt-btn gt-btn-outline" href="{esc(ICS_URL)}">Subscribe to Calendar (.ics)</a>
</div>
</div>
</div>
<div class="gt-band">
<div class="gt-wrap">

<div class="gt-event-group">
<div class="gt-year-head">
<h2>Upcoming Productions · 2026–27</h2>
<span class="gt-year-sub">Public performance schedules</span>
</div>
{''.join(schedule_blocks)}
</div>

<div class="gt-event-group">
<div class="gt-year-head">
<h2>Earlier This Season · Fall 2026</h2>
<span class="gt-year-sub">Synced from the Garfield Theatre Outlook calendar</span>
</div>
{cyclone_block}
<ul class="gt-event-list">
{other_rows}
{_render_event_row("Fridays", "After school", "Student Improv Club", "Blackbox Theatre (Q120) · Guided by teaching artist Ben Lidgus. Open to all students.", _event_badge("Weekly"))}
</ul>
</div>

</div>
</div>
</div>
</div>
<!-- GT-EVOLVED-END -->"""


def render_cast_list_body(data: dict) -> str:
    cl = data.get("cast_list", {})
    rows = "".join(
        f'<tr><td><strong>{esc(r.get("role", ""))}</strong></td>'
        f'<td>{("<em>" + esc(r.get("student", "").strip()) + "</em>" if r.get("student", "").strip().upper() in ("TBA", "TBD") else esc(r.get("student", "")))}</td></tr>'
        for r in cl.get("roles", [])
    )
    footer = esc(cl.get("footer_note", "")).replace(
        "info@garfieldstage.org",
        '<a href="mailto:info@garfieldstage.org" style="color:#4B237A;font-weight:700;">info@garfieldstage.org</a>',
    )
    show_key = hashlib.md5(cl.get("roster_label", "Official Cast List").encode("utf-8")).hexdigest()[:8]
    reveal_js = f"""<style>.gt-cast-theater.is-instant .gt-curtain-wing,.gt-cast-theater.is-instant .gt-cast-curtain,.gt-cast-theater.is-instant .gt-cast-roster .gt-tricolor,.gt-cast-theater.is-instant .gt-cast-table tbody tr{{transition:none!important;animation:none!important;}}</style>
<script>
(function(){{
  var theater = document.getElementById('gt-cast-theater');
  var btn = document.getElementById('gt-cast-reveal-btn');
  var curtain = document.getElementById('gt-cast-curtain');
  var roster = document.getElementById('gt-cast-roster');
  var resetBtn = document.getElementById('gt-cast-reset-btn');
  if (!theater || !btn || !curtain || !roster) return;
  var STORAGE_KEY = 'gt_cast_curtain_open_{show_key}';
  function isOpened() {{
    try {{
      if (window.localStorage && localStorage.getItem(STORAGE_KEY) === '1') return true;
    }} catch (e) {{}}
    return document.cookie.split('; ').indexOf(STORAGE_KEY + '=1') !== -1;
  }}
  function setOpened(val) {{
    try {{
      if (window.localStorage) {{
        if (val) localStorage.setItem(STORAGE_KEY, '1');
        else localStorage.removeItem(STORAGE_KEY);
      }}
    }} catch (e) {{}}
    if (val) {{
      document.cookie = STORAGE_KEY + '=1; path=/; max-age=15552000; SameSite=Lax';
    }} else {{
      document.cookie = STORAGE_KEY + '=; path=/; max-age=0; SameSite=Lax';
    }}
  }}
  var trs = roster.querySelectorAll('.gt-cast-table tbody tr');
  trs.forEach(function(tr, i){{
    var d = (220 + i * 65) + 'ms';
    tr.style.transitionDelay = d;
    tr.style.animationDelay = d;
  }});
  if (isOpened()) {{
    theater.classList.add('is-instant', 'curtains-open');
    curtain.classList.add('is-gone');
    roster.classList.add('is-revealed');
    roster.setAttribute('aria-hidden', 'false');
    btn.setAttribute('aria-expanded', 'true');
  }}
  btn.addEventListener('click', function(){{
    setOpened(true);
    btn.setAttribute('aria-expanded', 'true');
    btn.classList.add('is-breaking');
    setTimeout(function(){{ curtain.classList.add('is-leaving'); }}, 140);
    setTimeout(function(){{
      curtain.classList.add('is-gone');
      curtain.classList.remove('is-leaving');
      btn.classList.remove('is-breaking');
      roster.setAttribute('aria-hidden', 'false');
      theater.classList.add('curtains-open');
      roster.classList.add('is-revealed');
    }}, 420);
  }});
  if (resetBtn) {{
    resetBtn.addEventListener('click', function(){{
      setOpened(false);
      if (theater.classList.contains('is-instant')) {{
        theater.classList.remove('is-instant');
        void theater.offsetWidth;
      }}
      theater.classList.remove('curtains-open');
      roster.classList.remove('is-revealed');
      roster.setAttribute('aria-hidden', 'true');
      setTimeout(function(){{
        curtain.classList.remove('is-gone');
        btn.setAttribute('aria-expanded', 'false');
        btn.focus();
      }}, 720);
    }});
  }}
}})();
</script>"""
    return f"""<!-- GT-EVOLVED-START -->
<div class="gt-purple-canvas gt-cast-canvas">
<div class="gt-cast-stage">
<div class="gt-cast-theater" id="gt-cast-theater">
<div class="gt-curtain-panels" aria-hidden="true">
<div class="gt-curtain-wing gt-curtain-left"></div>
<div class="gt-curtain-wing gt-curtain-right"></div>
</div>
<div class="gt-cast-curtain" id="gt-cast-curtain">
<div class="gt-tricolor" aria-hidden="true"><span></span><span></span><span></span></div>
<img class="gt-cast-art" src="/assets/shows/les-miserables-cosette.jpg" alt="Cosette — Les Misérables">
<p class="gt-cast-place">{esc(cl.get("place", "Paris, 1832 · Quincy Jones Auditorium"))}</p>
<h2 class="gt-cast-heading">{esc(cl.get("heading", "One Day More…"))}</h2>
<p class="gt-cast-sub">{esc(cl.get("subtitle", ""))}</p>
<button type="button" class="gt-btn-seal" id="gt-cast-reveal-btn" aria-expanded="false" aria-controls="gt-cast-roster">
<span class="gt-seal-mark" aria-hidden="true">24601</span>
<span>Break the Seal &mdash; Reveal the Cast</span>
</button>
</div>
<div class="gt-cast-roster" id="gt-cast-roster" aria-hidden="true">
<div class="gt-tricolor" aria-hidden="true"><span></span><span></span><span></span></div>
<div class="gt-cast-roster-bar">
<span class="gt-cast-roster-label">{esc(cl.get("roster_label", "Official Cast List · Les Misérables"))}</span>
<button type="button" class="gt-cast-reset" id="gt-cast-reset-btn">Close curtain &amp; replay</button>
</div>
<p class="gt-cast-note">{esc(cl.get("thank_you", ""))}</p>
<table class="gt-cast-table">
<thead><tr><th>Role</th><th>Cast Member</th></tr></thead>
<tbody>{rows}</tbody>
</table>
{f'<p class="gt-cast-note" style="margin-bottom:0;">{footer}</p>' if footer.strip() else ""}
</div>
</div>
</div>
</div>
{reveal_js}
<!-- GT-EVOLVED-END -->"""


def replace_body(page_html: str, first_body_widget_cls: str, replacement: str) -> str:
    if "<!-- GT-EVOLVED-START -->" in page_html and "<!-- GT-EVOLVED-END -->" in page_html:
        return re.sub(
            r"<!-- GT-EVOLVED-START -->.*?<!-- GT-EVOLVED-END -->",
            lambda _: replacement,
            page_html,
            flags=re.S,
        )
    m_footer = re.search(r'<div id="[^"]+" class="widget widget-footer ', page_html)
    m_start = re.search(rf'<div id="[^"]+" class="widget {re.escape(first_body_widget_cls)} ', page_html)
    if not m_start or not m_footer:
        raise RuntimeError(f"Could not find widget markers ({first_body_widget_cls} -> widget-footer)")
    return page_html[:m_start.start()] + replacement + page_html[m_footer.start():]


def render_clean_nav(active_key: str) -> str:
    lis = []
    for key, label, href in NAV_ITEMS:
        cls = ' class="is-active"' if key == active_key else ""
        lis.append(f'<li><a href="{esc(href)}"{cls}>{esc(label)}</a></li>')
    return f'<nav class="gt-top-nav" aria-label="Primary navigation"><ul>{"".join(lis)}</ul></nav>'


def replace_nav_cleanly(page_html: str, active_key: str) -> str:
    clean = render_clean_nav(active_key)
    if '<nav class="gt-top-nav"' in page_html:
        return re.sub(r'<nav class="gt-top-nav"[^>]*>.*?</nav>', lambda _: clean, page_html, count=1, flags=re.S)
    return re.sub(r'<nav\b[^>]*data-aid="HEADER_NAV_RENDERED"[^>]*>.*?</nav>', lambda _: clean, page_html, count=1, flags=re.S)


def main() -> None:
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))

    # 1. Shows (/ and /shows/)
    shows_body = render_shows_body(data)
    shows_path = CLONE / "shows" / "index.html"
    shows_html = replace_body(shows_path.read_text(encoding="utf-8"), "widget-content", shows_body)
    shows_html = re.sub(r"<title>[^<]*</title>", "<title>Garfield High School Theatre — Shows</title>", shows_html, count=1)
    shows_path.write_text(shows_html, encoding="utf-8")
    (CLONE / "index.html").write_text(shows_html, encoding="utf-8")

    # 2. Calendar (/calendar/)
    cal_path = CLONE / "calendar" / "index.html"
    cal_path.write_text(
        replace_body(cal_path.read_text(encoding="utf-8"), "widget-calendar", render_calendar_body(data)),
        encoding="utf-8",
    )

    # 3. Hidden Cast List (/cast-list/)
    cast_path = CLONE / "cast-list" / "index.html"
    cast_path.parent.mkdir(parents=True, exist_ok=True)
    cast_html = replace_body(shows_path.read_text(encoding="utf-8"), "widget-content", render_cast_list_body(data))
    cast_html = re.sub(r"<title>[^<]*</title>", "<title>Les Misérables — Cast List | Garfield High School Theatre</title>", cast_html, count=1)
    if 'name="robots"' not in cast_html:
        cast_html = cast_html.replace("<head>", '<head><meta name="robots" content="noindex, nofollow">', 1)
    cast_path.write_text(cast_html, encoding="utf-8")

    # 4. Nav + cache-busted polish.css across all pages
    css_hash = hashlib.md5((CLONE / "assets" / "css" / "polish.css").read_bytes()).hexdigest()[:8]
    preload_logo = '<link rel="preload" as="image" href="/assets/img/ws-b00e065b45.png">'
    css_link = f'{preload_logo}<link rel="stylesheet" href="/assets/css/polish.css?v={css_hash}">'

    for p in sorted(CLONE.rglob("*.html")):
        rel = p.relative_to(CLONE)
        page_key = "shows" if str(rel) in ("index.html", "shows/index.html") else rel.parts[0]
        t = p.read_text(encoding="utf-8")
        t = replace_nav_cleanly(t, page_key)
        t = re.sub(r'<link rel="preload" as="image" href="[^"]*ws-b00e065b45\.png">', "", t)
        t = re.sub(r'<link rel="stylesheet" href="[^"]*polish\.css[^"]*">', "", t)
        t = t.replace("</head>", css_link + "</head>", 1)
        p.write_text(t, encoding="utf-8")
    print(f"Built garfieldstage.org cleanly (polish.css?v={css_hash})")


if __name__ == "__main__":
    main()
