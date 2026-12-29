from advanced_analytics import analyze_advanced_features
from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash
)

import pandas as pd
import os
import sqlite3
import re
from collections import Counter

from werkzeug.utils import secure_filename
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from database import create_database, DATABASE
from analytics import analyze_koo_dataset


# --------------------------------------------------
# APP CONFIGURATION
# --------------------------------------------------

app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "trendscope-development-secret-change-before-deployment"
)

UPLOAD_FOLDER = "dataset"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

create_database()

sentiment_analyzer = SentimentIntensityAnalyzer()


# --------------------------------------------------
# DATABASE
# --------------------------------------------------

def get_database():
    return sqlite3.connect(DATABASE)


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def find_column(df, possible_names):
    """Find a column without depending on capitalization or spaces."""

    columns = {
        str(column).strip().lower(): column
        for column in df.columns
    }

    for name in possible_names:
        if name.lower() in columns:
            return columns[name.lower()]

    return None


def empty_dashboard_data():
    """Default values used when no dataset has been uploaded."""

    return {
        "total_posts": 0,
        "average_likes": 0,
        "filename": None,
                # Advanced Trend Analytics
        "advanced_analytics": {
            "available": False,
            "message": (
                "Upload a CSV containing date and text columns "
                "to unlock advanced trend analytics."
            ),
            "date_column": None,
            "date_range": "",
            "daily_posts": [],
            "daily_sentiment": [],
            "trend_stats": [],
            "breakouts": [],
            "root_causes": [],
            "diagnostics": {},
            "total_posts": 0,
            "dated_posts": 0,
            "undated_posts": 0
        },

        "platform_stats": [],
        "hashtag_stats": [],
        "keyword_stats": [],
        "engagement_stats": [],

        "impact_stats": [],
        "top_impact_posts": [],
        "average_impact_score": 0,

        "sentiment_stats": [],
        "sentiment_posts": [],
        "total_sentiment_posts": 0,

        "positive_sentiment_count": 0,
        "negative_sentiment_count": 0,
        "neutral_sentiment_count": 0,

        "positive_sentiment_posts": [],
        "negative_sentiment_posts": [],
        "neutral_sentiment_posts": [],

        "regional_stats": [],
        "regional_available": False,
        "regional_message": (
            "Upload a dataset containing region or location "
            "information to view regional insights."
        ),

        "business_stats": [],
        "business_posts_count": 0,
        "business_available": False,
        "business_message": (
            "Upload posts containing business-related topics "
            "to view business intelligence."
        ),

        "youth_stats": [],
        "youth_posts_count": 0,
        "youth_available": False,
        "youth_message": (
            "Upload posts containing youth-related topics "
            "to view youth intelligence."
        )
    }


def get_topic_insights(texts, keywords):
    """
    Count posts containing each topic keyword.

    These are keyword-based signals, not verified
    demographic or customer classifications.
    """

    keyword_counts = Counter()
    matching_posts = 0

    for text in texts:

        text = str(text).lower()
        matched_in_post = set()

        for keyword in keywords:

            pattern = r"\b" + re.escape(keyword) + r"\b"

            if re.search(pattern, text):
                matched_in_post.add(keyword)

        if matched_in_post:
            matching_posts += 1

            for keyword in matched_in_post:
                keyword_counts[keyword] += 1

    stats = [
        {
            "name": keyword,
            "count": count
        }
        for keyword, count in keyword_counts.most_common(8)
    ]

    return stats, matching_posts


# --------------------------------------------------
# BUILD DASHBOARD CONTEXT
# --------------------------------------------------

