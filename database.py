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

def get_leaderboard(supabase, category_id=None, limit=10):
    """Fetch the best quiz result for each user."""
    query = supabase.table("quiz_attempts").select("*")

    if category_id is not None:
        query = query.eq("category_id", category_id)

    attempts = query.execute().data
    profiles = supabase.table("profiles").select("user_id, username").execute().data

    usernames = {profile["user_id"]: profile["username"] for profile in profiles}

    best_results = {}

    for attempt in attempts:
        user_id = attempt["user_id"]
        total = attempt["total_questions"]

        if total == 0:
            continue

        percentage = attempt["score"] / total * 100

        if user_id not in best_results or percentage > best_results[user_id]["percentage"]:
            best_results[user_id] = {
                "username": usernames.get(user_id, "Unknown"),
                "score": attempt["score"],
                "total_questions": total,
                "percentage": percentage,
                "completed_at": attempt["completed_at"]
            }

    leaderboard = sorted(
        best_results.values(),
        key=lambda result: result["percentage"],
        reverse=True
    )

    return leaderboard[:limit]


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