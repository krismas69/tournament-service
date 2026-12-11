-- Tournament Service — схема БД.
-- Идемпотентна: CREATE TABLE IF NOT EXISTS.

PRAGMA foreign_keys = ON;


-- 1. users
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nickname VARCHAR(20) NOT NULL UNIQUE
        CHECK (length(nickname) <= 20),
    email VARCHAR(120) NOT NULL UNIQUE
        CHECK (length(email) <= 120),
    password_hash VARCHAR(255) NOT NULL
        CHECK (length(password_hash) <= 255),
    role TEXT NOT NULL DEFAULT 'player'
        CHECK (role IN ('player', 'organizer', 'admin')),
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- 2. games (справочник дисциплин)
CREATE TABLE IF NOT EXISTS games (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(120) NOT NULL UNIQUE
        CHECK (length(name) <= 120),
    team_size_min INTEGER NOT NULL DEFAULT 1,
    team_size_max INTEGER NOT NULL DEFAULT 1,
    format TEXT NOT NULL DEFAULT 'team'
        CHECK (format IN ('solo', 'team')),
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (team_size_min >= 1),
    CHECK (team_size_max >= team_size_min),
    CHECK (
        (format = 'solo' AND team_size_min = 1 AND team_size_max = 1)
        OR (format = 'team' AND team_size_min >= 2)
    )
);
-- 3. teams
-- captain_id — денормализация ради быстрых запросов;
-- канонический источник — team_members.role='captain'.
CREATE TABLE IF NOT EXISTS teams (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(120) NOT NULL UNIQUE
        CHECK (length(name) <= 120),
    captain_id INTEGER NOT NULL,
    game_id INTEGER NOT NULL,
    logo VARCHAR(255) NULL
        CHECK (length(logo) <= 255),
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (captain_id) REFERENCES users(id) ON DELETE RESTRICT,
    FOREIGN KEY (game_id) REFERENCES games(id) ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS idx_teams_game ON teams(game_id);


-- 4. team_members — состав команды
CREATE TABLE IF NOT EXISTS team_members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    team_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    role TEXT NOT NULL DEFAULT 'player'
        CHECK (role IN ('captain', 'player')),
    joined_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE (team_id, user_id),
    UNIQUE (user_id)
);
-- 5. tournaments
CREATE TABLE IF NOT EXISTS tournaments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title VARCHAR(120) NOT NULL
        CHECK (length(title) <= 120),
    description TEXT NOT NULL,
    game_id INTEGER NOT NULL,
    organizer_id INTEGER NOT NULL,
    format TEXT NOT NULL
        CHECK (format IN ('single_elimination', 'round_robin')),
    registration_type TEXT NOT NULL
        CHECK (registration_type IN ('team', 'solo')),
    status TEXT NOT NULL DEFAULT 'draft'
        CHECK (status IN (
            'draft', 'published', 'in_progress',
            'completed', 'cancelled'
        )),
    max_participants INTEGER NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    banner VARCHAR(255) NULL
        CHECK (length(banner) <= 255),
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (game_id) REFERENCES games(id) ON DELETE RESTRICT,
    FOREIGN KEY (organizer_id) REFERENCES users(id) ON DELETE RESTRICT,
    CHECK (end_date >= start_date),
    CHECK (max_participants >= 2)
);

CREATE INDEX IF NOT EXISTS idx_tournaments_status
    ON tournaments(status);

CREATE INDEX IF NOT EXISTS idx_tournaments_status_date
    ON tournaments(status, start_date);


-- 6. registrations — заявки: либо от команды, либо от одного игрока
CREATE TABLE IF NOT EXISTS registrations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tournament_id INTEGER NOT NULL,
    team_id INTEGER NULL,
    user_id INTEGER NULL,
    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN (
            'pending', 'approved', 'rejected', 'withdrawn'
        )),
    rejection_reason VARCHAR(255) NULL
        CHECK (length(rejection_reason) <= 255),
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (tournament_id) REFERENCES tournaments(id) ON DELETE CASCADE,
    FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CHECK (
        (team_id IS NOT NULL AND user_id IS NULL) OR
        (team_id IS NULL AND user_id IS NOT NULL)
    )
);