def build_dashboard_context(df=None, filename=None):
    """Generate dashboard statistics from a CSV dataset."""

    data = empty_dashboard_data()

    if df is None:
        return data

    # --------------------------------------------------
    # FIND TEXT COLUMN
    # --------------------------------------------------

    text_column = find_column(
        df,
        ["text", "post", "content", "caption", "message"]
    )

    if text_column is None:
        raise ValueError(
            "Your CSV must contain a text, post, content, "
            "caption or message column."
        )

    df = df.copy()

    df[text_column] = (
        df[text_column]
        .fillna("")
        .astype(str)
    )

    texts = df[text_column].tolist()

    data["total_posts"] = len(df)
    data["filename"] = filename
        # --------------------------------------------------
    # ADVANCED TREND ANALYTICS
    # --------------------------------------------------

    try:
        data["advanced_analytics"] = analyze_advanced_features(df)

    except Exception as error:
        app.logger.exception("Advanced analytics calculation failed")

        data["advanced_analytics"] = {
            "available": False,
            "message": "Advanced analytics could not be calculated.",
            "date_column": None,
            "date_range": "",
            "daily_posts": [],
            "daily_sentiment": [],
            "trend_stats": [],
            "breakouts": [],
            "root_causes": [],
            "diagnostics": {},
            "total_posts": len(df),
            "dated_posts": 0,
            "undated_posts": len(df)
        }

    # --------------------------------------------------
    # AVERAGE LIKES
    # --------------------------------------------------

    likes_column = find_column(
        df,
        ["likes", "like", "total_likes"]
    )

    if likes_column:

        likes = pd.to_numeric(
            df[likes_column],
            errors="coerce"
        ).fillna(0)

        data["average_likes"] = round(
            float(likes.mean()), 2
        )

    # --------------------------------------------------
    # PLATFORM ANALYSIS
    # --------------------------------------------------

    platform_column = find_column(
        df,
        ["platform", "social_media", "source"]
    )

    if platform_column:

        platform_counts = (
            df[platform_column]
            .dropna()
            .astype(str)
            .str.strip()
        )

        platform_counts = platform_counts[
            platform_counts != ""
        ].value_counts()

        total_platform_posts = int(platform_counts.sum())

        for name, count in platform_counts.items():

            percentage = (
                count / total_platform_posts * 100
                if total_platform_posts else 0
            )

            data["platform_stats"].append({
                "name": name,
                "count": int(count),
                "percentage": round(percentage, 1),
                "bar_width": round(percentage, 1)
            })

    # --------------------------------------------------
    # SENTIMENT ANALYSIS
    # --------------------------------------------------

    sentiment_counts = {
        "Positive": 0,
        "Negative": 0,
        "Neutral": 0
    }

    sentiment_colors = {
        "Positive": "#22c55e",
        "Negative": "#ef4444",
        "Neutral": "#a78bfa"
    }

    for text_value in texts:

        if not text_value.strip():
            continue

        scores = sentiment_analyzer.polarity_scores(
            text_value
        )

        compound = scores["compound"]

        if compound >= 0.05:
            sentiment = "Positive"

        elif compound <= -0.05:
            sentiment = "Negative"

        else:
            sentiment = "Neutral"

        sentiment_counts[sentiment] += 1

        post_record = {
            "text": text_value[:500],
            "sentiment": sentiment,
            "score": round(compound, 3)
        }

        if len(data["sentiment_posts"]) < 10:
            data["sentiment_posts"].append(post_record)

        if sentiment == "Positive":

            data["positive_sentiment_count"] += 1

            if len(data["positive_sentiment_posts"]) < 25:
                data["positive_sentiment_posts"].append(post_record)

        elif sentiment == "Negative":

            data["negative_sentiment_count"] += 1

            if len(data["negative_sentiment_posts"]) < 25:
                data["negative_sentiment_posts"].append(post_record)

        else:

            data["neutral_sentiment_count"] += 1

            if len(data["neutral_sentiment_posts"]) < 25:
                data["neutral_sentiment_posts"].append(post_record)

    data["total_sentiment_posts"] = sum(
        sentiment_counts.values()
    )

    if data["total_sentiment_posts"] > 0:

        for name, count in sentiment_counts.items():

            total = data["total_sentiment_posts"]
            percentage = count / total * 100

            data["sentiment_stats"].append({
                "name": name,
                "count": count,
                "percentage": round(percentage, 1),
                "bar_width": round(percentage, 1),
                "color": sentiment_colors[name]
            })

    # --------------------------------------------------
    # HASHTAG ANALYSIS
    # --------------------------------------------------

    hashtag_counter = Counter()

    hashtag_column = find_column(
        df,
        ["hashtag", "hashtags"]
    )

    if hashtag_column:

        for value in df[hashtag_column].dropna():

            hashtags = re.findall(
                r"#\w+",
                str(value).lower()
            )

            hashtag_counter.update(hashtags)

    else:

        for text_value in texts:

            hashtags = re.findall(
                r"#\w+",
                text_value.lower()
            )

            hashtag_counter.update(hashtags)

    data["hashtag_stats"] = [
        {
            "name": hashtag,
            "count": count
        }
        for hashtag, count in hashtag_counter.most_common(10)
    ]

    # --------------------------------------------------
    # KEYWORD ANALYSIS
    # --------------------------------------------------

    stop_words = {
        "the", "and", "for", "are", "but", "not",
        "you", "your", "with", "this", "that",
        "have", "has", "was", "were", "from",
        "they", "their", "them", "our", "out",
        "about", "into", "just", "very", "more",
        "some", "what", "when", "where", "will",
        "would", "could", "should", "been", "being",
        "also", "than", "then", "there", "here",
        "how", "why", "who", "all", "can", "get",
        "got", "its", "it's", "one", "two", "via",
        "www", "http", "https"
    }

    keyword_counter = Counter()

    for text_value in texts:

        words = re.findall(
            r"\b[a-zA-Z]{3,}\b",
            text_value.lower()
        )

        for word in words:

            if word not in stop_words:
                keyword_counter[word] += 1

    data["keyword_stats"] = [
        {
            "name": word,
            "count": count
        }
        for word, count in keyword_counter.most_common(10)
    ]

    # --------------------------------------------------
    # ENGAGEMENT ANALYSIS
    # --------------------------------------------------

    engagement_columns = [
        ("Likes", ["likes", "like", "total_likes"]),
        ("Comments", ["comments", "comment", "total_comments"]),
        ("Shares", ["shares", "share", "total_shares"])
    ]

    for label, aliases in engagement_columns:

        column = find_column(df, aliases)

        if column:

            values = pd.to_numeric(
                df[column],
                errors="coerce"
            ).fillna(0)

            data["engagement_stats"].append({
                "name": label,
                "count": round(float(values.mean()), 2)
            })

    # --------------------------------------------------
    # ENGAGEMENT-WEIGHTED IMPACT ANALYSIS
    # --------------------------------------------------

    likes_column = find_column(
        df,
        ["likes", "like", "total_likes"]
    )

    comments_column = find_column(
        df,
        ["comments", "comment", "total_comments"]
    )

    shares_column = find_column(
        df,
        ["shares", "share", "total_shares"]
    )

    post_id_column = find_column(
        df,
        ["post_id", "id", "postid"]
    )

    platform_column = find_column(
        df,
        ["platform", "social_media", "source"]
    )

    if likes_column or comments_column or shares_column:

        likes_values = (
            pd.to_numeric(
                df[likes_column],
                errors="coerce"
            ).fillna(0)
            if likes_column else pd.Series(0, index=df.index)
        )

        comments_values = (
            pd.to_numeric(
                df[comments_column],
                errors="coerce"
            ).fillna(0)
            if comments_column else pd.Series(0, index=df.index)
        )

        shares_values = (
            pd.to_numeric(
                df[shares_column],
                errors="coerce"
            ).fillna(0)
            if shares_column else pd.Series(0, index=df.index)
        )

        weighted_scores = (
            likes_values * 1
            + comments_values * 2
            + shares_values * 3
        )

        maximum_score = float(weighted_scores.max())

        if maximum_score > 0:

            impact_scores = (
                weighted_scores / maximum_score * 100
            )

        else:

            impact_scores = pd.Series(0, index=df.index)

        data["average_impact_score"] = round(
            float(impact_scores.mean()), 2
        )

        impact_records = []

        for index in df.index:

            post_id = (
                str(df.at[index, post_id_column])
                if post_id_column else str(index + 1)
            )

            platform = (
                str(df.at[index, platform_column])
                if platform_column else "Unknown"
            )

            impact_records.append({
                "post_id": post_id,
                "platform": platform,
                "likes": int(likes_values.at[index]),
                "comments": int(comments_values.at[index]),
                "shares": int(shares_values.at[index]),
                "weighted_engagement": round(
                    float(weighted_scores.at[index]), 2
                ),
                "impact_score": round(
                    float(impact_scores.at[index]), 2
                )
            })

        impact_records.sort(
            key=lambda item: item["impact_score"],
            reverse=True
        )

        data["top_impact_posts"] = impact_records[:10]

        data["impact_stats"] = [
            {
                "name": "High Impact",
                "count": int((impact_scores >= 70).sum())
            },
            {
                "name": "Medium Impact",
                "count": int(
                    (
                        (impact_scores >= 30)
                        & (impact_scores < 70)
                    ).sum()
                )
            },
            {
                "name": "Low Impact",
                "count": int((impact_scores < 30).sum())
            }
        ]

    # --------------------------------------------------
    # GLOBAL INTELLIGENCE
    # --------------------------------------------------

    # Global insights use the overall statistics above.
    # No live external social-media data is being claimed.

    # --------------------------------------------------
    # REGIONAL INTELLIGENCE
    # --------------------------------------------------

    region_column = find_column(
        df,
        [
            "region",
            "location",
            "city",
            "state",
            "country"
        ]
    )

    if region_column:

        region_values = (
            df[region_column]
            .dropna()
            .astype(str)
            .str.strip()
        )

        region_values = region_values[
            region_values != ""
        ]

        region_counts = region_values.value_counts()

        total_regions = int(region_counts.sum())

        for region, count in region_counts.head(10).items():

            percentage = (
                count / total_regions * 100
                if total_regions else 0
            )

            data["regional_stats"].append({
                "name": region,
                "count": int(count),
                "percentage": round(percentage, 1)
            })

        data["regional_available"] = bool(
            data["regional_stats"]
        )

        if not data["regional_available"]:

            data["regional_message"] = (
                "The location column does not contain "
                "usable regional information."
            )

    else:

        data["regional_message"] = (
            "Your CSV does not contain a Region, Location, "
            "City, State or Country column. Upload a dataset "
            "with location information to view regional trends."
        )

    # --------------------------------------------------
    # BUSINESS INTELLIGENCE
    # --------------------------------------------------

    business_keywords = [
        "business", "brand", "customer", "product",
        "service", "sales", "marketing", "shopping",
        "delivery", "price", "quality", "review",
        "company", "startup", "finance", "investment",
        "ecommerce", "support", "complaint", "refund",
        "purchase", "store", "retail", "advertising",
        "promotion", "entrepreneur", "profit", "market"
    ]

    (
        data["business_stats"],
        data["business_posts_count"]
    ) = get_topic_insights(
        texts,
        business_keywords
    )

    data["business_available"] = bool(
        data["business_stats"]
    )

    if not data["business_available"]:

        data["business_message"] = (
            "No business-related keyword signals were "
            "found in the uploaded posts."
        )

    # --------------------------------------------------
    # YOUTH INTELLIGENCE
    # --------------------------------------------------

    youth_keywords = [
        "student", "school", "college", "university",
        "exam", "study", "education", "gaming",
        "game", "esports", "fashion", "style",
        "trend", "music", "dance", "technology",
        "tech", "app", "smartphone", "creator",
        "influencer", "career", "job", "youth",
        "teenager", "campus", "learning", "sports",
        "entertainment", "movie", "fitness"
    ]

    (
        data["youth_stats"],
        data["youth_posts_count"]
    ) = get_topic_insights(
        texts,
        youth_keywords
    )

    data["youth_available"] = bool(
        data["youth_stats"]
    )

    if not data["youth_available"]:

        data["youth_message"] = (
            "No youth-related keyword signals were "
            "found in the uploaded posts."
        )

    return data


