import pandas as pd
from langchain_community.document_loaders import DataFrameLoader

def extract_excel_text(file_path: str):

    df = pd.read_excel(file_path)

    # ✅ FIX 1: handle NaN values
    df = df.fillna("")

    # Convert dataframe to LangChain documents
    loader = DataFrameLoader(df, page_content_column=df.columns[0])
    documents = loader.load()

    # ✅ FIX 2: return string (not documents)
    text = "\n".join([str(doc.page_content) for doc in documents])

    return text
