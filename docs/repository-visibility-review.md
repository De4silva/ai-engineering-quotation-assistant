# Repository visibility review

Reviewed 2026-12-21 before any visibility change. Repository `De4silva/ai-engineering-quotation-assistant` remains private. The owner is considering public source access for a lecturer plus a live owner-run demonstration; no application port or Drive file is authorized for public access by that choice.

## Source/history scope

- Enumerated 13 available branches, 60 unique reachable commits and 48 unique Git trees. All parent commits of that enumerated history were covered.
- Examined 224 unique text blob versions from those trees with no failed content reads. No binary file candidates or credential-file/private-key/database filenames were found.
- Pattern checks looked for Google API keys, Google OAuth secret literals, GitHub token literals, private-key blocks, literal JWTs, Supabase secret keys and password-bearing PostgreSQL URIs. No live-provider credential pattern was detected in the inspected source/history.
- Eight URI-pattern matches were reviewed: seven versions of the CI workflow use the matching password for their disposable loopback test database; one Compose URI uses an environment placeholder. These are not evidence of a production password.
- This is a scoped heuristic source/history review, not proof that no secret or personal information exists anywhere. It does not cover every Actions log/artifact, issue/comment, external fork/cache, unreachable Git object, provider-side secret store or local untracked file. Tag enumeration was unavailable through the current connector and is not claimed.

## What public visibility would expose

The source, reachable history and Git author metadata include project infrastructure identifiers and author contact metadata. Identifiers/URLs are not authorization credentials, but become public alongside the code. GitHub's official visibility documentation states that Actions history and logs also become public when a private repository becomes public, and anyone may fork the public repository.

No visibility change was made as part of this review. The simplest bounded course-access option is to keep the repository private and grant the lecturer access through the agreed course mechanism. If the owner chooses a public portfolio/repository instead, separately confirm the exact repository and exposure at the final change step, including the history and Actions logs. Publishing source does not publish the private Codespaces port or grant anyone access to Supabase/Google Drive.

Official reference: [GitHub repository visibility](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility).
