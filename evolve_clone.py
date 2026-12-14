#!/usr/bin/env python3
"""Apply Phase-1 gradual improvements to garfield-theatre-cloned:
  1. Inject gentle polish.css into all 9 cloned pages.
  2. Upgrade /shows/index.html inside a purple-framed stage panel with oversized
     school-year cards (Fall -> Winter -> Spring), clear dates on every card,
     and all 2026-27 shows including The Mysteries of Camp Evergreen.
  3. Replace /calendar/index.html with a purple-framed Events List populated
     from Garfield's live Outlook/SharePoint ICS feed + upcoming 2026-27 dates.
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
BP = "/garfield-theatre-cloned"
ICS_URL = "https://outlook.office365.com/owa/calendar/d8f858e473e84afaaf379754d468580f@garfieldstage.org/b46fe92880774a75ba31feab68eb0ec81605346851348215131/calendar.ics"

ASSET_COPIES = [
    ("artwork/almost-maine.jpg", "almost-maine.jpg"),
    ("artwork/james-and-the-giant-peach.jpg", "james-and-the-giant-peach.jpg"),
    ("artwork/addams-family.png", "addams-family.png"),
    ("artwork/play-that-goes-wrong.jpg", "play-that-goes-wrong.jpg"),
    ("photos/love-loss-and-what-i-wore/love-loss-and-what-i-wore-01.jpg", "love-loss-and-what-i-wore.jpg"),
    ("artwork/into-the-woods.jpg", "into-the-woods.jpg"),
    ("photos/twelfth-night/twelfth-night-01.jpg", "twelfth-night.jpg"),
    ("photos/alice-at-wonderland/alice-at-wonderland-01.jpg", "alice-at-wonderland.jpg"),
    ("artwork/matilda.jpg", "matilda.jpg"),
    ("artwork/radium-girls.jpg", "radium-girls.jpg"),
    ("photos/dramatic-paws/dramatic-paws-01.jpg", "dramatic-paws.jpg"),
]

# Official 2026-27 posters already mirrored from garfieldstage.org
CLONE_POSTERS = {
    "ride-the-cyclone": f"{BP}/assets/img/ws-055ae8cbd2.png",
    "camp-evergreen": f"{BP}/assets/img/ws-c05aa27fca.png",
    "les-miserables": f"{BP}/assets/img/ws-c615282f95.png",
}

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
                ("Show Times & Events", f"{BP}/calendar/", "gt-btn-outline"),
            ],
        },
        {
            "kicker": "Winter Play",
            "title": "The Mysteries of Camp Evergreen",
            "date": "January 12–16, 2027",
            "upcoming": True,
            "img_url": CLONE_POSTERS["camp-evergreen"],
            "mode": "is-art",
            "desc": "Garfield High School Theatre's 2026–27 Winter Play on stage at the Quincy Jones Performing Arts Center.",
            "meta": "Directed by Natalie Gress · Quincy Jones Performing Arts Center",
            "actions": [
                ("Buy Tickets", "https://gstage.booktix.com/", "gt-btn-gold"),
            ],
        },
        {
            "kicker": "Spring Musical",
            "title": "Les Misérables",
            "date": "Spring 2027 · Auditions Open",
            "upcoming": True,
            "img_url": CLONE_POSTERS["les-miserables"],
            "mode": "is-art",
            "desc": "Set against the 1832 Paris uprising, following Jean Valjean and Inspector Javert in an epic story of redemption, justice, courage, and hope.",
            "meta": "Directed by Natalie Gress · Music Directed by Blake Saunders",
            "actions": [
                ("Audition Sign-Up & Packet", "https://linktr.ee/garfieldtheatre", "gt-btn-gold"),
                ("Audition Form", "https://forms.cloud.microsoft/Pages/ResponsePage.aspx?id=WNEx1HRgMkiHg1Hqb23SJ61RDDwdwpdFlHhR69XGB9ZURElTMkZXTDBXQktHTE85VEc0RUg4NVFIQi4u", "gt-btn-outline"),
            ],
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
            "date": "January 13–17, 2026",
            "img": "james-and-the-giant-peach.jpg",
            "mode": "is-art",
            "desc": "Roald Dahl's children's classic performed for elementary school audiences and public weekend performances.",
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
<h1>Shows &amp; Productions</h1>
<p>Three mainstage productions each school year in the Quincy Jones Performing Arts Center — fall, winter, and spring musical — plus student-led showcases and clubs. Tickets are sold through <a href="https://gstage.booktix.com/" target="_blank" rel="noopener" style="font-weight:700;">gstage.booktix.com</a>.</p>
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


def render_calendar_body() -> str:
    ics_events = fetch_outlook_events()
    recent_rows = []
    for _, d_lbl, t_lbl, summary, loc in ics_events:
        badge = ""
        low = summary.lower()
        if "opening" in low:
            badge = '<span class="gt-ev-badge">Opening Night</span>'
        elif "closing" in low:
            badge = '<span class="gt-ev-badge">Closing</span>'
        elif "pay what you can" in low:
            badge = '<span class="gt-ev-badge">Pay What You Can</span>'
        elif "matin" in low:
            badge = '<span class="gt-ev-badge">Matinée</span>'
        elif "hogan cup" in low:
            badge = '<span class="gt-ev-badge">Improv</span>'
        recent_rows.append(f"""<li class="gt-event-item">
