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
    results_path: Path
    database_path: Path
    open_browser: bool

    @classmethod
    def from_environment(cls):
        project_dir = Path(sys._MEIPASS) if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS") else Path(__file__).resolve().parent.parent
        if os.name == "nt":
            default_results = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "RedTeamTraining" / "results.csv"
        else:
            state_dir = Path(os.environ.get("XDG_STATE_HOME", Path.home() / ".local" / "state"))
            default_results = state_dir / "red-team-training" / "results.csv"
        results_path = Path(os.environ.get("RED_TEAM_RESULTS_CSV", default_results))
        return cls(
            project_dir=project_dir,
            views_dir=project_dir / "views",
            host=os.environ.get("RED_TEAM_HOST", "127.0.0.1"),
            port=int(os.environ.get("PORT", os.environ.get("RED_TEAM_PORT", "8000"))),
            results_path=results_path,
            database_path=results_path.parent / "challenge.db",
            open_browser=os.environ.get("RED_TEAM_OPEN_BROWSER") == "1",
        )