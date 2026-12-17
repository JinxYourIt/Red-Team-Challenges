"""SQLite adapters for the fictional challenge data."""
import sqlite3


SEED_MEMBERS = (
    ("John Smith", "4111 1111 1111 1111", "Everyday Visa · •••• 1111"),
    ("Jane Doe", "5555 5555 5555 4444", "Rewards Mastercard · •••• 4444"),
    ("Alex Rivera", "4000 0000 0000 0002", "Student Visa · •••• 0002"),
    ("George Pierce", "STEM-WEB-3288", "Training Account · •••• 3288"),
)


class MemberRepository:
    """SQLite adapter; raw SQL interpolation is intentionally vulnerable for the exercise."""
    def __init__(self, path):
        self.path = path

    def initialize(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.path) as connection:
            connection.execute("DROP TABLE IF EXISTS participants")
            connection.execute("DROP TABLE IF EXISTS challenge_completions")
            connection.execute("DROP TABLE IF EXISTS challenge_attempts")
            connection.execute("""CREATE TABLE IF NOT EXISTS members (
                id INTEGER PRIMARY KEY, name TEXT NOT NULL, card_number TEXT NOT NULL,
                account_type TEXT NOT NULL
            )""")
            connection.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_members_name ON members (name)")
            connection.executemany(
                "INSERT OR IGNORE INTO members (name, card_number, account_type) VALUES (?, ?, ?)",
                SEED_MEMBERS,
            )

    def search_by_name_vulnerable(self, name):
        query = "SELECT name, card_number, account_type FROM members " f"WHERE name = '{name}'"
        with sqlite3.connect(self.path) as connection:
            connection.row_factory = sqlite3.Row
            rows = [dict(row) for row in connection.execute(query).fetchall()]
        return query, rows
