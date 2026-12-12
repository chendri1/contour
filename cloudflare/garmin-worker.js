// Cloudflare Worker: doorgeefluik tussen Contour (het sportdashboard) en de Garmin Connect Personal API.
// Garmin staat niet toe dat een website rechtstreeks met de API praat; deze Worker geeft
// de verzoeken door en zet de juiste CORS-headers. Hij bewaart en logt geen keys of tokens.
//
// Instelling (Settings > Variables): ALLOWED_ORIGINS = https://jouwnaam.github.io
// (meerdere adressen met komma's scheiden). Zonder die instelling werkt hij voor elke website.

const GARMIN = 'https://personal.connectapi.garmin.com';
const TOKEN_PATH = '/personalapitoken-service/personal-api/personal-api-key/token';
// Alleen deze onderdelen van de Garmin-API worden doorgegeven.
const ALLOWED_PATHS = ['/activitylist-service/', '/usersummary-service/', '/sleep-service/', '/hrv-service/', '/wellness-service/'];

export default {
  async fetch(request, env) {
    const origin = request.headers.get('Origin') || '';
    const allowed = String(env.ALLOWED_ORIGINS || '*').split(',').map((s) => s.trim().replace(/\/+$/, '')).filter(Boolean);
    const originOk = allowed.includes('*') || allowed.includes(origin);
    const cors = {
      'Access-Control-Allow-Origin': originOk ? (origin || '*') : 'null',
      'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
      'Access-Control-Allow-Headers': 'Authorization, Accept',
      'Access-Control-Max-Age': '86400',
      'Vary': 'Origin',
    };
    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors });
    if (!originOk) return new Response('Deze website mag dit doorgeefluik niet gebruiken.', { status: 403, headers: cors });

    const url = new URL(request.url);
    const auth = request.headers.get('Authorization') || '';
    let target, init;
    if (request.method === 'POST' && url.pathname === '/token') {
      target = GARMIN + TOKEN_PATH;
      init = { method: 'POST', headers: { Authorization: auth, Accept: '*/*' } };
    } else if (request.method === 'GET' && ALLOWED_PATHS.some((p) => url.pathname.startsWith(p)) && !url.pathname.includes('..')) {
      target = GARMIN + url.pathname + url.search;
      init = { method: 'GET', headers: { Authorization: auth, Accept: 'application/json' } };
    } else if (request.method === 'GET' && url.pathname === '/') {
      return new Response('Garmin-doorgeefluik voor Contour werkt.', { status: 200, headers: { ...cors, 'Content-Type': 'text/plain; charset=utf-8' } });
    } else {
      return new Response('Niet gevonden', { status: 404, headers: cors });
    }

    let res;
    try { res = await fetch(target, init); }
    catch (e) { return new Response('Garmin is niet bereikbaar', { status: 502, headers: cors }); }
    const headers = new Headers(cors);
    headers.set('Content-Type', res.headers.get('Content-Type') || 'application/json');
    headers.set('Cache-Control', 'no-store');
    return new Response(res.body, { status: res.status, headers });
  },
};
