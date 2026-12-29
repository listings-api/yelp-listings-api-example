"""Design example: group unanswered 1- and 2-star reviews by store code, keeping the review link."""
from collections import defaultdict

reviews_by_store = defaultdict(list)

def add_reviews(store_code, response):
    for edge in response["data"]["interactions"]["edges"]:
        review = edge["node"]
        if review["rating"] in (1, 2) and not review["responded"]:
            reviews_by_store[store_code].append({
                "rating": review["rating"],
                "review_link": review["permalink"],
            })
