// `npm run release`: checks, version prompt, bump, commit and tag, tox export, draft GitHub release with the tox, push.
// The pushed tag starts `.github/workflows/release.yml`, which adds the built files and publishes after approval.
// Steps and what stays manual: docs/dev/release.md.
const TOX = 'src/midimap/dist/midimap.tox';
const NOTES = 'Changes: [CHANGELOG.md](https://github.com/littlevoid-io/midimap/blob/v${version}/CHANGELOG.md)';

/** @type {import('release-it').Config} */
export default {
  plugins: {
    '@release-it/bumper': {
      in: 'web/package.json',
      // One entry per file: the entries are written in parallel, so two on one file lose a write. The example's range
      // is written by `tools/bump.py`.
      out: ['web/package.json', { file: 'package-lock.json', path: 'packages.web.version' }],
    },
  },
  hooks: {
    'before:init': [
      'python tools/version.py',
      'python tools/toxcheck.py',
      'uv run ruff check',
      'uv run pytest -q',
      'npm test -w web',
      'npm run fresh -w web',
      // Every shot taken, its image named in `docs/screenshots`; written to the ignored `dist/`, as CI does: Chromium
      // rasterises text differently from run to run, so images taken into `docs/` would leave the tree dirty.
      'npm run screenshots -w web -- --check --out ../dist/screenshots',
    ],
    'after:bump': 'python tools/bump.py ${version}',
    // Not `after:git:release`: with `git.push` off the git plugin's release returns false and skips its after hooks.
    'after:release': [
      'python tools/exporttox.py',
      // `--target`: the tag is not pushed yet; a draft creates no tag, and the pushed one wins.
      `gh release create v\${version} ${TOX} --draft --target main --title v\${version} --notes "${NOTES}"`,
      'git push origin HEAD v${version}',
    ],
  },
  git: {
    requireBranch: 'main',
    commitMessage: 'chore: release v${version}',
    tagName: 'v${version}',
    push: false,
  },
  npm: false,
  github: { release: false },
};
