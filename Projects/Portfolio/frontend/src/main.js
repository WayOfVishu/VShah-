/** The page arrives complete (see sections/render.js). This only adds what
 *  responds to a visitor, so everything still reads without it. */

import { initField } from './gl/field.js';
import { earliestStart } from './lib/dom.js';
import { initTheme } from './lib/theme.js';
import { mountChecker } from './demos/checker.js';

const menu = document.getElementById('menu');
menu.addEventListener('click', (e) => {
  if (e.target.closest('a')) menu.hidePopover?.();
});
menu.addEventListener('toggle', (e) => {
  document.querySelector('.nav-toggle').textContent = e.newState === 'open' ? 'Close' : 'Menu';
});

// Mark the section being read. Contact is short and last, so it may never reach
// the middle of a tall screen: being fully visible counts too. Education has no
// link of its own and falls under About, the section before it.
if (document.body.dataset.page === 'home') {
  const links = [...menu.querySelectorAll('a')].map((a) => [a, document.querySelector(a.hash)]);
  const contact = document.getElementById('contact');
  const mark = () => {
    const atEnd = contact.getBoundingClientRect().bottom <= innerHeight + 1;
    const current = links.findLast(([, el]) => (atEnd && el === contact) || el.getBoundingClientRect().top <= innerHeight / 2);
    for (const [a] of links) a.toggleAttribute('aria-current', a === current?.[0]);
    current?.[0].setAttribute('aria-current', 'true');
  };
  const middle = new IntersectionObserver(mark, { rootMargin: '-50% 0px' });
  links.forEach(([, el]) => middle.observe(el));
  new IntersectionObserver(mark, { threshold: [0.95, 1] }).observe(contact);
}

document.querySelectorAll('[data-checker]').forEach(mountChecker);

const canvas = document.getElementById('field');
const redraw = canvas && initField(canvas);
initTheme(document.getElementById('theme'), () => redraw?.());

// For visitors whose browser has no mail app behind mailto links.
for (const copy of navigator.clipboard ? document.querySelectorAll('[data-copy]') : []) {
  const label = copy.textContent;
  copy.hidden = false;
  copy.addEventListener('click', async () => {
    const said = await navigator.clipboard.writeText(copy.dataset.copy).then(
      () => 'Address copied',
      () => 'Select the address to copy it'
    );
    copy.textContent = copy.nextElementSibling.textContent = said;
    setTimeout(() => {
      copy.textContent = label;
      copy.nextElementSibling.textContent = '';
    }, 2500);
  });
}

// Worked out on each visit, because the page itself only changes on a deploy.
const earliest = document.getElementById('earliest');
if (earliest) {
  const date = earliestStart().toLocaleDateString('en-CA', { weekday: 'long', month: 'long', day: 'numeric' });
  earliest.textContent = `As early as ${date}`;
  earliest.parentElement.hidden = false;
}

// A closed case study would print as a lone heading.
window.addEventListener('beforeprint', () => {
  document.querySelectorAll('details').forEach((d) => (d.open = true));
});
