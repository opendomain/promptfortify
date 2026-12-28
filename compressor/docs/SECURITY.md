# Security notes for the compressor

## What it defends against

A link can carry anything: broken data, active HTML, hidden instructions or a decompression bomb.

- **Decoding** is strict about format, size (5 MB decoded) and time, and runs in workers that can be stopped.
- **Prompt text** is only ever placed in a text box, never parsed as HTML by the page.
- **The scanner** runs in a sandboxed frame with its own origin and no network access. The page accepts results only from that frame, for the current request.
- **Nothing leaves the page** until the check passes or each problem is acknowledged. Editing, importing, clearing or opening another link withdraws that approval immediately. A failed or incomplete check cannot be acknowledged away.
- **The page** loads nothing from other sites and stores no prompts, links or passwords. After a protected link is unlocked, its password stays in the page's password fields so that a re-shared copy stays protected. Clear, or opening another link, removes it.
- **The offline copy** holds only the page's own code. It cannot pin an old version: whenever the site answers, the newest page is used and replaces the copy.

## What it does not do

- **It is not proof of safety.** The check combines this project's rules with five open source detectors. It finds known patterns, can miss new wording, and can flag harmless text that quotes attacks or contains code.
- **It cannot always stop itself.** The time limit cannot interrupt a single very slow pattern.
- **Link checksums are not signatures.** They catch damage, not deliberate changes. Anyone can alter an unprotected link and recompute the checksum. Old `b1` and `t1` links have weaker or no checksums.
- **Passwords are only as strong as you make them.** Whoever has a protected link can guess offline without limit. Eight characters is the minimum for new links, not a recommendation: use four or more random words. A protected link still reveals roughly how long the prompt is.
- **It cannot protect against the device or browser.** History, sync, extensions and the clipboard may keep links or prompts, and memory cannot be reliably erased.
- **AI services see the prompt.** It is sent in the web address, so it can appear in their logs and your history.

## Hosting

The page sets its own Content-Security-Policy. GitHub Pages cannot send custom headers, so the page cannot forbid being shown inside another site's frame there. On a host that supports headers, use `hosting-headers.txt`. Never publish `../vendor/baseline.html`, the original page kept for comparison.

Prompts over 100,000 characters open as a shortened, view-only preview and stay locked.
