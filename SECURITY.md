# Security Policy

## Supported Versions

| Version | Supported  |
| ------- | ---------- |
| v0.2.4  | ✅ Current |

Only the latest release receives security fixes. Please update to the latest
version before reporting issues found in older releases.

## Reporting a Vulnerability

Please do **not** open public issues for security problems. Report privately instead:

- **GitHub Security Advisory**: https://github.com/LarsArtmann/airspace-3d-card/security/advisories/new
- For anything affecting the card itself, please also report it upstream at https://github.com/Eastyuk/airspace-3d-card/security/advisories/new — that is where the code lives.

### What to include

- Vulnerability type and severity
- Steps to reproduce
- Potential impact
- Proof of concept (if available)

### Response commitments

This is a personal fork maintained best-effort, not a supported product: no
timeline guarantees. Anything critical should also go upstream, where fixes
will reach every user of the card.

## Security Practices

- Changes land as small, reviewable commits on the fork's main branch; card changes are also offered upstream for review (PR #2)
- Automated build verification (compile + bundle smoke test) runs on every push and pull request via GitHub Actions
- Dependencies are kept up to date (Dependabot; esbuild at 0.25+, past GHSA-67mh-4wv8-2f99)

---

_Maintained with [securitymd](https://github.com/LarsArtmann/securitymd). Last updated: 2026-12-21._
