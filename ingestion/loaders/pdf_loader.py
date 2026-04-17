from langchain_community.document_loaders import PyPDFLoader

def extract_pdf_text(file_path: str) -> str:
    loader = PyPDFLoader(file_path)
    documents = loader.load()

    text = "\n".join([doc.page_content for doc in documents])
    return text

