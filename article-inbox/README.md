# Article inbox — automatic publishing, no key exposed

Drop one approved article JSON here (`<slug>.json`) in the discipline
repository. That single commit triggers GitHub Actions
(`.github/workflows/publish-articles.yml`), which publishes by itself:
pre-test -> rigorous quality (>=85) -> anti-repetition -> URN ->
showcase page + LaTeX + PDF (10-15 pages) -> publishing test -> one commit
back to this repository, using only GitHub's automatic short-lived
`secrets.GITHUB_TOKEN` (`permissions: contents: write`). No personal token
is created, copied, stored in this repository or shown to anyone.

Submit from an AI/program with an already-authorized route:

    python3 program/github_api.py submit article.json --dry-run   # validate+route
    python3 program/github_api.py submit article.json             # Contents API
    python3 program/github_api.py dispatch Mathematics            # run workflow now
    python3 program/github_api.py status Mathematics              # last runs

The program reads a token only from the environment (CI secret / secure
vault injection), never from an argument, and never prints or stores it.
Without an authorized route it sends nothing and asks for no key: use the
GitHub connector/app or a browser already logged in as andradepsa to drop
the JSON here. Never paste a token, password or code into chat, the site
or the repository. Reserve the topic first in `reservations.md`; rejected
articles publish nothing and are reported in `latest-report.json`.
