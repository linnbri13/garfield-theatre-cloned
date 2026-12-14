#!/usr/bin/env python3
"""Apply gradual improvements to garfield-theatre-cloned:
  - Move old Home -> /about-stage/ ("About STaGe"), removing Winter Play section.
  - Make Shows the new landing page (/) AND keep /shows/ synced identically.
  - Order Shows: 2026-27 Current Year -> Student-Led Programs -> Previous Years.
  - Remove Create Account / Sign In button and center all nav links cleanly.
  - Camp Evergreen public dates: Jan 15-16, 2027 only (zero Jan 12-14 mentions).
  - Les Misérables auditions over; real May 22-29 performance schedule.
"""
import hashlib
import html
import re
import shutil
import urllib.request
from datetime import datetime
from pathlib import Path

CLONE = Path("/home/linnbri13/Documents/workspace/garfield-theatre-cloned")
NEW_SITE = Path("/home/linnbri13/Documents/workspace/garfield-theatre")
BP = ""
ICS_URL = "https://outlook.office365.com/owa/calendar/d8f858e473e84afaaf379754d468580f@garfieldstage.org/b46fe92880774a75ba31feab68eb0ec81605346851348215131/calendar.ics"

ASSET_COPIES = [
    ("artwork/almost-maine.jpg", "almost-maine.jpg"),
    ("photos/james-and-the-giant-peach/james-01.jpg", "james-and-the-giant-peach.jpg"),
    ("artwork/addams-family.png", "addams-family.png"),
    ("artwork/play-that-goes-wrong.jpg", "play-that-goes-wrong.jpg"),
    ("photos/love-loss-and-what-i-wore/love-loss-and-what-i-wore-01.jpg", "love-loss-and-what-i-wore.jpg"),
    ("artwork/into-the-woods.jpg", "into-the-woods.jpg"),
    ("photos/twelfth-night/twelfth-night-01.jpg", "twelfth-night.jpg"),
    ("photos/alice-at-wonderland/alice-at-wonderland-01.jpg", "alice-at-wonderland.jpg"),
    ("artwork/matilda.jpg", "matilda.jpg"),
    ("artwork/radium-girls.jpg", "radium-girls.jpg"),
    ("artwork/les-miserables-cosette.jpg", "les-miserables-cosette.jpg"),
    ("photos/dramatic-paws/dramatic-paws-01.jpg", "dramatic-paws.jpg"),
]

CLONE_POSTERS = {
    "ride-the-cyclone": f"{BP}/assets/img/ws-055ae8cbd2.png",
    "camp-evergreen": f"{BP}/assets/img/ws-c05aa27fca.png",
    "les-miserables": f"{BP}/assets/shows/les-miserables.jpg",
}

