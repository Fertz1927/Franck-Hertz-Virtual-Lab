from pathlib import Path
from fastapi.staticfiles import StaticFiles
from backend.main import app

app.mount('/lab', StaticFiles(directory=Path(__file__).resolve().parent / 'frontend', html=True), name='lab')

from fastapi.responses import RedirectResponse

@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/lab/")
