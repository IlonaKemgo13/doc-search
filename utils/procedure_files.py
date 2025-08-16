from pathlib import Path

_STORAGE_DIR = Path(__file__).resolve().parent.parent / "storage" / "procedures"

def save_procedure_content(procedure_id: int, html: str) -> None:
    _STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    file_path = _STORAGE_DIR / f"{procedure_id}.html"
    file_path.write_text(html or "", encoding="utf-8")

def load_procedure_content(procedure_id: int) -> str:
    file_path = _STORAGE_DIR / f"{procedure_id}.html"
    return file_path.read_text(encoding="utf-8") if file_path.exists() else ""