# Ordered: Current Year -> Student-Led Programs -> Previous Years
SCHOOL_YEARS = [
    ("2026–27 School Year", "featured", "Fall Musical · Winter Play · Spring Musical", [
        {
            "kicker": "Fall Musical",
            "title": "Ride the Cyclone",
            "date": "October 23–31, 2026",
            "upcoming": False,
            "img_url": CLONE_POSTERS["ride-the-cyclone"],
            "mode": "is-art",
            "desc": "Six students. One last chance. Music and lyrics by Jacob Richmond and Brooke Maxwell.",
            "meta": "Directed by Natalie Gress · Quincy Jones Performing Arts Center",
            "actions": [
                ("Show Times", f"{BP}/calendar/#ride-the-cyclone", "gt-btn-outline"),
            ],
        },
        {
            "kicker": "Winter Play",
            "title": "The Mysteries of Camp Evergreen",
            "date": "January 15–16, 2027",
            "upcoming": True,
            "img_url": CLONE_POSTERS["camp-evergreen"],
            "mode": "is-art",
            "desc": "Garfield High School Theatre's 2026–27 Winter Play — public performances at the Quincy Jones Performing Arts Center.",
            "meta": "Directed by Natalie Gress · Quincy Jones Performing Arts Center",
            "actions": [
                ("Show Dates", f"{BP}/calendar/#camp-evergreen", "gt-btn-outline"),
            ],
        },
        {
            "kicker": "Spring Musical",
            "title": "Les Misérables",
            "date": "May 22–29 · Opens Fri May 22 at 7 PM",
            "upcoming": True,
            "img_url": CLONE_POSTERS["les-miserables"],
            "mode": "is-art",
            "desc": "Set against the 1832 Paris uprising, following Jean Valjean and Inspector Javert in an epic story of redemption, justice, courage, and hope.",
            "meta": "Directed by Natalie Gress · Music Directed by Blake Saunders · Quincy Jones PAC",
            "actions": [
                ("Show Times", f"{BP}/calendar/#les-miserables", "gt-btn-outline"),
            ],
        },
    ]),
    ("Student-Led Programs", "archive", "Open to all Garfield students — no experience required", [
        {
            "kicker": "Student Showcase",
            "title": "Dramatic Paws",
            "date": "3+ Showcases Each Year",
            "img": "dramatic-paws.jpg",
            "mode": "is-photo",
            "desc": "Students direct, stage manage, design, and produce showcases of student-created theatre, improv, video, music, and spoken word.",
            "meta": "Run by Garfield Thespians — Troupe #5419",
        },
        {
            "kicker": "Freshman Festival",
            "title": "5 Plays, 5 Days",
            "date": "Annual Freshman Festival",
            "img": "",
            "mode": "plate",
            "desc": "Five days from script selection to performance — one-act plays designed specifically for freshmen getting started in theatre at Garfield.",
            "meta": "Open to incoming & current freshmen",
        },
        {
            "kicker": "Weekly Club",
            "title": "Improv Club",
            "date": "Fridays · After School",
            "img": "",
            "mode": "plate",
            "desc": "Meets every Friday in the blackbox theatre (Q120), guided by local improviser and teaching artist Ben Lidgus.",
            "meta": "Blackbox Theatre (Q120) · Performs at Dramatic Paws & Hogan Cup",
        },
    ]),
    ("2025–26 School Year", "archive", "Fall Play · Winter Play · Spring Musical", [
        {
            "kicker": "Fall Play",
            "title": "Almost, Maine",
            "date": "November 14–22, 2025",
            "img": "almost-maine.jpg",
            "mode": "is-art",
            "desc": "One cold winter night under the northern lights, the residents of Almost, Maine fall in and out of love in unexpected and hilarious ways.",
            "meta": "Directed by Natalie Gress & Neely Seams · Quincy Jones PAC",
        },
        {
            "kicker": "Winter Play",
            "title": "James and the Giant Peach",
            "date": "January 16–17, 2026",
            "img": "james-and-the-giant-peach.jpg",
            "mode": "is-photo",
            "desc": "Roald Dahl's children's classic staged for elementary school audiences with public weekend performances.",
            "meta": "Quincy Jones Performing Arts Center · ASL interpretation",
        },
        {
            "kicker": "Spring Musical",
            "title": "The Addams Family!",
            "date": "May 15–23, 2026",
            "img": "addams-family.png",
            "mode": "is-art",
            "desc": "America's darkest family comes to life in an original musical about love, family, honesty, and growing up.",
            "meta": "Directed by Natalie Gress · Music Directed by Blake Saunders",
        },
    ]),
    ("2023–24 School Year", "archive", "Fall Play · Winter Play · Spring Musical", [
        {
            "kicker": "Fall Play",
            "title": "The Play That Goes Wrong",
            "date": "November 2023",
            "img": "play-that-goes-wrong.jpg",
            "mode": "is-art",
            "desc": "Physical comedy and theatrical chaos with student-built collapsing scenery, props, and ensemble timing.",
            "meta": "Quincy Jones Performing Arts Center",
        },
        {
            "kicker": "Winter Play",
            "title": "Love, Loss, and What I Wore",
            "date": "Winter 2024",
            "img": "love-loss-and-what-i-wore.jpg",
            "mode": "is-photo",
            "desc": "By Nora Ephron & Delia Ephron — intimate stories of memory, friendship, and identity told through the clothes we remember.",
            "meta": "Garfield High School Theatre",
        },
        {
            "kicker": "Spring Musical",
            "title": "Into the Woods",
            "date": "May 14–18, 2024",
            "img": "into-the-woods.jpg",
            "mode": "is-art",
            "desc": "Stephen Sondheim and James Lapine's fairy-tale musical performed with a full student cast, pit orchestra, and design crews.",
            "meta": "Directed by Natalie Gress · Music Directed by Blake Saunders",
        },
    ]),
    ("2022–23 School Year", "archive", "Fall Play · Winter Play · Spring Musical", [
        {
            "kicker": "Fall Play",
            "title": "Twelfth Night",
            "date": "Fall 2022",
            "img": "twelfth-night.jpg",
            "mode": "is-photo",
            "desc": "Shakespeare's comedy of shipwrecks, disguises, and music on the Garfield stage.",
            "meta": "Garfield High School Theatre",
        },
        {
            "kicker": "Winter Play",
            "title": "Alice at Wonderland",
            "date": "Winter 2023",
            "img": "alice-at-wonderland.jpg",
            "mode": "is-photo",
            "desc": "Down the rabbit hole with Garfield High School Theatre's cast and student tech crew.",
            "meta": "Garfield High School Theatre",
        },
        {
            "kicker": "Spring Musical",
            "title": "Matilda the Musical",
            "date": "Spring 2023",
            "img": "matilda.jpg",
            "mode": "is-art",
            "desc": "Roald Dahl's musical about courage, imagination, and standing up for what's right.",
            "meta": "Directed by Natalie Gress · Music Directed by Blake Saunders",
        },
    ]),
    ("2021–22 School Year", "archive", "Fall Play", [
        {
            "kicker": "Fall Play",
            "title": "Radium Girls",
            "date": "November 12–20, 2021",
            "img": "radium-girls.jpg",
            "mode": "is-art",
            "desc": "D.W. Gregory's drama telling the true story of the dial painters who fought for justice in the 1920s.",
            "meta": "Directed by Natalie Gress · Quincy Jones PAC",
        },
    ]),
]


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def render_shows_body() -> str:
    blocks = []
    for year_title, kind, sub, items in SCHOOL_YEARS:
        grid_cls = "gt-grid-featured" if kind == "featured" else "gt-grid-archive"
        cards = []
        for s in items:
            src = s.get("img_url") or (f"{BP}/assets/shows/{s['img']}" if s.get("img") else "")
            if src:
                media = (f'<div class="gt-card-media {s["mode"]}">'
                         f'<img src="{esc(src)}" alt="{esc(s["title"])}" loading="lazy">'
                         f'</div>')
            else:
                media = (f'<div class="gt-card-media"><div class="gt-card-plate">'
                         f'<span class="gt-card-plate-type">{esc(s["kicker"])}</span>'
                         f'<span class="gt-card-plate-title">{esc(s["title"])}</span>'
                         f'</div></div>')
            actions_html = ""
            if s.get("actions"):
                btns = []
                for lbl, href, cls in s["actions"]:
                    ext = ' target="_blank" rel="noopener"' if href.startswith("http") else ""
                    btns.append(f'<a class="gt-btn {cls}" href="{esc(href)}"{ext}>{esc(lbl)}</a>')
                actions_html = f'<div class="gt-card-actions">{"".join(btns)}</div>'
            date_cls = "gt-card-date is-upcoming" if s.get("upcoming") else "gt-card-date"
            cards.append(f"""<article class="gt-show-card">
{media}
<div class="gt-card-body">
<p class="gt-card-kicker">{esc(s["kicker"])}</p>
<h3>{esc(s["title"])}</h3>
<span class="{date_cls}">{esc(s["date"])}</span>
<p class="gt-card-desc">{esc(s["desc"])}</p>
<p class="gt-card-meta">{esc(s["meta"])}</p>
{actions_html}
</div>
</article>""")
        blocks.append(f"""<div class="gt-year-block">
<div class="gt-year-head">
<h2>{esc(year_title)}</h2>
<span class="gt-year-sub">{esc(sub)}</span>
</div>
<div class="{grid_cls}">{''.join(cards)}</div>
</div>""")

    return f"""<!-- GT-EVOLVED-START -->
<div class="gt-purple-canvas">
<div class="gt-framed-panel">
<div class="gt-page-intro">
<div class="gt-wrap">
<h1>Garfield High School Theatre — Shows</h1>
<p>Three mainstage productions each school year in the Quincy Jones Performing Arts Center, plus student-led showcases and clubs. Tickets are sold through <a href="https://gstage.booktix.com/" target="_blank" rel="noopener" style="font-weight:700;">gstage.booktix.com</a>.</p>
</div>
</div>
<div class="gt-band">
<div class="gt-wrap">
{''.join(blocks)}
</div>
</div>
</div>
</div>
<!-- GT-EVOLVED-END -->"""


