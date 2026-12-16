
import logging

from app.rag.vector_store import (
    create_vector_store,
    get_vector_store_info
)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


def main():

    print("Building TravelMate AI vector database...")

    create_vector_store()

    info = get_vector_store_info()

    print("\nVector database created successfully!\n")

    for key, value in info.items():

        print(f"{key}: {value}")


if __name__ == "__main__":

    main()
