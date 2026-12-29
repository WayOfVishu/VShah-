# Portfolio

My professional portfolio. A Vite + vanilla-JS static site with a hand-written
WebGL contour map behind the hero, hosted on Cloudflare.

| Address | Serves |
|---|---|
| `home.vihangshah.ca` | `index.html`: hero with the live demo, experience, skills, education, contact |
| `projects.vihangshah.ca` | `projects.html`: projects, case studies, the full demo |
| `vihangshah.ca`, `www.vihangshah.ca` | redirect to home |

```
cd frontend
npm install
npm run dev      # home at :5173, projects at :5173/projects.html
npm test         # hostname routing, demo verdicts
npm run build
```

## Deploying

Cloudflare builds and deploys on every push to `main`. `frontend/wrangler.jsonc`
lists the hostnames, and `frontend/worker.js` picks the page for each one. To
redirect another name to home, add a line to `routes`.

---

## The one architectural decision worth knowing

**Everything is written into the HTML at build time. There is no server.**

The `prerender` plugin in `vite.config.js` reads `backend/app/data/*.json`,
calls `renderPage()` in `sections/render.js`, and puts the result in the page.
The HTML that ships already holds all the copy, so it reads fine before any
script loads, with JavaScript off, and in a crawler. `main.js` only adds what
responds to a visitor: the theme picker, the phone menu, the demo, and the
contour map.

The FastAPI process in `backend/` is not deployed and the site does not call
it. It is kept for the stocks forecaster and the LoL build suggestor, which will
need inference endpoints. Only `backend/app/data/` is used by the live site.

Cloudflare adds one thing the repo does not contain: its Web Analytics script,
injected into both pages at the edge. The footer says so. If you turn it off in
the Cloudflare dashboard, remove that sentence from `contact()` in
`sections/render.js`.

---

## Layout

```
Portfolio/
├── backend/
│   ├── app/
│   │   ├── main.py          FastAPI app (not deployed)
│   │   ├── content.py       loads + caches app/data/*.json
│   │   ├── data/            ALL site copy lives here: edit content, not markup
│   │   │   ├── profile.json      name, summary, contact links
│   │   │   ├── projects.json     projects + case studies
│   │   │   ├── experience.json   roles and highlights
│   │   │   ├── skills.json       skills, and where each was used
│   │   │   └── education.json    degrees + notable
│   │   └── routers/content.py
│   ├── requirements.txt
│   └── run.py               entry point
└── frontend/
    ├── index.html, projects.html, 404.html    <head> only; the body is generated
    ├── vite.config.js       the prerender plugin
    ├── worker.js            hostname routing on Cloudflare
    ├── wrangler.jsonc       Cloudflare config
    ├── public/              favicon, robots.txt, og.png (the link-preview image),
    │                        _headers (security and cache headers on Cloudflare)
    └── src/
        ├── main.js          wires up the parts that respond
        ├── gl/field.js      the WebGL2 contour map
        ├── lib/dom.js       escaping, dates, highlighting
        ├── lib/theme.js     light, dark, or system
        ├── fonts/           Archivo, self-hosted, with its licence
        ├── sections/render.js   all page markup (runs at build time)
        └── demos/           classify.js (verdicts), checker.js (its interface)
```

### Editing the site

Almost everything is a content edit, not a code edit. Change a file in
`backend/app/data/` and push.

- A highlight in `experience.json` can carry a `mark`: the exact phrase in its
  `text` that states the outcome. It gets the highlighter.
- To add a résumé, put `resume.pdf` in `frontend/public/` and add
  `{ "label": "Résumé", "url": "https://home.vihangshah.ca/resume.pdf" }` to
  `links` in `profile.json`.

---

## Design

A survey sheet: pale ground, blue-black ink, one blue for anything clickable.
Highlighter yellow means evidence, on the demo's deciding phrase and on the
measured outcome of each job. If it is not evidence, it is not yellow. Tokens
are in `src/styles/tokens.css`.

Colours are written once as `light-dark(day, night)`. The site follows the
system's setting until the visitor picks a theme in the header. The choice is
kept in a cookie on `vihangshah.ca`, because `home.` and `projects.` are
separate origins and do not share `localStorage`.

The square chart is drawn at build time from `corpus` in `projects.json`: one
square per job posting the classifier was measured on.

---

## The live demo is real

The remote classifier runs in the visitor's browser. `demos/classify.js` imports
the Jobs Web App's own `lib/remote.js`, the code that decides whether a job
posting is genuinely remote, secretly hybrid, or US-only. There is no second
copy to fall behind, so a change there reaches the demo on the next deploy.

Every verdict marks the phrase that decided it. The six samples are each chosen
because they break a naive implementation: a hybrid team with a remote job,
"build things with us" (not the United States), Canada-or-US, and so on. A word
that was read but decided nothing gets a dashed underline, not yellow.

The diagnostics report on the projects page is a labelled mockup. Replace it
with real output once the engine runs.

---

## What is deliberately not here

Work done for Pembina and for the CPKC capstone is employer-owned. The
experience section carries outcomes and scope, the same level of detail as a
résumé, and says so once at the end. There is no source, no architecture detail,
and no client data for those roles, and there should never be. Case studies
exist only for projects I own outright.

---

## Accessibility and performance notes

- No runtime JS dependencies: about 15 KB of script, 7 KB gzipped.
- The contour map settles in 3.5 seconds and stops. `prefers-reduced-motion`
  skips to the settled frame, and without WebGL2 there are simply no lines.
- Nothing is hidden until scrolled to, so printing and page capture work.
- Every text colour is at least 4.5:1 on its background, in both themes.
- Demo input is escaped before it reaches `innerHTML`; site copy is trusted.
