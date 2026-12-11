"""Заполнение БД тестовыми данными. Идемпотентно."""

from werkzeug.security import generate_password_hash

from db import get_connection


GAMES = [
    ("Dota 2", 5, 5, "team"),
    ("CS2", 5, 5, "team"),
    ("Valorant", 5, 5, "team"),
    ("League of Legends", 5, 5, "team"),
    ("FIFA", 1, 1, "solo"),
    ("Standoff 2", 5, 5, "team"),
]


# nickname, email, plain_password, role
USERS = [
    ("admin", "admin@example.com", "admin12345", "admin"),
    ("organizer1", "org1@example.com", "org12345", "organizer"),
    ("organizer2", "org2@example.com", "org12345", "organizer"),
    ("player1", "p1@example.com", "player123", "player"),
    ("player2", "p2@example.com", "player123", "player"),
    ("player3", "p3@example.com", "player123", "player"),
    ("player4", "p4@example.com", "player123", "player"),
    ("captain1", "c1@example.com", "captain123", "player"),
    ("captain2", "c2@example.com", "captain123", "player"),
]


def seed():
    conn = get_connection()
    try:
        cur = conn.cursor()

        cur.execute("SELECT COUNT(*) AS cnt FROM games")
        if cur.fetchone()["cnt"] > 0:
            print("Данные уже есть — пропускаем.")
            return

        # games
        for name, size_min, size_max, fmt in GAMES:
            cur.execute(
                "INSERT INTO games (name, team_size_min, team_size_max, format) "
                "VALUES (?, ?, ?, ?)",
                (name, size_min, size_max, fmt),
            )

        # users
        for nickname, email, plain_pw, role in USERS:
            cur.execute(
                "INSERT INTO users (nickname, email, password_hash, role) "
                "VALUES (?, ?, ?, ?)",
                (nickname, email, generate_password_hash(plain_pw), role),
            )

        # id-ы
        def uid(nickname):
            cur.execute(
                "SELECT id FROM users WHERE nickname = ?",
                (nickname,),
            )
            return cur.fetchone()["id"]

        def gid(name):
            cur.execute("SELECT id FROM games WHERE name = ?", (name,))
            return cur.fetchone()["id"]

        captain1 = uid("captain1")
        captain2 = uid("captain2")
        player1 = uid("player1")
        player2 = uid("player2")
        player3 = uid("player3")
        player4 = uid("player4")
        organizer1 = uid("organizer1")
        organizer2 = uid("organizer2")

        # teams
        cur.execute(
            "INSERT INTO teams (name, captain_id, game_id) VALUES (?, ?, ?)",
            ("Team Alpha", captain1, gid("Dota 2")),
        )
        team_alpha_id = cur.lastrowid

        cur.execute(
            "INSERT INTO teams (name, captain_id, game_id) VALUES (?, ?, ?)",
            ("Team Beta", captain2, gid("CS2")),
        )
        team_beta_id = cur.lastrowid

        # team_members
        members = [
            (team_alpha_id, captain1, "captain"),
            (team_alpha_id, player1, "player"),
            (team_alpha_id, player2, "player"),
            (team_beta_id, captain2, "captain"),
            (team_beta_id, player3, "player"),
            (team_beta_id, player4, "player"),
        ]

        for team_id, user_id, role in members:
            cur.execute(
                "INSERT INTO team_members (team_id, user_id, role) VALUES (?, ?, ?)",
                (team_id, user_id, role),
            )

        # tournaments
        tournaments = [
            # title, desc, game, organizer, format, reg_type, status,
            # max, start, end
            (
                "Dota Cup Spring",
                "Весенний турнир по Dota 2 для команд.",
                gid("Dota 2"), organizer1, "single_elimination", "team",
                "draft", 8, "2026-04-15", "2026-04-20",
            ),
            (
                "CS2 Championship",
                "Открытый турнир по CS2. Призовой фонд — символический.",
                gid("CS2"), organizer1, "single_elimination", "team",
                "published", 8, "2026-05-10", "2026-05-15",
            ),
            (
                "Valorant Masters",
                "Круговой турнир по Valorant для 4 команд.",
                gid("Valorant"), organizer2, "round_robin", "team",
                "published", 4, "2026-06-01", "2026-06-10",
            ),
            (
                "FIFA Solo Cup",
                "Круговой турнир 1×1 по FIFA.",
                gid("FIFA"), organizer2, "round_robin", "solo",
                "in_progress", 4, "2026-03-01", "2026-03-05",
            ),
            (
                "LoL Old Cup",
                "Завершённый турнир по League of Legends.",
                gid("League of Legends"), organizer1,
                "single_elimination", "team",
                "completed", 4, "2025-11-01", "2025-11-05",
            ),
        ]

        for t in tournaments:
            cur.execute(
                "INSERT INTO tournaments "
                "(title, description, game_id, organizer_id, format, "
                "registration_type, status, max_participants, start_date, end_date) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                t,
            )

        # registrations
        def tid(title):
            cur.execute(
                "SELECT id FROM tournaments WHERE title = ?",
                (title,),
            )
            return cur.fetchone()["id"]

        regs = [
            # (tournament_id, team_id, user_id, status)
            (tid("Dota Cup Spring"), team_alpha_id, None, "pending"),
            (tid("CS2 Championship"), team_alpha_id, None, "approved"),
            (tid("CS2 Championship"), team_beta_id, None, "approved"),
            (tid("FIFA Solo Cup"), None, player1, "approved"),
            (tid("FIFA Solo Cup"), None, player3, "pending"),
            (tid("LoL Old Cup"), team_alpha_id, None, "approved"),
        ]

        for tournament_id, team_id, user_id, status in regs:
            cur.execute(
                "INSERT INTO registrations "
                "(tournament_id, team_id, user_id, status) "
                "VALUES (?, ?, ?, ?)",
                (tournament_id, team_id, user_id, status),
            )

        # matches / chat — пусто, заполним на занятиях 16–18

        conn.commit()
        print("seed: ok")

    finally:
        conn.close()


if __name__ == "__main__":
    seed()
