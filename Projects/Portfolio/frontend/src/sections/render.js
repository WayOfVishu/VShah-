/** Every page's markup, built from the content JSON.
 *
 *  This runs at BUILD time (see the prerender plugin in vite.config.js), so
 *  the HTML that ships already holds all the copy. Nothing here touches the
 *  DOM; main.js wires up the few things that respond to a visitor. */

import { esc, fmtMonth } from '../lib/dom.js';
import { checkerHtml } from '../demos/checker.js';

const REPO = 'https://github.com/WayOfVishu/VShah-';

/* -------------------------------------------------------------------- head */

/** Shared by all three pages. The script runs before first paint, so a saved
 *  theme never flashes the other one. See lib/theme.js for the rest.
 *  public/_headers allows it by hash: `npm test` prints the new one if it changes. */
export const renderHead = () => `<meta name="color-scheme" content="light dark" />
    <meta name="theme-color" content="#f1f5f6" media="(prefers-color-scheme: light)" />
    <meta name="theme-color" content="#0c1822" media="(prefers-color-scheme: dark)" />
    <script>document.documentElement.dataset.theme = (document.cookie.match(/(?:^|; )theme=(light|dark)/) || [, 'system'])[1];</script>
    <link rel="icon" href="/favicon.svg" type="image/svg+xml" />
    <link rel="preload" href="/src/fonts/archivo.woff2" as="font" type="font/woff2" crossorigin />
    <link rel="stylesheet" href="/src/styles/main.css" />`;

/* ------------------------------------------------------------------ chrome */

const themePicker = `
  <label class="theme" title="Colour theme">
    <span>Colour theme</span>
    <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M12 3.5a8.5 8.5 0 0 1 0 17z"/></svg>
    <select id="theme" autocomplete="off">
      <option value="system">System</option>
      <option value="light">Light</option>
      <option value="dark">Dark</option>
    </select>
  </label>`;

function nav(profile, page, site) {
  const home = page === 'home' ? '' : site.home;
  const links = [
    [`${home}#experience`, 'Experience'],
    [page === 'projects' ? '#main' : `${home}#projects`, 'Projects', page === 'projects'],
    [`${home}#skills`, 'Skills'],
    [`${home}#about`, 'About'],
    ['#contact', 'Contact'],
  ];

  return `
    <a class="skip-link" href="#main">Skip to content</a>
    <header class="nav">
      <div class="shell">
        <a class="nav-brand" href="${page === 'home' ? '#main' : site.home}">${esc(profile.name)}</a>
        <nav id="menu" popover aria-label="Main">
          ${links
            .map(([href, label, here]) => `<a href="${href}"${here ? ' aria-current="page"' : ''}>${label}</a>`)
            .join('')}
          ${themePicker}
        </nav>
        <a class="nav-email" href="mailto:${esc(profile.email)}">Email</a>
        <button class="nav-toggle" type="button" popovertarget="menu">Menu</button>
      </div>
    </header>`;
}

/** Hidden until main.js knows the browser can copy. */
const copyButton = (email, cls) => `
  <button class="${cls}" type="button" data-copy="${esc(email)}" hidden>Copy address</button>
  <span class="visually-hidden" role="status"></span>`;

const socialLinks = (profile) =>
  profile.links
    .filter((l) => l.icon !== 'mail')
    .map((l) => `<li><a href="${esc(l.url)}">${esc(l.label)}</a></li>`)
    .join('');

function contact(profile) {
  const { seeking } = profile;
  return `
    <footer class="contact" id="contact">
      <div class="shell">
        <h2>Hiring? Let's talk.</h2>
        <p>
          I'm looking for ${seeking.slice(0, -1).map(esc).join(', ')}, or ${esc(seeking.at(-1))} roles.
          Email is the fastest way to reach me.
        </p>
        <div class="contact-main">
          <a class="contact-email" href="mailto:${esc(profile.email)}">${esc(profile.email)}</a>
          ${copyButton(profile.email, 'copy')}
        </div>
        <ul class="contact-links">
          ${socialLinks(profile)}
          <li><a href="${REPO}/tree/main/Projects/Portfolio">Source for this site</a></li>
        </ul>
        <p class="site-note">
          This site uses Cloudflare Web Analytics, which records the page, its load
          time, and your browser, and sets no cookies. If you pick a colour theme,
          one cookie remembers it.
        </p>
      </div>
    </footer>`;
}

