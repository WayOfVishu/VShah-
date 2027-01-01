# Generic patterns and their fixes

Read this before editing in step 4. Each entry gives the pattern, when to keep it, and the fix. Adapt the code to the project's own tokens.

## Label above the headline

**Keep it when** it adds a fact the heading lacks, such as a date, a category in a mixed list, or a step in a real sequence.

```html
<!-- Before -->
<span class="eyebrow">Solar forecasting</span>
<h1>Solar forecasts for plant operators</h1>

<!-- After -->
<h1>Solar forecasts for plant operators</h1>
```

## Pills and badges

**Keep them when** they are filters, removable tags, or a state that changes. A pill that never changes and cannot be clicked is usually decoration. If the text matters, make it plain text at a readable size.

```html
<!-- Before -->
<span class="pill"><i class="dot"></i> Now in beta</span>

<!-- After: only if it affects the visitor -->
<p>Free while in beta.</p>
```

## Pulsing dots

**Keep them when** they are bound to live data. Even then, give the state in text, because color and motion alone are not accessible.

```html
<p>Feed connected. Last update 12:04.</p>
```

## Decorative lines and borders

**Keep them when** they separate things that would otherwise be confused, such as table rows, inputs or adjacent panes. Input boundaries must stay visible.

Remove the outer border first, then inner ones, checking after each. Use space or a small background change instead.

```css
/* Before */
.card { border: 1px solid var(--line); padding: 16px; }

/* After */
.card { padding: 24px 0; }
```

## Glow

**Keep it when** the subject is literally light, or it shows focus.

Do not swap a glow for a random gradient. Take color from the subject: a dawn sky suits a solar product and means nothing on an accounting tool. A flat color is often the best answer.

## Same layout in every section

The label, heading, paragraph and three equal cards appear regardless of content. Let the content choose the form:

| Content | Form |
|---|---|
| A real sequence | Numbered steps |
| Options to compare | Table |
| One strong example | Large single feature |
| Many similar items | Compact list |
| A process or result | Screenshot, demo or diagram |

## Weak hierarchy

Blur the screenshot, or view it at quarter size. The headline and primary action should still stand out. If not:

1. Make the headline clearly larger than anything else.
2. Give one button the strong fill. Turn the second into a text link.
3. Reduce competing weight elsewhere before making the button larger.

## Cramped spacing

Start from these values, then judge by eye:

- Body text: line height 1.5 to 1.7, 45 to 80 characters per line
- Large headings: line height 1.05 to 1.2
- Space between groups at least twice the space within a group

## Slogan copy

Common signs are paired fragments ("More speed. Less stress."), "not just X, but Y", and verbs such as unlock, elevate, supercharge and transform.

Replace with: **what it is, who it is for, what they get.** Buttons name the result: "Download the report", not "Get started".

## Optional motion

Use one effect at most, and always guard it:

```css
@media (prefers-reduced-motion: no-preference) {
  .panel { animation: rise 300ms ease-out both; }
}
```

Content must be visible if the animation or script never runs. Cursor effects need a touch fallback, which can be nothing at all.
