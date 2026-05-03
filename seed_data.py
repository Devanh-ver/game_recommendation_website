"""
Seed the database with 50+ real games across multiple genres.
"""
from database import init_db, get_db
from werkzeug.security import generate_password_hash
import random

GENRES = [
    ("Action", "action"), ("RPG", "rpg"), ("Strategy", "strategy"),
    ("Horror", "horror"), ("Puzzle", "puzzle"), ("Simulation", "simulation"),
    ("Adventure", "adventure"), ("Sports", "sports"), ("Racing", "racing"),
    ("Shooter", "shooter"), ("Platformer", "platformer"), ("Indie", "indie"),
    ("Open World", "open-world"), ("Survival", "survival"), ("Fighting", "fighting"),
]

GAMES = [
    {"title": "The Witcher 3: Wild Hunt", "desc": "An epic open-world RPG where you play as Geralt of Rivia, a monster hunter searching for his adopted daughter.", "dev": "CD Projekt Red", "pub": "CD Projekt", "year": 2015, "platform": "PC, PS4, Xbox One, Switch", "genres": ["RPG", "Open World", "Action", "Adventure"], "tags": ["fantasy", "story-rich", "dark", "choices-matter", "medieval"]},
    {"title": "Red Dead Redemption 2", "desc": "An epic tale of life in America's unforgiving heartland as outlaw Arthur Morgan.", "dev": "Rockstar Games", "pub": "Rockstar Games", "year": 2018, "platform": "PC, PS4, Xbox One", "genres": ["Action", "Adventure", "Open World", "Shooter"], "tags": ["western", "story-rich", "open-world", "realistic", "horses"]},
    {"title": "Dark Souls III", "desc": "A dark fantasy action RPG known for its punishing difficulty and intricate level design.", "dev": "FromSoftware", "pub": "Bandai Namco", "year": 2016, "platform": "PC, PS4, Xbox One", "genres": ["RPG", "Action"], "tags": ["difficult", "dark", "souls-like", "medieval", "boss-battles"]},
    {"title": "Elden Ring", "desc": "A vast open-world action RPG created by Hidetaka Miyazaki and George R.R. Martin.", "dev": "FromSoftware", "pub": "Bandai Namco", "year": 2022, "platform": "PC, PS5, PS4, Xbox", "genres": ["RPG", "Action", "Open World"], "tags": ["souls-like", "open-world", "fantasy", "difficult", "exploration"]},
    {"title": "Hades", "desc": "A rogue-like dungeon crawler where you defy the god of the dead as you fight your way out of the Underworld.", "dev": "Supergiant Games", "pub": "Supergiant Games", "year": 2020, "platform": "PC, PS5, PS4, Xbox, Switch", "genres": ["Action", "RPG", "Indie"], "tags": ["roguelike", "mythology", "fast-paced", "story-rich", "hack-and-slash"]},
    {"title": "Hollow Knight", "desc": "A challenging 2D action-adventure set in a vast interconnected underground kingdom.", "dev": "Team Cherry", "pub": "Team Cherry", "year": 2017, "platform": "PC, PS4, Xbox One, Switch", "genres": ["Platformer", "Action", "Indie", "Adventure"], "tags": ["metroidvania", "atmospheric", "difficult", "exploration", "beautiful"]},
    {"title": "Celeste", "desc": "Help Madeline survive her inner demons on her journey to the top of Celeste Mountain.", "dev": "Maddy Makes Games", "pub": "Maddy Makes Games", "year": 2018, "platform": "PC, PS4, Xbox One, Switch", "genres": ["Platformer", "Indie"], "tags": ["precision", "difficult", "heartfelt", "pixel-art", "speedrun"]},
    {"title": "Stardew Valley", "desc": "Build the farm of your dreams in this charming farming simulation RPG.", "dev": "ConcernedApe", "pub": "ConcernedApe", "year": 2016, "platform": "PC, PS4, Xbox One, Switch, Mobile", "genres": ["Simulation", "RPG", "Indie"], "tags": ["farming", "relaxing", "pixel-art", "crafting", "romance"]},
    {"title": "Civilization VI", "desc": "Build an empire to stand the test of time in this turn-based strategy masterpiece.", "dev": "Firaxis Games", "pub": "2K Games", "year": 2016, "platform": "PC, PS4, Xbox One, Switch", "genres": ["Strategy"], "tags": ["turn-based", "4x", "historical", "empire-building", "multiplayer"]},
    {"title": "XCOM 2", "desc": "Lead a guerrilla force against an alien occupation of Earth in this tactical strategy game.", "dev": "Firaxis Games", "pub": "2K Games", "year": 2016, "platform": "PC, PS4, Xbox One", "genres": ["Strategy"], "tags": ["tactical", "turn-based", "sci-fi", "difficult", "squad-based"]},
    {"title": "Portal 2", "desc": "A mind-bending first-person puzzle game with a brilliant narrative and co-op mode.", "dev": "Valve", "pub": "Valve", "year": 2011, "platform": "PC, PS3, Xbox 360", "genres": ["Puzzle", "Adventure"], "tags": ["physics", "co-op", "humor", "story-rich", "science"]},
    {"title": "Resident Evil Village", "desc": "Experience survival horror like never before in this eighth major installment.", "dev": "Capcom", "pub": "Capcom", "year": 2021, "platform": "PC, PS5, PS4, Xbox", "genres": ["Horror", "Action", "Shooter"], "tags": ["survival-horror", "first-person", "gothic", "vampires", "atmospheric"]},
    {"title": "Amnesia: The Dark Descent", "desc": "A first-person survival horror focused on exploration and puzzle-solving in a terrifying castle.", "dev": "Frictional Games", "pub": "Frictional Games", "year": 2010, "platform": "PC, PS4, Xbox One", "genres": ["Horror", "Adventure", "Indie"], "tags": ["psychological", "atmospheric", "stealth", "puzzle", "lovecraftian"]},
    {"title": "FIFA 23", "desc": "The world's most popular sports video game franchise with realistic football simulation.", "dev": "EA Sports", "pub": "Electronic Arts", "year": 2022, "platform": "PC, PS5, PS4, Xbox, Switch", "genres": ["Sports"], "tags": ["football", "multiplayer", "competitive", "simulation", "teams"]},
    {"title": "Forza Horizon 5", "desc": "An open-world racing game set in a vibrant recreation of Mexico.", "dev": "Playground Games", "pub": "Xbox Game Studios", "year": 2021, "platform": "PC, Xbox Series X/S, Xbox One", "genres": ["Racing", "Open World"], "tags": ["cars", "open-world", "beautiful", "arcade", "multiplayer"]},
    {"title": "Super Smash Bros. Ultimate", "desc": "The ultimate crossover fighting game featuring characters from across gaming history.", "dev": "Bandai Namco / Sora Ltd.", "pub": "Nintendo", "year": 2018, "platform": "Switch", "genres": ["Fighting", "Action"], "tags": ["crossover", "multiplayer", "competitive", "party-game", "nintendo"]},
    {"title": "Doom Eternal", "desc": "Rip and tear through demonic hordes in this ultra-fast first-person shooter.", "dev": "id Software", "pub": "Bethesda", "year": 2020, "platform": "PC, PS4, Xbox One, Switch", "genres": ["Shooter", "Action"], "tags": ["fast-paced", "demons", "gore", "fps", "metal"]},
    {"title": "Half-Life: Alyx", "desc": "A VR masterpiece set between Half-Life and Half-Life 2.", "dev": "Valve", "pub": "Valve", "year": 2020, "platform": "PC (VR)", "genres": ["Shooter", "Adventure", "Puzzle"], "tags": ["vr", "sci-fi", "story-rich", "immersive", "physics"]},
    {"title": "Subnautica", "desc": "Descend into the depths of an alien underwater world in this open-world survival adventure.", "dev": "Unknown Worlds", "pub": "Unknown Worlds", "year": 2018, "platform": "PC, PS4, Xbox One, Switch", "genres": ["Survival", "Adventure", "Open World"], "tags": ["underwater", "exploration", "crafting", "sci-fi", "atmospheric"]},
    {"title": "Minecraft", "desc": "Build anything you can imagine in this iconic sandbox survival game.", "dev": "Mojang Studios", "pub": "Microsoft", "year": 2011, "platform": "PC, PS4, Xbox, Switch, Mobile", "genres": ["Survival", "Sandbox", "Adventure"], "tags": ["creative", "multiplayer", "building", "exploration", "moddable"]},
    {"title": "God of War (2018)", "desc": "Kratos and his son Atreus embark on a journey through Norse mythology.", "dev": "Santa Monica Studio", "pub": "Sony", "year": 2018, "platform": "PC, PS4, PS5", "genres": ["Action", "Adventure", "RPG"], "tags": ["mythology", "story-rich", "combat", "father-son", "norse"]},
    {"title": "Sekiro: Shadows Die Twice", "desc": "A brutal action-adventure set in Sengoku-era Japan.", "dev": "FromSoftware", "pub": "Activision", "year": 2019, "platform": "PC, PS4, Xbox One", "genres": ["Action", "Adventure"], "tags": ["souls-like", "japanese", "sword-combat", "difficult", "stealth"]},
    {"title": "Disco Elysium", "desc": "A groundbreaking RPG where your skills are your personality in a detective mystery.", "dev": "ZA/UM", "pub": "ZA/UM", "year": 2019, "platform": "PC, PS4, PS5, Xbox, Switch", "genres": ["RPG", "Adventure", "Indie"], "tags": ["detective", "story-rich", "choices-matter", "dialogue-heavy", "philosophical"]},
    {"title": "Factorio", "desc": "Build and manage massive automated factories on an alien planet.", "dev": "Wube Software", "pub": "Wube Software", "year": 2020, "platform": "PC", "genres": ["Strategy", "Simulation", "Indie"], "tags": ["automation", "base-building", "complex", "addictive", "logistics"]},
    {"title": "Terraria", "desc": "Dig, fight, explore, build in this 2D action-adventure sandbox.", "dev": "Re-Logic", "pub": "Re-Logic", "year": 2011, "platform": "PC, PS4, Xbox, Switch, Mobile", "genres": ["Action", "Adventure", "Survival", "Indie"], "tags": ["sandbox", "crafting", "2d", "exploration", "boss-battles"]},
    {"title": "The Last of Us Part II", "desc": "A harrowing journey of vengeance in a post-apocalyptic world.", "dev": "Naughty Dog", "pub": "Sony", "year": 2020, "platform": "PS4, PS5, PC", "genres": ["Action", "Adventure"], "tags": ["story-rich", "post-apocalyptic", "emotional", "stealth", "cinematic"]},
    {"title": "Cyberpunk 2077", "desc": "An open-world RPG set in Night City, a megalopolis obsessed with power and body modification.", "dev": "CD Projekt Red", "pub": "CD Projekt", "year": 2020, "platform": "PC, PS5, Xbox Series X/S", "genres": ["RPG", "Action", "Open World", "Shooter"], "tags": ["cyberpunk", "futuristic", "story-rich", "open-world", "choices-matter"]},
    {"title": "Baldur's Gate 3", "desc": "A sprawling RPG based on D&D 5th Edition with deep storytelling and tactical combat.", "dev": "Larian Studios", "pub": "Larian Studios", "year": 2023, "platform": "PC, PS5, Xbox Series X/S", "genres": ["RPG", "Strategy", "Adventure"], "tags": ["dnd", "turn-based", "story-rich", "choices-matter", "co-op"]},
    {"title": "Animal Crossing: New Horizons", "desc": "Create your island paradise in this charming life simulation game.", "dev": "Nintendo", "pub": "Nintendo", "year": 2020, "platform": "Switch", "genres": ["Simulation"], "tags": ["relaxing", "cute", "creative", "life-sim", "multiplayer"]},
    {"title": "Ori and the Will of the Wisps", "desc": "A stunning action-platformer about a young spirit on a quest to save a lost owlet.", "dev": "Moon Studios", "pub": "Xbox Game Studios", "year": 2020, "platform": "PC, Xbox One, Switch", "genres": ["Platformer", "Action", "Indie"], "tags": ["beautiful", "metroidvania", "emotional", "atmospheric", "precision"]},
    {"title": "Overwatch 2", "desc": "A fast-paced team-based shooter with unique heroes and abilities.", "dev": "Blizzard Entertainment", "pub": "Blizzard", "year": 2022, "platform": "PC, PS5, Xbox, Switch", "genres": ["Shooter", "Action"], "tags": ["hero-shooter", "multiplayer", "competitive", "team-based", "colorful"]},
    {"title": "Monster Hunter: World", "desc": "Hunt massive monsters in a living, breathing ecosystem.", "dev": "Capcom", "pub": "Capcom", "year": 2018, "platform": "PC, PS4, Xbox One", "genres": ["Action", "RPG"], "tags": ["co-op", "hunting", "boss-battles", "crafting", "multiplayer"]},
    {"title": "Death Stranding", "desc": "Traverse a ravaged wasteland to reconnect a fractured society in Hideo Kojima's masterpiece.", "dev": "Kojima Productions", "pub": "Sony", "year": 2019, "platform": "PC, PS4, PS5", "genres": ["Action", "Adventure", "Open World"], "tags": ["walking-sim", "story-rich", "unique", "atmospheric", "cinematic"]},
    {"title": "Slay the Spire", "desc": "A fusion of card games and roguelikes — craft a unique deck and climb the Spire.", "dev": "MegaCrit", "pub": "MegaCrit", "year": 2019, "platform": "PC, PS4, Xbox, Switch, Mobile", "genres": ["Strategy", "Indie"], "tags": ["roguelike", "card-game", "deckbuilder", "turn-based", "addictive"]},
    {"title": "Outer Wilds", "desc": "Explore a handcrafted solar system stuck in an infinite time loop.", "dev": "Mobius Digital", "pub": "Annapurna", "year": 2019, "platform": "PC, PS4, Xbox One, Switch", "genres": ["Adventure", "Puzzle", "Indie"], "tags": ["exploration", "space", "mystery", "time-loop", "atmospheric"]},
    {"title": "It Takes Two", "desc": "A co-op adventure about a couple turned into dolls by their daughter's magic spell.", "dev": "Hazelight Studios", "pub": "EA", "year": 2021, "platform": "PC, PS5, PS4, Xbox, Switch", "genres": ["Adventure", "Platformer", "Action"], "tags": ["co-op", "creative", "story-rich", "variety", "emotional"]},
    {"title": "Valorant", "desc": "A tactical character-based 5v5 shooter where precise gunplay meets unique agent abilities.", "dev": "Riot Games", "pub": "Riot Games", "year": 2020, "platform": "PC", "genres": ["Shooter", "Action"], "tags": ["tactical", "competitive", "multiplayer", "fps", "esports"]},
    {"title": "League of Legends", "desc": "The world's most popular MOBA — team up and destroy the enemy Nexus.", "dev": "Riot Games", "pub": "Riot Games", "year": 2009, "platform": "PC", "genres": ["Strategy", "Action"], "tags": ["moba", "competitive", "multiplayer", "esports", "team-based"]},
    {"title": "Horizon Zero Dawn", "desc": "Explore a vibrant post-apocalyptic world ruled by robotic creatures.", "dev": "Guerrilla Games", "pub": "Sony", "year": 2017, "platform": "PC, PS4", "genres": ["Action", "RPG", "Open World", "Adventure"], "tags": ["robots", "post-apocalyptic", "bow-combat", "story-rich", "beautiful"]},
    {"title": "Phasmophobia", "desc": "A cooperative ghost hunting game where you use equipment to find and identify ghosts.", "dev": "Kinetic Games", "pub": "Kinetic Games", "year": 2020, "platform": "PC (VR optional)", "genres": ["Horror", "Indie"], "tags": ["co-op", "ghost", "multiplayer", "investigation", "scary"]},
    {"title": "Rocket League", "desc": "Soccer meets rocket-powered cars in this high-octane sports game.", "dev": "Psyonix", "pub": "Psyonix", "year": 2015, "platform": "PC, PS4, Xbox, Switch", "genres": ["Sports", "Racing"], "tags": ["cars", "competitive", "multiplayer", "physics", "esports"]},
    {"title": "Returnal", "desc": "A roguelike third-person shooter set on a shape-shifting alien planet.", "dev": "Housemarque", "pub": "Sony", "year": 2021, "platform": "PS5, PC", "genres": ["Shooter", "Action"], "tags": ["roguelike", "sci-fi", "bullet-hell", "atmospheric", "difficult"]},
    {"title": "Total War: Warhammer III", "desc": "Command massive armies in epic real-time battles set in the Warhammer Fantasy universe.", "dev": "Creative Assembly", "pub": "SEGA", "year": 2022, "platform": "PC", "genres": ["Strategy"], "tags": ["real-time", "fantasy", "grand-strategy", "army-management", "epic"]},
    {"title": "Persona 5 Royal", "desc": "Live a double life as a high school student and phantom thief in Tokyo.", "dev": "Atlus", "pub": "Atlus", "year": 2020, "platform": "PC, PS4, Xbox, Switch", "genres": ["RPG", "Adventure"], "tags": ["jrpg", "turn-based", "anime", "story-rich", "social-sim"]},
    {"title": "Dead Cells", "desc": "A brutal roguelike-metroidvania with tight combat and permadeath.", "dev": "Motion Twin", "pub": "Motion Twin", "year": 2018, "platform": "PC, PS4, Xbox, Switch, Mobile", "genres": ["Action", "Platformer", "Indie"], "tags": ["roguelike", "metroidvania", "pixel-art", "fast-paced", "difficult"]},
    {"title": "Among Us", "desc": "A social deduction game — find the impostor among your crewmates.", "dev": "InnerSloth", "pub": "InnerSloth", "year": 2018, "platform": "PC, Mobile, Switch, PS, Xbox", "genres": ["Indie"], "tags": ["social-deduction", "multiplayer", "party-game", "deception", "casual"]},
    {"title": "Ghost of Tsushima", "desc": "Become a samurai warrior defending Tsushima Island from the Mongol invasion.", "dev": "Sucker Punch", "pub": "Sony", "year": 2020, "platform": "PS4, PS5, PC", "genres": ["Action", "Adventure", "Open World"], "tags": ["samurai", "japanese", "beautiful", "combat", "open-world"]},
    {"title": "No Man's Sky", "desc": "Explore an infinite procedurally generated universe of planets and star systems.", "dev": "Hello Games", "pub": "Hello Games", "year": 2016, "platform": "PC, PS4, PS5, Xbox, Switch", "genres": ["Survival", "Adventure", "Open World"], "tags": ["space", "exploration", "crafting", "multiplayer", "procedural"]},
    {"title": "Cuphead", "desc": "A run-and-gun action game with stunning 1930s cartoon-style visuals.", "dev": "StudioMDHR", "pub": "StudioMDHR", "year": 2017, "platform": "PC, PS4, Xbox One, Switch", "genres": ["Action", "Platformer", "Indie"], "tags": ["difficult", "retro", "boss-battles", "co-op", "hand-drawn"]},
    {"title": "The Sims 4", "desc": "Create unique characters, build dream homes, and control every aspect of life.", "dev": "Maxis", "pub": "Electronic Arts", "year": 2014, "platform": "PC, PS4, Xbox One", "genres": ["Simulation"], "tags": ["life-sim", "creative", "building", "sandbox", "casual"]},
    {"title": "Undertale", "desc": "A RPG where you can talk your way out of every fight — or not.", "dev": "Toby Fox", "pub": "Toby Fox", "year": 2015, "platform": "PC, PS4, Switch", "genres": ["RPG", "Indie"], "tags": ["pixel-art", "story-rich", "humor", "choices-matter", "unique"]},
]


