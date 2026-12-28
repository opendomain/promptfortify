# Deployment

Every push to `main` publishes the repository root to https://promptfortify.com through GitHub Pages, usually within a few minutes. There is no server and no separate step for the compressor.

## Release

1. Change the version in `package.json`, `compressor/package.json`, `compressor/package-lock.json`, `plugin/plugin.json`, `plugin/.claude-plugin/plugin.json` and the top of `CHANGELOG.md`, then run `python tools/build.py`. `tools/test_site.py` fails if they differ.
2. Run `python tools/build.py`, then the tests in [TESTING.md](TESTING.md).
3. Commit, including the built files, and push to `main`.
4. When GitHub's tests pass, tag the commit: `git tag vX.Y.Z && git push origin vX.Y.Z`.
5. Check the live site:

```bash
COMPRESSOR_URL=https://promptfortify.com/p/ python compressor/tests/smoke.py
COMPRESSOR_URL=https://promptfortify.com/p/ python compressor/tests/offline.py
SITE_LIVE=1 python tests/site_smoke.py
```

## Plugin directories

Push the release first: both directories check the public repository or the public web pages.

**Anthropic** ([guide](https://claude.com/docs/plugins/submit)). You need a paid Claude plan, with a GitHub account connected that can push to this repository.

1. Open [claude.ai/directory/manage](https://claude.ai/directory/manage), then **Submit new → Plugin bundle**.
2. Repository `opendomain/promptfortify`, plugin path `plugin-claude`. Leave the branch empty to follow `main`. The path cannot be changed after you submit.
3. Select **Validate**, fix anything marked **Blocking**, answer the questions and submit.

Use `plugin-claude`, not `plugin`: Anthropic accepts scripts only from [Verified organizations](https://claude.com/docs/directory/publish#prepare-for-review), and the full plugin has two. You can ask for Verified status under **Help and appeals → Request verified**. It needs a paid plan and a proven domain, and a person at Anthropic decides.

**OpenAI** ([guide](https://learn.chatgpt.com/plugins/deploy/submission)). You need an OpenAI Platform organization with a verified individual or business identity. The listing shows the verified name.

1. Run `python tools/build.py`, which writes `dist/promptfortify-plugin.zip`.
2. Open [platform.openai.com/plugins](https://platform.openai.com/plugins), select **Upload new or existing plugin**, choose your identity and upload that ZIP.
3. Resolve the findings, then select **Submit for review**.

Anthropic picks up new versions from GitHub by itself. OpenAI needs a new ZIP for every version.

## What gets published

`_config.yml` lists what stays off the website: source, tests, tools and Markdown files. Add any new non-website folder there; `tools/test_site.py` fails if you forget. Do not add `.nojekyll`, which would turn those exclusions off. `CNAME` holds the domain.

## Offline copy

Visitors' browsers keep a copy of `/p/` through `p/sw.js`. Online they still get each release as soon as it is live, so nothing extra is needed. To withdraw offline use, do not just delete `sw.js`: publish a version whose `activate` step deletes the cache and calls `self.registration.unregister()`, and remove the registration from `app.js`.

## Settings

In the repository's **Settings → Pages**: deploy from a branch, `main`, `/ (root)`, custom domain `promptfortify.com`, **Enforce HTTPS** on. The compressor needs HTTPS because browsers only allow its encryption functions on secure pages.

Recommended:

- **Verify the domain.** In your GitHub account's **Settings → Pages**, add `promptfortify.com` and create the TXT record GitHub shows. This stops anyone else from claiming the domain on GitHub Pages. Keep the record afterwards.
- **Protect `main`** in **Settings → Rules**, so tests must pass and force pushes are blocked.

## DNS (Cloudflare)

All records are **DNS only** (gray cloud), so GitHub can issue and renew the certificate. Do not add a wildcard record.

| Type | Name | Content |
|---|---|---|
| A | @ | 185.199.108.153 |
| A | @ | 185.199.109.153 |
| A | @ | 185.199.110.153 |
| A | @ | 185.199.111.153 |
| CNAME | www | opendomain.github.io |

If the domain never sends email, these two records tell mail services to reject messages that pretend to come from it. Skip them if you use, or plan to use, email on this domain.

| Type | Name | Content |
|---|---|---|
| TXT | @ | `v=spf1 -all` |
| TXT | _dmarc | `v=DMARC1; p=reject;` |

GitHub's guides: [publishing source](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site), [custom domains](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site), [verifying a domain](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/verifying-your-custom-domain-for-github-pages), [HTTPS](https://docs.github.com/en/pages/getting-started-with-github-pages/securing-your-github-pages-site-with-https).
