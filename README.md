## 🌐 Live Demo

🚀 [Launch SubTrack](https://subtrack-fintech.streamlit.app)

💻 [View Source Code](https://github.com/hannahh-h/SubTrack)💳 SubTrack

Smart Subscription Management & Recurring Payment Analytics

A Python-based fintech application for tracking subscriptions, analyzing recurring expenses, and identifying potential savings.

⸻

📌 Overview

SubTrack is a personal fintech project designed to simplify subscription management and improve financial visibility.

As digital subscriptions become increasingly common, tracking recurring payments across entertainment, productivity, cloud storage, and other services can become challenging.

SubTrack addresses this problem by providing a centralized platform to monitor subscription expenses, visualize spending patterns, identify potentially underutilized services, and detect recurring transactions from bank statement data.

The application combines financial analytics, transaction processing, and interactive data visualization in a user-friendly dashboard.

✨ Key Features

💳 Subscription Management

* Add, edit, and delete subscriptions.
* Track monthly and annual subscription costs.
* Organize subscriptions into categories.
* Monitor upcoming renewal dates.
* Store subscription information using SQLite.

📊 Financial Analytics Dashboard

* Interactive spending visualizations.
* Category-wise expense distribution.
* Monthly and annual expenditure summaries.
* Subscription cost comparisons.
* Financial overview metrics.

🧠 Smart Spending Analyzer

* Analyze subscription spending patterns.
* Identify rarely used subscriptions.
* Estimate potential savings.
* Generate rule-based spending insights.
* Calculate an illustrative subscription usage score.

🏦 Bank Statement Analyzer

* Upload bank statements in CSV format.
* Process and normalize transaction data.
* Identify selected subscription merchants.
* Detect possible recurring monthly payments.
* Estimate recurring subscription expenses.

Recurring-payment detection considers transaction descriptions, payment amounts, and approximate billing intervals.

Note: Detection is rule-based and may produce false positives or miss subscriptions.

📅 Renewal Tracking & Forecasting

* Monitor upcoming subscription renewals.
* Estimate future recurring expenses.
* Visualize projected subscription spending over 12 months.

⸻

🛠️ Technology Stack

Technology	Purpose
Python	Core application logic
Streamlit	Interactive web application
Pandas	Financial data processing
Plotly	Interactive data visualization
SQLite	Local subscription database
Regular Expressions	Transaction description normalization
Git & GitHub	Version control and project hosting

⸻

🏗️ System Architecture

                   USER
                    |
                    v
           STREAMLIT INTERFACE
                    |
          +---------+---------+
          |                   |
          v                   v
   SUBSCRIPTION          BANK STATEMENT
    MANAGEMENT             ANALYZER
          |                   |
          v                   v
     SQLite DB          CSV Processing
          |                   |
          |                   v
          |             Merchant Detection
          |                   |
          |                   v
          |             Recurring Payment
          |                Analysis
          |                   |
          +---------+---------+
                    |
                    v
             FINANCIAL ANALYTICS
                    |
          +---------+---------+
          |                   |
          v                   v
    Spending Charts     Savings Insights
          |                   |
          +---------+---------+
                    |
                    v
              USER DASHBOARD

⸻

📂 Project Structure

SubTrack/
│
├── app.py                 # Main Streamlit application
├── bank_analyser.py       # Recurring payment detection
├── requirements.txt       # Python dependencies
├── .gitignore             # Git exclusions
└── README.md              # Project documentation

The application creates a local SQLite database during execution.

⸻

⚙️ Installation & Setup

1. Clone the Repository

git clone https://github.com/hannahh-h/SubTrack.git

2. Navigate to the Project

cd SubTrack

3. Create a Virtual Environment

python3 -m venv venv

Activate it:

macOS/Linux:

source venv/bin/activate

Windows:

venv\Scripts\activate

4. Install Dependencies

pip install -r requirements.txt

5. Run the Application

streamlit run app.py

Open the application at:

http://localhost:8501

⸻

🔍 Recurring Payment Detection

SubTrack uses a rule-based algorithm to identify potential subscription payments from transaction histories.

The detection process involves:

1. Data Preprocessing

Transaction dates, descriptions, and amounts are cleaned and standardized.

2. Merchant Identification

Transaction descriptions are normalized to identify known subscription providers.

3. Transaction Grouping

Payments are grouped according to normalized merchant names.

4. Recurrence Analysis

The algorithm examines transaction frequency and payment amount consistency.

5. Subscription Classification

Transactions matching approximate monthly billing patterns are flagged as potential recurring subscriptions.

Example

Merchant	Monthly Amount	Transactions	Confidence
Netflix	₹199	3	High
Spotify	₹119	3	High
ChatGPT	₹399	2	Medium

Illustrative data for demonstration purposes.

⸻

🔐 Privacy & Limitations

SubTrack is currently a prototype intended for local use and educational demonstrations.

* Bank statement analysis requires manually uploaded CSV files.
* The application does not connect directly to bank accounts.
* Subscription detection is based on predefined rules rather than a trained machine learning model.
* Merchant recognition depends on transaction description quality.
* The current SQLite implementation is intended for local use and does not provide account-level data isolation.
* The application should not be deployed for public handling of sensitive financial data without additional security controls.

Use synthetic or anonymized data for testing.

⸻

🚀 Future Enhancements

* Improved Indian UPI transaction recognition
* Support for additional bank statement formats
* AI-powered subscription recommendations
* Secure user authentication
* Personalized financial reports
* Downloadable PDF reports
* Enhanced recurring-payment classification
* Cloud deployment with secure data storage

⸻

🎯 Learning Outcomes

Developing SubTrack provided practical experience in:

* Python application development
* Financial data processing and analytics
* Database integration
* Transaction pattern recognition
* Interactive dashboard development
* Rule-based financial analysis
* Version control using Git and GitHub

⸻

👩‍💻 Developer

Hannah George

GitHub: hannahh-h

⸻

⭐ Project Status

Active Development

SubTrack is an evolving personal fintech project focused on making subscription expenses easier to understand and manage.

Feedback, suggestions, and contributions are welcome.