def fetch_outlook_events() -> list[tuple[str, str, str, str, str]]:
    req = urllib.request.Request(ICS_URL, headers={"User-Agent": "Mozilla/5.0"})
    txt = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="ignore")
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


def _event_badge(summary: str, upcoming: bool = False) -> str:
    low = summary.lower()
    if "opening" in low:
        return '<span class="gt-ev-badge">Opening Night</span>'
    if "closing" in low:
        return '<span class="gt-ev-badge">Closing</span>'
    if "pay what you can" in low:
        return '<span class="gt-ev-badge">Pay What You Can</span>'
    if "matin" in low:
        return '<span class="gt-ev-badge">Matinée</span>'
    if "hogan cup" in low:
        return '<span class="gt-ev-badge">Improv</span>'
    if upcoming:
        return '<span class="gt-ev-badge is-upcoming">Upcoming</span>'
    return ""


def _render_event_row(d_lbl: str, t_lbl: str, title: str, detail: str, badge_html: str) -> str:
    return f"""<li class="gt-event-item">
<div class="gt-ev-date">{esc(d_lbl)}<span class="gt-ev-time">{esc(t_lbl)}</span></div>
<div><p class="gt-ev-title">{esc(title)}</p>{f'<p class="gt-ev-detail">{detail}</p>' if detail else ''}</div>
<div>{badge_html}</div>
</li>"""


