# 🎮 GameVault — Game Recommendation Website

A full-stack game recommendation website with a Python Flask backend, SQLite database, and a premium dark-mode frontend. Browse 50+ real games, rate them, and get AI-powered personalized recommendations.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-3.x-lightgrey?logo=flask)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite)

## ✨ Features

- **50+ Real Games** across 15 genres with accurate ratings
- **Smart Recommendations** — content-based filtering with genre/tag similarity + popularity boost
- **User Authentication** — signup, login, session-based auth
- **Rate Games** — interactive star rating with live updates
- **Browse & Filter** — by genre, platform, sort order, and search
- **Game Details** — full game pages with similar games section
- **Live Search** — instant search with debounced autocomplete
- **Real Cover Art** — game images from Steam CDN
- **Premium UI** — dark mode, glassmorphism, gradients, smooth animations

## 🚀 Quick Start

### 1. Clone the repo
```bash
git clone https://github.com/Devanh-ver/game-recommendation-website.git
cd game-recommendation-website
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the app
```bash
python app.py
```

The app will automatically initialize the database and seed it with 50+ games on first run.

### 4. Open in browser
Navigate to **http://127.0.0.1:5000**

### Demo Account
- **Username:** `demo`
- **Password:** `demo123`

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python + Flask |
| Database | SQLite3 |
| Frontend | HTML / CSS / JavaScript |
| Auth | Flask sessions + Werkzeug password hashing |
| Recommendations | Content-based filtering + popularity hybrid |

## 📁 Project Structure

```
├── app.py                 # Flask routes & auth
├── database.py            # SQLite schema & queries
├── recommendations.py     # Recommendation engine
├── seed_data.py           # 50+ games seed data
├── requirements.txt       # Python dependencies
├── static/
│   ├── css/style.css      # Design system
│   └── js/app.js          # Frontend interactivity
└── templates/
    ├── base.html           # Layout shell
    ├── index.html          # Home page
    ├── browse.html         # Browse + filter
    ├── game_detail.html    # Game page
    ├── recommendations.html # Personalized recs
    ├── login.html          # Login
    └── signup.html         # Signup
```

## 📸 Screenshots

### Home Page
Premium dark-mode landing with hero section, top-rated games, genre chips, and latest releases.

### Browse
Filter by genre, platform, sort order. Search by title or developer.

### Recommendations
AI-powered personalized recommendations with "why recommended" labels.

## 📄 License

MIT License — feel free to use and modify.
