/** The page arrives complete (see sections/render.js). This only adds what
 *  responds to a visitor, so everything still reads without it. */

import { initField } from './gl/field.js';
import { initTheme } from './lib/theme.js';
import { mountChecker } from './demos/checker.js';

const menu = document.getElementById('menu');
menu.addEventListener('click', (e) => {
  if (e.target.closest('a')) menu.hidePopover?.();
});

document.querySelectorAll('[data-checker]').forEach(mountChecker);

const canvas = document.getElementById('field');
const redraw = canvas && initField(canvas);
initTheme(document.getElementById('theme'), () => redraw?.());

// A closed case study would print as a lone heading.
window.addEventListener('beforeprint', () => {
  document.querySelectorAll('details').forEach((d) => (d.open = true));
});
