# Expense Tracker

A simple web application to track daily expenses with analytics dashboard and user authentication.

## Features

- User registration and login system
- Add daily expenses with date, amount, category, and description
- View all personal expenses in a list
- **Analytics dashboard with:**
  - Month selector dropdown to view specific month reports
  - Detailed expense list for selected month (similar to home page)
  - Month total and overall total summaries
  - Spending breakdown by category (pie chart) for selected month
  - Category summary table for selected month
- Each user has their own private expense data
- Built with Flask, SQLAlchemy, and Flask-Login

## Installation

1. Clone the repository
2. Create a virtual environment: `python -m venv .venv`
3. Activate the virtual environment: `.venv\Scripts\activate` (Windows)
4. Install dependencies: `pip install -r requirements.txt`
5. Run the app: `python app.py`

## Usage

- Navigate to http://localhost:5000
- Register a new account or login with existing credentials
- Add expenses using the "Add Expense" page
- View your personal expenses and analytics from the navigation menu
- Each user sees only their own expense data

## Requirements

- Python 3.x
- Tkinter (usually included with Python installations)

## Usage

1. Run the calculator.py file:
   ```
   python calculator.py
   ```

2. Use the buttons to input numbers and operations.
3. Press "=" to calculate the result.
4. Press "C" to clear the display.

## Troubleshooting

- If the window doesn't appear, ensure Tkinter is installed. On some systems, you may need to install it separately (e.g., `sudo apt-get install python3-tk` on Ubuntu).
- For any calculation errors, the display will show "Error". Clear and try again.