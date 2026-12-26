"""Optional X integration. Import the SDK only on an explicit request."""

def recent_posts(symbol, bearer_token):
    import tweepy

    client = tweepy.Client(bearer_token=bearer_token)
    result = client.search_recent_tweets(query=f"${symbol} -is:retweet", max_results=10)
    return [post.text for post in (result.data or [])]
