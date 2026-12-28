// Run: npm test
import test from 'node:test';
import assert from 'node:assert/strict';
import { earliestStart } from './dom.js';

test('earliest start is next Monday until Wednesday, then the Monday after', () => {
  const start = (y, m, d) => earliestStart(new Date(y, m - 1, d, 23, 30)).toDateString();
  for (const d of [28, 29, 30]) assert.equal(start(2026, 12, d), 'Mon Jan 04 2027');
  assert.equal(start(2026, 12, 31), 'Mon Jan 11 2027');
  for (const d of [1, 2, 3, 4, 5, 6]) assert.equal(start(2027, 1, d), 'Mon Jan 11 2027');
  assert.equal(start(2027, 1, 7), 'Mon Jan 18 2027');
});
