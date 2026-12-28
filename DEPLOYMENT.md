# Deployment

Every push to `main` publishes the repository root to https://promptfortify.com through GitHub Pages, usually within a few minutes. There is no server and no separate step for the compressor.

## Release

1. Change the version in `package.json`, `compressor/package.json`, `compressor/package-lock.json` and the top of `CHANGELOG.md`.
2. Run `python tools/build.py`, then the tests in [TESTING.md](TESTING.md).
3. Commit, including the built files, and push to `main`.
4. When GitHub's tests pass, tag the commit: `git tag vX.Y.Z && git push origin vX.Y.Z`.
5. Check the live site:

```bash
COMPRESSOR_URL=https://promptfortify.com/p/ python compressor/tests/smoke.py
SITE_LIVE=1 python tests/site_smoke.py
```

## What gets published

`_config.yml` lists what stays off the website: source, tests, tools and Markdown files. Add any new non-website folder there; `tools/test_site.py` fails if you forget. Do not add `.nojekyll`, which would turn those exclusions off. `CNAME` holds the domain.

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
