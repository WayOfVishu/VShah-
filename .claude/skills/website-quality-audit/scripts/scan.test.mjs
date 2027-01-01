// Run: node --test scan.test.mjs
import assert from 'node:assert/strict';
import test from 'node:test';
import { projectNotes, scanText } from './scan.mjs';

const ids = (s) => scanText(s).map((h) => h.id);

test('each rule finds its pattern and ignores the close legitimate case', () => {
  const cases = [
    ['pulsing-element', '.d{animation: pulse 2s infinite}', '.d{animation: rise 1s}'],
    ['pill-shape', '.p{border-radius:999px}', '.p{border-radius:8px}'],
    ['label-above-heading', '<p class="hero eyebrow">x</p>', '<p class="intro">x</p>'],
    ['uppercase-label', '.l{text-transform: uppercase}', '.l{text-transform:none}'],
    ['glow', '.g{box-shadow: 0 0 40px red}', '.g{box-shadow: 0 1px 3px #000}'],
    ['accented-headline', '<h1>Know <em>now</em></h1>', '<h1>Know</h1><p><em>now</em></p>'],
    ['slogan-wording', 'Unlock your potential', 'unlock(door)'],
    ['claim-needs-source', '10,000+ users', '10 users'],
    ['placeholder', 'Lorem ipsum dolor', 'Real words'],
    ['image-without-alt', '<img\n src="a.png">', '<img src="a.png" alt="">'],
    ['image-without-alt', '<img onClick={() => go()} src={a} />', '<img onClick={() => go()} src={a} alt="A" />'],
    ['focus-removed', 'a:focus{outline:none}', 'a:focus{outline:2px solid}'],
    ['clickable-non-button', '<div onClick={go}>', '<button onClick={go}>'],
    ['positive-tabindex', '<a tabindex="3">', '<a tabindex="0">'],
    ['html-without-lang', '<html>', '<html lang="en">'],
    ['tracking', 'gtag("config")', 'tag("config")'],
    ['browser-storage', 'localStorage.setItem("a",1)', 'localStorage.getItem("a")'],
    ['third-party-load', '<script src="https://x.test/a.js">', '<script src="/a.js">'],
    ['third-party-load', '<link href="https://x.test/a.css" rel="stylesheet">', '<link rel="canonical" href="https://x.test/">'],
    ['personal-data-input', '<input type="email">', '<input type="search">'],
    ['prechecked-box', '<input type="checkbox" checked>', '<input type="checkbox">'],
    ['payments', 'https://js.stripe.com/v3', 'a stripe pattern'],
    ['possible-secret', 'k="sk_live_' + 'abcdefgh1234"', 'k="sk_test"'],
    ['raw-html', 'el.innerHTML = x', 'el.textContent = x'],
  ];
  for (const [id, bad, good] of cases) {
    assert.ok(ids(bad).includes(id), `${id} should match: ${bad}`);
    assert.ok(!ids(good).includes(id), `${id} should not match: ${good}`);
  }
});

test('reports the right line and never prints a secret', () => {
  const [hit] = scanText('a\nb\nkey = "sk_live_' + 'abcdefgh1234"');
  assert.equal(hit.line, 3);
  assert.ok(!JSON.stringify(hit).includes('abcdefgh'));
});

test('project notes depend on what is missing', () => {
  const form = '<input type="email">';
  assert.equal(projectNotes(form, scanText(form)).length, 1);
  const linked = form + '<a href="/privacy">Privacy</a>';
  assert.equal(projectNotes(linked, scanText(linked)).length, 0);
  assert.equal(projectNotes('@keyframes a{}', []).length, 1);
  assert.equal(projectNotes('@keyframes a{} @media (prefers-reduced-motion){}', []).length, 0);
});
