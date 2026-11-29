# Release

One command, `npm run release`, checks the repo, bumps the version, exports the tox from TouchDesigner and opens a draft GitHub release. Pushing the tag then starts a workflow that builds the wheel and the npm tarball; nothing reaches npm or PyPI until someone approves it.

See also: the steps ([README](../../README.md#release)), saving the toxes ([agents/saving-toxes.md](../agents/saving-toxes.md)).

## Flow

1. Checks: versions agree, toxes are clean, lint, tests, generated files and screenshots are fresh.
2. Bump: `web/package.json`, `src/midimap/version.py`, the `CHANGELOG.md` heading.
3. Commit and tag `v<version>`, not pushed yet.
4. Export: TouchDesigner opens `dev/release.toe`, writes `src/midimap/dist/midimap.tox` and quits (about 10 s).
5. Draft release on GitHub with `midimap.tox`.
6. Push branch and tag: the workflow adds wheel, sdist and tarball to the draft.
7. Approve the environments `npm` and `pypi` to publish.

- Local stages: [.release-it.js](../../.release-it.js); workflow: [release.yml](../../.github/workflows/release.yml).
- `-- --dry-run` shows the steps without changes; `-- --no-increment` releases the version as it is.

## Where it breaks

- Changed screenshots leave the tree dirty and stop the release: review and commit the images, run again.
- The export passes only from the clean release commit: no `+dirty` build, no key, no absolute path.
- Export failed after the commit: fix it, `npm run export`, then run the `gh` and `git push` lines of `.release-it.js` by hand.
- TouchDesigner not found: set `TOUCHDESIGNER` to its path.
- A bump outside the example's range: set `@littlevoid/midimap` in `examples/web-vite/package.json` first.
- A failed publish job: re-run it from the run page. A published release is never changed.
- A publish job waiting for approval fails after 30 days.
- PyPI waits for the organisation's approval there: leave `pypi` unapproved until then.
- The `screenshots` job compares names only and gates nothing: Chromium draws text differently on Linux.
- PyPI readme: links are made absolute at the tag; check with `uv build`, `uvx twine check --strict dist/*`.

## One-time setup

By the owner, before the first release:

1. Make the repo public: npm provenance and the README links need it.
2. GitHub environments `npm` and `pypi`, each with required reviewers, deployment tags `v*` only.
3. PyPI: a pending trusted publisher for project `midimap` (workflow `release.yml`, environment `pypi`).
4. First npm version by hand from `web/`: `npm login`, `npm publish --provenance=false`; reject the `npm` job of that run.
5. npm: Trusted Publisher (GitHub Actions, `release.yml`, environment `npm`); then require 2FA and disallow tokens.

## Tox check

A tox is binary and easily carries state from the project it was saved in. [tools/toxcheck.py](../../tools/toxcheck.py) fails when one holds:

- a `Panelkey`, as a value or an expression (never printed),
- an absolute path,
- a `Version` other than `version.py`, or a `Build` other than `source`.

- It reads the tox with `toeexpand` of the local TouchDesigner, so it runs locally only; CI tests the checker itself.
- Not checked: `Inport`, `Outport`, `Panelport`, `Actionowners`, `Status`. Reset those by hand ([saving-toxes](../agents/saving-toxes.md)).

## Hook

- Opt in, per clone: `git config core.hooksPath tools/hooks`. The hooks run the tox check on staged toxes.
- They need `python` 3.11 or later on `PATH`.
- `core.hooksPath` replaces the hooks of `.git/hooks`. Merges on GitHub are not checked.
