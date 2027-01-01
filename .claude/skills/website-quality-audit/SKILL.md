---
name: website-quality-audit
description: Audits and fixes websites and web apps so they do not look AI-generated, lead visitors to one clear action, and cover legal, accessibility and security basics. Use when asked to unslop, de-AI or review a site, when a page looks generic or vibe-coded, when a hero or landing page is unclear, or before a site goes public. Use when asked about privacy policies, cookie banners, consent, refunds or other legal basics for a web app.
argument-hint: "[audit|fix|build] [path or URL]"
---

# Website Quality Audit

## Overview

A site can fail in three ways: visitors do not understand it, it looks like every other generated page, or it exposes its owner to avoidable risk. Check all three, in that order. Polish cannot rescue an unclear message, and a good design does not excuse a false privacy policy.

Every finding needs evidence: a file and line, a screenshot, or an observed behavior. Every pattern listed here is a clue, not proof of a defect. A status dot that shows real status is doing its job.

## When to Use

- Reviewing or fixing a site that looks templated, generic or AI-made
- Checking a landing page, portfolio, dashboard or web app before it goes public
- Working out which policies, consents and disclosures an app needs
- Setting constraints before building a new page

**When NOT to use:**

- Choosing a visual direction from scratch: use `frontend-design`, then return here to check the result
- Deep work on one design dimension, such as type or motion: use `impeccable`
- A full security review: use `security-and-hardening`
- Deployment, monitoring and rollback: use `shipping-and-launch`

## Modes

Infer the mode from the request. If it is unclear, use **audit**.

| Mode | Trigger | Result |
|---|---|---|
| **audit** | "review", "check", "what's wrong with" | Findings report. Change no files. |
| **fix** | "fix", "unslop", "clean up" | Audit, then edits, then a second check |
| **build** | "make", "create" | Apply steps 1 and 3-6 as constraints while building, then audit the result |

## Process

### Step 1: Establish context

Read the README, any design notes and the page content. Then write down:

```
SURFACE:   marketing page | portfolio | tool or dashboard | content
AUDIENCE:  who arrives, and from where
ACTION:    the one thing they should do
DATA:      what is collected, stored or sent to third parties
MONEY:     free | one-time | subscription
REACH:     where the users are, and whether children are likely users
```

Get the answers from the code where possible. Ask only about facts the code cannot show, such as where users live. Mark anything unknown as unknown.

Respect documented design decisions. If the README explains why something looks the way it does, treat it as a choice, not a default.

### Step 2: Collect evidence

**Scan the source.** The scanner needs Node 18+ and has no dependencies. `<skill>` is this skill's folder.

```sh
node "<skill>/scripts/scan.mjs" path/to/frontend
```

Add `--json` for machine-readable output. Pass several paths if templates and styles live apart. The scanner returns leads, not verdicts: open each location before reporting it. A clean scan does not mean a clean site, because it cannot judge layout, wording or runtime behavior.

**Look at the rendered page.** Use whatever browser tooling is available, as described in `browser-testing-with-devtools`. Capture about 1440px and 390px wide. At each size:

1. Look for five seconds. What is it, who is it for, and what do you click?
2. Tab through the page. Is focus always visible, and does every control work?
3. Check the console and the network panel. Which third parties are contacted before any consent?
4. Turn on reduced motion and reload.

If no browser is available, say so in the report and mark visual checks as not verified.

### Step 3: Message and structure

Fix this layer first.

- [ ] The headline says plainly what this is and who it is for
- [ ] The hero carries one message and one primary action
- [ ] The primary action is the most prominent control on the screen
- [ ] Each section answers the visitor's next question and leads toward the action
- [ ] Claims are backed by real evidence: work, numbers with a source, or named people

Slogan headlines are the most common failure. They sound finished and say nothing:

| Slogan | Plain |
|---|---|
| "All the power. None of the hassle." | "Invoicing for freelance translators" |
| "Know tomorrow's output before the sun does." | "Hourly output forecasts for solar farms" |

An overloaded hero stacks a label, headline, paragraph, two buttons, three statistics and a product card. Keep the headline, one supporting sentence and the primary action, plus a visual if it explains the product. Move the rest down the page.

For tools and dashboards, start inside the task. They need a clear next step, not a marketing hero.

### Step 4: Remove generic styling

Apply one test to each element: **if it were deleted, would the visitor lose information?** If not, delete it.

- [ ] No small label above a heading that repeats the heading
- [ ] No decorative pills, badges or pulsing dots
- [ ] No decorative lines beside text, and no borders around things spacing already separates
- [ ] No generic glow. Any background relates to the subject
- [ ] Type, layout and shape are chosen for this subject, not only recolored

Swapping the font and palette is not enough, because the underlying composition still reads as a template. For before-and-after code and the cases where each pattern is legitimate, read [references/generic-patterns.md](references/generic-patterns.md) before editing.

### Step 5: Layout, motion and accessibility

- [ ] Size, weight and contrast make the reading order obvious
- [ ] Line height and spacing give text and components room
- [ ] The page works at 390px wide with no horizontal scroll
- [ ] Meaningful images have alt text, and decorative images have `alt=""`
- [ ] Text contrast is at least 4.5:1, or 3:1 for large text and control boundaries
- [ ] Everything works by keyboard, with visible focus
- [ ] Motion respects `prefers-reduced-motion`

