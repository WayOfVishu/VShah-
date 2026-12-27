/** "Is this job really remote?", in two sizes. The home page gets the sample
 *  postings; the projects page also gets inputs and the reason for each check.
 *
 *  checkerHtml() runs at build time, so the first sample is already on the page
 *  before any script loads. mountChecker() makes it respond. */

import { classify, SAMPLES } from './classify.js';
import { esc, highlight } from '../lib/dom.js';

const DEBOUNCE_MS = 350;

const ICON = {
  yes: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="m3 8.5 3.2 3.2L13 4.8"/></svg>',
  no: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="m4 4 8 8M12 4l-8 8"/></svg>',
};

/** The matched phrase with a little context on either side. */
function snippet(text, { start, end, ignored }, against, pad = 44) {
  const from = Math.max(0, start - pad);
  const to = Math.min(text.length, end + pad);
  const body = highlight(text.slice(from, to), [{ start: start - from, end: end - from, against, ignored }]);
  return `${from > 0 ? '…' : ''}${body}${to < text.length ? '…' : ''}`;
}

const verdictHtml = ({ headline, qualifies }) =>
  `<span class="verdict ${qualifies ? 'yes' : 'no'}">${ICON[qualifies ? 'yes' : 'no']}${esc(headline)}</span>`;

function postingHtml(posting, { gates }) {
  const marked = (field) =>
    highlight(
      posting[field],
      gates.filter((g) => g.evidence?.where === field).map((g) => ({ ...g.evidence, against: !g.passed }))
    );
  return `
    <p class="posting-location"><span>Location</span> ${marked('location')}</p>
    <p class="posting-body">${marked('description')}</p>`;
}

const gatesHtml = (posting, { gates }) =>
  gates
    .map(
      (g) => `
      <li class="${g.passed ? 'yes' : 'no'}">
        ${ICON[g.passed ? 'yes' : 'no']}
        <div>
          <strong>${esc(g.label)}<span class="visually-hidden">: ${g.passed ? 'yes' : 'no'}</span></strong>
          <p>${esc(g.detail)}</p>
          ${
            g.evidence
              ? `<blockquote>${snippet(posting[g.evidence.where], g.evidence, !g.passed)}<cite>${esc(g.evidence.where)}</cite></blockquote>`
              : ''
          }
        </div>
      </li>`
    )
    .join('');

const samplesHtml = (count) => `
  <div class="samples" role="group" aria-label="Sample postings">
    ${SAMPLES.slice(0, count)
      .map((s, i) => `<button type="button" data-i="${i}" aria-pressed="${i === 0}">${esc(s.label)}</button>`)
      .join('')}
  </div>`;

export function checkerHtml({ editable = false } = {}) {
  const first = SAMPLES[0];
  const result = classify(first);
  const verdict = `<div data-role="verdict" role="status">${verdictHtml(result)}</div>`;
  const note = `<p class="sample-note" data-role="note" role="status">${esc(first.note)}</p>`;

  if (!editable) {
    return `
    <div class="checker" data-checker>
      ${samplesHtml(3)}
      <div class="posting" data-role="posting">${postingHtml(first, result)}</div>
      ${verdict}
      ${note}
    </div>`;
  }

  return `
    <div class="checker checker-full" data-checker>
      <div>
        ${samplesHtml(SAMPLES.length)}
        ${note}
        <label for="rc-location">Location</label>
        <input id="rc-location" type="text" spellcheck="false" autocomplete="off"
               data-role="location" value="${esc(first.location)}">
        <label for="rc-desc">Description</label>
        <textarea id="rc-desc" spellcheck="false" rows="9" data-role="description">${esc(first.description)}</textarea>
      </div>
      <div>
        ${verdict}
        <ul class="gates" data-role="gates">${gatesHtml(first, result)}</ul>
      </div>
    </div>`;
}

export function mountChecker(root) {
  const get = (role) => root.querySelector(`[data-role="${role}"]`);
  const [location, description, note] = ['location', 'description', 'note'].map(get);
  const buttons = [...root.querySelectorAll('.samples button')];
  let timer;

  function show(posting) {
    const empty = !posting.location.trim() && !posting.description.trim();
    const result = classify(posting);
    get('verdict').innerHTML = empty ? 'Pick a sample, or paste a job posting.' : verdictHtml(result);
    if (get('posting')) get('posting').innerHTML = postingHtml(posting, result);
    if (get('gates')) get('gates').innerHTML = empty ? '' : gatesHtml(posting, result);
  }

  function select(sample) {
    buttons.forEach((b) => b.setAttribute('aria-pressed', String(SAMPLES[b.dataset.i] === sample)));
    note.textContent = sample?.note ?? '';
  }

  buttons.forEach((b) =>
    b.addEventListener('click', () => {
      const sample = SAMPLES[b.dataset.i];
      clearTimeout(timer);
      select(sample);
      if (location) {
        location.value = sample.location;
        description.value = sample.description;
      }
      show(sample);
    })
  );

  [location, description].forEach((field) =>
    field?.addEventListener('input', () => {
      select(null); // the text is the visitor's now, not the sample's
      clearTimeout(timer);
      timer = setTimeout(() => show({ location: location.value, description: description.value }), DEBOUNCE_MS);
    })
  );
}
