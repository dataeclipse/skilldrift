# Releasing `skilldrift`

## One-time: PyPI Trusted Publishing (OIDC)

1. Create an account on [PyPI](https://pypi.org) and sign in.
2. Open **Account settings → Publishing → Add a new pending publisher**.
3. Choose **GitHub** as the provider and fill in:
   - **Repository owner:** your GitHub username or organization  
   - **Repository name:** `skilldrift` (or whatever you named the repo)  
   - **Workflow name:** `publish.yml`  
   - **Environment name:** `pypi` (must match the `environment: name:` in `.github/workflows/publish.yml`)

4. Save. PyPI will show the publisher as *pending* until the first successful workflow run creates the project.

5. In **this GitHub repository**, create an environment named `pypi` (Settings → Environments → New environment → name `pypi`).  
   Optional: add protection rules or reviewers; publish still works without them for public repos.

> If you prefer API tokens instead of OIDC, you can store `PYPI_API_TOKEN` as a repository secret and extend the publish workflow; the template in this repo uses OIDC only.

## GitHub repository setup

1. Push the default branch as **`main`** (matches CI and this doc).
2. Replace placeholder **`OWNER`** in `README.md` badge URLs with your GitHub user or org.
3. (Optional) Add `[project.urls]` in `pyproject.toml` with your real `Homepage` / `Repository` before tagging so PyPI shows correct links.

## Cut a release

1. Ensure `pyproject.toml` `version` matches the tag you will push (e.g. `0.1.0` and tag `v0.1.0`).
2. Update `CHANGELOG.md` for the new version if needed.
3. Commit and push to `main`.
4. Create and push an annotated tag:

   ```bash
   git tag -a v0.1.0 -m "Release v0.1.0"
   git push origin v0.1.0
   ```

5. Confirm the **Publish to PyPI** workflow runs and succeeds.
6. Verify: [pypi.org/project/skilldrift](https://pypi.org/project/skilldrift/) (after the first upload).

## Version and tag must match

The **tag** (`v0.1.0`) and **`[project] version`** (`0.1.0`) should describe the same release. Keeping them in sync avoids confusion on PyPI and GitHub Releases.
