import os
import shutil
from fastapi import UploadFile

def save_video(file: UploadFile, session_id: str, q_no: int):
    os.makedirs("videos", exist_ok=True)
    path = f"videos/{session_id}_q{q_no}.mp4"

    with open(path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return path
