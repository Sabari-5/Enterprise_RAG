from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

from ingestion.loaders.pdf_loader import extract_pdf_text
from ingestion.loaders.text_loader import extract_text_file
from ingestion.loaders.excel_loader import extract_excel_text 

class FilePipeline:

    SUPPORTED_TYPES = ["pdf", "txt", "xlsx"]

    @staticmethod
    def run(file_path: str) -> dict:
        path = Path(file_path)

        # ✅ Validate file
        if not path.exists():
            raise FileNotFoundError(f"{file_path} not found")

        file_type = path.suffix.lower().replace(".", "")

        if file_type not in FilePipeline.SUPPORTED_TYPES:
            raise ValueError(f"Unsupported file type: {file_type}")

        # ✅ Route to correct extractor
        if file_type == "pdf":
            content = extract_pdf_text(str(path))
        elif file_type == "txt":
            content = extract_text_file(str(path))
        elif file_type == "xlsx":
            content = extract_excel_text(str(path))

        return {
            "file_name": path.name,
            "file_type": file_type,
            "content": content,
            "length": len(content)
        }

    # ✅ Multiple files (safe version)
    @staticmethod
    def run_multiple(file_paths: list[str]) -> list[dict]:
        results = []

        for file_path in file_paths:
            try:
                result = FilePipeline.run(file_path)
                results.append(result)

            except Exception as e:
                results.append({
                    "file_name": file_path,
                    "error": str(e)
                })

        return results

    # ✅ Parallel version (fixed)
    @staticmethod
    def run_multiple_parallel(file_paths: list[str]) -> list[dict]:
        results = []

        def safe_run(fp):
            try:
                return FilePipeline.run(fp)
            except Exception as e:
                return {
                    "file_name": fp,
                    "error": str(e)
                }

        with ThreadPoolExecutor() as executor:
            results = list(executor.map(safe_run, file_paths))

        return results