const chips = (stack) => `<ul class="chips" aria-label="Built with">${stack.map((s) => `<li>${esc(s)}</li>`).join('')}</ul>`;

/** Label column on the left, content on the right. Every list on the site
 *  uses it, so the left edge of the content never moves. */
const row = (label, body, attrs = '') => `
  <article class="row" ${attrs}>
    <div class="row-label">${label}</div>
    <div class="row-body">${body}</div>
  </article>`;

/* -------------------------------------------------------------------- home */

function hero(profile, site) {
  return `
    <section class="hero">
      <canvas id="field" aria-hidden="true"></canvas>
      <div class="shell">
        <div class="hero-intro">
          <h1>${esc(profile.name)}</h1>
          <p class="hero-role">${esc(profile.title)}</p>
          <p class="hero-meta"><a href="#education">${esc(profile.subtitle)}</a>.</p>
          <dl class="hero-proof">
            ${profile.proof.map((p) => `<div><dt><a href="#${esc(p.at)}">${esc(p.org)}</a></dt><dd><mark>${esc(p.outcome)}</mark> ${esc(p.how)}</dd></div>`).join('')}
          </dl>
          <div class="actions">
            <a class="btn btn-primary" href="mailto:${esc(profile.email)}">Email ${esc(profile.email)}</a>
            <a class="btn" href="${site.projects}">See my projects</a>
          </div>
          <ul class="hero-links">
            ${socialLinks(profile)}
            <li>${copyButton(profile.email, 'link-button')}</li>
          </ul>
        </div>
        <section class="hero-demo" aria-labelledby="hero-demo-title">
          <h2 id="hero-demo-title">Is this job really remote?</h2>
          <p>
            This is code from my job-search app. It checks whether I could do a
            job remotely from Canada, and marks the words that decided it.
          </p>
          ${checkerHtml()}
          <a class="text-link" href="${site.projects}#demo">Try it on your own posting</a>
        </section>
      </div>
    </section>`;
}

/** One square per posting the classifier was measured on. */
function corpusChart({ total, remote, hybrid, usOnly }) {
  const COLS = 21;
  const caught = hybrid + usOnly;
  const cells = (from, count) =>
    Array.from({ length: count }, (_, i) => `M${((from + i) % COLS) * 10} ${Math.floor((from + i) / COLS) * 10}h8v8h-8z`).join('');
  const groups = [
    ['remote', remote, 'said remote, and can be done from Canada'],
    ['caught', caught, `said remote, but cannot: ${hybrid} hybrid, ${usOnly} US only`],
    ['rest', total - remote - caught, 'never said remote'],
  ];
  let at = 0;
  return `
    <figure class="corpus">
      <figcaption>Checked on ${total} real job postings</figcaption>
      <svg viewBox="0 0 208 ${Math.ceil(total / COLS) * 10 - 2}" aria-hidden="true">
        ${groups
          .map(([key, count, label]) => {
            const path = `<path class="${key}" d="${cells(at, count)}"><title>${count} ${label}</title></path>`;
            at += count;
            return path;
          })
          .join('')}
      </svg>
      <ul>${groups.map(([key, count, label]) => `<li class="${key}"><strong>${count}</strong> ${label}</li>`).join('')}</ul>
      <p class="muted">Each square is one posting. They come from six Canadian employers.</p>
    </figure>`;
}

const status = (p) => `<p class="status" data-status="${esc(p.status)}">${esc(p.statusLabel)}</p>`;

