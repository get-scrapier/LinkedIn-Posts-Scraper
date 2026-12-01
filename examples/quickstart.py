"""LinkedIn Posts Scraper: quickstart.

    export SCRAPIER_API_KEY=sk_live_...
    python examples/quickstart.py
"""
from scrapier_linkedin_posts import LinkedinPosts

client = LinkedinPosts()  # reads SCRAPIER_API_KEY

for post in client.iter_posts(
        "https://www.linkedin.com/company/google/",
        max_items=55):
    if post["isRepost"]:
        continue          # text is the resharer's commentary
    print(post["numLikes"], post["numComments"],
          post["text"][:60])
