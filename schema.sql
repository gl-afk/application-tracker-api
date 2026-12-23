PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS Company (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    website TEXT,
    UNIQUE(name)
);

CREATE TABLE IF NOT EXISTS Application (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company INTEGER NOT NULL,
    role TEXT NOT NULL,
    sent_in TEXT NOT NULL,
    link TEXT,
    notes TEXT,
    state TEXT NOT NULL,
    FOREIGN KEY (company) REFERENCES Company(id) ON DELETE CASCADE,
    CHECK (state IN ('sent', 'under_review', 'interview', 'offer', 'rejected')),
    UNIQUE (company, role, sent_in)
);

CREATE TABLE IF NOT EXISTS Interview (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    application INTEGER NOT NULL,
    i_date TEXT NOT NULL,
    type TEXT NOT NULL,
    notes TEXT,
    FOREIGN KEY (application) REFERENCES Application(id) ON DELETE CASCADE,
    CHECK (type IN ('HR', 'tech'))
);