# --------------------------------------------------
# LOAD PREVIOUSLY UPLOADED DATASET
# --------------------------------------------------

def get_uploaded_dashboard_context():

    if not session.get("dataset_uploaded_this_login"):
        return empty_dashboard_data()

    filename = session.get("uploaded_filename")

    if not filename:
        return empty_dashboard_data()

    filepath = os.path.join(
        app.config["UPLOAD_FOLDER"],
        filename
    )

    if not os.path.isfile(filepath):
        return empty_dashboard_data()

    try:

        df = pd.read_csv(filepath)

        return build_dashboard_context(df, filename)

    except Exception as error:

        print("DATA LOAD ERROR:", repr(error))
        return empty_dashboard_data()


# --------------------------------------------------
# HOME
# --------------------------------------------------

@app.route("/")
def home():

    if "user_id" in session:
        return redirect(url_for("dashboard"))

    return redirect(url_for("login"))


# --------------------------------------------------
# REGISTER
# --------------------------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        user_name = request.form.get(
            "name", ""
        ).strip()

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get(
            "password", ""
        )

        if not user_name or not email or not password:

            flash("Please fill in all fields.", "error")

            return render_template("register.html")

        if len(password) < 8:

            flash(
                "Password must contain at least 8 characters.",
                "error"
            )

            return render_template("register.html")

        password_hash = generate_password_hash(password)

        connection = get_database()
        cursor = connection.cursor()

        try:

            cursor.execute(
                """
                INSERT INTO users (name, email, password)
                VALUES (?, ?, ?)
                """,
                (user_name, email, password_hash)
            )

            connection.commit()

            flash(
                "Registration successful. Please log in.",
                "success"
            )

            return redirect(url_for("login"))

        except sqlite3.IntegrityError:

            flash(
                "This email is already registered.",
                "error"
            )

        finally:

            connection.close()

    return render_template("register.html")


