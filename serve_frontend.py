from pathlib import Path
from fastapi.staticfiles import StaticFiles
from backend.main import app

app.mount('/lab', StaticFiles(directory=Path(__file__).resolve().parent / 'frontend', html=True), name='lab')
