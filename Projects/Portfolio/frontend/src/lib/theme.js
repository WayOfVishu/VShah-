/** Light, dark, or whatever the system says.
 *
 *  A cookie rather than localStorage: home. and projects. are different origins,
 *  and only a cookie on the parent domain reaches both. The inline script in
 *  render.js reads it before first paint; this file handles changes. */

const DOMAIN = 'vihangshah.ca';

const root = document.documentElement;
const saved = () => document.cookie.match(/(?:^|; )theme=(light|dark)/)?.[1] ?? 'system';

function save(choice) {
  const live = location.hostname.endsWith(DOMAIN) ? `; domain=${DOMAIN}; secure` : '';
  const age = choice === 'system' ? 0 : 60 * 60 * 24 * 365;
  document.cookie = `theme=${choice}; path=/; max-age=${age}; samesite=lax${live}`;
}

/** `onChange` runs whenever the colours on screen may have changed. */
export function initTheme(select, onChange) {
  function apply(choice) {
    root.dataset.theme = select.value = choice;
    const ground = getComputedStyle(document.body).backgroundColor;
    document.querySelectorAll('meta[name="theme-color"]').forEach((m) => (m.content = ground));
    onChange();
  }

  select.addEventListener('change', () => {
    save(select.value);
    apply(select.value);
  });
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => apply(saved()));
  // The back button can restore a page from before the choice was made.
  window.addEventListener('pageshow', (e) => e.persisted && apply(saved()));
  apply(saved());
}
