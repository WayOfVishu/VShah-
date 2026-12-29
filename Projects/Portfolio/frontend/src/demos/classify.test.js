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
  // Its note credits the description, so the marked words must be there.
  assert.equal(classify(SAMPLES[2]).gates[2].evidence.where, 'description');
});

test('an office job that never says remote is not called US-only', () => {
  assert.equal(classify({ location: 'Austin, TX', description: 'US only.' }).verdict, 'not-remote');
});

test('a country the classifier does not know is not called really remote', () => {
  for (const location of ['Remote - India', 'Remote - UK', 'Remote']) {
    const { headline, gates } = classify({ location });
    assert.equal(headline, 'Remote, but check the country', location);
    assert.match(gates[2].detail, /^Neither Canada nor the US is named/);
  }
  assert.equal(classify({ location: 'Remote - Canada' }).headline, 'Really remote');
});

test('an on-site job labelled remote is caught, with its evidence', () => {
  const { headline, gates } = classify({ location: 'Remote', description: 'On-site in Calgary 5 days per week.' });
  assert.equal(headline, 'Not remote: the job needs you on site');
  assert.equal(gates[1].evidence.match, 'On-site in Calgary 5 days per week');
});

test('a hybrid team is shown as read but ignored', () => {
  const { gates, qualifies } = classify(SAMPLES[0]);
  const { evidence: e } = gates[1];
  assert.equal(qualifies, true);
  assert.deepEqual([e.match, e.ignored], ['hybrid', true]);
  assert.equal(highlight('a hybrid team', [{ start: 2, end: 8, ignored: true }]), 'a <mark class="ignored">hybrid</mark> team');
});

test('highlight merges overlaps and escapes everything', () => {
  assert.equal(
    highlight('<b> Remote - US', [{ start: 4, end: 10 }, { start: 4, end: 15, against: true }]),
    '&lt;b&gt; <mark class="against">Remote - US</mark>'
  );
});
