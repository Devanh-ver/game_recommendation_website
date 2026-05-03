"""
Recommendation Engine — Content-based filtering with popularity boost.
"""
from database import get_db, get_game_genres, get_game_tags


def get_user_profile(user_id):
    """
    Build a user preference profile from their ratings.
    Returns weighted genre/tag preferences.
    """
    conn = get_db()
    ratings = conn.execute("""
        SELECT r.game_id, r.score FROM ratings r
        WHERE r.user_id = ?
        ORDER BY r.score DESC
    """, (user_id,)).fetchall()
    conn.close()

    if not ratings:
        return None, None

    genre_weights = {}
    tag_weights = {}

    for rating in ratings:
        game_id = rating["game_id"]
        score = rating["score"]
        # Weight: positive for high scores, negative for low
        weight = (score - 3) / 2.0  # Maps 1-5 to -1.0 to 1.0

        genres = get_game_genres(game_id)
        for genre in genres:
            genre_weights[genre] = genre_weights.get(genre, 0) + weight

        tags = get_game_tags(game_id)
        for tag in tags:
            tag_weights[tag] = tag_weights.get(tag, 0) + weight

    return genre_weights, tag_weights


def jaccard_similarity(set_a, set_b):
    """Calculate Jaccard similarity between two sets."""
    if not set_a or not set_b:
        return 0.0
    intersection = len(set_a & set_b)
    union = len(set_a | set_b)
    return intersection / union if union > 0 else 0.0


def get_recommendations(user_id, limit=12):
    """
    Generate personalized game recommendations for a user.

    Algorithm:
    1. Build user preference profile from ratings
    2. Score each unrated game based on genre/tag overlap with preferences
    3. Apply popularity boost
    4. Ensure genre diversity in results
    """
    genre_weights, tag_weights = get_user_profile(user_id)

    conn = get_db()

    # Get games the user has already rated
    rated_game_ids = set()
    rated = conn.execute("SELECT game_id FROM ratings WHERE user_id = ?", (user_id,)).fetchall()
    for r in rated:
        rated_game_ids.add(r["game_id"])

    # Cold start: if user has rated fewer than 2 games, return popular diverse games
    if not genre_weights or len(rated_game_ids) < 2:
        games = conn.execute("""
            SELECT g.*, 'popular' as rec_reason FROM games g
            WHERE g.id NOT IN ({})
            ORDER BY g.rating_avg DESC, g.rating_count DESC
            LIMIT ?
        """.format(",".join("?" * len(rated_game_ids)) if rated_game_ids else "0"),
            list(rated_game_ids) + [limit]
        ).fetchall()
        conn.close()
        return [dict(g) for g in games]

    # Get liked genres (positive weight)
    liked_genres = {g for g, w in genre_weights.items() if w > 0}
    liked_tags = {t for t, w in tag_weights.items() if w > 0}

    # Score all unrated games
    all_games = conn.execute("SELECT * FROM games").fetchall()
    conn.close()

    scored_games = []

    for game in all_games:
        if game["id"] in rated_game_ids:
            continue

        game_genres = set(get_game_genres(game["id"]))
        game_tags = set(get_game_tags(game["id"]))

        # Genre similarity score (0-1)
        genre_score = 0.0
        for genre in game_genres:
            if genre in genre_weights:
                genre_score += genre_weights[genre]

        # Tag similarity score (0-1)
        tag_score = 0.0
        for tag in game_tags:
            if tag in tag_weights:
                tag_score += tag_weights[tag]

        # Jaccard similarity bonus
        jaccard_genre = jaccard_similarity(liked_genres, game_genres)
        jaccard_tag = jaccard_similarity(liked_tags, game_tags)

        # Popularity boost (normalized 0-1)
        popularity = (game["rating_avg"] / 5.0) * 0.3 if game["rating_avg"] else 0

        # Combined score
        total_score = (genre_score * 0.4) + (tag_score * 0.2) + (jaccard_genre * 0.2) + (jaccard_tag * 0.1) + (popularity * 0.1)

        # Build reason string
        matching_genres = liked_genres & game_genres
        reason = ""
        if matching_genres:
            reason = "Because you like " + ", ".join(list(matching_genres)[:3])
        elif game["rating_avg"] and game["rating_avg"] >= 4.0:
            reason = "Highly rated by the community"
        else:
            reason = "You might enjoy this"

        game_dict = dict(game)
        game_dict["rec_score"] = total_score
        game_dict["rec_reason"] = reason
        game_dict["matching_genres"] = list(matching_genres) if matching_genres else []
        scored_games.append(game_dict)

    # Sort by score descending
    scored_games.sort(key=lambda x: x["rec_score"], reverse=True)

    # Diversity injection: ensure we don't have too many from one genre
    final_recs = []
    genre_counts = {}
    max_per_genre = max(3, limit // 3)

    for game in scored_games:
        if len(final_recs) >= limit:
            break

        game_genres = get_game_genres(game["id"])
        # Check if any genre is over-represented
        can_add = True
        for genre in game_genres:
            if genre_counts.get(genre, 0) >= max_per_genre:
                can_add = False
                break

        if can_add:
            final_recs.append(game)
            for genre in game_genres:
                genre_counts[genre] = genre_counts.get(genre, 0) + 1

    # If we didn't fill up due to diversity constraints, add remaining top-scored
    if len(final_recs) < limit:
        for game in scored_games:
            if len(final_recs) >= limit:
                break
            if game not in final_recs:
                final_recs.append(game)

    return final_recs


def get_trending_games(limit=6):
    """Get games with the most recent ratings (trending)."""
    conn = get_db()
    games = conn.execute("""
        SELECT g.*, COUNT(r.id) as recent_ratings
        FROM games g
        JOIN ratings r ON g.id = r.game_id
        GROUP BY g.id
        ORDER BY MAX(r.created_at) DESC, COUNT(r.id) DESC
        LIMIT ?
    """, (limit,)).fetchall()
    conn.close()
    return games
