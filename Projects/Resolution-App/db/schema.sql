-- Phase 1a tables. Safe to run on every start: nothing existing is changed.
-- Later phases add tables here; changing an existing table needs ALTER TABLE.

CREATE TABLE IF NOT EXISTS resolutions (
    id            integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title         text    NOT NULL CHECK (title <> ''),
    type          text    NOT NULL DEFAULT 'count',
    target        integer NOT NULL CHECK (target >= 1),
    unit          text    NOT NULL CHECK (unit <> ''),
    start_date    date    NOT NULL,
    deadline      date    NOT NULL,
    reason        text,                            -- phase 1b
    status        text    NOT NULL DEFAULT 'active',
    focus         boolean NOT NULL DEFAULT false,  -- phase 2
    created_on    date    NOT NULL,
    hidden_until  date,                            -- phase 1b: Comeback "Not now"
    CHECK (start_date <= deadline)
);

CREATE TABLE IF NOT EXISTS checkins (
    id             integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    resolution_id  integer NOT NULL REFERENCES resolutions (id) ON DELETE CASCADE,
    date           date    NOT NULL,
    amount         integer NOT NULL CHECK (amount >= 0),
    note           text    NOT NULL DEFAULT ''
);