<div class="gt-ev-date">{esc(d_lbl)}<span class="gt-ev-time">{esc(t_lbl)}</span></div>
<div><p class="gt-ev-title">{esc(summary)}</p>{f'<p class="gt-ev-detail">{esc(loc)}</p>' if loc else ''}</div>
<div>{badge}</div>
</li>""")

    return f"""<!-- GT-EVOLVED-START -->
<div class="gt-purple-canvas">
<div class="gt-framed-panel">
<div class="gt-page-intro">
<div class="gt-wrap">
<h1>Events &amp; Schedule</h1>
<p>Upcoming auditions, performances, and theatre dates at Garfield High School. Events are synced from the Garfield Theatre Outlook calendar.</p>
<div class="gt-events-actions">
<a class="gt-btn gt-btn-gold" href="https://linktr.ee/garfieldtheatre" target="_blank" rel="noopener">Les Misérables Auditions &amp; Sign-Up</a>
<a class="gt-btn gt-btn-outline" href="{esc(ICS_URL)}">Subscribe to Calendar (.ics)</a>
<a class="gt-btn gt-btn-outline" href="https://gstage.booktix.com/" target="_blank" rel="noopener">Box Office (BookTix)</a>
</div>
</div>
</div>
<div class="gt-band">
<div class="gt-wrap">

<div class="gt-event-group">
<div class="gt-year-head">
<h2>Upcoming · 2026–27 Season</h2>
<span class="gt-year-sub">Winter Play, Spring Musical &amp; Student Programs</span>
</div>
<ul class="gt-event-list">
<li class="gt-event-item">
<div class="gt-ev-date">Dates on Linktree<span class="gt-ev-time">Auditions &amp; Crew</span></div>
<div>
<p class="gt-ev-title">Les Misérables — Spring Musical Auditions</p>
<p class="gt-ev-detail">Quincy Jones Performing Arts Center · Open to all Garfield students. Sign up for a time slot and read the Info Packet at <a href="https://linktr.ee/garfieldtheatre" target="_blank" rel="noopener" style="color:#4B237A;font-weight:600;">linktr.ee/garfieldtheatre</a>.</p>
</div>
<div><span class="gt-ev-badge is-upcoming">Auditions</span></div>
</li>
<li class="gt-event-item">
<div class="gt-ev-date">Jan 12–16, 2027<span class="gt-ev-time">Winter Play</span></div>
<div>
<p class="gt-ev-title">The Mysteries of Camp Evergreen</p>
<p class="gt-ev-detail">Quincy Jones Performing Arts Center · Directed by Natalie Gress. Tickets at <a href="https://gstage.booktix.com/" target="_blank" rel="noopener" style="color:#4B237A;font-weight:600;">gstage.booktix.com</a>.</p>
</div>
<div><span class="gt-ev-badge is-upcoming">Upcoming</span></div>
</li>
<li class="gt-event-item">
<div class="gt-ev-date">Spring 2027<span class="gt-ev-time">Dates TBA</span></div>
<div>
<p class="gt-ev-title">Les Misérables — Mainstage Performances</p>
<p class="gt-ev-detail">Quincy Jones Performing Arts Center · Directed by Natalie Gress &amp; Music Directed by Blake Saunders.</p>
</div>
<div><span class="gt-ev-badge is-upcoming">Spring Musical</span></div>
</li>
<li class="gt-event-item">
<div class="gt-ev-date">Fridays<span class="gt-ev-time">After school</span></div>
<div>
<p class="gt-ev-title">Student Improv Club</p>
<p class="gt-ev-detail">Blackbox Theatre (Q120) · Guided by teaching artist Ben Lidgus. Open to all students.</p>
</div>
<div><span class="gt-ev-badge">Weekly</span></div>
</li>
</ul>
</div>

