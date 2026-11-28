# Release

How a version of midimap reaches its users: the wheel and sdist on PyPI (`midimap`), the tarball on npm (`@littlevoid/midimap`), and all of them plus `midimap.tox` on a GitHub release.

- Workflow: `.github/workflows/release.yml`; on a tag `v*`, or by hand (Actions, `release`, Run workflow).
- Nothing reaches a registry without the approval of environment `npm` or `pypi`.
- Releases start as drafts; the owner publishes the draft.

```mermaid
flowchart TD
  bump[Bump version] --> tox[Export tox]
  tox --> tag[Push tag]
  tag --> build[Build, draft]
  build --> approve[Approve publish]
  approve --> registries[npm, PyPI]
  registries --> publish[Publish draft]
```

## Steps

1. Version: `VERSION` in `src/midimap/version.py`.
2. In `web/`: `npm version <version> --no-git-tag-version` (`web/package.json`, root `package-lock.json`); `python tools/version.py` passes.
3. `CHANGELOG.md`: heading `## <version> (unreleased)` becomes `## <version> (<date>)`.
4. Screenshots: in `web/`, `npm run screenshots`; review the changed images in `docs/screenshots` and `docs/screenshots/devices`, commit them in step 6.
5. TouchDesigner: save the toxes from a default state ([saving the toxes](saving-toxes.md)); `python tools/toxcheck.py` reports them clean.
6. Commit (`chore: release v<version>`), push; wait for workflow `midimap` to pass.
7. Export from a clean working tree at the release commit: pulse `Exporttox` ([export](export.md)); `Build` is the commit, with `+dirty` otherwise.
8. `python tools/toxcheck.py src/midimap/dist/midimap.tox`: one line only, `Build is <commit>, expected source`.
9. `git tag v<version>`, `git push origin v<version>`: starts `release`.
10. Job `release` makes the draft `v<version>` with wheel, sdist and tarball; it warns while `midimap.tox` is missing.
11. Attach `src/midimap/dist/midimap.tox` to the draft (web page, or `gh release upload v<version> <path>`).
12. Approve the job `npm` (Actions, the run, Review deployments); `pypi` too once PyPI is set up.
13. Check the registries, then publish the draft release.

- A bump outside the example's range (`^0.1.0`): set `@littlevoid/midimap` in `examples/web-vite/package.json` first.
- PyPI waits for the approval of the Little Void organisation on PyPI: leave `pypi` unapproved until then.
- The GitHub release and npm go first; `npm` and `pypi` are separate jobs and do not wait for each other.
- A waiting job fails after 30 days; re-run `pypi` of that run while its artifacts exist (90 days by default).
- A draft made by hand before step 9 keeps its `midimap.tox`; the workflow adds the built files to it.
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

## release-it (open)

`release-it` in `web/` could do steps 1 to 3, 6 and 9 in one command; not installed. Proposed `web/.release-it.json`:

```json
{
  "git": { "commitMessage": "chore: release v${version}", "tagName": "v${version}", "requireCleanWorkingDir": true },
  "npm": { "publish": false },
  "github": { "release": false },
  "hooks": {
    "before:init": ["python ../tools/version.py", "python ../tools/toxcheck.py"],
    "after:bump": "python ../tools/bump.py ${version}"
  }
}
```

- `npm.publish`, `github.release` off: the workflow publishes and drafts.
- `tools/bump.py` does not exist yet: it would write `VERSION` and the changelog heading.
- Steps 5, 7, 8 stay manual: they need TouchDesigner. Step 4 needs a review of the images. The export follows the release commit, so after release-it.
