// Run: npm test
import test from 'node:test';
import assert from 'node:assert/strict';
import { classify, SAMPLES } from './classify.js';
import { highlight } from '../lib/dom.js';

test('each sample gets its verdict, and its evidence points at the real text', () => {
  const want = ['remote', 'hybrid', 'us-only', 'remote', 'remote', 'hybrid'];
  SAMPLES.forEach((s, i) => {
    const result = classify(s);
    assert.equal(result.verdict, want[i], s.label);
    for (const { evidence: e } of result.gates) {
      if (e) assert.equal(s[e.where].slice(e.start, e.end), e.match, s.label);
    }
  });
});

test('an office job that never says remote is not called US-only', () => {
  assert.equal(classify({ location: 'Austin, TX', description: 'US only.' }).verdict, 'not-remote');
});

test('highlight merges overlaps and escapes everything', () => {
  assert.equal(
    highlight('<b> Remote - US', [{ start: 4, end: 10 }, { start: 4, end: 15, against: true }]),
    '&lt;b&gt; <mark class="against">Remote - US</mark>'
  );
});