def render_calendar_body() -> str:
    ics_events = fetch_outlook_events()
    cyclone_events = [e for e in ics_events if "ride the cyclone" in e[3].lower()]
    other_events = [
        e for e in ics_events
        if e not in cyclone_events and "evergreen" not in e[3].lower() and "mis" not in e[3].lower()
    ]

    # Winter Play public performances ONLY (Jan 15-16, 2027 — Jan 12-14 are not open to the public)
    evergreen_dates = [
        ("Fri, Jan 15, 2027", "Evening · Time TBA", "The Mysteries of Camp Evergreen — Public Performance", "Quincy Jones Performing Arts Center", '<span class="gt-ev-badge is-upcoming">Public Show</span>'),
        ("Sat, Jan 16, 2027", "Time TBA", "The Mysteries of Camp Evergreen — Closing Performance", "Quincy Jones Performing Arts Center", '<span class="gt-ev-badge is-upcoming">Closing</span>'),
    ]
    evergreen_rows = "".join(_render_event_row(*r) for r in evergreen_dates)

    # Les Misérables performance schedule (2 weekends: Opening Night, Sat matinée + evening, Thu PWYC, Fri evening, Sat matinée + Closing Night)
    lesmis_dates = [
        ("Fri, May 22", "7:00 PM", "Les Misérables — Opening Night", "Quincy Jones Performing Arts Center", '<span class="gt-ev-badge is-upcoming">Opening Night</span>'),
        ("Sat, May 23", "2:00 PM", "Les Misérables — Saturday Matinée", "Quincy Jones Performing Arts Center", '<span class="gt-ev-badge is-upcoming">Matinée</span>'),
        ("Sat, May 23", "7:00 PM", "Les Misérables — Evening Performance", "Quincy Jones Performing Arts Center", ""),
        ("Thu, May 27", "7:00 PM", "Les Misérables — Pay What You Can", "Quincy Jones Performing Arts Center", '<span class="gt-ev-badge is-upcoming">Pay What You Can</span>'),
        ("Fri, May 28", "7:00 PM", "Les Misérables — Evening Performance", "Quincy Jones Performing Arts Center", ""),
        ("Sat, May 29", "2:00 PM", "Les Misérables — Saturday Matinée", "Quincy Jones Performing Arts Center", '<span class="gt-ev-badge is-upcoming">Matinée</span>'),
        ("Sat, May 29", "7:00 PM", "Les Misérables — Closing Night", "Quincy Jones Performing Arts Center", '<span class="gt-ev-badge is-upcoming">Closing Night</span>'),
    ]
    lesmis_rows = "".join(_render_event_row(*r) for r in lesmis_dates)

    cyclone_rows = "".join(
        _render_event_row(d_lbl, t_lbl, summary, esc(loc), _event_badge(summary))
        for _, d_lbl, t_lbl, summary, loc in cyclone_events
    )
    other_rows = "".join(
        _render_event_row(d_lbl, t_lbl, summary, esc(loc), _event_badge(summary))
        for _, d_lbl, t_lbl, summary, loc in other_events
    )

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