def seed():
    print("Initializing database...")
    init_db()

    conn = get_db()

    # Check if already seeded
    count = conn.execute("SELECT COUNT(*) FROM games").fetchone()[0]
    if count > 0:
        print(f"Database already has {count} games. Skipping seed.")
        conn.close()
        return

    print("Seeding genres...")
    genre_map = {}
    for name, slug in GENRES:
        conn.execute("INSERT INTO genres (name, slug) VALUES (?, ?)", (name, slug))
        genre_map[name] = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    conn.commit()

    print("Seeding games...")
    for g in GAMES:
        conn.execute("""
            INSERT INTO games (title, description, developer, publisher, release_year, platform, image_url)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (g["title"], g["desc"], g["dev"], g["pub"], g["year"], g["platform"],
              f"/static/images/game_{GAMES.index(g)+1}.jpg"))
        game_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]

        for genre_name in g["genres"]:
            if genre_name in genre_map:
                conn.execute("INSERT OR IGNORE INTO game_genres (game_id, genre_id) VALUES (?, ?)",
                             (game_id, genre_map[genre_name]))

        for tag in g["tags"]:
            conn.execute("INSERT INTO game_tags (game_id, tag) VALUES (?, ?)", (game_id, tag))

    conn.commit()

    # Create demo user
    print("Creating demo user...")
    demo_hash = generate_password_hash("demo123")
    conn.execute("INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                 ("demo", "demo@example.com", demo_hash))
    demo_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]

    # Add some ratings for demo user
    print("Adding demo ratings...")
    sample_ratings = [
        (1, 5), (3, 4), (4, 5), (5, 4), (6, 5), (8, 3),
        (11, 5), (21, 4), (22, 5), (23, 5), (27, 4), (28, 5),
    ]
    for game_id, score in sample_ratings:
        conn.execute("INSERT INTO ratings (user_id, game_id, score) VALUES (?, ?, ?)",
                     (demo_id, game_id, score))

    # Create a few more users with ratings for collaborative signals
    print("Creating synthetic users...")
    for i in range(1, 6):
        pw = generate_password_hash(f"user{i}pass")
        conn.execute("INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                     (f"gamer{i}", f"gamer{i}@example.com", pw))
        uid = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        # Random ratings
        game_ids = random.sample(range(1, len(GAMES) + 1), random.randint(8, 15))
        for gid in game_ids:
            score = random.randint(2, 5)
            conn.execute("INSERT OR IGNORE INTO ratings (user_id, game_id, score) VALUES (?, ?, ?)",
                         (uid, gid, score))

    conn.commit()

    # Recalculate all averages
    print("Calculating averages...")
    games = conn.execute("SELECT id FROM games").fetchall()
    for game in games:
        result = conn.execute(
            "SELECT AVG(score) as a, COUNT(*) as c FROM ratings WHERE game_id = ?",
            (game["id"],)
        ).fetchone()
        if result["a"]:
            conn.execute("UPDATE games SET rating_avg = ?, rating_count = ? WHERE id = ?",
                         (round(result["a"], 2), result["c"], game["id"]))
    conn.commit()
    conn.close()
    print(f"Done! Seeded {len(GAMES)} games, {len(GENRES)} genres, 6 users.")


if __name__ == "__main__":
    seed()
