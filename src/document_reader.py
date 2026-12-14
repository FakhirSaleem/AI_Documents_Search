
from pathlib import Path


def read_documents(folder_path):

    documents = {}

    folder_path = Path(folder_path)

    if not folder_path.exists():
        return documents

    for file in folder_path.glob("*.txt"):

        with open(file, "r", encoding="utf-8") as f:
            documents[file.name] = f.read()

    return documents