Grain, animated data, staggered loading and cursor parallax are optional. Add at most one, and only when steps 3 and 4 are clean. Never delay the headline for an animation, and never animate a number through values that could be mistaken for real data.

### Step 6: Legal, trust and security

Work from what the app does, not from a list of documents. A static portfolio does not need a refund policy.

**Every site:**

- [ ] No dark patterns, hidden fees, fake reviews or unsupported claims
- [ ] Images, fonts and icons are licensed for this use
- [ ] The owner can be identified and contacted
- [ ] No secrets in client code or the repository
- [ ] Access control and input validation are enforced on the server

**When it applies:**

| If the app... | It usually needs |
|---|---|
| Collects personal data | Privacy policy, clear form consent, minimal collection, a deletion route |
| Uses non-essential cookies or tracking | Cookie disclosure, and consent before loading where required |
| Uses third-party SDKs | A record of what each one collects, reflected in the privacy policy |
| Has accounts or a paid service | Terms of service |
| Sells something | Full price up front, refund policy, easy cancellation |
| Sends marketing email | Consent where required, sender identity, a working unsubscribe link |
| Is likely to be used by children | Age and parental consent rules, checked for each region |

Read [references/legal-and-trust.md](references/legal-and-trust.md) when any row applies. Policies must describe what the code really does: trace the data first, then write. Say that the result is not legal advice, and recommend a lawyer for payments, health data, children's data or any regulated activity.

### Step 7: Report or fix

**Audit mode.** Lead with the biggest problem. Use this format:

```markdown
## Website audit: <name>

**Verdict:** <one sentence>
**Checked:** <pages, viewports, tools>  **Not checked:** <gaps>

### Must fix
1. **<problem>** (`file:line` or screenshot). <effect on the visitor or owner>. Fix: <specific change>.

### Should fix
### Optional
### Leave alone
<patterns that look generic but are justified here, and why>
```

- **Must fix:** visitors cannot understand or use the page, a claim is false, data is mishandled, or a secret is exposed
- **Should fix:** weak hierarchy, generic styling, missing polish that affects use
- **Optional:** taste

Do not pad the report. Three real findings beat twenty weak ones.

**Fix mode.** Edit in step order, in small changes, and stay inside the requested scope. Keep the site's identity and existing design tokens. Then rerun the scanner, recapture both viewports and compare with the originals.

Ask before doing any of these:

- Changing factual copy, prices or claims
- Publishing or replacing legal text
- Removing analytics or a third-party service
- Replacing the visual identity

Never invent testimonials, statistics, customer logos, business details or policy commitments. Leave a clearly marked `TODO` and list it in the report.

If a secret is found, report its location but never repeat its value. Tell the owner to rotate it, because deleting it from the code does not revoke it.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "I changed the font and colors, so it looks custom" | The composition is what reads as a template. Change structure, not only paint. |
| "The scanner is clean, so the site is fine" | The scanner cannot see hierarchy, wording or runtime behavior. Look at the page. |
| "The scanner flagged it, so it must go" | Hits are leads. A pill can be a real filter, and a dot can show real status. |
| "The hero needs more to feel complete" | Extra elements compete with the action. Move them down the page. |
| "Some animation will make it feel premium" | Motion on a weak layout draws attention to the weak layout. |
| "I'll generate a standard privacy policy" | A policy that does not match the code is a false statement. Trace the data first. |
| "Add a cookie banner to be safe" | A banner without non-essential cookies is noise. One that loads trackers before consent is worse than none. |
| "Placeholder testimonials are fine for now" | Placeholders ship. Use a marked `TODO`. |

## Red Flags

- The headline would fit a competitor's site unchanged
- Two or more controls compete to be the primary action
- Every section uses the same label, heading and three-card layout
- One generic style was replaced with another, such as glow with an unrelated gradient
- Findings have no file, line or screenshot
- Legal text names services the app does not use, or omits ones it does
- The report claims a site is "compliant" or "lawsuit-proof"
- Copy or claims changed without the owner's approval

## Verification

- [ ] Context from step 1 is written down, with unknowns marked
- [ ] The scanner ran, and each reported hit was opened and judged
- [ ] The page was viewed at desktop and phone widths, or the gap is stated
- [ ] Keyboard and reduced-motion checks were done, or the gap is stated
- [ ] Every finding has evidence and a specific fix
- [ ] Legal items follow from observed app behavior
- [ ] In fix mode: the project's tests or build pass, and before-and-after views were compared
- [ ] No invented facts, and all `TODO` items are listed

## Sources

The core advice combines three short videos, with corrections and additions:

- [Legal basics for apps](https://www.tiktok.com/@cooked_dev_/video/7702821446724226326), @cooked_dev_
- [Signs of a Claude-made website](https://www.tiktok.com/@superlunardesign/video/7717805079071345951), @superlunardesign
- [Ten fixes for generic pages](https://www.tiktok.com/@charles.unemployed/video/7718903644493663509), @charles.unemployed

Added here: context first, evidence rules, mobile, reduced motion, contrast thresholds, security, and conditions for when each legal item applies.
