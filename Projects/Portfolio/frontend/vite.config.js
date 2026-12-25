import { readFileSync } from 'node:fs';
import { defineConfig } from 'vite';
import { renderHead, renderPage } from './src/sections/render.js';

const path = (p) => new URL(p, import.meta.url);

// Two pages, two hostnames. worker.js maps projects.vihangshah.ca to
// projects.html; the Vite dev server just serves both files.
const LIVE = { home: 'https://home.vihangshah.ca/', projects: 'https://projects.vihangshah.ca/' };
const DEV = { home: '/', projects: '/projects.html' };

// Site copy lives in the backend's data directory and is written into the HTML
// here, at build time. No server, no loading state, and the page reads fine
// before (or without) any script. In dev it is re-read on every page load.
const prerender = {
  name: 'prerender',
  transformIndexHtml: {
    order: 'pre',
    handler(html, { server }) {
      const [, page] = html.match(/data-page="(\w+)"/);
      const data = Object.fromEntries(
        ['profile', 'projects', 'experience', 'skills', 'education'].map((name) => [
          name,
          JSON.parse(readFileSync(path(`../backend/app/data/${name}.json`), 'utf8')),
        ])
      );
      return html
        .replace('<!--head-->', renderHead)
        .replace('<!--page-->', () => renderPage(page, data, server ? DEV : LIVE));
    },
  },
};

export default defineConfig({
  plugins: [prerender],
  server: { port: 5173 },
  build: {
    target: 'es2022',
    rolldownOptions: { input: ['index.html', 'projects.html', '404.html'] },
  },
});
