from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List, Annotated # Import Annotated
from pathlib import Path
import uuid
import time
import os

from ingestion.pipeline import FilePipeline

router = APIRouter()

UPLOAD_DIR = Path("temp_uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

def generate_unique_filename(filename: str) -> str:
    safe_name = filename.replace(" ", "_")
    return f"{int(time.time())}{uuid.uuid4()}{safe_name}"

@router.post("/ingest-multiple")
async def ingest_multiple(
    # ✅ Use Annotated and list[UploadFile] to force binary format in Swagger
    files: Annotated[list[UploadFile], File(description="Upload PDF or TXT files")]
):
    temp_paths = []
    meta_map = {}

    try:
        for file in files:
            # Check if a file was actually uploaded (prevents empty slots)
            if not file.filename:
                continue

            ext = file.filename.split(".")[-1].lower()
            if ext not in ["pdf", "txt" ,"xlsx"]:
                continue

            unique_name = generate_unique_filename(file.filename)
            temp_path = UPLOAD_DIR / unique_name

            content = await file.read()
            with open(temp_path, "wb") as f:
                f.write(content)

            temp_paths.append(str(temp_path))
            meta_map[str(temp_path)] = {
                "original_name": file.filename,
                "stored_name": unique_name
            }

        if not temp_paths:
            raise HTTPException(status_code=400, detail="No valid PDF/TXT files uploaded")

        results = FilePipeline.run_multiple_parallel(temp_paths)

        final = []
        for res, path in zip(results, temp_paths):
            meta = meta_map[path]
            if "error" in res:
                final.append({**meta, "error": res["error"]})
            else:
                final.append({
                    **meta,
                    "file_type": res["file_type"],
                    "preview": res.get("content", "")[:500],
                    "length": res.get("length", 0)
                })

        return final

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Cleanup
        for path in temp_paths:
            if os.path.exists(path):
                os.remove(path)