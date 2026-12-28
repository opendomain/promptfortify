# Deployment: GitHub Pages + Cloudflare

Target: **https://promptfortify.com**
Repository: **https://github.com/opendomain/promptfortify**

## 0. Preview the combined site

The website is served from the repository root: `index.html`, `p/`, `assets/`, `downloads/` and `robots.txt`, including the homepage, skill ZIP, quick scanner, and `/p/` compressor. No duplicate Pages site or separate domain is needed. Before pushing:

```bash
python tools/build.py --check
python tools/test_site.py
python -m http.server 8000
```

Open `http://localhost:8000/` and `http://localhost:8000/p/`. Test both homepage options, direct skill download, normal/flagged prompts, acknowledgment, encrypted share-link round-trip and provider controls. Review `INTEGRATION-TESTS.md` and third-party notices before publishing. If editing source, regenerate all artifacts with `python tools/build.py`. Keep `CNAME` and `_config.yml` in the repository root. `_config.yml` excludes the source and baseline files from the published site, so do not add `.nojekyll`, which would disable it. List any new non-website folder there.

## 1. Create and push the repository

Create an empty public repository named `promptfortify` under the `opendomain` account or organization. Do not initialize a second README, license, or .gitignore if pushing this full project. The MIT license is already included.

From the extracted project directory, run these commands with Git and GitHub CLI installed and authenticated:

```bash
git init -b main
git add .
git commit -m "Initial PromptFortify release"
gh auth login
gh repo create opendomain/promptfortify --public --source=. --remote=origin --push
```

If the repository already exists, **do not** run the create command or force push. Inspect its history and push your changes on an appropriate branch. For an empty existing repository, use:

```bash
git remote add origin https://github.com/opendomain/promptfortify.git
git push -u origin main
```

## 2. Enable GitHub Pages and verify ownership

1. In repository **Settings → Pages**, set Source to **Deploy from a branch**, select `main` and `/ (root)`, and Save.
2. In account or organization settings, find **Pages** and verify `promptfortify.com` by adding the exact TXT challenge record given by GitHub to Cloudflare DNS. Keep the verification record after validation.
3. In repository **Settings → Pages**, set the Custom domain to `promptfortify.com`. The project includes `CNAME` with this domain. Inspect the result; GitHub may update the file when the custom domain is saved.

Verify domain ownership before pointing public DNS at the Pages infrastructure. Do not add wildcard DNS records.

## 3. Configure Cloudflare DNS

Select the `promptfortify.com` zone in Cloudflare, then **DNS → Records**. Inspect existing records before making changes. Preserve unrelated MX, TXT, and other service records; replace only conflicting website records after verification.

| Type | Name | Content | Proxy status | TTL |
| --- | --- | --- | --- | --- |
| A | @ | 185.199.108.153 | DNS only | Auto |
| A | @ | 185.199.109.153 | DNS only | Auto |
| A | @ | 185.199.110.153 | DNS only | Auto |
| A | @ | 185.199.111.153 | DNS only | Auto |
| CNAME | www | opendomain.github.io | DNS only | Auto |
| TXT | GitHub-provided verification name | GitHub-provided verification value | DNS only | Auto |

Optional IPv6 (if desired, add all four correct GitHub Pages AAAA records; don't retain unrelated apex AAAA records): `2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`, `2606:50c0:8003::153`.

Use DNS-only (gray cloud) for the web records initially so GitHub can validate the direct record targets and provision the certificate. The project does not require Cloudflare proxying. Do not enable a wildcard or redirect before Pages and HTTPS work.

## 4. Confirm deployment

After DNS propagation, wait for the GitHub Pages custom-domain check and TLS certificate, and enable **Enforce HTTPS** when available. This matters for the compressor: browsers only allow the Web Crypto functions it needs on HTTPS pages.

On Windows PowerShell:

```powershell
Resolve-DnsName promptfortify.com -Type A
Resolve-DnsName www.promptfortify.com -Type CNAME
```

Test both HTTPS URLs:
- https://promptfortify.com
- https://www.promptfortify.com

Confirm the apex serves the branded homepage, the www hostname redirects to the canonical site, both homepage choices work, `https://promptfortify.com/p/` opens the compressor, `https://promptfortify.com/downloads/promptfortify-skill.zip` downloads the skill, and the quick scanner works. Test actual browser security and provider behavior before public promotion. Inspect the GitHub Actions test workflow for failures.

## References

- [GitHub Pages publishing source](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
- [Custom domain configuration](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site)
- [Verify a custom domain](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/verifying-your-custom-domain-for-github-pages)
- [HTTPS and DNS records](https://docs.github.com/en/pages/getting-started-with-github-pages/securing-your-github-pages-site-with-https)
- [Cloudflare DNS proxy status](https://developers.cloudflare.com/dns/proxy-status/)