/** Planned work has nothing to show yet, so it is only on the projects page. */
function projectsPreview(projects, site) {
  const [first, ...rest] = projects.filter((p) => p.status !== 'planned');
  return `
  <section class="section shell" id="projects">
    <h2>Projects</h2>
    <div class="feature">
      <div>
        <h3>${esc(first.name)}</h3>
        ${status(first)}
        <p class="row-lead">${esc(first.tagline)}</p>
        <p>${esc(first.caseStudy.problem)}</p>
        <p>
          <strong>The obvious rule threw out 37 real remote jobs.</strong> It rejected
          every posting containing the word “hybrid”, even where that described
          the company and not the job. Mine reads what the word refers to.
        </p>
        ${chips(first.stack)}
        <a class="text-link" href="${site.projects}#${esc(first.slug)}">Read about the ${esc(first.name)}</a>
      </div>
      ${corpusChart(first.corpus)}
    </div>
    <ul class="project-list">
      ${rest
        .map(
          (p) => `
        <li>
          <h3><a href="${site.projects}#${esc(p.slug)}">${esc(p.name)}</a></h3>
          <p>${esc(p.tagline)}</p>
          ${status(p)}
        </li>`
        )
        .join('')}
    </ul>
    <a class="text-link" href="${site.projects}">See all projects, including what is next</a>
  </section>`;
}

/** The outcome each highlight is judged on, marked like the classifier marks
 *  its evidence. */
function markOutcome({ text, mark }) {
  const safe = esc(text);
  return mark ? safe.replace(esc(mark), (m) => `<mark>${m}</mark>`) : safe;
}

const experience = (roles) => `
  <section class="section shell" id="experience">
    <h2>Experience</h2>
    ${roles
      .map((r) =>
        row(
          `<h3>${esc(r.role)}</h3>
           <p>${esc(r.org)}</p>
           <p class="muted">${fmtMonth(r.start)} – ${fmtMonth(r.end)}</p>`,
          `<p class="row-lead">${esc(r.blurb)}</p>
           ${r.note ? `<p>${esc(r.note)}</p>` : ''}
           <ul class="points">
             ${r.highlights.map((h) => `<li><strong>${esc(h.tag)}.</strong> ${markOutcome(h)}</li>`).join('')}
           </ul>
           ${chips(r.stack)}`,
          `id="${esc(r.id)}"`
        )
      )
      .join('')}
    <p class="section-note">
      This work belongs to my employers. I describe it at résumé level and share
      no source code or client data.
    </p>
  </section>`;

/** `used` points at the role or project on this page that proves the group. */
const skillsSection = (groups) => `
  <section class="section shell" id="skills">
    <h2>Skills</h2>
    ${groups
      .map((g) =>
        row(
          `<h3>${esc(g.group)}</h3>`,
          `<p class="row-lead">${g.items.map(esc).join(', ')}</p>
           <p class="muted">
             Used in: ${g.used.map((u) => `<a href="#${esc(u.at)}">${esc(u.label)}</a>`).join(', ')}.
             Also familiar with: ${g.also.map(esc).join(', ')}.
           </p>`
        )
      )
      .join('')}
  </section>`;

const aboutSection = (profile) => `
  <section class="section shell" id="about">
    <h2>About me</h2>
    <div class="about">
      <div class="about-text">${[profile.summary, ...profile.about].map((p) => `<p>${esc(p)}</p>`).join('')}</div>
      <dl>
        <div><dt>Based in</dt><dd>${esc(profile.location)}</dd></div>
        <div><dt>Looking for</dt><dd>${profile.seeking.map(esc).join('<br>')}</dd></div>
        <div hidden><dt>Can start</dt><dd id="earliest"></dd></div>
        <div><dt>Can work</dt><dd>${esc(profile.availability.where)}. ${esc(profile.availability.eligibility)}.</dd></div>
        <div><dt>Find me on</dt><dd>${profile.links
          .filter((l) => l.icon !== 'mail')
          .map((l) => `<a href="${esc(l.url)}">${esc(l.label)}</a>`)
          .join('<br>')}</dd></div>
      </dl>
    </div>
  </section>`;

const educationSection = ({ education, notable }) => `
  <section class="section shell" id="education">
    <h2>Education</h2>
    ${education
      .map((e) =>
        row(
          `<h3>${esc(e.credential)}</h3>
           <p class="muted">${fmtMonth(e.end)}</p>`,
          `<p class="row-lead">${esc(e.school)}, ${esc(e.location)}</p>
           <ul class="points">${e.notes.map((n) => `<li>${esc(n)}</li>`).join('')}</ul>`
        )
      )
      .join('')}
    ${notable
      .map((n) =>
        row(
          `<h3>${esc(n.title)}</h3>`,
          `<p class="row-lead">${esc(n.detail)}</p>
           <a class="text-link" href="${esc(n.url)}">${esc(n.linkLabel)}</a>`
        )
      )
      .join('')}
  </section>`;

