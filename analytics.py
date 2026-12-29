import os
import json
import sqlite3
import pandas as pd
# --------------------------------------------------
# TRENDSCOPE AI - KOO DATASET ANALYTICS
# --------------------------------------------------

DEFAULT_KOO_DATASET_PATH = (
    r"C:\Users\admin\Downloads\kooCharacterizationDataset_old"
    r"\KooCharacterizationData"
)

CHUNK_SIZE = 100_000


def _create_tables(connection):
    """Create temporary tables for memory-efficient aggregation."""

    tables = [
        "user_posts",
        "rekoo_received",
        "rekoo_given",
        "rekoo_edges",
        "commented_posts",
        "commenters"
    ]

    for table in tables:
        connection.execute(f"DROP TABLE IF EXISTS {table}")

    connection.executescript("""
        CREATE TABLE user_posts (
            user_id TEXT PRIMARY KEY,
            total INTEGER NOT NULL
        );

        CREATE TABLE rekoo_received (
            user_id TEXT PRIMARY KEY,
            total INTEGER NOT NULL
        );

        CREATE TABLE rekoo_given (
            user_id TEXT PRIMARY KEY,
            total INTEGER NOT NULL
        );

        CREATE TABLE rekoo_edges (
            source TEXT NOT NULL,
            target TEXT NOT NULL,
            total INTEGER NOT NULL,
            PRIMARY KEY (source, target)
        );

        CREATE TABLE commented_posts (
            post_id TEXT PRIMARY KEY,
            total INTEGER NOT NULL
        );

        CREATE TABLE commenters (
            user_id TEXT PRIMARY KEY,
            total INTEGER NOT NULL
        );
    """)

    connection.commit()


def _add_counts(connection, table, column, values):
    """Add grouped counts to a SQLite table."""

    counts = values.value_counts()

    rows = [
        (str(key), int(value))
        for key, value in counts.items()
        if str(key).strip()
    ]

    if not rows:
        return

    connection.executemany(
        f"""
        INSERT INTO {table} ({column}, total)
        VALUES (?, ?)
        ON CONFLICT({column})
        DO UPDATE SET total = total + excluded.total
        """,
        rows
    )


def _top_results(connection, table, column, limit=10):
    """Return the most frequent values from a table."""

    rows = connection.execute(
        f"""
        SELECT {column}, total
        FROM {table}
        ORDER BY total DESC
        LIMIT ?
        """,
        (limit,)
    ).fetchall()

    return [
        {
            "user_id" if column in ("user_id", "source")
            else "post_id": row[0],
            "total": int(row[1])
        }
        for row in rows
    ]


