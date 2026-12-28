# Python Quiz Application 🔤

An interactive Python quiz application featuring multiple-choice and open-ended questions, randomized question selection, category filtering, an administrative interface, and a persistent high-score system.

The project originally started as a command-line application and is now being extended with a graphical web interface built using Streamlit.

## Features

### Quiz functionality

- **Multiple question types:** Supports both multiple-choice and open-ended questions.
- **Randomized questions:** Questions are shuffled before each quiz.
- **Category selection:** Choose between Mathematics, Nature, Geography, or a mixed quiz.
- **Custom quiz length:** Select how many questions you want to answer.
- **Case-insensitive answers:** Answers are not affected by letter casing.
- **Replay option:** Restart the quiz after completing a round.
- **Input validation:** Validates user input to handle unexpected or invalid entries.

### Admin functionality

- **(Hidden) admin menu:** Access administrative features (for CLI only when using the Admin username and password).
- **Question management:** Add, display, and remove questions.
- **High-score management:** View the current high-score list.
- **Persistent question storage:** Save and load questions using a Pickle file.

### High-score system

- Saves high scores to a JSON file.
- Loads previously saved scores on startup.
- Displays the top five scores.
- Automatically removes the lowest score when the leaderboard is full and a new qualifying score is added.

## User Interfaces

The project contains two interfaces:

### Command-line interface (CLI)

The original command-line application is retained in `quiz.py`.

It supports the complete quiz functionality, administrative features, and command-line arguments using Python's `argparse` module.

Run the original application with:

```bash
python quiz.py
```

You can also provide a username directly:

```bash
python quiz.py --name "Alex"
python quiz.py --name "Admin"
```

### Streamlit web interface

A new graphical interface is being developed using Streamlit.

The intention is to reuse the existing quiz functionality from `quiz.py` while building a more interactive and user-friendly experience.

The Streamlit interface will be developed separately in `app.py`, keeping the original command-line implementation intact.

Run the Streamlit application with:

```bash
streamlit run app.py
```

## Project Structure

```text
quiz/
│
├── app.py                  # Streamlit user interface
├── quiz.py                 # Original quiz implementation
├── quiz_questions.pkl      # Persistent question storage
├── quiz_highscore.json     # Persistent high-score storage
├── requirements.txt        # Project dependencies
└── README.md
```

## Technical Implementation

The original application was developed with a focus on object-oriented programming, defensive coding, file handling, and maintainability.

Key concepts and techniques include:

- **Object-oriented programming (OOP):** Classes, constructors, class methods, and instance methods.
- **Inheritance:** Specialized question classes inherit from a common Question base class.
- **Defensive programming:** Input validation and error handling.
- **File handling:** JSON and Pickle for persistent data storage.
- **Command-line interface:** Argument handling with `argparse`.
- **Data structures:** Lists, dictionaries, and tuples.
- **Control flow:** Loops, conditional statements, and pattern matching with `match/case`.

The Streamlit version introduces additional concepts:

- Building interactive web interfaces with Streamlit.
- Managing application state with `st.session_state`.
- Creating multi-step forms and interactive components.
- Separating application logic from the user interface.

## Technologies

- Python 3
- Streamlit
- Standard Python libraries:
  - random
  - json
  - pickle
  - argparse

## Installation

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

## Running the Application

To run the original command-line application:

```bash
python quiz.py
```

To run the Streamlit application:

```bash
streamlit run app.py
```

## Data Storage and Security

The application uses two file formats for persistent storage:

- **JSON (`quiz_highscore.json`):** Stores high scores in a human-readable format.
- **Pickle (`quiz_questions.pkl`):** Stores quiz questions using Python object serialization.

Only load Pickle files from trusted sources. Loading an untrusted Pickle file can execute malicious code.

## Project Background

This project started as an assignment to create a basic quiz application and was subsequently expanded with administrative features, persistent data storage, a high-score system, command-line argument handling, and a more structured object-oriented design.

The next development stage focuses on introducing a graphical interface using Streamlit while preserving and reusing the original quiz implementation.

The goal is to maintain the existing functionality while exploring interactive web application development with Python.