<div class="gt-show-schedule" id="camp-evergreen">
<div class="gt-show-schedule-head">
<div>
<h3>The Mysteries of Camp Evergreen — Winter Play</h3>
<p class="gt-show-schedule-meta">January 15–16, 2027 · Directed by Natalie Gress · Quincy Jones Performing Arts Center</p>
</div>
</div>
<ul class="gt-event-list">{evergreen_rows}</ul>
</div>

<div class="gt-show-schedule" id="les-miserables">
<div class="gt-show-schedule-head">
<div>
<h3>Les Misérables — Spring Musical</h3>
<p class="gt-show-schedule-meta">May 22–29 · Directed by Natalie Gress &amp; Music Directed by Blake Saunders · Quincy Jones PAC</p>
</div>
</div>
<ul class="gt-event-list">{lesmis_rows}</ul>
</div>
</div>

<div class="gt-event-group">
<div class="gt-year-head">
<h2>Earlier This Season · Fall 2026</h2>
<span class="gt-year-sub">Synced from the Garfield Theatre Outlook calendar</span>
</div>

<div class="gt-show-schedule" id="ride-the-cyclone">
<div class="gt-show-schedule-head">
<div>
<h3>Ride the Cyclone — Fall Musical</h3>
<p class="gt-show-schedule-meta">October 23–31, 2026 · 6 Performances · Quincy Jones Performing Arts Center</p>
</div>
</div>
<ul class="gt-event-list">{cyclone_rows}</ul>
</div>

<ul class="gt-event-list">
{other_rows}
{_render_event_row("Fridays", "After school", "Student Improv Club", "Blackbox Theatre (Q120) · Guided by teaching artist Ben Lidgus. Open to all students.", '<span class="gt-ev-badge">Weekly</span>')}
</ul>
</div>

</div>
</div>
</div>
</div>
<!-- GT-EVOLVED-END -->"""


LES_MIS_CAST = [
    ("Jean Valjean", "TBA"),
    ("Inspector Javert", "TBA"),
    ("Fantine", "TBA"),
    ("Cosette", "TBA"),
    ("Marius Pontmercy", "TBA"),
    ("Éponine Thénardier", "TBA"),
    ("Enjolras", "TBA"),
    ("Monsieur Thénardier", "TBA"),
    ("Madame Thénardier", "TBA"),
    ("Gavroche", "TBA"),
    ("Young Cosette", "TBA"),
    ("Young Éponine", "TBA"),
    ("Bishop of Digne", "TBA"),
    ("Grantaire", "TBA"),
    ("Factory Foreman / Bamatabois", "TBA"),
]


def render_cast_list_body() -> str:
    rows = "".join(
        f'<tr><td><strong>{esc(role)}</strong></td><td><em>{esc(name)}</em></td></tr>'
        for role, name in LES_MIS_CAST
    )
    reveal_js = """<script>