def analyze_koo_dataset(
    data_dir=DEFAULT_KOO_DATASET_PATH,
    chunksize=CHUNK_SIZE
):
    """
    Analyze the Koo research dataset using chunked CSV processing.

    Returns actual counts and chart-ready results.
    No timestamps, likes, sentiment, or locations are invented.
    """

    required_files = {
        "users": "users.csv",
        "posts": "posts.csv",
        "rekoos": "rekoos.csv",
        "comments": "comments.csv"
    }

    for filename in required_files.values():
        full_path = os.path.join(data_dir, filename)

        if not os.path.isfile(full_path):
            raise FileNotFoundError(
                f"Required Koo dataset file not found: {full_path}"
            )
                # Check whether previously calculated results can be reused.
    cache_json_path = os.path.join(
        data_dir,
        ".koo_analysis_results.json"
    )

    source_files = {
        filename: {
            "size": os.path.getsize(os.path.join(data_dir, filename)),
            "modified": os.path.getmtime(os.path.join(data_dir, filename))
        }
        for filename in required_files.values()
    }

    if os.path.isfile(cache_json_path):
        try:
            with open(cache_json_path, "r", encoding="utf-8") as file:
                cached_data = json.load(file)

            if cached_data.get("source_files") == source_files:
                print("Loading saved Koo analysis results...")
                return cached_data["result"]

        except (OSError, ValueError, KeyError):
            print("Saved cache unavailable. Rebuilding Koo analysis...")

    cache_path = os.path.join(
        data_dir,
        ".koo_analysis_cache.sqlite"
    )

    connection = sqlite3.connect(cache_path)

    try:
        _create_tables(connection)

        # ------------------------------------------
        # 1. COUNT USERS
        # ------------------------------------------

        total_users = 0

        for chunk in pd.read_csv(
            os.path.join(data_dir, "users.csv"),
            usecols=["users"],
            dtype=str,
            chunksize=chunksize,
            keep_default_na=False
        ):
            total_users += int(
                chunk["users"].astype(str).str.strip().ne("").sum()
            )

        # ------------------------------------------
        # 2. ANALYZE POSTS
        # ------------------------------------------

        total_posts = 0

        for chunk in pd.read_csv(
            os.path.join(data_dir, "posts.csv"),
            usecols=["user_id", "post_id"],
            dtype=str,
            chunksize=chunksize,
            keep_default_na=False
        ):
            total_posts += len(chunk)

            _add_counts(
                connection,
                "user_posts",
                "user_id",
                chunk["user_id"]
            )

            connection.commit()

        # ------------------------------------------
        # 3. ANALYZE REKOOS
        # ------------------------------------------

        total_rekoos = 0

        for chunk in pd.read_csv(
            os.path.join(data_dir, "rekoos.csv"),
            usecols=["creatorId", "reKooById"],
            dtype=str,
            chunksize=chunksize,
            keep_default_na=False
        ):
            total_rekoos += len(chunk)

            _add_counts(
                connection,
                "rekoo_received",
                "user_id",
                chunk["creatorId"]
            )

            _add_counts(
                connection,
                "rekoo_given",
                "user_id",
                chunk["reKooById"]
            )

            edge_counts = (
                chunk.groupby(
                    ["creatorId", "reKooById"]
                )
                .size()
                .reset_index(name="total")
            )

            connection.executemany(
                """
                INSERT INTO rekoo_edges (source, target, total)
                VALUES (?, ?, ?)
                ON CONFLICT(source, target)
                DO UPDATE SET total = total + excluded.total
                """,
                [
                    (str(row.creatorId), str(row.reKooById), int(row.total))
                    for row in edge_counts.itertuples(index=False)
                    if str(row.creatorId).strip()
                    and str(row.reKooById).strip()
                ]
            )

            connection.commit()

        # ------------------------------------------
        # 4. ANALYZE COMMENTS
        # ------------------------------------------

        total_comments = 0

        for chunk in pd.read_csv(
            os.path.join(data_dir, "comments.csv"),
            usecols=["parentKuContentId", "creatorId"],
            dtype=str,
            chunksize=chunksize,
            keep_default_na=False
        ):
            total_comments += len(chunk)

            _add_counts(
                connection,
                "commented_posts",
                "post_id",
                chunk["parentKuContentId"]
            )

            _add_counts(
                connection,
                "commenters",
                "user_id",
                chunk["creatorId"]
            )

            connection.commit()

        # ------------------------------------------
        # 5. PREPARE RESULTS
        # ------------------------------------------

        unique_post_creators = connection.execute(
            "SELECT COUNT(*) FROM user_posts"
        ).fetchone()[0]

        unique_rekoo_creators = connection.execute(
            "SELECT COUNT(*) FROM rekoo_given"
        ).fetchone()[0]

        unique_commenters = connection.execute(
            "SELECT COUNT(*) FROM commenters"
        ).fetchone()[0]

        top_post_creators = _top_results(
            connection, "user_posts", "user_id"
        )

        top_rekoo_received = _top_results(
            connection, "rekoo_received", "user_id"
        )

        top_rekoo_users = _top_results(
            connection, "rekoo_given", "user_id"
        )

        top_commenters = _top_results(
            connection, "commenters", "user_id"
        )

        most_commented_posts = _top_results(
            connection, "commented_posts", "post_id"
        )

        edge_rows = connection.execute("""
            SELECT source, target, total
            FROM rekoo_edges
            ORDER BY total DESC
            LIMIT 20
        """).fetchall()

        interaction_edges = [
            {
                "source": row[0],
                "target": row[1],
                "total": int(row[2])
            }
            for row in edge_rows
        ]

       
        # ------------------------------------------
        # 6. SAVE AND RETURN DASHBOARD DATA
        # ------------------------------------------

        result = {
            "success": True,
            "dataset_name": "Koo Characterization Dataset",

            "summary": {
                "total_users": int(total_users),
                "total_posts": int(total_posts),
                "total_rekoos": int(total_rekoos),
                "total_comments": int(total_comments),
                "unique_post_creators": int(unique_post_creators),
                "unique_rekoo_users": int(unique_rekoo_creators),
                "unique_commenters": int(unique_commenters)
            },

            "top_post_creators": top_post_creators,
            "top_rekoo_received": top_rekoo_received,
            "top_rekoo_users": top_rekoo_users,
            "top_commenters": top_commenters,
            "most_commented_posts": most_commented_posts,
            "interaction_edges": interaction_edges,

            "limitations": [
                "The dataset does not contain post text for sentiment analysis.",
                "The dataset does not contain timestamps for time-based trend analysis.",
                "The dataset does not provide likes or regional information."
            ]
        }

        # Save results so future page visits do not
        # need to process millions of CSV records again.
        temporary_cache = cache_json_path + ".tmp"

        with open(temporary_cache, "w", encoding="utf-8") as file:
            json.dump(
                {
                    "source_files": source_files,
                    "result": result
                },
                file
            )

        os.replace(temporary_cache, cache_json_path)

        print("Koo analysis results saved successfully.")

        return result

    finally:
        connection.close()
