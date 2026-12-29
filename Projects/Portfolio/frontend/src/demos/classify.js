/** Verdicts come from the Jobs Web App's lib/remote.js, imported as is. This
 *  file only adds what a reader needs: which phrase decided each check, and
 *  where it sits in the text. */

import { classifyRemote, beforeDisclaimer, PATTERNS as P } from '../../../../Jobs-Web-App/lib/remote.js';

// The classifier reads both fields as one text, so its match can start in one
// and end in the other. The bare country names catch those here.
const SCOPE_PATTERNS = {
  canada: [...P.CANADA_SCOPE, /\bcanada\b/i],
  us: [...P.US_SCOPE, /\b(?:U\.S\.A?|USA?|United States)\b/],
  global: P.GLOBAL_SCOPE,
};

const SCOPE_DETAIL = {
  canada: 'Canada is named.',
  us: 'Only the US is named.',
  global: 'Open worldwide.',
  // Unknown means neither of the two was found, not that no country was named:
  // the classifier does not look for others, so "Remote - India" lands here.
  unknown: 'Neither Canada nor the US is named. The app does not check for other countries, so it lets this through.',
};

function firstHit(patterns, text) {
  for (const re of patterns) {
    const m = re.exec(text);
    if (m) return m;
  }
  return null;
}

const evidence = (m, where) => m && { match: m[0], where, start: m.index, end: m.index + m[0].length };

export function classify({ location = '', description = '' }) {
  const { claimsRemote, isHybrid, scope, qualifies } = classifyRemote({ location, description });

  const claimsHit = P.CLAIMS_REMOTE.exec(location);
  const fullyHit = firstHit(P.FULLY_REMOTE, description);

  const headerHybrid = /\bhybrid\b/i.exec(location);
  const hybridHit = headerHybrid || firstHit(P.HYBRID_SIGNALS, beforeDisclaimer(description));

  // Said, but not about the job. Shown so a reader can see it was not missed.
  const bareHybrid = !hybridHit && /\bhybrid\b/i.exec(description);

  const scopePatterns = SCOPE_PATTERNS[scope] || [];

  const gates = [
    {
      label: 'Says it is remote',
      passed: claimsRemote,
      detail: claimsHit
        ? 'The location field says so.'
        : fullyHit
          ? 'The description says it is fully remote.'
          : 'Nothing in the posting says so.',
      evidence: claimsHit ? evidence(claimsHit, 'location') : evidence(fullyHit, 'description'),
    },
    {
      label: 'No time on site needed',
      passed: !isHybrid,
      detail: isHybrid
        ? 'This is said about the role itself.'
        : hybridHit
          ? 'It mentions hybrid, but also says fully remote, which wins.'
          : bareHybrid
            ? 'It says "hybrid", but not about the job.'
            : 'Nothing in the posting asks for it.',
      evidence: bareHybrid
        ? { ...evidence(bareHybrid, 'description'), ignored: true }
        : evidence(hybridHit, headerHybrid ? 'location' : 'description'),
    },
    {
      label: 'Not limited to the US',
      passed: scope !== 'us',
      detail: SCOPE_DETAIL[scope],
      evidence:
        evidence(firstHit(scopePatterns, location), 'location') ||
        evidence(firstHit(scopePatterns, description), 'description'),
    },
  ];

  const [verdict, headline] = qualifies
    ? ['remote', scope === 'unknown' ? 'Remote, but check the country' : 'Really remote']
    : isHybrid
      ? ['hybrid', `Not remote: the job ${/hybrid/i.test(hybridHit) ? 'is hybrid' : 'needs you on site'}`]
      : !claimsRemote
        ? ['not-remote', 'Not remote']
        : ['us-only', 'Remote, but only from the US'];

  return { verdict, headline, qualifies, gates };
}

/** Worked examples, each chosen because it breaks a naive implementation. */
export const SAMPLES = [
  {
    label: 'Hybrid team',
    note: '"Hybrid" describes the team, not the job, so the app reads it and ignores it.',
    location: 'Remote - Canada',
    description:
      'We are looking for a Machine Learning Engineer to join our data platform team. You will own ingestion pipelines end to end.\n\nWe are a hybrid team with over 1,500 employees across North America.',
  },
  {
    label: 'Hybrid job',
    note: 'The location field says remote. The description overrules it.',
    location: 'Remote',
    description:
      'This is a hybrid role. You will be expected in the Toronto office 3 days per week in office, with the remainder worked from home.',
  },
  {
    label: 'US only',
    note: 'The location field says remote. The description limits it to people living in the US.',
    location: 'Remote',
    description: 'Fully remote within the United States. Must reside in the United States.',
  },
  {
    label: 'With "us"',
    note: 'Lowercase "us" means the team, not the country, so the app matches capital letters.',
    location: 'Remote',
    description: 'Remote - come build great things with us. Open to applicants across Canada.',
  },
  {
    label: 'Canada or US',
    note: 'Naming the US is fine as long as Canada is named too.',
    location: 'Remote - Canada or US',
    description: 'Work from anywhere in Canada or the United States.',
  },
  {
    label: 'Hybrid in Calgary',
    note: 'Not remote, but still worth reading: I live in Calgary, so the app files it as a Calgary job.',
    location: 'Calgary, AB - Hybrid',
    description: 'Hybrid role, 2 days per week in the office in downtown Calgary.',
  },
];
