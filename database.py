from supabase import create_client


def get_supabase_client(url, key):
    """Create and return a Supabase client."""
    return create_client(url, key)



def get_categories(supabase):
    """Fetch all quiz categories."""
    response = (supabase.table("categories").select("*").order("name").execute())
    return response.data


def get_questions(supabase, category_id=None):
    """Fetch quiz questions, optionally filtered by category."""
    query = supabase.table("questions").select("*")

    if category_id is not None:
        query = query.eq("category_id", category_id)

    response = query.execute()
    return response.data


def save_quiz_attempt(supabase, user_id, score, total_questions, category_id=None):
    """Save a completed quiz attempt."""
    response = supabase.table("quiz_attempts").insert({
        "user_id": user_id,
        "category_id": category_id,
        "score": score,
        "total_questions": total_questions
    }).execute()

    return response.data[0]["attempt_id"]




def create_profile(supabase, username):
    """Create a new user profile."""
    response = supabase.table("profiles").insert({
        "username": username
    }).execute()

    return response.data[0]


def get_profile(supabase, username):
    """Fetch a user profile by username."""
    response = (
        supabase.table("profiles")
        .select("*")
        .eq("username", username)
        .execute()
    )

    return response.data[0] if response.data else None

def get_leaderboard(supabase, limit=10):
    """Fetch leaderboard sorted by best round score and total score."""

    attempts = (
        supabase.table("quiz_attempts")
        .select("user_id, score, total_questions")
        .execute()
        .data
    )

    profiles = (
        supabase.table("profiles")
        .select("user_id, username")
        .execute()
        .data
    )

    usernames = {
        profile["user_id"]: profile["username"]
        for profile in profiles
    }

    leaderboard = {}

    for attempt in attempts:
        user_id = attempt["user_id"]
        score = attempt["score"]
        total_questions = attempt["total_questions"]

        if user_id not in leaderboard:
            leaderboard[user_id] = {
                "username": usernames.get(user_id, "Unknown"),
                "best_score": score,
                "best_total_questions": total_questions,
                "total_score": 0
            }

        if score > leaderboard[user_id]["best_score"]:
            leaderboard[user_id]["best_score"] = score
            leaderboard[user_id]["best_total_questions"] = total_questions

        leaderboard[user_id]["total_score"] += score

    results = sorted(
        leaderboard.values(),
        key=lambda player: (
            player["best_score"],
            player["total_score"]
        ),
        reverse=True
    )

    for position, player in enumerate(results, start=1):
        player["position"] = position

    return results[:limit]


def sync_questions(supabase, edited_questions):
    """Synchronize questions with the edited table.
        Handles comparison with database, inserts, updates and deletes where needed. """

    current_questions = get_questions(supabase)

    current_ids = {q["question_id"] for q in current_questions}
    edited_ids = {q["question_id"] for q in edited_questions if q.get("question_id") is not None}

    # Delete removed questions
    deleted_ids = current_ids - edited_ids

    for question_id in deleted_ids:
        supabase.table("questions").delete().eq(
            "question_id", question_id
        ).execute()

    # Insert new questions and update existing ones
    for question in edited_questions:
        data = {
            "category_id": question["category_id"],
            "question_text": question["question_text"],
            "question_type": question["question_type"],
            "options": question["options"],
            "correct_answer": question["correct_answer"]
        }

        if question.get("question_id") is None:
            supabase.table("questions").insert(data).execute()
        else:
            supabase.table("questions").update(data).eq(
                "question_id", question["question_id"]
            ).execute()


def add_category(supabase, name):
    """Add a new quiz category."""
    response = supabase.table("categories").insert({
        "name": name
    }).execute()

    return response.data[0]

def add_question(supabase, question):
    """Add a new quiz question."""
    data = {
        "category_id": question["category_id"],
        "question_text": question["question_text"],
        "question_type": "mcq",
        "options": question["options"],
        "correct_answer": question["correct_answer"]
    }

    response = supabase.table("questions").insert(data).execute()
    return response.data[0]


def save_category_stats(supabase, stats):
    """Saves the category stats from a finished round."""
    response = (
        supabase
        .table("quiz_category_stats")
        .insert(stats)
        .execute()
    )
    return response.data


def get_progress_data(supabase, user_id):
    """Fetch quiz and category results for an individual player."""

    attempts = (
        supabase.table("quiz_attempts")
        .select("attempt_id, completed_at, score, total_questions")
        .eq("user_id", user_id)
        .order("completed_at")
        .execute()
        .data
    )

    category_stats = (
        supabase.table("quiz_category_stats")
        .select("attempt_id, category_id, correct_answers, wrong_answers")
        .eq("user_id", user_id)
        .execute()
        .data
    )

    categories = (
        supabase.table("categories")
        .select("category_id, name")
        .order("name")
        .execute()
        .data
    )

    return {
        "attempts": attempts,
        "category_stats": category_stats,
        "categories": categories
    }


def get_global_progress_data(supabase):
    """Fetch quiz, category and player data for the global dashboard."""
    page_size = 1000

    attempts = []
    start = 0

    while True:
        response = (
            supabase.table("quiz_attempts")
            .select("attempt_id, completed_at, score, total_questions")
            .order("attempt_id")
            .range(start, start + page_size - 1)
            .execute()
        )
        attempts.extend(response.data)

        if len(response.data) < page_size:
            break

        start += page_size

    category_stats = []
    start = 0

    while True:
        response = (
            supabase.table("quiz_category_stats")
            .select("attempt_id, category_id, correct_answers, wrong_answers")
            .order("attempt_id")
            .order("category_id")
            .range(start, start + page_size - 1)
            .execute()
        )
        category_stats.extend(response.data)

        if len(response.data) < page_size:
            break

        start += page_size

    # Fetch all players
    profiles = []
    start = 0

    while True:
        response = (
            supabase.table("profiles")
            .select("user_id")
            .order("user_id")
            .range(start, start + page_size - 1)
            .execute()
        )
        profiles.extend(response.data)

        if len(response.data) < page_size:
            break

        start += page_size

    categories = (supabase.table("categories").select("category_id, name").order("name").execute().data)

    return {"attempts": attempts,"category_stats": category_stats,"profiles": profiles,"categories": categories}