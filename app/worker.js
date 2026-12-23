// worker.js: converts a model file (.io, .ldr, .mpd, .lxf) in the browser, for the static copy of the site (GitHub Pages),
// which has no server.
// It runs app/convert.py in Pyodide (Python compiled to WebAssembly) through app/browser.py, with the part library
// from the site's library/ folder (app/site.py makes it), and keeps the model.json in IndexedDB, where the viewer finds it.
// A module worker: new Worker('app/worker.js', {type: 'module'}).
//   in:  {file: ArrayBuffer, name, keep: [ids of recent uploads]}
//   out: {id, title, pieces, steps, warnings}, the server's answer to POST api/convert, or {error}
const PYODIDE = 'https://cdn.jsdelivr.net/pyodide/v314.0.8/full/';
const HERE = new URL('./', location.href).href, LIB = new URL('../library/', location.href).href;
const RECENT = 8;                   // models kept, as many as the home page lists
const get = async (u, how = 'text') => { const r = await fetch(u); if (!r.ok) throw Error(`${r.status} ${u}`); return r[how]() };
const say = (code, msg) => Object.assign(Error(msg), { code });
const url = k => LIB + k.split('/').map(encodeURIComponent).join('/') + '.gz';

const ready = (async () => {
  const keys = await get(LIB + 'index.json', 'json').catch(() => { throw say('nolib', "Uploading isn't available on this site yet.") });
  let py;
  try {
    const { loadPyodide } = await import(PYODIDE + 'pyodide.mjs');
    py = await loadPyodide({ indexURL: PYODIDE });
    await py.loadPackage('numpy', { messageCallback: () => {} });
  } catch (e) { console.error(e); throw say('net', 'The converter could not load. Check your connection and try again.') }
  const FS = py.FS, put = (path, bytes) => { FS.mkdirTree(path.slice(0, path.lastIndexOf('/'))); FS.writeFile(path, new Uint8Array(bytes)) };
  const files = ['convert.py', 'lxf.py', 'browser.py', 'colors.json', 'library_fixes.json'];      // ldraw.xml comes when an .lxf does
  const [ldconfig, ...app] = await Promise.all([get(LIB + 'LDConfig.ldr', 'arrayBuffer'), ...files.map(f => get(HERE + f, 'arrayBuffer'))]);
  put('/ldraw/LDConfig.ldr', ldconfig); files.forEach((f, i) => put('/app/' + f, app[i]));
  // the library files a model needs: many at a time before converting, and one at a time if convert.py asks for another
  const fetchMany = async list => {
    const ks = list ? list.split('\n') : []; let i = 0;
    const next = async () => { while (i < ks.length) { const k = ks[i++]; put('/lib/' + k, await get(url(k), 'arrayBuffer')) } };
    await Promise.all(Array.from({ length: Math.min(48, ks.length) }, next));
  };
  const fetchNow = k => {
    const x = new XMLHttpRequest(); x.open('GET', url(k), false); x.responseType = 'arraybuffer'; x.send();
    if (x.status !== 200) throw Error(`${x.status} ${url(k)}`);
    put('/lib/' + k, x.response);
  };
  const fetchApp = async name => put('/app/' + name, await get(HERE + name, 'arrayBuffer'));
  py.runPython("import sys; sys.path.insert(0, '/app')");
  const browser = py.pyimport('browser');
  browser.setup(keys.join('\n'), fetchNow);
  return { browser, fetchMany, fetchApp };
})();
ready.catch(() => {});              // reported when a file comes in

const db = () => new Promise((ok, no) => {
  const r = indexedDB.open('brick-viewer', 1);
  r.onupgradeneeded = () => r.result.createObjectStore('models');
  r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error);
});
// keep the new model, and drop those no longer in the recent list
const store = async (id, json, keep) => {
  const d = await db(), t = d.transaction('models', 'readwrite'), s = t.objectStore('models');
  const ids = new Set([id, ...keep.filter(k => k !== id)].slice(0, RECENT));
  s.put(json, id);
  s.getAllKeys().onsuccess = e => { for (const k of e.target.result) if (!ids.has(k)) s.delete(k) };
  await new Promise((ok, no) => { t.oncomplete = ok; t.onerror = t.onabort = () => no(t.error) });
  d.close();
};

onmessage = async ({ data: { file, name, keep = [] } }) => {
  try {
    const { browser, fetchMany, fetchApp } = await ready;
    const hash = new Uint8Array(await crypto.subtle.digest('SHA-256', file));
    const id = [...hash.slice(0, 8)].map(b => b.toString(16).padStart(2, '0')).join('');        // the server's id for the same file
    const title = String(name).split('/').pop().replace(/\.(io|ldr|mpd|lxf)$/i, '').trim().slice(0, 80) || 'Model';
    const r = await browser.convert_file(new Uint8Array(file), title, id, fetchMany, fetchApp);
    if (r.error) return postMessage({ error: r.error });
    await store(id, r.json, keep).catch(e => { console.error(e); throw say('store', 'This browser could not keep the model. Free some space and try again.') });
    postMessage({ id, title: r.title, pieces: r.pieces, steps: r.steps, warnings: [...r.warnings] });
  } catch (e) {
    if (!e.code) console.error(e);
    postMessage({ error: e.code ? e.message : 'Something went wrong reading this file.' });
  }
};
