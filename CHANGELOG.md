# Changelog

All notable changes to `scrapier-linkedin-posts` are recorded here. This
project follows [Semantic
Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-10-28

First release. Wraps the `linkedin-posts` endpoint.

### Added

- `LinkedinPosts` and `AsyncLinkedinPosts`, with identical surfaces.
- `posts`, `iter_posts` and `posts_page`, bounded by `max_items` and `max_pages`, with a repeated-cursor guard so a server that re-serves a cursor cannot bill an endless loop.
- `bulk()` and `job()` for the v1 background job form, with `Job`/`AsyncJob` handles that poll, wait and reattach by id.
- A typed error hierarchy under `ScrapierError`, including `InsufficientCreditsError` carrying `.balance` and `.required`, and `RateLimitError` carrying `.retry_after`. 429/503/5xx and transport failures retry with jittered backoff; 400/401/404 and a 402 about the balance do not.
- `scrapier-linkedin-posts` command-line tool, JSON-only on stdout.
- `fetch()` as an escape hatch for parameters not yet wrapped.
- `py.typed`, so type checkers see the annotations.

### Renamed parameters

The wire name is kept in `_params.py` and nowhere else:

- `url` for the wire's `urls`.

### Notes on the API

Measured against the live endpoint and documented in the README rather
than smoothed over:

- **Rows are camelCase on this endpoint.** LinkedIn's own payloads are,
and this client passes rows through untouched rather than renaming keys,
so what you see is what the upstream returned.

- **``commentsComplete`` and ``commentsTruncated`` are the fields to
check before analysing comments.** The embedded ``comments`` list is
whatever LinkedIn served with the post; on a popular post that is a
fraction of them. Counting sentiment from a truncated list silently
measures only the top comments.

- **``reactionsTruncated`` works the same way** for the reaction
breakdown -- ``numLikes`` stays accurate, but the per-type split may not
be.

- **A repost has two sets of content.** ``isRepost`` true means ``text``
is the resharer's commentary and ``resharedPost`` holds the original.
Treating ``text`` as the post's content attributes someone else's words
to the resharer.

- ``scrape_until`` bounds the walk server-side, which beats filtering
rows yourself -- the older pages are never fetched or billed.

[0.1.0]: https://github.com/devscraper-007/scrapier-linkedin-posts/releases/tag/v0.1.0
