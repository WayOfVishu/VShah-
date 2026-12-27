# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

1. **Recruiters (primary).** They arrive for a quick screen and decide whether to contact Vihang. The home page serves them.
2. **Hiring managers and engineers (secondary).** They check technical depth through the case studies and the live demo. The projects page serves them.

## Product Purpose

The professional portfolio of Vihang Shah, a data engineer and ML engineer in Calgary with degrees in software engineering and business (completed December 2026). It supports a search for data engineering, ML engineering and MLOps, and software engineering roles.

It succeeds when a recruiter quickly understands what Vihang does and gets in touch, and when a technical reader finds evidence that holds up.

## Positioning

The site proves its claims instead of only stating them. The remote-job classifier runs in the visitor's browser using the same code as the Jobs Web App, and shows the phrase that decided each verdict.

## Operating Context

- `home.vihangshah.ca`: hero with the live demo, experience, skills, education, contact.
- `projects.vihangshah.ca`: projects, case studies, the full demo.
- `vihangshah.ca` and `www.vihangshah.ca` redirect to home.
- Cloudflare builds and deploys on every push to `main`.

## Capabilities and Constraints

- Vite and vanilla JavaScript. All copy lives in `../backend/app/data/*.json` and is written into the HTML at build time by `src/sections/render.js`. The FastAPI backend is not deployed.
- All text must stay readable with JavaScript off.
- GSAP is allowed for animation. The site currently ships no runtime JavaScript libraries; any other library needs a fresh decision.
- **Confidentiality:** Pembina and CPKC work is employer-owned. Show outcomes and scope, with technical detail no deeper than a résumé. Never add source, internal design, or client data.
- **The demo stays real.** It keeps running the Jobs Web App's own classifier code. Anything illustrative is labelled as a mockup.

## Brand Commitments

- Name: Vihang Shah.
- The current visual identity is not binding. It is open to a redesign when Vihang asks for one; content and facts carry over.

## Evidence on Hand

- Measured work outcomes: `../backend/app/data/experience.json` (the `mark` phrases).
- Jobs Web App case study and its 441-posting classifier corpus: `../backend/app/data/projects.json`.
- Live classifier demo: `src/demos/`.
- Education, awards, and a recorded RBC Fast Pitch video link: `../backend/app/data/education.json`.
- The diagnostics toolkit is in progress and its report is a mockup with made-up numbers. The stocks forecaster and League of Legends build suggestor are planned. None of the three has results to show.
- The site data holds no testimonials, press, résumé file, portrait, or product screenshots. Do not invent them.

## Product Principles

1. Serve the quick screen first, then reward the reader who goes deeper.
2. Back claims with evidence the visitor can check.
3. State project status honestly: in use, being built, or planned.
4. Protect employer information over telling a better story.

## Accessibility & Inclusion

No formal standard has been chosen. `../README.md` documents these current behaviours, which are the baseline to keep:

- Text contrast of at least 4.5:1 in both light and dark themes.
- `prefers-reduced-motion` is respected.
- Content is never hidden until scrolled to, so printing and page capture work.
