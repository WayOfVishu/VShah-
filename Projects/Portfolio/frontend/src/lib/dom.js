/** Escape anything before it goes near innerHTML. */
export const esc = (s) =>
  String(s ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');

/** "2026-05" -> "May 2026"; null -> "Present". */
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
export function fmtMonth(value) {
  if (!value) return 'Present';
  const [y, m] = String(value).split('-');
  const month = MONTHS[Number(m) - 1];
  return month ? `${month} ${y}` : String(value);
}

/** Monday to Wednesday gives next Monday; from Thursday on, the one after. */
export function earliestStart(from = new Date()) {
  const d = new Date(from.getFullYear(), from.getMonth(), from.getDate() + 5);
  d.setDate(d.getDate() + ((8 - d.getDay()) % 7));
  return d;
}

/** Wrap character ranges of `text` in <mark>. Overlapping ranges merge, and a
 *  merged range counts against the posting if any part of it does. `ignored`
 *  marks a phrase that was read but did not decide anything. */
export function highlight(text, ranges) {
  const merged = [];
  for (const r of [...ranges].sort((a, b) => a.start - b.start)) {
    const last = merged.at(-1);
    if (last && r.start <= last.end) {
      last.end = Math.max(last.end, r.end);
      last.against ||= r.against;
      last.ignored &&= r.ignored;
    } else merged.push({ ...r });
  }
  let out = '';
  let at = 0;
  for (const { start, end, against, ignored } of merged) {
    const cls = against ? ' class="against"' : ignored ? ' class="ignored"' : '';
    out += `${esc(text.slice(at, start))}<mark${cls}>${esc(text.slice(start, end))}</mark>`;
    at = end;
  }
  return out + esc(text.slice(at));
}