(function(){
  var theater = document.getElementById('gt-cast-theater');
  var btn = document.getElementById('gt-cast-reveal-btn');
  var curtain = document.getElementById('gt-cast-curtain');
  var roster = document.getElementById('gt-cast-roster');
  var resetBtn = document.getElementById('gt-cast-reset-btn');
  if (!theater || !btn || !curtain || !roster) return;
  var trs = roster.querySelectorAll('.gt-cast-table tbody tr');
  trs.forEach(function(tr, i){
    var d = (220 + i * 65) + 'ms';
    tr.style.transitionDelay = d;
    tr.style.animationDelay = d;
  });
  btn.addEventListener('click', function(){
    btn.setAttribute('aria-expanded', 'true');
    btn.classList.add('is-breaking');
    setTimeout(function(){ curtain.classList.add('is-leaving'); }, 140);
    setTimeout(function(){
      curtain.classList.add('is-gone');
      curtain.classList.remove('is-leaving');
      btn.classList.remove('is-breaking');
      roster.setAttribute('aria-hidden', 'false');
      theater.classList.add('curtains-open');
      roster.classList.add('is-revealed');
    }, 420);
  });
  if (resetBtn) {
    resetBtn.addEventListener('click', function(){
      theater.classList.remove('curtains-open');
      roster.classList.remove('is-revealed');
      roster.setAttribute('aria-hidden', 'true');
      setTimeout(function(){
        curtain.classList.remove('is-gone');
        btn.setAttribute('aria-expanded', 'false');
        btn.focus();
      }, 720);
    });
  }
})();
</script>"""
    return f"""<!-- GT-EVOLVED-START -->
<div class="gt-purple-canvas">
<div class="gt-framed-panel">
<div class="gt-page-intro">
<div class="gt-wrap">
<h1>Les Misérables — Cast List</h1>
<p>2026–27 Spring Musical · Directed by Natalie Gress &amp; Music Directed by Blake Saunders · Quincy Jones Performing Arts Center</p>
</div>
</div>
<div class="gt-band">
<div class="gt-wrap gt-cast-stage">
<div class="gt-cast-theater" id="gt-cast-theater">
<div class="gt-curtain-panels" aria-hidden="true">
<div class="gt-curtain-wing gt-curtain-left"></div>
<div class="gt-curtain-wing gt-curtain-right"></div>
</div>
<div class="gt-cast-curtain" id="gt-cast-curtain">
<div class="gt-tricolor" aria-hidden="true"><span></span><span></span><span></span></div>
<img class="gt-cast-art" src="{BP}/assets/shows/les-miserables-cosette.jpg" alt="Cosette — Les Misérables">
<p class="gt-cast-place">Paris, 1832 · Quincy Jones Auditorium</p>
<h2 class="gt-cast-heading">One Day More&hellip;</h2>
<p class="gt-cast-sub">The 2026–27 Spring Musical company of <em>Les Misérables</em> is ready.</p>
<button type="button" class="gt-btn-seal" id="gt-cast-reveal-btn" aria-expanded="false" aria-controls="gt-cast-roster">
<span class="gt-seal-mark" aria-hidden="true">24601</span>
<span>Break the Seal &mdash; Reveal the Cast</span>
</button>
</div>
<div class="gt-cast-roster" id="gt-cast-roster" aria-hidden="true">
<div class="gt-tricolor" aria-hidden="true"><span></span><span></span><span></span></div>
<div class="gt-cast-roster-bar">
<span class="gt-cast-roster-label">Official Cast List · Les Misérables</span>
<button type="button" class="gt-cast-reset" id="gt-cast-reset-btn">Close curtain &amp; replay</button>
</div>
<p class="gt-cast-note">Thank you to every Garfield student who auditioned for <em>Les Misérables</em>. We are grateful for the preparation, courage, and heart everyone brought into the room.</p>
<table class="gt-cast-table">
<thead><tr><th>Role</th><th>Cast Member</th></tr></thead>
<tbody>{rows}</tbody>
</table>
<p class="gt-cast-note" style="margin-bottom:0;">Questions or role acceptance? Talk to Ms. Gress or email <a href="mailto:info@garfieldstage.org" style="color:#4B237A;font-weight:700;">info@garfieldstage.org</a>.</p>
</div>
</div>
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


