
import numpy as np
import logging
from pathlib import Path

from src.document_reader import read_documents
from src.embedding import model
from src.chunking import chunk_text
from src.chunks_embedding import chunks_embedding
from src.rag import Question_Answer

from src.vector_store import (
    load_vector_store,
    save_vector_store,
    create_hashes,
    split_documents,
    get_unchanged_chunks,
    get_vector_store_path
)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


CANDIDATE_K = 10
FINAL_K = 3
THRESHOLD = 0.25


def initialize_rag(user_id):

    base_folder = Path(__file__).resolve().parent

    user_documents_folder = (
        base_folder
        / "data"
        / "users"
        / str(user_id)
        / "documents"
    )

    vector_store_path = get_vector_store_path(user_id)

    # Read only this user's documents
    documents = read_documents(user_documents_folder)

    current_hashes = create_hashes(documents)

    chunks = {}

    for filename, text in documents.items():

        chunks[filename] = chunk_text(text)


    # Check whether this user already has a vector store
    if vector_store_path.exists():

        (
            embeddings,
            chunk_texts,
            chunk_info,
            chunk_ids,
            documents_hashes
        ) = load_vector_store(vector_store_path)


        if current_hashes == documents_hashes:

            logger.info("Loaded existing Vector Store")


        else:

            unchanged, changed = split_documents(
                documents,
                documents_hashes,
                current_hashes
            )

            changed_chunks = {}

            for filename, text in changed.items():

                changed_chunks[filename] = chunk_text(text)


            if changed_chunks:

                (
                    new_embeddings,
                    new_chunk_texts,
                    new_chunk_info,
                    new_chunk_ids
                ) = chunks_embedding(model, changed_chunks)

            else:

                new_embeddings = np.array([])
                new_chunk_texts = []
                new_chunk_info = []
                new_chunk_ids = []


            (
                old_embeddings,
                old_chunk_texts,
                old_chunk_info,
                old_chunk_ids
            ) = get_unchanged_chunks(
                embeddings,
                chunk_texts,
                chunk_info,
                chunk_ids,
                unchanged
            )


            if changed_chunks:

                if old_embeddings.size == 0:

                    embeddings = new_embeddings

                else:

                    embeddings = np.concatenate(
                        [
                            old_embeddings,
                            new_embeddings
                        ]
                    )

                chunk_texts = (
                    old_chunk_texts + new_chunk_texts
                )

                chunk_info = (
                    old_chunk_info + new_chunk_info
                )

                chunk_ids = (
                    old_chunk_ids + new_chunk_ids
                )

            else:

                embeddings = old_embeddings
                chunk_texts = old_chunk_texts
                chunk_info = old_chunk_info
                chunk_ids = old_chunk_ids


            save_vector_store(
                embeddings,
                chunk_texts,
                chunk_info,
                chunk_ids,
                current_hashes,
                vector_store_path
            )

            logger.info(
                "Documents changed. New Vector Store saved."
            )


    else:

        if chunks:

            (
                embeddings,
                chunk_texts,
                chunk_info,
                chunk_ids
            ) = chunks_embedding(model, chunks)

        else:

            embeddings = np.empty(
                (0, model.get_sentence_embedding_dimension())
            )

            chunk_texts = []
            chunk_info = []
            chunk_ids = []


        save_vector_store(
            embeddings,
            chunk_texts,
            chunk_info,
            chunk_ids,
            current_hashes,
            vector_store_path
        )

        logger.info("New Vector Store saved.")


    return (
        embeddings,
        chunk_texts,
        chunk_info,
        chunk_ids
    )


if __name__ == "__main__":

    user_id = int(input("Enter user ID: "))

    (
        embeddings,
        chunk_texts,
        chunk_info,
        chunk_ids
    ) = initialize_rag(user_id)

    history = []

    while True:

        query = input("Enter Query (or exit to quit): ")

        if query.lower() == "exit":
            break

        answer, sources = Question_Answer(
            model,
            embeddings,
            chunk_texts,
            chunk_info,
            chunk_ids,
            query,
            top_k=CANDIDATE_K,
            final_k=FINAL_K,
            threshold=THRESHOLD,
            history=history
        )

        if answer is None:

            print("\nNo relevant information found in the documents.")

        else:

            print("\nAnswer:")
            print(answer)

            print("\nSources:")

            for i, filename, ids, similarity_score, rerank_score, text in sources:

                print(
                    f"[{i}] {filename} -> {ids} -> "
                    f"Similarity_score: {similarity_score * 100:.2f}% "
                    f"-> Rerank: {rerank_score:.2f}"
                )

                print("Retrieved text:", text)

            history.append((query, answer))
            history = history[-5:]