<div class="gt-event-group">
<div class="gt-year-head">
<h2>2026–27 Season Highlights (Outlook Feed)</h2>
<span class="gt-year-sub">{len(ics_events)} events from the Garfield Theatre calendar</span>
</div>
<ul class="gt-event-list">
{''.join(recent_rows)}
</ul>
</div>

</div>
</div>
</div>
</div>
<!-- GT-EVOLVED-END -->"""


def replace_body(page_html: str, first_body_widget_cls: str, replacement: str) -> str:
    if "<!-- GT-EVOLVED-START -->" in page_html and "<!-- GT-EVOLVED-END -->" in page_html:
        return re.sub(
            r"<!-- GT-EVOLVED-START -->.*?<!-- GT-EVOLVED-END -->",
            lambda _: replacement,
            page_html,
            flags=re.S,
        )
    # Also handle previous non-commented version (gt-page-intro .. widget-footer)
    m_prev = re.search(r'<div class="gt-page-intro">', page_html)
    m_footer = re.search(r'<div id="[^"]+" class="widget widget-footer ', page_html)
    if m_prev and m_footer:
        return page_html[:m_prev.start()] + replacement + page_html[m_footer.start():]
    m_start = re.search(rf'<div id="[^"]+" class="widget {re.escape(first_body_widget_cls)} ', page_html)
    if not m_start or not m_footer:
        raise RuntimeError(f"Could not find widget markers ({first_body_widget_cls} -> widget-footer)")
    return page_html[:m_start.start()] + replacement + page_html[m_footer.start():]


def main() -> None:
    shows_dir = CLONE / "assets" / "shows"
    shows_dir.mkdir(parents=True, exist_ok=True)
    for src_rel, dst_name in ASSET_COPIES:
        src = NEW_SITE / "media" / src_rel
        if src.exists():
            shutil.copy2(src, shows_dir / dst_name)

    css_hash = hashlib.md5((CLONE / "assets" / "css" / "polish.css").read_bytes()).hexdigest()[:8]
    css_link = f'<link rel="stylesheet" href="{BP}/assets/css/polish.css?v={css_hash}">'

    shows_path = CLONE / "shows" / "index.html"
    shows_path.write_text(
        replace_body(shows_path.read_text(encoding="utf-8"), "widget-content", render_shows_body()),
        encoding="utf-8",
    )
    print("Updated shows/index.html")

    cal_path = CLONE / "calendar" / "index.html"
    cal_path.write_text(
        replace_body(cal_path.read_text(encoding="utf-8"), "widget-calendar", render_calendar_body()),
        encoding="utf-8",
    )
    print("Updated calendar/index.html")

    for p in sorted(CLONE.rglob("*.html")):
        t = p.read_text(encoding="utf-8")
        t = re.sub(r'<link rel="stylesheet" href="[^"]*polish\.css[^"]*">', "", t)
        t = t.replace("</head>", css_link + "</head>", 1)
        p.write_text(t, encoding="utf-8")
    print("Injected polish.css?v=" + css_hash + " across all 9 pages")


if __name__ == "__main__":
    main()