NAV_ITEMS = [
    ("shows", "Shows", f"{BP}/"),
    ("about-stage", "About STaGe", f"{BP}/about-stage/"),
    ("garfield-thespians", "Garfield Thespians", f"{BP}/garfield-thespians/"),
    ("calendar", "Calendar", f"{BP}/calendar/"),
    ("donate", "Donate", f"{BP}/donate/"),
    ("volunteer-1", "Volunteer", f"{BP}/volunteer-1/"),
    ("playbill-ads", "Playbill Ads", f"{BP}/playbill-ads/"),
]


def render_clean_nav(active_key: str) -> str:
    lis = []
    for key, label, href in NAV_ITEMS:
        cls = ' class="is-active"' if key == active_key else ""
        lis.append(f'<li><a href="{esc(href)}"{cls}>{esc(label)}</a></li>')
    return f'<nav class="gt-top-nav" aria-label="Primary navigation"><ul>{"".join(lis)}</ul></nav>'


def replace_nav_cleanly(page_html: str, active_key: str) -> str:
    """Replace GoDaddy's duplicated desktop <nav> with a single clean centered nav bar."""
    clean = render_clean_nav(active_key)
    if '<nav class="gt-top-nav"' in page_html:
        page_html = re.sub(r'<nav class="gt-top-nav"[^>]*>.*?</nav>', lambda _: clean, page_html, count=1, flags=re.S)
    else:
        page_html = re.sub(r'<nav\b[^>]*data-aid="HEADER_NAV_RENDERED"[^>]*>.*?</nav>', lambda _: clean, page_html, count=1, flags=re.S)
    # Also fix mobile drawer links if present
    page_html = re.sub(
        rf'(<a\b[^>]*href="{re.escape(BP)}/shows/"[^>]*>)Shows(</a>)',
        rf'\1About STaGe\2',
        page_html,
    )
    page_html = page_html.replace(f'href="{BP}/shows/"', f'href="{BP}/about-stage/"')
    page_html = re.sub(
        rf'(<a\b[^>]*href="{re.escape(BP)}/"[^>]*>)Home(</a>)',
        rf'\1Shows\2',
        page_html,
    )
    return page_html


