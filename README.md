[![LinkedIn Posts Scraper API by Scrapier](assets/banner.svg)](https://scrapier.io?utm_source=github&utm_medium=referral&utm_content=linkedin-posts-scraper)

# LinkedIn Posts Scraper for Python

Scrape the posts of a LinkedIn company or person to JSON, with text, reaction counts, comment counts and reshares. Built on the [Scrapier API](https://scrapier.io?utm_source=github&utm_medium=referral&utm_content=linkedin-posts-scraper):
one HTTPS request, no headless browser to run, no parser to maintain.

[![tests](https://github.com/get-scrapier/LinkedIn-Posts-Scraper/actions/workflows/test.yml/badge.svg)](https://github.com/get-scrapier/LinkedIn-Posts-Scraper/actions/workflows/test.yml)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)](pyproject.toml)
[![Get a free API key](https://img.shields.io/badge/Get_a_free_API_key-F4511E)](https://app.scrapier.io/dashboard/api-keys?utm_source=github&utm_medium=referral&utm_content=linkedin-posts-scraper)

[Quickstart](#quickstart) · [Fields](#what-it-does) · [CLI](#command-line) · [FAQ](#faq)

## Quickstart

1. Get an API key from the [Scrapier dashboard](https://app.scrapier.io/dashboard/api-keys?utm_source=github&utm_medium=referral&utm_content=linkedin-posts-scraper). No credit card needed to start.
2. Install:

   ```bash
   pip install git+https://github.com/get-scrapier/LinkedIn-Posts-Scraper
   ```

3. Run:

```python
from scrapier_linkedin_posts import LinkedinPosts

client = LinkedinPosts(api_key="sk_live_...")   # or set SCRAPIER_API_KEY

for post in client.iter_posts(
        "https://www.linkedin.com/company/google/",
        max_items=55):
    if post["isRepost"]:
        continue          # text is the resharer's commentary
    print(post["numLikes"], post["numComments"],
          post["text"][:60])
```

The same code is in [`examples/quickstart.py`](examples/quickstart.py).

## Use cases

- **Competitor content tracking**
- **Engagement analysis**
- **Sales signals**
- **Social reporting**

## What it does

Walks the posts on a company page or a personal profile, with the text,
the reaction and comment counts, the reshares, and the embedded
comments.

The richest LinkedIn endpoint here -- forty-odd fields a row, including
what the post permits (comments, reactions, resharing) and whether the
embedded comments are complete.

Wraps the `linkedin-posts` endpoint, 11 rows a page.

## Three ways to call

```python
# 1. A list. For scripts and one-liners.
rows = client.posts(url, max_items=100)

# 2. A generator. Streams, so you can stop early and stop paying.
for row in client.iter_posts(url):
    handle(row)

# 3. A page at a time. You hold the cursor, so you can resume later.
page = client.posts_page(url)
save(page.items)
while page.has_more:
    page = client.posts_page(cursor=page.next_cursor)
    save(page.items)
```

A `Page` carries the rows plus the envelope:

```python
page.items          # the rows
page.next_cursor    # opaque string, or None
page.has_more       # bool
page.raw_responses  # upstream payloads, when raw_data=True
page.data           # the whole envelope
len(page)           # number of rows
```

## Fields you actually get back

Observed on live responses, not copied from a schema.

| Field | Notes |
|---|---|
| `urn`, `activity_id`, `post_url`, `url` | identity, four ways |
| `text` | the post's text |
| `numLikes`, `numComments`, `numShares` | engagement |
| `reactions`, `reactionsTruncated` | the reaction breakdown, and whether it is complete |
| `comments`, `commentsComplete`, `commentsTruncated` | **the embedded comments and whether they are all there** |
| `isRepost`, `repostedBy`, `resharedPost`, `rootShare` | the repost chain |
| `author`, `authorName`, `authorFullName`, `authorHeadline`, `authorTitle`, `authorProfileId`, `authorProfileUrl`, `authorType` | who posted it, eight ways |
| `image`, `images`, `video`, `article` | the attachments |
| `hashtags`, `attributes` | tagging and rich-text spans |
| `type` | what kind of post |
| `canPostComments`, `canReact`, `canShare`, `commentingDisabled`, `allowedCommentersScope`, `shareAudience` | **what the post permits** -- rare elsewhere |
| `postedAtISO`, `postedAtTimestamp`, `activityTimestamp`, `timeSincePosted` | when, four ways |
| `input_url`, `scraped_at` | echoes your input, and when |

## Options

| Argument | What it does |
|---|---|
| `scrape_until` | Stop when posts reach this date. The cheap way to bound a historical walk rather than paying for pages you discard. |

## Quirks worth knowing

**Rows are camelCase on this endpoint.** LinkedIn's own payloads are,
and this client passes rows through untouched rather than renaming keys,
so what you see is what the upstream returned.

**``commentsComplete`` and ``commentsTruncated`` are the fields to check
before analysing comments.** The embedded ``comments`` list is whatever
LinkedIn served with the post; on a popular post that is a fraction of
them. Counting sentiment from a truncated list silently measures only
the top comments.

**``reactionsTruncated`` works the same way** for the reaction breakdown
-- ``numLikes`` stays accurate, but the per-type split may not be.

**A repost has two sets of content.** ``isRepost`` true means ``text``
is the resharer's commentary and ``resharedPost`` holds the original.
Treating ``text`` as the post's content attributes someone else's words
to the resharer.

``scrape_until`` bounds the walk server-side, which beats filtering rows
yourself -- the older pages are never fetched or billed.

## Controlling what you spend

Each page is a billable request, so bound a broad walk:

```python
client.posts(url, max_items=200)   # stop after 200 rows
client.posts(url, max_pages=5)     # stop after 5 requests
```

`max_items` truncates mid-page rather than buying another page to fill a
quota. Checking your balance is free:

```python
print(client.credits())
print(client.account())
```

## Async

`AsyncLinkedinPosts` exposes every method `LinkedinPosts` does, with
identical arguments.

```python
import asyncio
from scrapier_linkedin_posts import AsyncLinkedinPosts

async def main():
    async with AsyncLinkedinPosts() as client:
        rows = await client.posts(url)

asyncio.run(main())
```

## Bulk jobs

For hundreds of inputs, submit one background job instead of paging:

```python
job = client.bulk([...], max_items=1000)   # up to 10,000 per input
print(job.job_id, job.status)

rows = job.wait(timeout=1800, poll_interval=5)
```

Reattach from another process with `client.job(job_id)`, then read
`job.data`.

Submits are deduplicated server-side on the request parameters, so an
identical submit returns the job the first one created — including when
that job **failed**. Vary a parameter to force a fresh attempt.

## Errors

Everything derives from `ScrapierError`, so one `except` can catch the
lot while you still get to be specific when it matters.

```python
from scrapier_linkedin_posts import InsufficientCreditsError, RateLimitError, ScrapierError

try:
    rows = client.posts(url)
except InsufficientCreditsError as exc:
    print(f"out of credits: {exc.balance} left, {exc.required} needed")
except RateLimitError as exc:
    print(f"slow down for {exc.retry_after}s")
except ScrapierError as exc:
    print(f"something else: {exc}")
```

| Exception | When |
|---|---|
| `ConfigurationError` | no API key, or a reserved parameter was passed |
| `TransportError` | the request never got a response |
| `BadRequestError` | 400 — bad input |
| `AuthenticationError` | 401 — bad or missing key |
| `InsufficientCreditsError` | 402 with a balance — carries `.balance` and `.required` |
| `NotFoundError` | 404 |
| `RateLimitError` | 429 — carries `.retry_after` |
| `ScrapeTimeoutError` | 504 — the scrape itself ran out of time |
| `ServiceUnavailableError` | 503 |
| `ServerError` | 5xx |
| `JobFailedError` | a bulk job finished in `failed` — carries `.errors` |
| `APIError` | the base for anything with a status code |

429, 503, 5xx and transport failures are retried automatically with
jittered backoff that honours `Retry-After`. 400, 401, 404 and a 402
about your balance are not — retrying those only wastes time.

## Command line

```bash
export SCRAPIER_API_KEY=sk_live_...

scrapier-linkedin-posts <url> --max-items 50 --jsonl
```

JSON on stdout and nothing else, so it pipes. Global flags (`--api-key`,
`--base-url`, `--timeout`, `--jsonl`, `--indent`) work anywhere on the
line. Exit codes: `0` success, `2` usage or configuration, `3` API
error.

## Client reference

```python
LinkedinPosts(
    api_key=None,        # falls back to $SCRAPIER_API_KEY
    base_url=None,       # falls back to $SCRAPIER_BASE_URL, then the default
    timeout=150.0,
    max_retries=3,       # for 429/503/5xx and transport failures
    http_client=None,    # bring your own httpx.Client
)
```

The key is sent in the `X-API-Key` header only — never in a URL or a
request body, so it will not end up in a proxy log.

Every call also accepts `method="GET"` if you would rather the
parameters went in the query string, `use_proxy=True` to route the
scrape through Scrapier's proxy pool, and `raw_data=True` to get the
upstream payloads instead of parsed rows.

Python 3.9+. The only dependency is `httpx`. Ships `py.typed`.

## FAQ

### Is this LinkedIn Posts Scraper free?
The client code is MIT-licensed. It needs a Scrapier API key, and requests are
billed in credits; failed requests are not billed. See
[pricing](https://scrapier.io/pricing?utm_source=github&utm_medium=referral&utm_content=linkedin-posts-scraper). You can start without a credit card.

### Do I need proxies or a headless browser?
No. The scrape runs on Scrapier's servers and returns JSON.

### How do I scrape in bulk?
Use [bulk jobs](#bulk-jobs): submit many inputs as one background job, then `job.wait()`.

### Can an AI agent use this?
Yes. See [`AGENTS.md`](AGENTS.md), or connect the
[Scrapier MCP server](https://docs.scrapier.io/ai/mcp/?utm_source=github&utm_medium=referral&utm_content=linkedin-posts-scraper).

## More from Scrapier

180+ endpoints across 35+ platforms: [browse them all](https://github.com/get-scrapier).

## Support

[Open an issue](https://github.com/get-scrapier/LinkedIn-Posts-Scraper/issues) or read the [docs](https://docs.scrapier.io/?utm_source=github&utm_medium=referral&utm_content=linkedin-posts-scraper).

## License

MIT. See [LICENSE](LICENSE).
