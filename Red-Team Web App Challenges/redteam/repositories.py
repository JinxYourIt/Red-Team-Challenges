"""Persistence adapters for the challenge database and attempt CSV."""
import csv
import sqlite3
import threading
from datetime import datetime, timezone



RESULT_FIELDS = ("participant_name", "machine_name", "challenge_id", "result", "try_count", "completed_at_utc")
SEED_MEMBERS = (
    ("John Smith", "4111 1111 1111 1111", "Everyday Visa · •••• 1111"),
    ("Jane Doe", "5555 5555 5555 4444", "Rewards Mastercard · •••• 4444"),
    ("Alex Rivera", "4000 0000 0000 0002", "Student Visa · •••• 0002"),
)


class ResultsRepository:
    def __init__(self, path, machine_name):
        self.path = path
        self.machine_name = machine_name
        self._lock = threading.Lock()
        self._attempt_counts = {}

    def initialize(self):
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            if not self.path.exists():
                with self.path.open("w", newline="", encoding="utf-8") as stream:
                    csv.DictWriter(stream, fieldnames=RESULT_FIELDS).writeheader()

            with self.path.open("r", newline="", encoding="utf-8") as stream:
                reader = csv.DictReader(stream)
                fieldnames = reader.fieldnames or []
                rows = list(reader)

            if "participant_code" in fieldnames and "participant_name" not in fieldnames:
                fieldnames = ["participant_name" if field == "participant_code" else field for field in fieldnames]
                for row in rows:
                    row["participant_name"] = row.pop("participant_code", "")
                temporary_path = self.path.with_suffix(self.path.suffix + ".tmp")
                with temporary_path.open("w", newline="", encoding="utf-8") as stream:
                    writer = csv.DictWriter(stream, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(rows)
                temporary_path.replace(self.path)

            for row in rows:
                key = (row.get("participant_name", ""), row.get("challenge_id", ""))
                try:
                    self._attempt_counts[key] = max(self._attempt_counts.get(key, 0), int(row.get("try_count", "0")))
                except ValueError:
                    continue
        except OSError as error:
            raise RuntimeError(f"Cannot write results to {self.path}. Check folder permissions or set RED_TEAM_RESULTS_CSV.") from error

    def record_attempt(self, participant_name, challenge_id, succeeded):
        key = (participant_name, challenge_id)
        with self._lock:
            try_count = self._attempt_counts.get(key, 0) + 1
            row = {
                "participant_name": participant_name,
                "machine_name": self.machine_name,
                "challenge_id": challenge_id,
                "result": "success" if succeeded else "fail",
                "try_count": try_count,
                "completed_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            }
            try:
                with self.path.open("a", newline="", encoding="utf-8") as stream:
                    csv.DictWriter(stream, fieldnames=RESULT_FIELDS).writerow(row)
            except OSError as error:
                raise RuntimeError("Could not write the challenge result to the CSV file.") from error
            self._attempt_counts[key] = try_count
            return try_count


class MemberRepository:
    """SQLite adapter; its raw SQL interpolation is intentionally vulnerable for SQL Sleuth."""
    def __init__(self, path):
        self.path = path

    def initialize(self):
        with sqlite3.connect(self.path) as connection:
            connection.execute("""CREATE TABLE IF NOT EXISTS members (
                id INTEGER PRIMARY KEY, name TEXT NOT NULL, card_number TEXT NOT NULL,
                account_type TEXT NOT NULL
            )""")
            if connection.execute("SELECT COUNT(*) FROM members").fetchone()[0] == 0:
                connection.executemany("INSERT INTO members (name, card_number, account_type) VALUES (?, ?, ?)", SEED_MEMBERS)

    def search_by_name_vulnerable(self, name):
        query = "SELECT name, card_number, account_type FROM members " f"WHERE name = '{name}'"
        with sqlite3.connect(self.path) as connection:
            connection.row_factory = sqlite3.Row
            rows = [dict(row) for row in connection.execute(query).fetchall()]
        return query, rows