def main() -> None:
    shows_dir = CLONE / "assets" / "shows"
    shows_dir.mkdir(parents=True, exist_ok=True)
    for src_rel, dst_name in ASSET_COPIES:
        src = NEW_SITE / "media" / src_rel
        if src.exists():
            shutil.copy2(src, shows_dir / dst_name)

    # 1. Create /about-stage/index.html from the original Home page (only if not yet created)
    about_path = CLONE / "about-stage" / "index.html"
    index_path = CLONE / "index.html"
    if not about_path.exists():
        orig_home = index_path.read_text(encoding="utf-8")
        # Remove widget-buttons ("Upcoming Performance") and widget-flex ("Winter musical: Camp Evergreen")
        m_btn = re.search(r'<div id="[^"]+" class="widget widget-buttons ', orig_home)
        m_footer = re.search(r'<div id="[^"]+" class="widget widget-footer ', orig_home)
        if m_btn and m_footer:
            orig_home = orig_home[:m_btn.start()] + orig_home[m_footer.start():]
        orig_home = re.sub(r"<title>[^<]*</title>", "<title>About STaGe | Garfield STAGE</title>", orig_home, count=1)
        about_path.parent.mkdir(parents=True, exist_ok=True)
        about_path.write_text(orig_home, encoding="utf-8")
        print("Created about-stage/index.html (Winter Play removed)")

    # 2. Build Shows body: use compact Shows header shell (no giant James hero photo) on both / and /shows/
    #    (while about-stage/index.html keeps the full Home hero photo of James and the Giant Peach!)
    shows_body = render_shows_body()
    shows_path = CLONE / "shows" / "index.html"
    shows_html = replace_body(shows_path.read_text(encoding="utf-8"), "widget-content", shows_body)
    shows_html = re.sub(r"<title>[^<]*</title>", "<title>Garfield High School Theatre — Shows</title>", shows_html, count=1)
    shows_path.write_text(shows_html, encoding="utf-8")
    index_path.write_text(shows_html, encoding="utf-8")
    print("Updated index.html (clean banner + Shows) and shows/index.html")

    # 3. Update /calendar/index.html
    cal_path = CLONE / "calendar" / "index.html"
    cal_path.write_text(
        replace_body(cal_path.read_text(encoding="utf-8"), "widget-calendar", render_calendar_body()),
        encoding="utf-8",
    )
    print("Updated calendar/index.html")

    # 3b. Update /garfield-thespians/index.html: remove banner Linktree button, add clean Linktree button under International Thespian Society
    thesp_path = CLONE / "garfield-thespians" / "index.html"
    thesp_html = thesp_path.read_text(encoding="utf-8")
    # Remove the Linktree CardBannerButton from the top banner
    thesp_html = re.sub(
        r'<a\b[^>]*data-ux="CardBannerButton"[^>]*linktr\.ee[^>]*>.*?</a>',
        "",
        thesp_html,
        flags=re.S | re.I,
    )
    # Insert clean Linktree button right after the International Thespian Society text block
    its_cta = (
        '<div class="gt-its-cta">'
        '<a class="gt-btn gt-btn-gold" href="https://linktr.ee/garfieldtheatre" target="_blank" rel="noopener">'
        'Garfield Theatre Linktree &amp; Sign-Ups</a>'
        '</div>'
    )
    if 'class="gt-its-cta"' not in thesp_html:
        thesp_html = re.sub(
            r'(data-aid="CONTENT_DESCRIPTION1_RENDERED"[^>]*>.*?</div>)',
            r'\1' + its_cta,
            thesp_html,
            count=1,
            flags=re.S,
        )
    thesp_path.write_text(thesp_html, encoding="utf-8")
    print("Updated garfield-thespians/index.html (un-squished banner + Linktree under ITS)")

    # 3c. Build hidden /cast-list/index.html matching Shows & Calendar purple-framed style (noindex, not in nav)
    cast_path = CLONE / "cast-list" / "index.html"
    cast_path.parent.mkdir(parents=True, exist_ok=True)
    cast_html = replace_body(shows_path.read_text(encoding="utf-8"), "widget-content", render_cast_list_body())
    cast_html = re.sub(r"<title>[^<]*</title>", "<title>Les Misérables — Cast List | Garfield High School Theatre</title>", cast_html, count=1)
    if 'name="robots"' not in cast_html:
        cast_html = cast_html.replace("<head>", '<head><meta name="robots" content="noindex, nofollow">', 1)
    cast_path.write_text(cast_html, encoding="utf-8")
    print("Built hidden cast-list/index.html (noindex, purple-framed, parting curtains)")

    # 4. Replace nav cleanly with exact active state + inject preload & polish.css across ALL pages
    css_hash = hashlib.md5((CLONE / "assets" / "css" / "polish.css").read_bytes()).hexdigest()[:8]
    preload_logo = f'<link rel="preload" as="image" href="{BP}/assets/img/ws-b00e065b45.png">'
    css_link = f'{preload_logo}<link rel="stylesheet" href="{BP}/assets/css/polish.css?v={css_hash}">'

    for p in sorted(CLONE.rglob("*.html")):
        rel = p.relative_to(CLONE)
        page_key = "shows" if str(rel) in ("index.html", "shows/index.html") else rel.parts[0]
        t = p.read_text(encoding="utf-8")
        t = replace_nav_cleanly(t, page_key)
        t = re.sub(r'<link rel="preload" as="image" href="[^"]*ws-b00e065b45\.png">', "", t)
        t = re.sub(r'<link rel="stylesheet" href="[^"]*polish\.css[^"]*">', "", t)
        t = t.replace("</head>", css_link + "</head>", 1)
        p.write_text(t, encoding="utf-8")
    print("Replaced nav + injected polish.css?v=" + css_hash + " across all pages")


if __name__ == "__main__":
    main()
