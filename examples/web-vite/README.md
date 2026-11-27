# midimap in a Vite app

A Vite app with `@littlevoid/midimap`: lil-gui params mapped to an XL3, the panel beside the scene.

- `vite.config.ts`: the Vite plugin `midimap()`.
- `src/main.ts`: lil-gui adapter, panel, one binding (`size` on knob `k1`).
- API, browsers, plugin: [web/README.md](../../web/README.md).

## Run

In the repo, a workspace of the root `package.json`: `@littlevoid/midimap` resolves to `web/`.

```sh
npm ci                          # in the repo root
npm run library -w web          # the package in web/dist/ (needs uv)
npm run dev -w examples/web-vite    # http://localhost:5173; /?fake without a device
npm run build -w examples/web-vite  # tsc, then dist/ with dist/midimap/
```

- Outside the repo, before the package is on npm: in `web/`, `npm pack`; in a copy of this folder, `npm install <path>/littlevoid-midimap-<version>.tgz`.
- Do not commit `node_modules` or a lock file that names a local tarball.
- `?fake`: `FakeXl3` of `@littlevoid/midimap/testing` instead of Web MIDI.
