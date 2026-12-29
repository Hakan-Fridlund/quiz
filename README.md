# Python Quiz Application 🧠

An interactive quiz application built with Python and Streamlit, featuring multiple-choice and open-ended questions, randomized question selection, category filtering, user scores, and administrative functionality.

The project originally started as a command-line application and is now being extended into a graphical web application using Streamlit.

The long-term goal is to deploy the application on **Streamlit Community Cloud** and use **Supabase** as the database for persistent storage of quiz questions and high scores.

## ✨ Planned Features

### 🎮 Quiz functionality

- **Multiple question types:** Support for multiple-choice and open-ended questions.
- **Randomized questions:** Shuffle questions before each quiz.
- **Category selection:** Choose between Mathematics, Nature, Geography, or a mixed quiz.
- **Custom quiz length:** Select how many questions to answer.
- **Case-insensitive answers:** Answers are not affected by letter casing.
- **Score tracking:** Keep track of correct answers and quiz results.
- **Replay option:** Restart the quiz after completing a round.
- **Input validation:** Handle unexpected or invalid user input.

### ⚙️ Admin functionality

- **Admin interface:** A dedicated section for administrative tasks.
- **Question management:** Add, display, and remove quiz questions.
- **High-score management:** View and manage the leaderboard.
- **Access control:** Restrict administrative functionality to authorized users.

### 🏆 High-score system

- Store and retrieve high scores from a persistent database.
- Display the top five scores.
- Maintain a leaderboard across application sessions.
- Update scores when new qualifying results are submitted.

## 🖥️ User Interfaces

The project contains an original command-line implementation and a new graphical interface under development.

### 🌐 Streamlit web interface

The primary focus of the project is developing an interactive web application using Streamlit.

Planned functionality includes:

- Interactive quiz interface.
- Multi-step forms and navigation.
- Session state management using `st.session_state`.
- Dedicated administrative interface.
- Persistent storage through Supabase.
- Online deployment using Streamlit Community Cloud.

The web interface will be developed separately in `app.py`, reusing the existing quiz functionality where appropriate.

### 💻 Command-line interface (CLI)

The original command-line application is retained in `quiz.py`.

It supports the original quiz functionality, administrative features, and command-line arguments using Python's `argparse` module.

Run the original application with:

```bash
python quiz.py
```

You can also provide a username directly:

```bash
python quiz.py --name "Alex"
python quiz.py --name "Admin"
```

## ☁️ Deployment and Database

The planned web application will use the following services:

- **Streamlit Community Cloud:** Hosting and deployment of the Streamlit application.
- **Supabase:** Cloud-based database for storing quiz questions, high scores, and other application data.
- **GitHub:** Source code management and version control.

This architecture separates the application code from its persistent data storage, allowing quiz data and scores to remain available across application restarts and deployments.

## 🗄️ Database schema

The application uses a PostgreSQL database hosted on Supabase. Row Level Security (RLS) is enabled on all tables.

| Table | Description | Relationships | Public access |
|---|---|---|---|
| `profiles` | Stores user profiles and unique usernames. | One-to-many with `quiz_attempts`. | Read |
| `categories` | Stores quiz categories. | One-to-many with `questions` and `quiz_attempts`. | Read |
| `questions` | Stores questions, answer options (JSONB), question types (`mcq` or `open`) and correct answers. | Many-to-one with `categories`; one-to-many with `question_answers`. | None |
| `quiz_attempts` | Stores completed quizzes, scores and completion dates. | Many-to-one with `profiles` and optionally `categories`; one-to-many with `question_answers`. | None |
| `question_answers` | Stores individual answers submitted during quiz attempts. | Many-to-one with `quiz_attempts` and `questions`. | None |

Public leaderboards will be implemented separately to expose only the information required for ranking.

## 📁 Project Structure

```text
quiz/
│
├── app.py                  # Streamlit user interface
├── quiz.py                 # Original CLI implementation
├── quiz_questions.pkl      # Original question storage
├── quiz_highscore.json     # Original high-score storage
├── requirements.txt        # Project dependencies
└── README.md
```

The file-based storage belongs to the original CLI implementation. The planned Streamlit version will use Supabase for persistent cloud storage.

## 🛠️ Technical Implementation

The original application was developed with a focus on object-oriented programming, defensive coding, file handling, and maintainability.

The project also explores additional concepts through the development of the Streamlit interface.

### Core Python concepts

- **Object-oriented programming (OOP):** Classes, constructors, class methods, and instance methods.
- **Inheritance:** Specialized question classes inherit from a common Question base class.
- **Defensive programming:** Input validation and error handling.
- **File handling:** JSON and Pickle serialization.
- **Command-line interface:** Argument handling with `argparse`.
- **Data structures:** Lists, dictionaries, and tuples.
- **Control flow:** Loops, conditional statements, and pattern matching with `match/case`.

### Web application development

- Building interactive web interfaces with Streamlit.
- Managing application state with `st.session_state`.
- Creating multi-step forms and interactive components.
- Separating application logic from the user interface.
- Connecting Python applications to Supabase.
- Deploying web applications using Streamlit Community Cloud.

## 🧰 Technologies

- **Python 3.14**
- **Streamlit** – Pythonbased web application framework.
- **Supabase** – PostgreSQL cloud database.

Standard Python libraries:

- `random`
- `json`
- `pickle`
- `argparse`

## 🚀 Installation

Clone the repository:

```bash
git clone https://github.com/Hakan-Fridlund/quiz.git
```

Navigate to the project directory:

```bash
cd quiz
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## ▶️ Running the Application

To run the original command-line application:

```bash
python quiz.py
```

To run the Streamlit application:

```bash
streamlit run app.py
```

## 🔒 Data Storage and Security

The original CLI application uses two file formats for persistent storage:

- **JSON (`quiz_highscore.json`):** Stores high scores in a human-readable format.
- **Pickle (`quiz_questions.pkl`):** Stores quiz questions using Python object serialization.

The planned Streamlit application will use Supabase instead of local files for persistent cloud storage.

Only load Pickle files from trusted sources. Loading an untrusted Pickle file can execute malicious code.

Sensitive configuration values, such as database credentials and API keys, should be stored securely using Streamlit secrets rather than hardcoded in the application.

## 📚 Project Background

This project started as an assignment to create a basic quiz application and was subsequently expanded with administrative features, persistent data storage, a high-score system, command-line argument handling, and a structured object-oriented design.

The next development stage focuses on transforming the original application into an interactive web-based quiz using Streamlit.

The goal is to preserve the original CLI implementation while developing a more accessible web interface with cloud-based data storage and online deployment.
