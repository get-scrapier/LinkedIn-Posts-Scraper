"""Official Python client for the Scrapier ``linkedin-posts`` endpoint.

Scrape a LinkedIn company's or person's posts, with reactions and
comments.

Walks the posts on a company page or a personal profile, with the text,
the reaction and comment counts, the reshares, and the embedded
comments.

The richest LinkedIn endpoint here -- forty-odd fields a row, including
what the post permits (comments, reactions, resharing) and whether the
embedded comments are complete.

::

    from scrapier_linkedin_posts import LinkedinPosts

    client = LinkedinPosts(api_key="sk_live_...")   # or $SCRAPIER_API_KEY

    for post in client.iter_posts(
            "https://www.linkedin.com/company/google/",
            max_items=55):
        if post["isRepost"]:
            continue          # text is the resharer's commentary
        print(post["numLikes"], post["numComments"],
              post["text"][:60])

For many inputs at once there is ``client.bulk(...)``, which submits a
background job instead of paging.

:class:`AsyncLinkedinPosts` is the same surface, awaited.

One package per endpoint: this one wraps ``linkedin-posts`` and nothing
else. See the README for the other Scrapier endpoint packages.

Create a key at https://app.scrapier.io/dashboard/api-keys.
"""
from ._endpoints import ENDPOINT, ITEMS_KEY, SLUG, BULK_INPUT_KEY
from ._http import DEFAULT_BASE_URL, ENV_API_KEY, ENV_BASE_URL
from ._version import __version__
from .async_client import AsyncLinkedinPosts
from .client import LinkedinPosts
from .errors import (
    APIError,
    AuthenticationError,
    BadRequestError,
    ConfigurationError,
    InsufficientCreditsError,
    JobFailedError,
    NotFoundError,
    RateLimitError,
    ScrapeTimeoutError,
    ScrapierError,
    ServerError,
    ServiceUnavailableError,
    TransportError,
)
from .jobs import AsyncJob, Job
from .models import Page

__all__ = [
    "__version__",
    "LinkedinPosts",
    "AsyncLinkedinPosts",
    "Page",
    "Job",
    "AsyncJob",
    "ScrapierError",
    "ConfigurationError",
    "TransportError",
    "APIError",
    "BadRequestError",
    "AuthenticationError",
    "InsufficientCreditsError",
    "NotFoundError",
    "RateLimitError",
    "ServiceUnavailableError",
    "ScrapeTimeoutError",
    "ServerError",
    "JobFailedError",
    "DEFAULT_BASE_URL",
    "ENV_API_KEY",
    "ENV_BASE_URL",
    "ENDPOINT",
    "SLUG",
    "ITEMS_KEY",
    "BULK_INPUT_KEY",
]
