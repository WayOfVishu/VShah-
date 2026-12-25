/** Hostname routing for the static build. Two real sites, everything else
 *  redirects to home. */

const HOME = 'home.vihangshah.ca';
const PROJECTS = 'projects.vihangshah.ca';

// 302, not 301: browsers cache a 301 indefinitely, so moving home to another
// name later would trap past visitors in a redirect loop.
const go = (url) => Response.redirect(url, 302);

export default {
  fetch(request, env) {
    const url = new URL(request.url);
    const isProjectsPath = /^\/projects(\.html)?\/?$/.test(url.pathname);

    if (url.hostname === PROJECTS) {
      if (isProjectsPath) return go(`https://${PROJECTS}/${url.search}`);
      if (url.pathname === '/') {
        url.pathname = '/projects';
        return env.ASSETS.fetch(new Request(url, request));
      }
      return env.ASSETS.fetch(request);
    }

    if (isProjectsPath) return go(`https://${PROJECTS}/${url.search}`);
    if (url.hostname !== HOME) return go(`https://${HOME}${url.pathname}${url.search}`);
    return env.ASSETS.fetch(request);
  },
};
