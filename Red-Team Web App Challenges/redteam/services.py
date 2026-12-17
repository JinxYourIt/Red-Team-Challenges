"""Application services: challenge rules and attempt recording."""
import ctypes
import sqlite3

from .models import BUFFER_SIZE, FLAG_SIZE, TrainingFrame


class TrainingService:
    def __init__(self, members, results):
        self.members = members
        self.results = results

    def initialize(self):
        self.results.initialize()
        self.members.initialize()

    def search_members(self, participant_name, name):
        try:
            query, rows = self.members.search_by_name_vulnerable(name)
        except sqlite3.Error:
            query = "SELECT name, card_number, account_type FROM members " f"WHERE name = '{name}'"
            try_count = self.results.record_attempt(participant_name, "sql-sleuth", False)
            return 400, {"error": "The database rejected that query.", "query": query, "try_count": try_count}
        solved = len(rows) > 1
        try_count = self.results.record_attempt(participant_name, "sql-sleuth", solved)
        return 200, {"rows": rows, "query": query, "solved": solved, "try_count": try_count}

    def try_overflow(self, participant_name, value):
        payload = str(value).encode("ascii")
        frame_size = ctypes.sizeof(TrainingFrame)
        frame = TrainingFrame()
        address = ctypes.addressof(frame)
        ctypes.memset(address, ord("."), frame_size)
        ctypes.memmove(address + BUFFER_SIZE, b"LOCKED!!", FLAG_SIZE)
        ctypes.memmove(address, payload[:frame_size], min(len(payload), frame_size))
        flag = ctypes.string_at(address + BUFFER_SIZE, FLAG_SIZE)
        unlocked = flag == b"UNLOCKED"
        changed = flag != b"LOCKED!!"
        try_count = self.results.record_attempt(participant_name, "buffer-overflow", unlocked)
        message = "Maintenance access granted." if unlocked else "The panel glitches and resets. Access denied." if changed else "Access denied."
        return {"unlocked": unlocked, "try_count": try_count, "message": message}

    def open_staff_menu(self, participant_name, access_cookie):
        allowed = access_cookie == "staff"
        try_count = self.results.record_attempt(participant_name, "cookie-jar", allowed)
        if allowed:
            return 200, {"allowed": True, "message": "Staff specials unlocked.", "special": "Red Team cookie code: CRUMB-42", "try_count": try_count}
        return 403, {"allowed": False, "message": "Staff access only. Check your member status.", "try_count": try_count}