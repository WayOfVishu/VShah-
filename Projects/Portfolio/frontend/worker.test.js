// Run: npm test
import test from 'node:test';
import assert from 'node:assert/strict';
import worker from './worker.js';

const env = { ASSETS: { fetch: (r) => ({ served: new URL(r.url).pathname }) } };
const hit = (url) => {
  const r = worker.fetch(new Request(url), env);
  return r.served ?? `${r.status} ${r.headers.get('location')}`;
};

test('hostname routing', () => {
  const cases = {
    'https://home.vihangshah.ca/': '/',
    'https://home.vihangshah.ca/assets/a.js': '/assets/a.js',
    'https://projects.vihangshah.ca/': '/projects',
    'https://projects.vihangshah.ca/assets/a.js': '/assets/a.js',
    'https://vihangshah.ca/': '302 https://home.vihangshah.ca/',
    'https://www.vihangshah.ca/x?y=1': '302 https://home.vihangshah.ca/x?y=1',
    'https://vihangshah.ca/projects': '302 https://projects.vihangshah.ca/',
    'https://home.vihangshah.ca/projects.html': '302 https://projects.vihangshah.ca/',
    'https://projects.vihangshah.ca/projects': '302 https://projects.vihangshah.ca/',
  };
  for (const [url, want] of Object.entries(cases)) assert.equal(hit(url), want, url);
});
