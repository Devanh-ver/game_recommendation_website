"""
Flask application — routes, auth, and API endpoints.
"""
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from werkzeug.security import generate_password_hash, check_password_hash
from database import (
    init_db, get_all_games, get_game_by_id, get_featured_games, get_latest_games,
    search_games, get_all_genres, get_all_platforms, add_or_update_rating,
    get_user_rating, get_user_ratings, create_user, get_user_by_username,
    get_user_by_id, get_similar_games
)
from recommendations import get_recommendations, get_trending_games
from seed_data import seed
import os

app = Flask(__name__)
app.secret_key = os.urandom(24)


def current_user():
    if "user_id" in session:
        return get_user_by_id(session["user_id"])
    return None


@app.context_processor
def inject_user():
    return dict(current_user=current_user())


# ─── Pages ───

@app.route("/")
def index():
    featured = get_featured_games(6)
    latest = get_latest_games(6)
    trending = get_trending_games(6)
    genres = get_all_genres()
    return render_template("index.html", featured=featured, latest=latest, trending=trending, genres=genres)


@app.route("/browse")
def browse():
    genre = request.args.get("genre", "")
    platform = request.args.get("platform", "")
    search = request.args.get("search", "")
    sort = request.args.get("sort", "rating")
    page = int(request.args.get("page", 1))

    games, total = get_all_games(
        genre_slug=genre if genre else None,
        platform=platform if platform else None,
        search=search if search else None,
        sort=sort,
        page=page,
        per_page=12
    )

    total_pages = max(1, (total + 11) // 12)
    genres = get_all_genres()
    platforms = get_all_platforms()

    return render_template("browse.html", games=games, genres=genres, platforms=platforms,
                           current_genre=genre, current_platform=platform,
                           current_search=search, current_sort=sort,
                           page=page, total_pages=total_pages, total=total)


@app.route("/game/<int:game_id>")
def game_detail(game_id):
    game, genres, tags = get_game_by_id(game_id)
    if not game:
        flash("Game not found.", "error")
        return redirect(url_for("browse"))

    similar = get_similar_games(game_id, 6)
    user_rating = None
    if "user_id" in session:
        user_rating = get_user_rating(session["user_id"], game_id)

    return render_template("game_detail.html", game=game, genres=genres, tags=tags,
                           similar=similar, user_rating=user_rating)


@app.route("/recommendations")
def recommendations_page():
    if "user_id" not in session:
        flash("Please log in to get personalized recommendations.", "info")
        return redirect(url_for("login"))

    recs = get_recommendations(session["user_id"], 12)
    user_ratings = get_user_ratings(session["user_id"])
    return render_template("recommendations.html", recommendations=recs, user_ratings=user_ratings)


# ─── Auth ───

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = get_user_by_username(username)
        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            flash(f"Welcome back, {user['username']}!", "success")
            return redirect(url_for("index"))
        flash("Invalid username or password.", "error")

    return render_template("login.html")


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        if not username or not email or not password:
            flash("All fields are required.", "error")
        elif len(password) < 6:
            flash("Password must be at least 6 characters.", "error")
        elif password != confirm:
            flash("Passwords do not match.", "error")
        else:
            pw_hash = generate_password_hash(password)
            user_id, error = create_user(username, email, pw_hash)
            if user_id:
                session["user_id"] = user_id
                session["username"] = username
                flash("Account created! Start rating games to get recommendations.", "success")
                return redirect(url_for("browse"))
            flash(error, "error")

    return render_template("signup.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You've been logged out.", "info")
    return redirect(url_for("index"))


# ─── API ───

@app.route("/api/rate", methods=["POST"])
def api_rate():
    if "user_id" not in session:
        return jsonify({"error": "Not logged in"}), 401

    data = request.get_json()
    game_id = data.get("game_id")
    score = data.get("score")

    if not game_id or not score or score < 1 or score > 5:
        return jsonify({"error": "Invalid rating"}), 400

    new_avg, new_count = add_or_update_rating(session["user_id"], game_id, score)
    return jsonify({"success": True, "new_avg": new_avg, "new_count": new_count})


@app.route("/api/search")
def api_search():
    q = request.args.get("q", "").strip()
    if len(q) < 2:
        return jsonify([])

    results = search_games(q, 8)
    return jsonify([{
        "id": g["id"], "title": g["title"],
        "image_url": g["image_url"],
        "rating_avg": g["rating_avg"]
    } for g in results])


@app.route("/api/recommendations")
def api_recommendations():
    if "user_id" not in session:
        return jsonify({"error": "Not logged in"}), 401

    recs = get_recommendations(session["user_id"], 12)
    return jsonify(recs)


if __name__ == "__main__":
    init_db()
    seed()
    app.run(debug=True, port=5000)
