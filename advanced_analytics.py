
import re
from collections import Counter

import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


analyzer = SentimentIntensityAnalyzer()


STOP_WORDS = {
    "this", "that", "with", "from", "have", "your", "they",
    "them", "their", "about", "after", "more", "great",
    "very", "much", "just", "been", "does", "will", "would",
    "could", "should", "into", "than", "when", "what",
    "where", "which", "while", "need", "like", "finally",
    "because", "there", "here", "helpful", "simple",
    "also", "some", "only", "then", "these", "those",
    "being", "were", "was", "are", "is", "and", "but",
    "for", "not", "you", "our", "out", "all", "can",
    "get", "got", "one", "two", "how", "why", "its",
    "it's", "im", "i'm", "ive", "i've", "dont", "don't",
    "doesnt", "doesn't", "really", "today", "tomorrow",
    "yesterday", "make", "made", "using", "used", "want",
    "wanted", "know", "think", "thing", "things", "still",
    "even", "well", "good", "bad", "many", "every", "each",
    "new", "best", "first", "last", "next", "back",
    "going", "come", "came", "try", "trying", "clearly",
    "real", "less", "quite", "now","today", "tomorrow", "yesterday", "really",
"thing", "things", "good", "great", "best",
"first", "last", "next", "back", "using",
"used", "make", "made", "want", "wanted",
"know", "think", "still", "even"
}


def find_column(df, names):
    columns = {
        str(column).strip().lower(): column
        for column in df.columns
    }

    for name in names:
        if name.lower() in columns:
            return columns[name.lower()]

    return None


def classify_sentiment(text):
    score = analyzer.polarity_scores(str(text))["compound"]

    if score >= 0.05:
        return "Positive"

    if score <= -0.05:
        return "Negative"

    return "Neutral"


def extract_topics(text, hashtag_value=""):
    topics = set()

    combined_text = (
        str(text) + " " + str(hashtag_value)
    ).lower()

    hashtags = re.findall(
        r"#([a-z0-9_]{2,})",
        combined_text
    )

    for tag in hashtags:
        topics.add(tag)

    words = re.findall(
        r"\b[a-z][a-z0-9]{3,}\b",
        combined_text
    )

    for word in words:
        if word not in STOP_WORDS and not word.isdigit():
            topics.add(word)

    return topics


