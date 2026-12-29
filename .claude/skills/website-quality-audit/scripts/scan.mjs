#!/usr/bin/env node
// Finds leads for the website-quality-audit skill. Hits need human judgment.
// Usage: node scan.mjs [--json] <file-or-folder>...
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { extname, join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const EXT = new Set(['.html', '.htm', '.css', '.scss', '.sass', '.less', '.js', '.mjs', '.cjs', '.ts', '.jsx', '.tsx', '.vue', '.svelte', '.astro', '.php', '.erb', '.ejs', '.hbs', '.njk', '.mdx']);
const SKIP = new Set(['node_modules', '.git', 'dist', 'build', 'out', '.next', '.nuxt', '.svelte-kit', 'coverage', 'vendor', 'venv', '.venv', '__pycache__']);
const MAX_BYTES = 1_000_000;
const PER_RULE = 8; // locations printed per rule; --json has all of them

// ponytail: regex, not a parser. Misses computed values and flags comments.
// Move to a real HTML/CSS parser if false positives outweigh useful leads.
const RULES = [
  ['style', 'pulsing-element', 'Is it bound to live status?', /animation(?:-name)?\s*:[^;{}]*\b(?:pulse|ping|blink)|\banimate-(?:pulse|ping)\b/gi],
  ['style', 'pill-shape', 'Is it a control or real state, or decoration?', /border-radius\s*:\s*(?:\d{3,}px|[5-9]\dpx|\d{2,}rem)|\brounded-full\b/gi],
  ['style', 'label-above-heading', 'Does it repeat the heading?', /class(?:Name)?\s*=\s*["'{`][^"'`>]*\b(?:eyebrow|kicker|overline)\b/gi],
  ['style', 'uppercase-label', 'Is a small caps label needed here?', /text-transform\s*:\s*uppercase|\btracking-(?:wider|widest)\b/gi],
  ['style', 'glow', 'Does the light relate to the subject?', /\bblur\(\s*(?:[3-9]\d|\d{3,})px|box-shadow\s*:[^;{}]*\b0(?:px)?\s+0(?:px)?\s+(?:[2-9]\d|\d{3,})px|\bblur-(?:2xl|3xl)\b/gi],
  ['style', 'accented-headline', 'Is one styled phrase in the headline a real choice?', /<h1\b[^>]*>(?:(?!<\/h1>)[\s\S]){0,400}?<(?:em|i|span)\b/gi],
  ['copy', 'slogan-wording', 'Say what it is and who it is for.', /\b(?:unlock (?:the|your)|supercharge|elevate your|seamless(?:ly)?|effortless(?:ly)?|next[- ]level|game[- ]chang(?:er|ing)|revolutioni[sz]e)\b/gi],
  ['copy', 'claim-needs-source', 'Can the owner prove this?', /\btrusted by\b|\b\d[\d,.]*[kKmM]?\+\s*(?:happy |active )?(?:users|customers|clients|teams|companies)\b|\bguaranteed\b/gi],
  ['copy', 'placeholder', 'Replace before launch.', /\blorem ipsum\b|\b(?:jane|john) doe\b/gi],
  ['access', 'image-without-alt', 'Add alt text, or alt="" if decorative.', /<img\b(?=[\s/>])(?:(?!\balt\s*=|\{\.\.\.)(?:=>|=(?!>)|[^>=]))*>/gi],
  ['access', 'focus-removed', 'Is there a visible replacement?', /outline\s*:\s*(?:none|0)\b|\b(?:focus:)?outline-none\b/gi],
  ['access', 'clickable-non-button', 'Use a button or link, or add keyboard support.', /<(?:div|span)\b[^>]*\b(?:onclick|@click|on:click)\s*=/gi],
  ['access', 'positive-tabindex', 'Use DOM order instead.', /\btabindex\s*=\s*["'{]*[1-9]/gi],
  ['access', 'html-without-lang', 'Set the page language.', /<html\b(?![^>]*\blang\s*=)[^>]*>/gi],
  ['data', 'tracking', 'Disclose it. Check whether consent must come first.', /googletagmanager\.com|google-analytics\.com|\bgtag\(|\bfbq\(|connect\.facebook\.net|hotjar|clarity\.ms|posthog|mixpanel|cdn\.segment\.com|doubleclick\.net|plausible\.io/gi],
  ['data', 'browser-storage', 'What is stored, and is it essential?', /document\.cookie|\b(?:localStorage|sessionStorage)\.setItem/g],
  ['data', 'third-party-load', 'The host receives visitor IP addresses.', /<(?:script|iframe|img)\b[^>]*\bsrc\s*=\s*["'](?:https?:)?\/\/[^"']+|<link\b(?=[^>]*\brel\s*=\s*["'](?:stylesheet|preconnect))[^>]*\bhref\s*=\s*["'](?:https?:)?\/\/[^"']+|@import\s+(?:url\()?["']?https?:\/\/[^"')]+/gi],
  ['data', 'personal-data-input', 'Purpose, consent and policy link?', /<input\b[^>]*\b(?:type|name|autocomplete)\s*=\s*["'](?:email|tel|password|phone|address|birthday|dob|name)["']/gi],
  ['data', 'prechecked-box', 'If this is consent, it must start unchecked.', /<input\b(?=[^>]*\btype\s*=\s*["']checkbox)(?=[^>]*\s(?:checked|defaultChecked)\b)[^>]*>/gi],
  ['data', 'payments', 'Check price display, terms and refunds.', /js\.stripe\.com|@stripe\/|paypal\.com\/sdk|paddle\.com|lemonsqueezy/gi],
  ['security', 'possible-secret', 'Verify. If real, rotate it; removal is not enough.', /\bsk_live_\w{8,}|\bAKIA[0-9A-Z]{16}\b|\bsk-ant-[\w-]{10,}|\bgh[pousr]_\w{20,}|-----BEGIN (?:\w+ )?PRIVATE KEY-----/g],
  ['security', 'raw-html', 'Can user input reach this?', /\.innerHTML\s*\+?=(?!=)|dangerouslySetInnerHTML|\bv-html\s*=|\{@html\b/g],
].map(([area, id, ask, re]) => ({ area, id, ask, re }));

export function scanText(text) {
  const hits = [];
  for (const { area, id, ask, re } of RULES) {
    for (const m of text.matchAll(re)) {
      const line = text.slice(0, m.index).split('\n').length;
      const excerpt = id === 'possible-secret' ? '[value hidden]' : m[0].replace(/\s+/g, ' ').slice(0, 90);
      hits.push({ area, id, ask, line, excerpt });
    }
  }
  return hits;
}

// Findings that depend on the whole project instead of one line.
export function projectNotes(text, hits) {
  const has = (...ids) => hits.some((h) => ids.includes(h.id));
  const notes = [];
  const borders = (text.match(/\bborder(?:-(?:top|right|bottom|left))?\s*:\s*1px\s+solid/gi) ?? []).length;
  if (borders >= 12) notes.push(`${borders} one-pixel borders. Check which ones separate something.`);
  if (/@keyframes|\btransition\s*:|\banimate-|requestAnimationFrame|\bgsap\b/i.test(text) && !/prefers-reduced-motion|motion-reduce|motion-safe/i.test(text)) {
    notes.push('Motion found, but no reduced-motion handling.');
  }
  if (has('tracking', 'personal-data-input', 'payments') && !/privacy/i.test(text)) {
    notes.push('Personal data, tracking or payments found, but the word "privacy" never appears.');
  }
  if (has('payments') && !/refund/i.test(text)) notes.push('Payments found, but the word "refund" never appears.');
  return notes;
}

export function collect(path, found = []) {
  const stat = statSync(path);
  if (stat.isFile()) {
    if (EXT.has(extname(path).toLowerCase())) found.push({ path, tooBig: stat.size > MAX_BYTES });
    return found;
  }
  if (!stat.isDirectory()) return found;
  for (const e of readdirSync(path, { withFileTypes: true })) {
    // Symlinks are neither file nor directory here, so loops are impossible.
    if (e.isDirectory() ? !SKIP.has(e.name) : e.isFile()) collect(join(path, e.name), found);
  }
  return found;
}

function main(argv) {
  const json = argv.includes('--json');
  const paths = argv.filter((a) => a !== '--json');
  if (!paths.length || paths.some((p) => p.startsWith('--'))) {
    console.error('Usage: node scan.mjs [--json] <file-or-folder>...');
    return 2;
  }
  let files;
  try {
    files = paths.flatMap((p) => collect(p));
  } catch (err) {
    console.error(`Cannot read input: ${err.message}`);
    return 2;
  }
  const skipped = files.filter((f) => f.tooBig).map((f) => f.path);
  const read = files.filter((f) => !f.tooBig);
  if (!read.length) {
    console.error('No web source files were scanned. Check the path.');
    return 2;
  }
  const hits = [];
  let all = '';
  for (const { path } of read) {
    const text = readFileSync(path, 'utf8');
    all += text + '\n';
    for (const h of scanText(text)) hits.push({ ...h, file: path.replaceAll('\\', '/') });
  }
  const notes = projectNotes(all, hits);
  if (json) {
    console.log(JSON.stringify({ filesScanned: read.length, skipped, notes, hits }, null, 2));
    return 0;
  }
  console.log(`Scanned ${read.length} files. These are leads: open each one before reporting it.`);
  if (skipped.length) console.log(`Skipped, over 1 MB: ${skipped.join(', ')}`);
  for (const { area, id, ask } of RULES) {
    const group = hits.filter((h) => h.id === id);
    if (!group.length) continue;
    console.log(`\n[${area}] ${id} (${group.length}): ${ask}`);
    for (const h of group.slice(0, PER_RULE)) console.log(`  ${h.file}:${h.line}  ${h.excerpt}`);
    if (group.length > PER_RULE) console.log(`  ...${group.length - PER_RULE} more, see --json`);
  }
  if (notes.length) console.log(`\nProject notes:\n${notes.map((n) => `  - ${n}`).join('\n')}`);
  if (!hits.length && !notes.length) console.log('No leads. This does not cover layout, wording or runtime behavior.');
  return 0;
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  process.exitCode = main(process.argv.slice(2));
}
