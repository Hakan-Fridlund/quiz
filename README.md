# Quiz 🧠

**Play the application here:**

**[Open Tänktwist Quiz](https://tanktwist-quiz.streamlit.app/)**

An interactive quiz application built with Python and Streamlit, featuring multiple-choice questions, category selection, randomized quizzes, user accounts, score tracking, leaderboards, individual statistics, and administrative tools.

The application uses **Supabase** for persistent cloud storage and is deployed through **Streamlit Community Cloud**.

The project originally started as a command-line application and has evolved into a graphical web application with a focus on interactive functionality, data visualization, accessibility, and user experience.

The project follows my own [Visualization Policy](visualization_policy.md), covering color palettes, accessibility, and general design principles for data visualizations.

## ✨ Features

### 🎮 Quiz functionality

- **Multiple-choice questions:** Answer randomized questions with multiple answer options.
- **Category selection:** Choose which categories to include in a quiz.
- **Custom quiz length:** Select the number of questions.
- **Randomized questions:** Questions and answer options are randomized.
- **Score tracking:** Calculate and store quiz results.
- **Replay option:** Play additional quizzes without restarting the application.
- **User accounts:** Identify players and associate their results with individual profiles.

### 🎨 Visual themes and customization

The application includes three visual themes:

- **Scientific:** Minimalist design focused on scientific visualization and accessibility.
- **Nordic:** A clean visual style.
- **YlOrBr:** A warm sequential color scheme.

Each theme supports light and dark mode.

Additional customization includes:

- Selectable application logos.
- Theme-specific visualization palettes.
- Consistent styling across statistical charts.

### 🏆 High-score system

- Persistent storage of quiz results.
- Global leaderboard.
- Ranking of players based on quiz performance.
- Automatic updates when new quiz results are submitted.
- Individual player statistics.

### 📊 Individual statistics

Each player has access to a statistical dashboard that updates as new quiz results are recorded.

The dashboard currently includes:

- **Progress over time:** Visualizes changes in quiz performance.
- **Correct answer distribution:** Sunburst chart showing correct and incorrect answers by category.
- **Quiz activity:** Heatmap showing playing activity over time.
- **Average score by category:** Compares performance across categories.

The visualizations use Plotly and adapt their colors to the selected theme.

### ⚙️ Administrative functionality

A dedicated administrative interface provides tools for managing the quiz content.

Current functionality includes:

- Manage quiz questions directly through the interface.
- Add, edit, and remove questions.
- Manage quiz categories.
- Maintain the question bank without manually editing database records.
- Restrict administrative functionality to authorized users.

## 🚧 Planned Features

### 🌍 Global statistics dashboard

A larger global dashboard is planned beneath the leaderboard.

The goal is to provide an overview of application-wide activity and performance through:

- Global KPIs and summary statistics.
- Player activity and participation.
- Quiz performance over time.
- Category difficulty analysis.
- Player rankings and activity statistics.
- Interactive charts and data visualizations.
- Result distributions.
- Long-term participation and growth metrics.

The dashboard is intended to support a customizable layout where users can move, resize, show, and hide individual chart panels.

### 🌐 Streamlit web interface

The primary application is built with Streamlit.

The application separates its user interface, database operations, and visualization logic into dedicated Python modules.

### 💻 Command-line interface (CLI)

The project originally started as a command-line quiz application.

The original implementation is retained as part of the project's development history.

## ☁️ Deployment and Database

The application is deployed using:

- **Streamlit Community Cloud:** Hosting and deployment of the web application.
- **Supabase:** Cloud-hosted PostgreSQL database for persistent application data.
- **GitHub:** Source code management and version control.

This architecture separates application logic from persistent data storage, allowing questions, categories, user profiles, and quiz results to remain available across application restarts and deployments.

## 🗄️ Database Schema

The application uses a PostgreSQL database hosted on Supabase. Row Level Security (RLS) is enabled on the database tables.

| Table | Description | Relationships |
|---|---|---|
| `profiles` | Stores user profiles and unique usernames. | One-to-many with `quiz_attempts`. |
| `categories` | Stores quiz categories. | One-to-many with `questions` and `quiz_attempts`. |
| `questions` | Stores questions, answer options (JSONB), and correct answers. | Many-to-one with `categories`. |
| `quiz_attempts` | Stores completed quizzes, scores, and completion dates. | Many-to-one with `profiles` and optionally `categories`. |
| `quiz_category_stats` | Stores correct and wrong answers by category. | |
## 📁 Project Structure

```text
quiz/
│
├── app.py                  # Streamlit application
├── db.py                   # Supabase database operations
├── viz.py                  # Plotly visualizations
├── themes.py               # Theme definitions and color palettes
├── requirements.txt        # Project dependencies
├── visualization_policy.md # Visualization and accessibility guidelines
└── README.md
```

## 🛠️ Technical Implementation

The project combines object-oriented programming, database integration, interactive web development, and data visualization.

### Core Python concepts

- **Object-oriented programming (OOP):** Classes, constructors, class methods, and instance methods.
- **Defensive programming:** Input validation and error handling.
- **Data structures:** Lists, dictionaries, and tuples.
- **Control flow:** Loops, conditional statements, and pattern matching.
- **File handling:** JSON and Pickle serialization in the original CLI implementation.

### Web application development

- Building interactive web interfaces with Streamlit.
- Managing application state with `st.session_state`.
- Creating multi-step forms and interactive components.
- Separating application logic, database operations, and visualization code.
- Connecting Python applications to Supabase.
- Deploying web applications using Streamlit Community Cloud.

### Data visualization

- Interactive charts using Plotly.
- Time-series analysis.
- Sunburst charts.
- Activity heatmaps.
- Category performance comparisons.
- Custom color palettes and theme-aware visualizations.
- Accessibility considerations for color vision deficiencies.

## 🧰 Technologies

- **Python 3.14**
- **Streamlit** – Python-based web application framework.
- **Supabase** – Cloud-hosted PostgreSQL database.
- **Plotly** – Interactive data visualization.
- **Pandas** – Data manipulation and analysis.
- **Git and GitHub** – Version control and source code management.

## 🚀 Installation

Clone the repository:

```bash
git clone https://github.com/Hakan-Fridlund/quiz.git
```

Navigate to the project directory:

```bash
cd quiz
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment in Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## ▶️ Running the Application

Start the Streamlit application:

```bash
streamlit run app.py
```

## 🔒 Configuration and Security

Sensitive configuration values, such as database credentials and API keys, are stored securely using Streamlit secrets rather than being hardcoded in the application.

Database access is managed through Supabase, with Row Level Security enabled on the database tables.

## 📚 Project Background

The project started as an assignment to create a basic quiz application and was gradually expanded with administrative functionality, persistent storage, a high-score system, and a graphical interface.

It has since evolved into a deployed web application with user profiles, interactive statistics, customizable visual themes, and cloud-based database integration.

The current development focus is improving the administrative experience and expanding the application's global analytics capabilities.
