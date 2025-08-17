CREATE TABLE urls (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    original_url TEXT NOT NULL,
    short_code TEXT UNIQUE NOT NULL,
    alias TEXT,
    expiry DATETIME,
    password TEXT,
    is_deleted BOOLEAN DEFAULT 0,
    ab_variant TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    owner_id INTEGER,
    FOREIGN KEY(owner_id) REFERENCES users(id)
);
