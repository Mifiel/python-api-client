---
releasing_schema: 1
repo: Mifiel/python-api-client
default_branch: master
owners: ["@genaromadrid"]
packages:
  - id: api-client
    name: mifiel
    path: "."
    registry: pypi
    registry_url: https://pypi.org
    visibility: public
    version_files:
      - path: pyproject.toml
        const: "[tool.poetry] version"
      - path: mifiel/version.py
        const: __version__
    changelog:
      path: CHANGELOG.md
      format: keep-a-changelog
    tag:
      pattern: "v{version}"
      annotated: true
      signed: true
release_tool:
  name: release-please
  mode: pr-only
  commands:
    prepare: []
    verify:
      - ["python", "-m", "build"]
      - ["poetry", "run", "pytest"]
publish:
  mode: ci-trusted-publishing
  workflow: .github/workflows/publish.yml
  trigger: tag
  environment: release
secrets: []
bot:
  registry_credentials: none
---

# Releasing mifiel

Pip, Mifiel's release-preparer bot, runs the release-please CLI pinned to 17.11.2 and opens the bump PR. This repo has no release-please workflow or config, and no workflow creates tags.

## Steps

1. Squash-merge the bump PR.
2. On the merge commit, a maintainer runs:

```sh
git tag -s vX.Y.Z -m "mifiel X.Y.Z" && git push origin vX.Y.Z
```

3. Approve the `release` environment deployment.
4. Confirm the version on PyPI with attestations.

No GitHub Release for now.

Never move or delete a pushed tag.

## Secrets and 2FA

- No `PYPI_API_TOKEN`, `PYPI_TOKEN`, or `TWINE_PASSWORD` anywhere: not in repository, organization, or environment secrets.
- PyPI 2FA is required for every owner.
- The PyPI trusted publisher is owner `Mifiel`, repo `python-api-client`, workflow `publish.yml`, environment `release`.
