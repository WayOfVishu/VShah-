// Run: npm test
import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { renderHead } from './render.js';

test('the CSP allows the inline theme script', () => {
  const [, script] = renderHead().match(/<script>(.*?)<\/script>/s);
  const hash = `'sha256-${createHash('sha256').update(script).digest('base64')}'`;
  const headers = readFileSync(new URL('../../public/_headers', import.meta.url), 'utf8');
  assert.ok(headers.includes(hash), `put ${hash} in script-src in public/_headers`);
});
