
from sqlalchemy import text

from backend.database import engine


def get_all_associates():

    query = text("""
        SELECT
            associate_id,
            name,
            experience,
            location,
            availability_status
        FROM associates
        ORDER BY associate_id
    """)

    with engine.connect() as connection:

        result = connection.execute(query)

        return [
            dict(row._mapping)
            for row in result
        ]


def get_available_associates():

    query = text("""
        SELECT
            associate_id,
            name,
            experience,
            location,
            availability_status
        FROM associates
        WHERE availability_status = :status
        ORDER BY experience DESC
    """)

    with engine.connect() as connection:

        result = connection.execute(
            query,
            {"status": "Available"}
        )

        return [
            dict(row._mapping)
            for row in result
        ]


def count_available_associates():

    query = text("""
        SELECT COUNT(*)
        FROM associates
        WHERE availability_status = :status
    """)

    with engine.connect() as connection:

        result = connection.execute(
            query,
            {"status": "Available"}
        )

        return result.scalar_one()


if __name__ == "__main__":

    print("Total associates count:", len(get_all_associates()))

    print(
        "Available associates:",
        count_available_associates()
    )

    print("\nFirst five available associates:")

    for associate in get_available_associates()[:5]:
        print(associate)