/* ---------------------------------------------------------------- projects */

const bullets = (items) => `<ul class="points">${items.map((r) => `<li>${esc(r)}</li>`).join('')}</ul>`;

function caseStudy({ caseStudy: cs, corpus }) {
  return `
    <details class="case">
      <summary>Read the case study</summary>
      <div class="case-body">
        <h3>The problem</h3>
        <p>${esc(cs.problem)}</p>
        <h3>Approach</h3>
        ${cs.approach.map((s) => `<h4>${esc(s.head)}</h4><p>${esc(s.body)}</p>`).join('')}
        ${
          cs.deepDive
            ? `<h3>${esc(cs.deepDive.head)}</h3>
               <p>${esc(cs.deepDive.body)}</p>
               <p><strong>${esc(cs.deepDive.result)}</strong></p>
               ${corpus ? corpusChart(corpus) : ''}`
            : ''
        }
        <h3>${cs.results.some((r) => r.startsWith('Being written')) ? 'Where it stands' : 'Result'}</h3>
        ${bullets(cs.results)}
        <h3>What it taught me</h3>
        ${bullets(cs.learned)}
      </div>
    </details>`;
}

const demo = () => `
  <section class="demo" id="demo" aria-labelledby="demo-title">
    <h3 id="demo-title">Try it: is this job really remote?</h3>
    <p>
      Pick a sample or paste a real posting. The app's own classifier runs in
      your browser, and nothing you paste leaves this page. It matches known
      phrases, so unusual wording can still fool it.
    </p>
    ${checkerHtml({ editable: true })}
  </section>`;

function project(p) {
  const built = p.caseStudy.approach.length > 0;
  return row(
    `<h2>${esc(p.name)}</h2>
     ${status(p)}
     ${p.links.map((l) => `<a class="text-link" href="${esc(l.url)}">${esc(l.label)}<span class="visually-hidden"> for ${esc(p.name)}</span></a>`).join('')}`,
    `<p class="row-lead">${esc(p.tagline)}</p>
     <p>${esc(p.summary)}</p>
     ${built ? '' : `<p><strong>The hard part.</strong> ${esc(p.caseStudy.problem)}</p>`}
     ${
       p.metrics.length
         ? `<dl class="metrics">${p.metrics.map((m) => `<div><dt>${esc(m.label)}</dt><dd>${esc(m.display)}</dd></div>`).join('')}</dl>`
         : ''
     }
     ${
       p.mockup
         ? `<figure class="mockup"><pre>${esc(p.mockup.lines.join('\n'))}</pre><figcaption>${esc(p.mockup.caption)}</figcaption></figure>`
         : ''
     }
     ${chips(p.stack)}
     ${built ? caseStudy(p) : ''}`,
    `id="${esc(p.slug)}"`
  ) + (p.demo ? demo() : '');
}

const projectsPage = (projects) => `
  <section class="section shell">
    <h1>Projects</h1>
    <p class="lede">
      One finished and in use, one in progress, two planned.
      The source for all of them is public.
    </p>
    ${projects.map(project).join('')}
  </section>`;

/* --------------------------------------------------------------- 404 + all */

const notFound = (site) => `
  <section class="section shell">
    <h1>There is no page here</h1>
    <p class="lede">The address may be mistyped, or the page may have moved.</p>
    <div class="actions">
      <a class="btn btn-primary" href="${site.home}">Go to the home page</a>
      <a class="btn" href="${site.projects}">See my projects</a>
    </div>
  </section>`;

export function renderPage(page, data, site) {
  const projects = [...data.projects].sort((a, b) => a.order - b.order);
  const main = {
    home: () =>
      hero(data.profile, site) +
      experience(data.experience) +
      projectsPreview(projects, site) +
      skillsSection(data.skills) +
      aboutSection(data.profile) +
      educationSection(data.education),
    projects: () => projectsPage(projects),
    404: () => notFound(site),
  }[page]();

  return `${nav(data.profile, page, site)}<main id="main" tabindex="-1">${main}</main>${contact(data.profile)}`;
}
