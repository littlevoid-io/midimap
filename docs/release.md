# Release

How a version of midimap reaches its users: the wheel and sdist on PyPI (`midimap`), the tarball on npm (`@littlevoid/midimap`), and all of them plus `midimap.tox` on a GitHub release.

- Workflow: `.github/workflows/release.yml`; on a tag `v*`, or by hand (Actions, `release`, Run workflow).
- Nothing reaches a registry without the approval of environment `npm` or `pypi`.
- Releases start as drafts; the owner publishes the draft.

```mermaid
flowchart TD
  save[Save toxes] --> bump[Bump, commit, tag]
  bump --> tox[Export tox]
  tox --> tag[Draft, push tag]
  tag --> build[Build, draft]
  build --> approve[Approve publish]
  approve --> registries[npm, PyPI]
  registries --> publish[Publish draft]
```

## Steps

1. TouchDesigner: save the toxes from a default state ([saving the toxes](saving-toxes.md)); commit them.
2. `npm run release` at the repo root, on `main` with a clean tree; choose the version at the prompt.
3. Approve the job `npm` (Actions, the run, Review deployments); `pypi` too once PyPI is set up.
4. Check the registries, then publish the draft release.

`npm run release` (release-it, `.release-it.js`) does, in order:

| Stage | Does |
|---|---|
| Checks | `tools/version.py`, `tools/toxcheck.py`, ruff, pytest, vitest, `npm run fresh`, `npm run screenshots` |
| Bump | `web/package.json`, `package-lock.json` (bumper); `version.py` and the `CHANGELOG.md` heading (`tools/bump.py`) |
| Commit, tag | `chore: release v<version>`, tag `v<version>`; nothing pushed yet |
| Export | `tools/exporttox.py`: TouchDesigner opens `dev/release.toe`, exports `src/midimap/dist/midimap.tox`, quits |
| Draft | `gh release create v<version> --draft` with `midimap.tox` |
| Push | Branch and tag: starts workflow `release`, which adds wheel, sdist and tarball to the draft |

- Screenshots that changed leave the tree dirty: release-it stops; review and commit the images, run again.
- `npm run release -- --dry-run` shows the steps without changes; `-- --no-increment` releases the version as it is.
- The export fails unless `Build` of the exported tox is the release commit: no `+dirty`, no key, no absolute path.
- Export failed after the commit: fix, then `npm run export`, and run the `gh release create` and `git push` lines of `.release-it.js` by hand.
- `tools/exporttox.py` needs TouchDesigner on this machine (`TOUCHDESIGNER`: its executable; default: the install changed last); a window opens for about 10 s.
- `dev/release.toe` holds one Execute DAT on `dev/release.py`; opened by hand it does nothing. It was built with `toeexpand` and `toecollapse`; change it in TouchDesigner.
- The exported tox loads with `Active` and `Panelactive` set off in the frame of the load: no port opens.
- Needs `gh auth login` and `uv`.
- A bump outside the example's range (`^0.1.0`): set `@littlevoid/midimap` in `examples/web-vite/package.json` first.
- PyPI waits for the approval of the Little Void organisation on PyPI: leave `pypi` unapproved until then.
- The GitHub release and npm go first; `npm` and `pypi` are separate jobs and do not wait for each other.
- A waiting job fails after 30 days; re-run `pypi` of that run while its artifacts exist (90 days by default).
- The draft of `npm run release` keeps its `midimap.tox`; the workflow adds the built files to it.
- A published release is never changed: the workflow fails for its tag.
- Run by hand on a branch: build, checks and draft, no publishing. Run on a tag: all jobs.
- A failed publish job: re-run it from the run page; the draft and the artifacts stay.

## Workflow

| Job | Does | Needs |
|---|---|---|
| `build` | `tools/version.py`, `tools/tag.py` (tag equals `v<version>`), `uv build`, `tools/distcheck.py`, `npm pack`, publint, attw | - |
| `release` | Draft release with the built files; warning without `midimap.tox` | `contents: write` |
| `npm` | `npm publish <tarball>`: public, provenance (`publishConfig`) | Environment `npm`, `id-token: write` |
| `pypi` | `pypa/gh-action-pypi-publish`: wheel, sdist, attestations | Environment `pypi`, `id-token: write` |
| `screenshots` | `npm run screenshots` on Linux; artifact `screenshots`, not on the release; gates nothing | - |

- The tox is not built in CI: TouchDesigner exports it.
- CI compares screenshots by name only (`--check`): Chromium rasterises text on Linux unlike on Windows or macOS.
- Images: the shots of `shots.ts`, `hosts.png`, and one layout per device folder (`layouts.ts`, `devices/<id>.png`).
- Same machine, same Chromium: two runs write identical bytes.
- Package checks also run in workflow `midimap`; locally in `web/`: `npm run publint`, `npm run attw`.
- attw runs with profile `esm-only`: the package is ESM only, no CommonJS or `node10` resolution.
- Python: `uv build`, then `python tools/distcheck.py`: no tox in the wheel or sdist, device folders and panel pages in the wheel.
- PyPI readme: `README.md`, relative links and images made absolute at tag `v<version>` (`hatch-fancy-pypi-readme`).
- Check it locally: `uv build`, then `uvx twine check --strict dist/*`.

## One-time setup

The owner, once, before the first release:

- Make the repo public: npm provenance and the README links need a public repo.
- GitHub, Settings, Environments: `npm` and `pypi`, each with required reviewers; deployment tags `v*` only.
- PyPI, after the organisation is approved, its Publishing page: a pending publisher, project `midimap`, owner `littlevoid-io`, repo `midimap`, workflow `release.yml`, environment `pypi`.
- A pending publisher reserves no name until the first upload.
- npm: the trusted publisher sits in the settings of an existing package; there is no pending publisher.
- First npm version: by hand from `web/`, `npm login`, then `npm publish --provenance=false` (provenance needs CI).
- Its release run: reject the `npm` job; npm refuses a version twice.
- Then npm, package settings, Trusted Publisher: GitHub Actions, `littlevoid-io`, `midimap`, `release.yml`, environment `npm`, allow `npm publish`.
- Then npm, package settings: require 2FA and disallow tokens.