def analyze_advanced_features(df):
    """Calculate trends, breakouts, root causes and diagnostics."""

    result = {
        "available": False,
        "message": "",
        "date_column": None,
        "date_range": "",
        "daily_posts": [],
        "daily_sentiment": [],
        "trend_stats": [],
        "breakouts": [],
        "root_causes": [],
        "diagnostics": {},
        "total_posts": len(df) if df is not None else 0,
        "dated_posts": 0,
        "undated_posts": 0
    }

    if df is None or df.empty:
        result["message"] = (
            "Upload a dataset to begin advanced analysis."
        )
        return result

    df = df.copy()

    # --------------------------------------------------
    # FIND REQUIRED COLUMNS
    # --------------------------------------------------

    date_column = find_column(
        df,
        [
            "created_at", "created_date", "timestamp",
            "date", "post_date", "published_at"
        ]
    )

    text_column = find_column(
        df,
        ["text", "post", "content", "caption", "message"]
    )

    hashtag_column = find_column(
        df,
        ["hashtag", "hashtags"]
    )

    platform_column = find_column(
        df,
        ["platform", "social_media", "source"]
    )

    if date_column is None:
        result["message"] = (
            "No date column was found. Add a created_at column."
        )
        return result

    if text_column is None:
        result["message"] = (
            "A text, post, content, caption or message column is required."
        )
        return result

    # --------------------------------------------------
    # CLEAN DATA
    # --------------------------------------------------

    df["_analysis_text"] = (
        df[text_column]
        .fillna("")
        .astype(str)
        .str.strip()
    )

    raw_dates = (
        df[date_column]
        .astype("string")
        .str.strip()
    )

    parsed_dates = pd.to_datetime(
        raw_dates,
        errors="coerce",
        utc=True,
        format="ISO8601"
    )

    missing_dates = parsed_dates.isna()

    if missing_dates.any():
        parsed_dates.loc[missing_dates] = pd.to_datetime(
            raw_dates.loc[missing_dates],
            errors="coerce",
            utc=True,
            format="mixed",
            dayfirst=True
        )

    df["_analysis_date"] = parsed_dates

    # Preserve every uploaded post for diagnostics.
    all_posts_df = df.copy()

    # Keep only valid dates for trend analysis.
    df = df[df["_analysis_date"].notna()].copy()

    result["dated_posts"] = len(df)

    result["undated_posts"] = (
        result["total_posts"] - result["dated_posts"]
    )

    result["date_column"] = str(date_column)

    if df.empty:
        result["message"] = (
            "The date column exists, but no valid dates were found."
        )
        return result

    df["_day"] = df["_analysis_date"].dt.strftime("%Y-%m-%d")

    result["date_range"] = (
        df["_analysis_date"].min().strftime("%Y-%m-%d")
        + " to "
        + df["_analysis_date"].max().strftime("%Y-%m-%d")
    )

    result["available"] = True

    # --------------------------------------------------
    # DAILY POST ACTIVITY
    # --------------------------------------------------

    daily_counts = (
        df.groupby("_day")
        .size()
        .sort_index()
    )

    result["daily_posts"] = [
        {
            "date": str(date),
            "count": int(count)
        }
        for date, count in daily_counts.items()
    ]

    # --------------------------------------------------
    # SENTIMENT ANALYSIS
    # --------------------------------------------------

    sentiment_records = []

    for _, row in df.iterrows():
        text = row["_analysis_text"]

        if not text.strip():
            continue

        sentiment_records.append({
            "date": row["_day"],
            "sentiment": classify_sentiment(text)
        })

    if sentiment_records:
        sentiment_df = pd.DataFrame(sentiment_records)

        grouped = (
            sentiment_df.groupby(["date", "sentiment"])
            .size()
            .unstack(fill_value=0)
            .sort_index()
        )

        for label in ["Positive", "Negative", "Neutral"]:
            if label not in grouped.columns:
                grouped[label] = 0

        result["daily_sentiment"] = [
            {
                "date": str(date),
                "positive": int(row["Positive"]),
                "negative": int(row["Negative"]),
                "neutral": int(row["Neutral"])
            }
            for date, row in grouped.iterrows()
        ]

    # --------------------------------------------------
    # EXTRACT TOPICS
    # --------------------------------------------------

    topic_rows = []

    for _, row in df.iterrows():

        text = row["_analysis_text"]

        hashtag_value = (
            row[hashtag_column]
            if hashtag_column
            else ""
        )

        topics = extract_topics(text, hashtag_value)

        platform = (
            str(row[platform_column])
            if platform_column and pd.notna(row[platform_column])
            else "Unknown"
        )

        for topic in topics:
            topic_rows.append({
                "date": row["_day"],
                "topic": topic,
                "text": text[:300],
                "platform": platform
            })

    if not topic_rows:
        result["message"] = (
            "Dates were found, but no meaningful topics were extracted. "
            "Daily activity and sentiment results are still available."
        )

    else:
        topic_df = pd.DataFrame(topic_rows)

        # --------------------------------------------------
        # ADAPTIVE COMPARISON WINDOWS
        # --------------------------------------------------

        earliest = df["_analysis_date"].min().normalize()
        latest = df["_analysis_date"].max().normalize()

        midpoint = earliest + (latest - earliest) / 2

        previous_topics = topic_df[
            pd.to_datetime(
                topic_df["date"],
                utc=True
            ) <= midpoint
        ]

        recent_topics = topic_df[
            pd.to_datetime(
                topic_df["date"],
                utc=True
            ) > midpoint
        ]

        if recent_topics.empty:
            recent_topics = topic_df.tail(
                max(1, len(topic_df) // 2)
            )

            previous_topics = topic_df.drop(
                recent_topics.index
            )

        recent_counts = Counter(recent_topics["topic"])
        previous_counts = Counter(previous_topics["topic"])

        all_topics = (
            set(recent_counts) | set(previous_counts)
        )

        trend_records = []

        for topic in all_topics:

            recent = recent_counts.get(topic, 0)
            previous = previous_counts.get(topic, 0)

            change = recent - previous

            if previous > 0:
                growth = (
                    (recent - previous) / previous
                ) * 100
            else:
                growth = None

            if previous == 0 and recent > 0:
                status = "New Topic"
            elif change > 0:
                status = "Growing"
            elif change < 0:
                status = "Declining"
            else:
                status = "Stable"

            trend_records.append({
                "topic": topic,
                "recent_posts": recent,
                "previous_posts": previous,
                "change": change,
                "growth_percentage": (
                    round(growth, 1)
                    if growth is not None
                    else None
                ),
                "status": status
            })

        trend_records.sort(
            key=lambda item: (
                item["change"],
                item["recent_posts"]
            ),
            reverse=True
        )

        result["trend_stats"] = trend_records[:15]

        # --------------------------------------------------
        # BREAKOUT DETECTION
        # --------------------------------------------------

        for item in trend_records:

            recent = item["recent_posts"]
            previous = item["previous_posts"]
            growth = item["growth_percentage"]

            if (
                previous >= 1
                and recent >= 2
                and growth is not None
                and growth >= 50
            ):
                result["breakouts"].append({
                    "topic": item["topic"],
                    "recent_posts": recent,
                    "previous_posts": previous,
                    "growth_percentage": growth,
                    "status": "Potential Breakout"
                })

        result["breakouts"].sort(
            key=lambda item: item["growth_percentage"],
            reverse=True
        )

        # --------------------------------------------------
        # ROOT-CAUSE ANALYSIS
        # --------------------------------------------------

        rising_topics = [
            item for item in trend_records
            if item["change"] > 0
        ]

        selected_topics = []

        for item in result["breakouts"]:
            selected_topics.append(item["topic"])

        for item in rising_topics:
            if item["topic"] not in selected_topics:
                selected_topics.append(item["topic"])

        for topic in selected_topics[:5]:

            matching = recent_topics[
                recent_topics["topic"] == topic
            ].drop_duplicates(subset=["text"])

            platforms = Counter(matching["platform"])
            sentiment_counts = Counter()

            for text in matching["text"]:
                sentiment_counts[
                    classify_sentiment(text)
                ] += 1

            trend_item = next(
                item for item in trend_records
                if item["topic"] == topic
            )

            result["root_causes"].append({
                "topic": topic,
                "growth_percentage": (
                    trend_item["growth_percentage"]
                    if trend_item["growth_percentage"] is not None
                    else "New topic"
                ),
                "post_count": len(matching),
                "platforms": [
                    {
                        "name": name,
                        "count": count
                    }
                    for name, count in platforms.most_common(5)
                ],
                "sentiment": dict(sentiment_counts),
                "sample_posts": (
                    matching["text"].head(3).tolist()
                )
            })

    # --------------------------------------------------
    # MODEL DIAGNOSTICS
    # --------------------------------------------------

    total_texts = len(all_posts_df)

    nonempty_texts = int(
        all_posts_df["_analysis_text"].str.strip().ne("").sum()
    )

    diagnostic_sentiments = [
        classify_sentiment(text)
        for text in all_posts_df["_analysis_text"]
        if str(text).strip()
    ]

    diagnostic_counts = Counter(diagnostic_sentiments)

    result["diagnostics"] = {
        "analyzer": "VADER SentimentIntensityAnalyzer",
        "total_posts": total_texts,
        "analyzed_posts": nonempty_texts,
        "empty_text_posts": total_texts - nonempty_texts,
        "coverage_percentage": round(
            nonempty_texts / total_texts * 100,
            1
        ) if total_texts else 0,
        "positive": diagnostic_counts.get("Positive", 0),
        "negative": diagnostic_counts.get("Negative", 0),
        "neutral": diagnostic_counts.get("Neutral", 0),
        "accuracy_available": False,
        "accuracy_note": (
            "Accuracy cannot be calculated without manually labelled "
            "ground-truth sentiment data. VADER is a lexicon and "
            "rule-based analyzer, not a trained classifier."
        )
    }

    if not result["message"]:
        result["message"] = (
            "Analysis completed using the uploaded dataset."
        )

    return result
