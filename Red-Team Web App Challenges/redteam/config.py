"""Runtime configuration and filesystem locations."""
from dataclasses import dataclass
from pathlib import Path
import os
import sys


@dataclass(frozen=True)
class Settings:
    project_dir: Path
    views_dir: Path
    host: str
    port: int
    allowed_hosts: tuple
    database_path: Path
    open_browser: bool

    @classmethod
    def from_environment(cls):
        project_dir = Path(sys._MEIPASS) if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS") else Path(__file__).resolve().parent.parent
        if os.name == "nt":
            default_data_dir = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "RedTeamTraining"
        else:
            state_dir = Path(os.environ.get("XDG_STATE_HOME", Path.home() / ".local" / "state"))
            default_data_dir = state_dir / "red-team-training"
        data_dir = Path(os.environ.get("RED_TEAM_DATA_DIR", default_data_dir))
        database_path = Path(os.environ.get("RED_TEAM_DATABASE_PATH", data_dir / "challenge.db"))
        allowed_hosts = tuple(
            host.strip().lower()
            for host in os.environ.get("RED_TEAM_ALLOWED_HOSTS", "localhost,127.0.0.1,::1").split(",")
            if host.strip()
        )
        return cls(
            project_dir=project_dir,
            views_dir=project_dir / "views",
            host=os.environ.get("RED_TEAM_HOST", "127.0.0.1"),
            port=int(os.environ.get("PORT", os.environ.get("RED_TEAM_PORT", "8000"))),
            allowed_hosts=allowed_hosts,
            database_path=database_path,
            open_browser=os.environ.get("RED_TEAM_OPEN_BROWSER") == "1",
        )
