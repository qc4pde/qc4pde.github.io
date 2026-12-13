# QC4PDE Consortium Website

Source for the QC4PDE (Quantum Computing for Partial Differential Equations)
Consortium website, hosted on GitHub Pages.

**Live site:** https://qc4pde.github.io

Anyone can suggest changes with a pull request. To be added to the
[qc4pde GitHub organization](https://github.com/qc4pde), send your GitHub
username to the Steering & Outreach co-chairs.

---

## How the site is built

The site mixes two kinds of pages:

- **HTML pages** (the landing page and events) are hand-written and use
  `assets/css/style.css` directly.
- **Markdown pages** (charter, committees, meetings) are turned into HTML by
  GitHub Pages' built-in Jekyll when you push to `main`, using the shared
  layout in `_layouts/default.html` (header, nav, footer, styles).

There is no build step to run yourself. Push to `main` and GitHub Pages
publishes the site within a minute or two.

```
qc4pde.github.io/
├── index.html                  ← Landing page (mission, committees, events, members, join)
├── _data/calendar.yml          ← Consortium calendar id, read by the meetings and join pages
├── _data/members.yml           ← Member list, read by the Members page and the landing page
├── members/index.md            ← Members, grouped by sector
├── _data/opportunities.yml     ← Internships, fellowships, postdocs, schools
├── opportunities/index.md      ← Opportunities page, read from the data file
├── charter/
│   ├── index.md                ← Full charter
│   └── summary.md              ← Executive summary
├── committees/
│   ├── index.md                ← Committees overview
│   ├── steering/index.md       ← Steering & Outreach (+ dated update docs)
│   ├── benchmarks/index.md     ← Benchmarks & Stewardship
│   └── software/index.md       ← Software & Tooling (+ assets.md)
├── meetings/
│   ├── index.md                ← Schedule and table of agendas/minutes
│   ├── YYYY-MM-DD-agenda.md
│   ├── YYYY-MM-DD-minutes.md
│   ├── join.html               ← Zoom link behind an hCaptcha check
│   └── assets/                 ← Meeting images (transcripts are git-ignored)
├── events/
│   ├── index.html              ← All workshops and community events
│   └── 2026-qce/index.html     ← QC4PDE @ IEEE QCE 2026 (Toronto)
├── _layouts/default.html       ← Layout for all Markdown pages
├── _includes/                  ← Copyright line, agenda-input button
├── .github/ISSUE_TEMPLATE/calendar-request.yml  ← Issue form for calendar event requests
├── .github/ISSUE_TEMPLATE/opportunity-request.yml  ← Issue form for opportunity suggestions
└── assets/
    ├── css/style.css           ← Shared stylesheet
    └── img/people/             ← Headshots
```

### Rules for Markdown pages

- **Name a folder's main page `index.md`, not `README.md`.** GitHub Pages
  publishes `README.md` as `README.html`, so `committees/steering/` would
  return "not found".
- **Start each page with a title** so the browser tab is named:
  ```markdown
  ---
  title: "Meeting · 2026-12-11 · Agenda"
  ---
  ```
- **Inside Markdown, link to the `.md` file**
  (e.g. `[agenda](2026-12-11-agenda.md)`). GitHub Pages rewrites these to
  `.html`.
- **Inside HTML pages, link to the published address**, not the `.md` file:
  `charter/`, `charter/summary.html`, `meetings/`.
- **The nav is written out in four places.** Keep `index.html`,
  `events/index.html`, `events/2026-qce/index.html` (its footer), and
  `_layouts/default.html` in sync when it changes.

---

## Common tasks

### Before a meeting

1. Copy the previous agenda and minutes to `meetings/YYYY-MM-DD-agenda.md`
   and `meetings/YYYY-MM-DD-minutes.md`, and update the dates and titles.
2. Add a row at the top of the table in `meetings/index.md`.
3. In the members-only [forum](https://github.com/qc4pde/forum), open an
   issue from the **Meeting agenda input** template ("YYYY-MM-DD Meeting —
   agenda input", labelled `meeting-agenda`) so members can add or flag items. The
   chair updates the agenda by the morning of the meeting and closes the
   issue once the minutes are posted.
4. Put the new issue's number in the agenda's front matter
   (`meeting_agenda_issue: 2`). The agenda page's "Add agenda items" button
   then links straight to it. Until it is set, it links to a search of the forum's
   `meeting-agenda` issues for that date. Keep {% raw %}`{% include meeting-agenda.html %}`{% endraw %}
   under the agenda's heading; remove it from past agendas if you like.
   The Meetings page's "Latest meeting agenda" button picks up the new
   agenda by itself: it shows the earliest agenda dated after the day of
   the last site build. On meeting day it already shows the next meeting;
   if it doesn't, check that the next agenda file exists and push.

### After a meeting

1. Save the Zoom transcript in `meetings/assets/meeting-transcripts/`. This
   folder is git-ignored, so transcripts stay local.
2. Combine live notes with an LLM summary of the transcript in the minutes
   file, including the action-items table (Item · Owner · Due ·
   Status / Notes).
3. Set up the next meeting's agenda and minutes files.

### Committee updates

Each committee page has a **Status** section linking to dated update docs
(e.g. `committees/steering/updates_2026-11-20.md`). Add a new dated doc for
each update and link it from both the committee page and that meeting's
agenda.

### Committee meetings

Each committee can keep its own agendas and minutes in
`committees/<committee>/meetings/`, with an `index.md` table like the main
Meetings page (see `committees/steering/meetings/`). Link that page from
the committee page's Meetings section. Committee agendas don't affect the
Meetings page's "Latest meeting agenda" button, which only looks at the
top-level `meetings/` folder.

Agenda input works as for consortium meetings: open a **Meeting agenda
input** issue in the forum (name the committee in the title and mention
its team, e.g. `@qc4pde/steering`), then set `meeting_agenda_issue` in the
agenda's front matter. If the date isn't settled, use a tentative date in
the file names and rename them later.

### Changing the Zoom links

`meetings/join.html` lists every meeting's Zoom details behind one CAPTCHA.
Its script has two parts:

- **`ROOMS`**: one entry per Zoom room, each the room's details as
  base64-encoded HTML, so URLs and passcodes aren't in the page as plain
  text.
- **`MEETINGS`**: one entry per meeting (monthly meeting and each
  committee), naming the room it uses. Meetings sharing a room are shown
  together. The `id` is the page anchor, so `join.html#software` jumps to
  the Software & Tooling details; committee pages link there.

To change a room's link or passcode, encode the new HTML block and replace
that room's string:

```bash
python3 -c 'import base64,sys; print(base64.b64encode(sys.stdin.read().strip().encode()).decode())' <<'EOF'
<p><a href="https://...">Join Zoom Meeting</a></p><p>Meeting ID: ...<br>Passcode: ...</p>
EOF
```

To give a committee its own Zoom, add a room (e.g. `software: "..."`) to
`ROOMS` and change that committee's `room` in `MEETINGS`. To add a meeting,
add an entry to `MEETINGS`.

The hCaptcha sitekey in that page is public and safe to commit. **Never
commit the hCaptcha secret.** The check only deters crawlers and casual
scraping: it runs in the browser, and the encoded details can still be
decoded from the page source by anyone determined.

### Setting the calendar

The meetings page embeds the consortium Google Calendar, and both the
meetings page and `meetings/join.html` offer subscribe links. They read
the calendar id from one place, `_data/calendar.yml`:

```yaml
id: "...@group.calendar.google.com"
```

Put the Google Calendar id there and push; both pages show it. Outlook
users subscribe by copying the iCal address shown on the meetings page;
opening the downloaded `.ics` file instead imports a copy that never
updates. Keep the Zoom link and passcode out of event details, since the
calendar is public; point events to `meetings/join.html` instead. While the
id is empty, the meetings page says the calendar is coming soon and shows
no subscribe links. The calendar must be public in its Google sharing
settings for the embed and the iCal address to work.

The meetings page also has a **Request a calendar event** button, which
opens the issue form in `.github/ISSUE_TEMPLATE/calendar-request.yml`.
Requests arrive as issues labelled `calendar-request`.

### Adding an event

1. Copy an existing event folder: `cp -r events/2026-qce events/2027-qce`.
2. Edit the new page's dates, venue, deadlines, speakers, and program.
3. Add an entry to `events/index.html`. Mark past events `archived` instead
   of `live`.
4. Update the "Current event" callout and the hero's "Next gathering" on
   `index.html`.
5. Leave past event folders as they are; they are permanent archives.

Event folders use lowercase `YYYY-venue` names (`2026-qce`, `2027-qce`) to
avoid case-sensitivity problems on GitHub Pages.

### Relative paths in HTML pages

| Page location | CSS path | Asset path | Link to home |
|---|---|---|---|
| `/index.html` | `assets/css/style.css` | `assets/img/...` | `index.html` |
| `/events/index.html` | `../assets/css/style.css` | `../assets/img/...` | `../index.html` |
| `/events/2026-qce/index.html` | `../../assets/css/style.css` | `../../assets/img/...` | `../../index.html` |

Markdown pages don't need this: the layout uses site-relative paths.

Every stylesheet link ends in `?v={% raw %}{{ site.time | date: '%s' }}{% endraw %}`, the time
of the site build, so browsers fetch the new stylesheet after each push
instead of a cached copy. Keep it when adding a page.

### Adding members

Members are listed in `_data/members.yml`. The Members page and the member
and institution counts on the landing page are built from it.

1. Check the approved join requests:
   <https://github.com/qc4pde/join/issues?q=label%3Aapproved>
2. Add each new person in last-name order, with `name`, `affiliation`, and
   `sector` (`academia`, `lab` for national and government laboratories, or
   `industry`). Write affiliations out in full and spelled the same way for
   everyone from that institution, so the institution count stays right.

### Adding opportunities

The Opportunities page lists internships, fellowships, postdoc positions
and schools from `_data/opportunities.yml`. Changes come in through issues
and are applied automatically once a maintainer approves them:

1. Anyone clicks **Suggest an opportunity** on the page, which opens the
   issue form in `.github/ISSUE_TEMPLATE/opportunity-request.yml`. The
   issue is labelled `opportunity`. The form can add, change or remove an
   entry.
2. A maintainer (anyone with triage or write access) checks the program
   page and adds the **`approved`** label.
3. The workflow `.github/workflows/opportunity.yml` runs
   `.github/scripts/opportunity.py`. It edits the data file, commits the
   change to `main`, asks GitHub Pages to rebuild, comments on the issue
   with a link to the commit, and closes the issue. The page updates a few
   minutes later. If the form can't be used (a bad date, a missing field,
   a name that doesn't match), it comments with the reason instead; edit
   the issue, then remove and re-add `approved`.

The label is the review, so check the program page before adding it. To
undo a change, revert its commit (the issue comment links to it).

Field notes for manual edits:

- Give `deadline` as a quoted date (`"2027-01-06"`). Until it passes, the
  entry shows "Apply by ..." and sorts to the top of its group.
- Give `cycle` for what to show once the deadline has passed, or for
  rolling programs. Write only what the program page says.
- Add important deadlines to the consortium calendar too.

One-time setup: create the `opportunity` and `approved` labels. If `main`
has branch protection that blocks direct pushes, the workflow can't
commit; it needs to be allowed to bypass it.

To test the script locally without git or GitHub, save an issue body to a
file and run `python3 .github/scripts/opportunity.py --dry-run body.md`; it
prints the edited data file.

### Member photos

Drop square JPEGs into `assets/img/people/` (e.g. `murali.jpg`). The
`.person .photo` CSS rule handles sizing; leave out the `<img>` tag for
anyone without a photo.

---

## Previewing changes

- **HTML pages:** `python3 -m http.server 8000`, then open
  http://localhost:8000. Don't double-click files: `file://` links behave
  differently.
- **Markdown pages:** the simple server shows them as raw text, because only
  Jekyll renders them. Either check the live site after merging, or run
  Jekyll locally with the GitHub Pages gem. This needs a newer Ruby than
  macOS's built-in 2.6 (e.g. `brew install ruby`):
  ```bash
  printf 'source "https://rubygems.org"\ngem "github-pages", group: :jekyll_plugins\n' > Gemfile
  bundle install && bundle exec jekyll serve
  # then visit http://localhost:4000
  ```

---

## Design notes

- **Fonts:** Fraunces (headings), Inter (body), JetBrains Mono (labels,
  dates). Loaded from Google Fonts.
- **Colors** are CSS variables at the top of `style.css`; change them there
  to retheme everything.
- **JavaScript** is used only on `meetings/join.html` (the CAPTCHA). The
  hero animation is CSS-only and respects `prefers-reduced-motion`.
- **Responsive** via CSS grid and media queries.
- **Accessibility:** semantic HTML, sufficient contrast, and descriptive
  `alt` text on images.

---

## URL stability

Once a URL is published (in a proposal, paper, or email), it should keep
working. If you move a page, leave a small HTML file at the old location
with `<meta http-equiv="refresh" content="0; url=NEW-URL">`.

---

## Deployment

- The GitHub organization is `qc4pde`, and the repo is `qc4pde.github.io`,
  which publishes at the bare org URL.
- GitHub Pages serves `main` from the repo root (*Settings → Pages*).
- **Custom domain (optional):** add a `CNAME` file containing the domain, set
  the DNS records GitHub lists, and enable HTTPS in Pages settings.

---

## Contact

Main contact: Muralikrishnan Gopalakrishnan Meena

Site issues: https://github.com/qc4pde/qc4pde.github.io/issues
