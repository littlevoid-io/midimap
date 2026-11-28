// `npm run release`: checks, version prompt, bump, commit and tag, tox export, draft GitHub release with the tox, push.
// The pushed tag starts `.github/workflows/release.yml`, which adds the built files and publishes after approval.
// Steps and what stays manual: docs/development.md, Release.
const TOX = 'src/midimap/dist/midimap.tox';
const NOTES = 'Changes: [CHANGELOG.md](https://github.com/littlevoid-io/midimap/blob/v${version}/CHANGELOG.md)';

/** @type {import('release-it').Config} */
export default {
  plugins: {
    '@release-it/bumper': {
      in: 'web/package.json',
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
      // Changed images leave the tree dirty: release-it stops, review and commit them, run again.
      'npm run screenshots -w web',
    ],
    'after:bump': 'python tools/bump.py ${version}',
    'after:git:release': [
      'python tools/exporttox.py',
      `gh release create v\${version} ${TOX} --draft --title v\${version} --notes "${NOTES}"`,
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
