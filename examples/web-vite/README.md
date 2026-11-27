# midimap in a Vite app

A Vite app with `@littlevoid/midimap`: lil-gui params mapped to an XL3, the panel beside the scene.

- `vite.config.ts`: the Vite plugin `midimap()`.
- `src/main.ts`: lil-gui adapter, panel, one binding (`size` on knob `k1`).
- API, browsers, plugin: [web/README.md](../../web/README.md).

## Run

```sh
npm install
npm run dev        # http://localhost:5173; /?fake without a device
npm run build      # tsc, then dist/ with dist/midimap/
```

- Before the package is on npm: in `web/`, `npm pack`; then in a copy of this folder outside the repo, `npm install <path>/littlevoid-midimap-<version>.tgz`.
- Do not commit `node_modules` or a lock file that names a local tarball.
- `?fake`: `FakeXl3` of `@littlevoid/midimap/testing` instead of Web MIDI.