# --------------------------------------------------
# LOGIN
# --------------------------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get(
            "password", ""
        )

        connection = get_database()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT id, name, password
            FROM users
            WHERE email = ?
            """,
            (email,)
        )

        user = cursor.fetchone()

        connection.close()

        if user and check_password_hash(
            user[2], password
        ):

            session["user_id"] = user[0]
            session["user_name"] = user[1]

            # Start every login with an empty dashboard.
            session.pop("uploaded_filename", None)
            session["dataset_uploaded_this_login"] = False

            session.permanent = True

            return redirect(url_for("dashboard"))

        flash(
            "Invalid email or password.",
            "error"
        )

    return render_template("login.html")


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    context = get_uploaded_dashboard_context()
    context["user_name"] = session.get("user_name")

    return render_template(
        "dashboard.html",
        **context
    )


# --------------------------------------------------
# INTELLIGENCE MODULE PAGES
# --------------------------------------------------

def render_intelligence_page(
    module_key,
    module_title,
    module_subtitle,
    module_description
):

    context = get_uploaded_dashboard_context()

    context.update({
        "user_name": session.get("user_name"),
        "module_key": module_key,
        "module_title": module_title,
        "module_subtitle": module_subtitle,
        "module_description": module_description
    })

    return render_template(
        "intelligence.html",
        **context
    )


@app.route("/intelligence/global")
def global_intelligence():

    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_intelligence_page(
        "global",
        "Global Intelligence",
        "WORLDWIDE OVERVIEW",
        "Explore overall social media discussions, "
        "platform distribution, trending hashtags "
        "and popular keywords in your uploaded dataset."
    )


@app.route("/intelligence/regional")
def regional_intelligence():

    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_intelligence_page(
        "regional",
        "Regional Intelligence",
        "LOCATION-BASED INSIGHTS",
        "Explore conversations and location-based "
        "patterns found in your uploaded dataset."
    )


@app.route("/intelligence/business")
def business_intelligence():

    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_intelligence_page(
        "business",
        "Business Intelligence",
        "BUSINESS AND MARKET INSIGHTS",
        "Explore business-related discussions, "
        "product topics and customer-related signals."
    )


@app.route("/intelligence/youth")
def youth_intelligence():

    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_intelligence_page(
        "youth",
        "Youth Intelligence",
        "YOUTH INTEREST DISCOVERY",
        "Explore education, gaming, fashion, music, "
        "technology and other youth-related topics."
    )


# --------------------------------------------------
# ENGAGEMENT IMPACT INTELLIGENCE
# --------------------------------------------------

@app.route("/intelligence/impact")
def impact_intelligence():

    if "user_id" not in session:
        return redirect(url_for("login"))

    context = get_uploaded_dashboard_context()

    return render_template(
        "impact_intelligence.html",
        impact_stats=context["impact_stats"],
        top_impact_posts=context["top_impact_posts"],
        average_impact_score=context["average_impact_score"],
        total_posts=context["total_posts"]
    )

# --------------------------------------------------
# ADVANCED TREND INTELLIGENCE
# --------------------------------------------------

@app.route("/intelligence/advanced")
def advanced_intelligence():

    if "user_id" not in session:
        return redirect(url_for("login"))

    advanced_data = {
        "available": False,
        "message": (
            "Upload a CSV containing date and text columns "
            "to unlock advanced trend analytics."
        ),
        "date_column": None,
        "date_range": "",
        "daily_posts": [],
        "daily_sentiment": [],
        "trend_stats": [],
        "breakouts": [],
        "root_causes": [],
        "diagnostics": {},
        "total_posts": 0,
        "dated_posts": 0,
        "undated_posts": 0
    }

    if session.get("dataset_uploaded_this_login"):

        filename = session.get("uploaded_filename")

        if filename:
            filepath = os.path.join(
                app.config["UPLOAD_FOLDER"],
                filename
            )

            if os.path.isfile(filepath):

                try:
                    df = pd.read_csv(
                        filepath,
                        encoding="utf-8-sig"
                    )

                    advanced_data = analyze_advanced_features(df)

                except Exception:
                    app.logger.exception(
                        "Advanced trend intelligence failed"
                    )

                    advanced_data["message"] = (
                        "Advanced analytics could not be loaded. "
                        "Please check your dataset."
                    )

    return render_template(
        "advanced_intelligence.html",
        advanced=advanced_data,
        user_name=session.get("user_name")
    )
# --------------------------------------------------
# KOO INTELLIGENCE
# --------------------------------------------------

@app.route("/intelligence/koo")
def koo_intelligence():

    if "user_id" not in session:
        return redirect(url_for("login"))

    try:

        koo_data = analyze_koo_dataset()

        return render_template(
            "koo_intelligence.html",
            summary=koo_data["summary"],
            top_post_creators=koo_data["top_post_creators"],
            top_rekoo_users=koo_data["top_rekoo_users"],
            most_commented_posts=koo_data["most_commented_posts"],
            top_rekoo_received=koo_data["top_rekoo_received"],
            interaction_edges=koo_data["interaction_edges"],
            limitations=koo_data["limitations"]
        )

    except Exception:

        app.logger.exception("Koo analysis failed")

        return (
            "Koo analysis could not be loaded. "
            "Check the Flask terminal for the error."
        ), 500


# --------------------------------------------------
# LOGOUT
# --------------------------------------------------

@app.route("/logout")
def logout():

    session.clear()

    flash(
        "You have been logged out successfully.",
        "success"
    )

    return redirect(url_for("login"))


# --------------------------------------------------
# UPLOAD DATASET
# --------------------------------------------------

@app.route("/upload", methods=["POST"])
def upload():

    if "user_id" not in session:
        return redirect(url_for("login"))

    # Clear previous dataset before processing a new upload.
    session.pop("uploaded_filename", None)
    session["dataset_uploaded_this_login"] = False

    context = empty_dashboard_data()
    context["user_name"] = session.get("user_name")

    if "file" not in request.files:
        context["error"] = "Please select a CSV file."
        return render_template("dashboard.html", **context)

    file = request.files["file"]

    if file.filename == "":
        context["error"] = "No file selected."
        return render_template("dashboard.html", **context)

    if not file.filename.lower().endswith(".csv"):
        context["error"] = "Only CSV files are supported."
        return render_template("dashboard.html", **context)

    filename = secure_filename(file.filename)

    if not filename:
        context["error"] = "Invalid filename."
        return render_template("dashboard.html", **context)

    filepath = os.path.join(
        app.config["UPLOAD_FOLDER"],
        filename
    )

    try:
        file.save(filepath)

        df = pd.read_csv(
            filepath,
            encoding="utf-8-sig"
        )

        if df.empty:
            context["error"] = "The uploaded CSV file is empty."
            return render_template("dashboard.html", **context)

        context = build_dashboard_context(df, filename)

        # Activate dataset only after successful analysis.
        session["uploaded_filename"] = filename
        session["dataset_uploaded_this_login"] = True

        context["user_name"] = session.get("user_name")
        context["success"] = (
            "Dataset uploaded and analyzed successfully!"
        )

        return render_template("dashboard.html", **context)

    except Exception as error:
        app.logger.exception("UPLOAD ERROR")
        context["user_name"] = session.get("user_name")
        context["error"] = (
            "Unable to analyze the dataset. "
            "Please check your CSV file and try again."
        )

        return render_template("dashboard.html", **context)

# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":

    app.run(debug=True)
