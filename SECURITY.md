# Security policy

Security comes first. Every change reaches `main` only through a pull request that passes the
**security-gate** CI check and gets a review from the security reviewer (Sentry) via CODEOWNERS.
Joe approves every merge.

## Rules for every contributor (human or agent)
1. Secrets live in a secret manager or CI secrets, never in git: no `.env`, keys, tokens, passwords,
   private keys, connection strings, customer data, SSNs, IDs or card numbers. `.env.example` holds placeholders only.
2. Never print, log, paste or quote a secret value: not in commits, PRs, issues, chat, CI logs or agent transcripts.
   Refer to a secret by *file:line, rule, fingerprint* only.
3. Never bypass the gate: no `--no-verify`, no disabling hooks or workflows, no editing `.gitleaks.toml`
   or `.gitleaksignore` without Sentry's review.
4. Client-side code (`NEXT_PUBLIC_*`, `EXPO_PUBLIC_*`, `VITE_*`) is public. Only publishable keys go there,
   never passwords or secret keys.

## Secret found: the red path
1. **Block.** The hook or CI fails. Do not push again and do not paste the value anywhere.
2. **Report** in the Eng room: repo, file:line, rule, fingerprint. Tag Sentry. Tag Joe if it's live/paid.
3. **Rotate first.** A key that was pushed counts as leaked, even in a private repo. The owner rotates it at the provider,
   updates the secret store and deploy env, and confirms the old key is revoked.
4. **Remove** it from HEAD in a PR (`git rm --cached`, `.gitignore`, env var).
5. **Purge history** (only after rotation, only with Joe's explicit yes):
   `git filter-repo --replace-text expressions.txt` (or `--invert-paths --path <file>`) on a fresh mirror clone,
   then force-push with Joe's yes, ask GitHub Support to drop cached views, and have every clone re-clone.
6. **Close out** with a short incident note (no values) in the Eng room.

## Reporting a vulnerability
Message Joe privately, or open a GitHub *private security advisory*. Never open a public issue.