CREATE INDEX IF NOT EXISTS idx_reg_tournament_status
    ON registrations(tournament_id, status);

CREATE INDEX IF NOT EXISTS idx_reg_user
    ON registrations(user_id);

CREATE INDEX IF NOT EXISTS idx_reg_team
    ON registrations(team_id);
    -- 7. matches — сетка турнира
-- Уточнение ТЗ: ссылаемся на registrations, а не на teams/users.
-- participant*_type не нужен — тип определяется турниром.
CREATE TABLE IF NOT EXISTS matches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tournament_id INTEGER NOT NULL,
    round_number INTEGER NOT NULL,
    match_number INTEGER NOT NULL,
    registration1_id INTEGER NULL,
    registration2_id INTEGER NULL,
    winner_registration_id INTEGER NULL,
    score1 INTEGER NULL,
    score2 INTEGER NULL,
    status TEXT NOT NULL DEFAULT 'scheduled'
        CHECK (status IN (
            'scheduled', 'played', 'walkover', 'cancelled'
        )),
    next_match_id INTEGER NULL,
    scheduled_at DATETIME NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (tournament_id)
        REFERENCES tournaments(id) ON DELETE CASCADE,
    FOREIGN KEY (registration1_id)
        REFERENCES registrations(id) ON DELETE SET NULL,
    FOREIGN KEY (registration2_id)
        REFERENCES registrations(id) ON DELETE SET NULL,
    FOREIGN KEY (winner_registration_id)
        REFERENCES registrations(id) ON DELETE SET NULL,
    FOREIGN KEY (next_match_id)
        REFERENCES matches(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_matches_tournament_round
    ON matches(tournament_id, round_number, match_number);

CREATE INDEX IF NOT EXISTS idx_matches_next
    ON matches(next_match_id);


-- 8. chat_threads — канал «участник ↔ организатор турнира»
CREATE TABLE IF NOT EXISTS chat_threads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tournament_id INTEGER NOT NULL,
    participant_user_id INTEGER NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (tournament_id)
        REFERENCES tournaments(id) ON DELETE CASCADE,
    FOREIGN KEY (participant_user_id)
        REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE (tournament_id, participant_user_id)
);


-- 9. chat_messages
CREATE TABLE IF NOT EXISTS chat_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    thread_id INTEGER NOT NULL,
    sender_id INTEGER NOT NULL,
    text TEXT NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (thread_id)
        REFERENCES chat_threads(id) ON DELETE CASCADE,
    FOREIGN KEY (sender_id)
        REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_chat_messages_thread_created
    ON chat_messages(thread_id, created_at);
    -- Автоматическое обновление updated_at

CREATE TRIGGER IF NOT EXISTS trg_users_updated_at
AFTER UPDATE ON users
FOR EACH ROW
WHEN NEW.updated_at = OLD.updated_at
BEGIN
    UPDATE users
    SET updated_at = CURRENT_TIMESTAMP
    WHERE id = NEW.id;
END;


CREATE TRIGGER IF NOT EXISTS trg_tournaments_updated_at
AFTER UPDATE ON tournaments
FOR EACH ROW
WHEN NEW.updated_at = OLD.updated_at
BEGIN
    UPDATE tournaments
    SET updated_at = CURRENT_TIMESTAMP
    WHERE id = NEW.id;
END;


CREATE TRIGGER IF NOT EXISTS trg_registrations_updated_at
AFTER UPDATE ON registrations
FOR EACH ROW
WHEN NEW.updated_at = OLD.updated_at
BEGIN
    UPDATE registrations
    SET updated_at = CURRENT_TIMESTAMP
    WHERE id = NEW.id;
END;