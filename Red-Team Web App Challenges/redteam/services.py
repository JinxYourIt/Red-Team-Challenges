"""Challenge rules for the local training application."""
import ctypes
import sqlite3

from .models import BUFFER_SIZE, FLAG_SIZE, TrainingFrame


class TrainingService:
    def __init__(self, members):
        self.members = members

    def initialize(self):
        self.members.initialize()

    def search_members(self, name):
        try:
            query, rows = self.members.search_by_name_vulnerable(name)
        except sqlite3.Error:
            query = "SELECT name, card_number, account_type FROM members " f"WHERE name = '{name}'"
            return 400, {"error": "The database rejected that query.", "query": query}
        return 200, {"rows": rows, "query": query, "solved": len(rows) > 1}

    def try_overflow(self, value):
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
        message = "Maintenance access granted." if unlocked else "The panel glitches and resets. Access denied." if changed else "Access denied."
        response = {"unlocked": unlocked, "message": message}
        if unlocked:
            response["flag"] = "STEM-WEB-3697"
            response["joke_answer"] = "It left it's Windows open"
        return response

    def open_staff_menu(self, access_cookie):
        allowed = access_cookie == "staff"
        if allowed:
            return 200, {
                "allowed": True,
                "message": "Staff specials unlocked.",
                "special": "Red Team cookie code: CRUMB-42",
                "available_discount": "$1.99",
            }
        return 403, {"allowed": False, "message": "Staff access only. Check your member status."}
