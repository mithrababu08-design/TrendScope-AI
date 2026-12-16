# TrendScope AI
### Social Media Trend Analysis System

TrendScope AI is a web-based project designed to explore and analyse social media datasets. It aims to help users understand online content patterns and discover useful insights from social media data.

## Project Overview

The system allows users to register, log in, upload CSV datasets, and perform initial data analysis through a web dashboard.

## Current Features

- User registration and login
- CSV dataset upload
- CSV file validation
- Social media text-column detection
- Initial dataset analysis
- Average likes calculation when a likes column is available
- Dashboard for displaying analysis results

## Technology Stack

- **Backend:** Python, Flask
- **Frontend:** HTML, CSS, JavaScript
- **Data Analysis:** Pandas
- **Database:** SQLite

## Project Structure

```text
TrendScopeAI/
│
├── app.py
├── database.py
├── requirements.txt
├── .gitignore
│
├── database/
├── dataset/
│
├── static/
│   ├── css/
│   ├── images/
│   └── js/
│
└── templates/
    ├── dashboard.html
    └── login.html
```

## How to Run the Project

1. Clone the repository:

```bash
git clone https://github.com/mithrababu08-design/TrendScope-AI.git
```

2. Open the project folder:

```bash
cd TrendScope-AI
```

3. Create a virtual environment:

```bash
python -m venv venv
```

4. Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

5. Install the required packages:

```bash
pip install -r requirements.txt
```

6. Start the application:

```bash
python app.py
```

7. Open your browser:

```text
http://127.0.0.1:5000
```

## Dataset Format

Upload a CSV file containing a social media text column named `text`, `post`, or `content`.

An optional `likes` column can be used to calculate average likes.

## Future Enhancements

- AI-based sentiment analysis
- Trending topic identification
- Multilingual social media analysis
- Interactive visual dashboards
- Trend prediction and reporting

These features are planned enhancements and are not all implemented in the current prototype.

## Project Status

**Current Stage:** Initial working prototype with authentication, CSV upload, validation, and basic dataset analysis.

## Repository

https://github.com/mithrababu08-design/TrendScope-AI

**Project Name:** TrendScope AI  
**Project Domain:** Artificial Intelligence and Data Analytics
