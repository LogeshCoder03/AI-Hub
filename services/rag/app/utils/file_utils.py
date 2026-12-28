from pathlib import Path
from core.config import settings

def get_safe_upload_path(filename:str)->Path:
    base_dir=settings.UPLOAD_DIR.resolve()
    file_path=(base_dir/filename).resolve()

    try:
        file_path.relative_to(base_dir)
    except ValueError:
        raise ValueError("Access outside upload directory is not allowed")
    return file_path