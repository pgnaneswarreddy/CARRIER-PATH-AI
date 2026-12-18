-- CareerPath AI SQLite database schema
CREATE TABLE IF NOT EXISTS profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    candidate_name TEXT,
    candidate_path TEXT,
    education TEXT,
    target_role TEXT,
    skills TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    candidate_name TEXT,
    target_role TEXT,
    company TEXT,
    status TEXT,
    applied_on TEXT
);

-- Example: count applications by status
SELECT status, COUNT(*) AS application_count
FROM applications
GROUP BY status
ORDER BY application_count DESC;
