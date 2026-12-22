import sys
from pathlib import Path

from dotenv import load_dotenv

PROJECT_FOLDER = Path(__file__).parent.parent

# The evals test the agent's own prompt and model, which live in server/.
sys.path.insert(0, str(PROJECT_FOLDER / "server"))
load_dotenv(PROJECT_FOLDER / ".env")
