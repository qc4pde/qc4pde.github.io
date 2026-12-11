---
title: "Meetings"
---

# QC4PDE Meetings

{% comment %}Latest agenda: the earliest agenda dated after today (as of the last
site build), or the newest agenda if none is upcoming. On meeting day it
already shows the next meeting, since the minutes are posted that day.{% endcomment %}
{% assign today = site.time | date: "%Y-%m-%d" %}
{% assign agendas = site.pages | where_exp: "p", "p.dir == '/meetings/'" | where_exp: "p", "p.name contains '-agenda.md'" | sort: "name" %}
{% assign latest_agenda = agendas | last %}
{% for p in agendas %}{% assign d = p.name | slice: 0, 10 %}{% if d > today %}{% assign latest_agenda = p %}{% break %}{% endif %}{% endfor %}
{% if latest_agenda %}
{% assign latest_date = latest_agenda.name | slice: 0, 10 %}
<p><a class="btn" href="{{ latest_agenda.url | relative_url }}">Latest meeting agenda ({{ latest_date | date: "%a %Y-%m-%d" }})</a></p>
{% endif %}

The full consortium meets monthly, generally but not always on the 2nd Friday
of the month at 11am Eastern Time. Each committee also runs its own working
meetings, open to anyone; see the [committee pages](../committees/index.md).

**Meeting links:** [get the Zoom links](join.html) for the monthly meeting and
committee working meetings (complete a quick CAPTCHA)

## Calendar

{% assign cal_id = site.data.calendar.id | strip %}
{% if cal_id != "" %}
<iframe class="calendar-embed" src="https://calendar.google.com/calendar/embed?src={{ cal_id | url_encode }}&amp;ctz=America%2FNew_York" title="QC4PDE consortium calendar, times in US Eastern time" loading="lazy"></iframe>

{% capture ical_url %}https://calendar.google.com/calendar/ical/{{ cal_id | url_encode }}/public/basic.ics{% endcapture %}
<p><strong>Google Calendar:</strong> <a href="https://calendar.google.com/calendar/render?cid={{ cal_id | url_encode }}">Add to Google Calendar</a></p>

<p><strong>Apple Calendar:</strong> <a href="{{ ical_url | replace_first: 'https://', 'webcal://' }}">Subscribe in Apple Calendar</a></p>

<p><strong>Outlook and other apps:</strong> copy this address and add it with <em>Add calendar → Subscribe from web</em> (Outlook on the web and new Outlook) or <em>Add Calendar → From Internet</em> (classic Outlook):</p>

<p><input type="text" readonly value="{{ ical_url }}" onfocus="this.select()" aria-label="Calendar subscription address" style="width:100%; font-family:var(--mono, monospace); font-size:0.85rem; padding:0.4rem;"></p>

<p><em>Don't download and open the .ics file: that makes a one-time copy that never updates. Subscribed calendars outside Google can take a few hours to show changes, so check this page for last-minute updates.</em></p>
{% else %}
<p>The consortium calendar is coming soon.</p>
{% endif %}

<p><a class="btn" href="https://github.com/qc4pde/qc4pde.github.io/issues/new?template=calendar-request.yml">Request a calendar event</a></p>


## Upcoming Meetings & Past Minutes

| Meeting                       | Agenda  | Minutes |
| ----------------------------- | ------- | ------- |
| Fri 2027-01-08                | [agenda](2027-01-08-agenda.md) | [minutes](2027-01-08-minutes.md) |
| Fri 2026-12-11                | [agenda](2026-12-11-agenda.md) | [minutes](2026-12-11-minutes.md) |
| Fri 2026-11-20                | [agenda](2026-11-20-agenda.md) | [minutes](2026-11-20-minutes.md) |
| Fri 2026-10-16                | [agenda](2026-10-16-agenda.md) | [minutes](2026-10-16-minutes.md) |
| Fri 2026-08-28                | [agenda](2026-08-28-agenda.md) | [minutes](2026-08-28-minutes.md) |
| Fri 2026-07-31                | [agenda](2026-07-31-agenda.md) | [minutes](2026-07-31-minutes.md) |
| Wed 2026-06-17                | [agenda](2026-06-17-agenda.md) | [minutes](2026-06-17-minutes.md) |
| Wed 2026-05-06                | [agenda](2026-05-06-agenda.md) | [notes](2026-05-06-minutes.md) |
