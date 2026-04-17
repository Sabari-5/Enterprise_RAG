from langchain_community.document_loaders import TextLoader

def extract_text_file(file_path: str) -> str:
    loader = TextLoader(file_path, encoding="utf-8")
    documents = loader.load()

    text = "\n".join([doc.page_content for doc in documents])
    return text

