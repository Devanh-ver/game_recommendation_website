"""
Database module — SQLite schema, connection helpers, and query functions.
"""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gamedb.sqlite")


def get_db():
    """Get a database connection with row factory enabled."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Initialize the database schema."""
    conn = get_db()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS genres (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            slug TEXT UNIQUE NOT NULL
        );

        CREATE TABLE IF NOT EXISTS games (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            developer TEXT,
            publisher TEXT,
            release_year INTEGER,
            platform TEXT,
            image_url TEXT,
            rating_avg REAL DEFAULT 0.0,
            rating_count INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS game_genres (
            game_id INTEGER NOT NULL,
            genre_id INTEGER NOT NULL,
            PRIMARY KEY (game_id, genre_id),
            FOREIGN KEY (game_id) REFERENCES games(id) ON DELETE CASCADE,
            FOREIGN KEY (genre_id) REFERENCES genres(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS game_tags (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game_id INTEGER NOT NULL,
            tag TEXT NOT NULL,
            FOREIGN KEY (game_id) REFERENCES games(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS ratings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            game_id INTEGER NOT NULL,
            score INTEGER NOT NULL CHECK(score >= 1 AND score <= 5),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (game_id) REFERENCES games(id) ON DELETE CASCADE,
            UNIQUE(user_id, game_id)
        );

        CREATE INDEX IF NOT EXISTS idx_ratings_user ON ratings(user_id);
        CREATE INDEX IF NOT EXISTS idx_ratings_game ON ratings(game_id);
        CREATE INDEX IF NOT EXISTS idx_game_genres_game ON game_genres(game_id);
        CREATE INDEX IF NOT EXISTS idx_game_genres_genre ON game_genres(genre_id);
        CREATE INDEX IF NOT EXISTS idx_game_tags_game ON game_tags(game_id);
        CREATE INDEX IF NOT EXISTS idx_games_title ON games(title);
    """)

    conn.commit()
    conn.close()


# ───────────────────── Game Queries ─────────────────────

def get_all_games(genre_slug=None, platform=None, search=None, sort="rating", page=1, per_page=12):
    """Get games with optional filters, search, sorting, and pagination."""
    conn = get_db()
    query = "SELECT DISTINCT g.* FROM games g"
    joins = []
    conditions = []
    params = []

    if genre_slug:
        joins.append("JOIN game_genres gg ON g.id = gg.game_id JOIN genres gn ON gg.genre_id = gn.id")
        conditions.append("gn.slug = ?")
        params.append(genre_slug)

    if platform:
        conditions.append("g.platform LIKE ?")
        params.append(f"%{platform}%")

    if search:
        conditions.append("(g.title LIKE ? OR g.developer LIKE ?)")
        params.extend([f"%{search}%", f"%{search}%"])

    query += " " + " ".join(joins)
    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    if sort == "rating":
        query += " ORDER BY g.rating_avg DESC, g.rating_count DESC"
    elif sort == "year":
        query += " ORDER BY g.release_year DESC"
    elif sort == "title":
        query += " ORDER BY g.title ASC"
    elif sort == "popular":
        query += " ORDER BY g.rating_count DESC, g.rating_avg DESC"

    # Count total before pagination
    count_query = f"SELECT COUNT(*) FROM ({query})"
    total = conn.execute(count_query, params).fetchone()[0]

    query += " LIMIT ? OFFSET ?"
    params.extend([per_page, (page - 1) * per_page])

    games = conn.execute(query, params).fetchall()
    conn.close()
    return games, total


def get_game_by_id(game_id):
    """Get a single game with its genres and tags."""
    conn = get_db()
    game = conn.execute("SELECT * FROM games WHERE id = ?", (game_id,)).fetchone()
    if not game:
        conn.close()
        return None, [], []

    genres = conn.execute("""
        SELECT gn.name, gn.slug FROM genres gn
        JOIN game_genres gg ON gn.id = gg.genre_id
        WHERE gg.game_id = ?
    """, (game_id,)).fetchall()

    tags = conn.execute("SELECT tag FROM game_tags WHERE game_id = ?", (game_id,)).fetchall()
    conn.close()
    return game, genres, tags


def get_featured_games(limit=6):
    """Get top-rated games for the home page."""
    conn = get_db()
    games = conn.execute("""
        SELECT * FROM games
        WHERE rating_count > 0
        ORDER BY rating_avg DESC, rating_count DESC
        LIMIT ?
    """, (limit,)).fetchall()
    conn.close()
    return games


def get_latest_games(limit=6):
    """Get most recently released games."""
    conn = get_db()
    games = conn.execute("""
        SELECT * FROM games
        ORDER BY release_year DESC, id DESC
        LIMIT ?
    """, (limit,)).fetchall()
    conn.close()
    return games


def search_games(query, limit=10):
    """Quick search for autocomplete."""
    conn = get_db()
    games = conn.execute("""
        SELECT id, title, image_url, rating_avg FROM games
        WHERE title LIKE ?
        ORDER BY rating_avg DESC
        LIMIT ?
    """, (f"%{query}%", limit)).fetchall()
    conn.close()
    return games


def get_all_genres():
    """Get all genres."""
    conn = get_db()
    genres = conn.execute("SELECT * FROM genres ORDER BY name").fetchall()
    conn.close()
    return genres


def get_all_platforms():
    """Get distinct platforms."""
    conn = get_db()
    platforms = conn.execute("SELECT DISTINCT platform FROM games ORDER BY platform").fetchall()
    conn.close()
    return [p["platform"] for p in platforms]


def get_game_genres(game_id):
    """Get genre names for a game."""
    conn = get_db()
    genres = conn.execute("""
        SELECT gn.name FROM genres gn
        JOIN game_genres gg ON gn.id = gg.genre_id
        WHERE gg.game_id = ?
    """, (game_id,)).fetchall()
    conn.close()
    return [g["name"] for g in genres]


def get_game_tags(game_id):
    """Get tags for a game."""
    conn = get_db()
    tags = conn.execute("SELECT tag FROM game_tags WHERE game_id = ?", (game_id,)).fetchall()
    conn.close()
    return [t["tag"] for t in tags]


# ───────────────────── Rating Queries ─────────────────────

def add_or_update_rating(user_id, game_id, score):
    """Add or update a user's rating for a game."""
    conn = get_db()
    conn.execute("""
        INSERT INTO ratings (user_id, game_id, score)
        VALUES (?, ?, ?)
        ON CONFLICT(user_id, game_id) DO UPDATE SET score = excluded.score, created_at = CURRENT_TIMESTAMP
    """, (user_id, game_id, score))

    # Recalculate game average
    result = conn.execute("""
        SELECT AVG(score) as avg_score, COUNT(*) as count FROM ratings WHERE game_id = ?
    """, (game_id,)).fetchone()

    conn.execute("""
        UPDATE games SET rating_avg = ?, rating_count = ? WHERE id = ?
    """, (round(result["avg_score"], 2), result["count"], game_id))

    conn.commit()
    new_avg = result["avg_score"]
    new_count = result["count"]
    conn.close()
    return round(new_avg, 2), new_count


def get_user_rating(user_id, game_id):
    """Get a user's rating for a specific game."""
    conn = get_db()
    rating = conn.execute(
        "SELECT score FROM ratings WHERE user_id = ? AND game_id = ?",
        (user_id, game_id)
    ).fetchone()
    conn.close()
    return rating["score"] if rating else None


def get_user_ratings(user_id):
    """Get all ratings by a user."""
    conn = get_db()
    ratings = conn.execute("""
        SELECT r.*, g.title, g.image_url FROM ratings r
        JOIN games g ON r.game_id = g.id
        WHERE r.user_id = ?
        ORDER BY r.created_at DESC
    """, (user_id,)).fetchall()
    conn.close()
    return ratings


# ───────────────────── User Queries ─────────────────────

def create_user(username, email, password_hash):
    """Create a new user."""
    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (username, email, password_hash)
        )
        conn.commit()
        user_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        conn.close()
        return user_id, None
    except sqlite3.IntegrityError as e:
        conn.close()
        if "username" in str(e):
            return None, "Username already taken"
        elif "email" in str(e):
            return None, "Email already registered"
        return None, "Registration failed"


def get_user_by_username(username):
    """Get user by username."""
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()
    return user


def get_user_by_id(user_id):
    """Get user by ID."""
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return user


def get_similar_games(game_id, limit=6):
    """Get games similar to the given game based on shared genres."""
    conn = get_db()
    games = conn.execute("""
        SELECT g.*, COUNT(gg2.genre_id) as shared_genres
        FROM games g
        JOIN game_genres gg2 ON g.id = gg2.game_id
        WHERE gg2.genre_id IN (
            SELECT genre_id FROM game_genres WHERE game_id = ?
        )
        AND g.id != ?
        GROUP BY g.id
        ORDER BY shared_genres DESC, g.rating_avg DESC
        LIMIT ?
    """, (game_id, game_id, limit)).fetchall()
    conn.close()
    return games
