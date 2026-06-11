# 💸 Spendly: Expense Tracker & Visual Dashboard

Spendly is a modern personal expense tracking application that combines a convenient **Telegram Bot** for logging expenses on the go with a premium **Streamlit Web Dashboard** for real-time visualization, category analytics, and budget monitoring.

---

## 🚀 Key Features

*   **Telegram Bot Interface (`@SpendlyBot`)**: Fast logging of expenses from your phone using simple commands.
*   **Modern Web Dashboard**: Interactive, responsive charts showing spending trends, breakdown by categories, and summaries per person.
*   **Budgets & Limit Alerts**: Define limits for specific categories and receive dynamic visual alerts when a budget is exceeded.
*   **Multi-Person Support**: Track who spent what, making it perfect for couples, roommates, or families.
*   **Real-time Synchronization**: The bot and dashboard share a unified JSON database storage.

---

## 🛠️ Architecture

```
                 ┌──────────────────┐
                 │   Telegram Bot   │ (Logs expenses via chat)
                 └────────┬─────────┘
                          │ (Appends)
                          ▼
                 ┌──────────────────┐
                 │  expenses.json   │ (Shared data storage)
                 └────────▲─────────┘
                          │ (Reads)
                          ▼
                 ┌──────────────────┐
                 │ Streamlit App    │ (Visualizes analytics)
                 └──────────────────┘
```

---

## 📦 Tech Stack

*   **Backend & Bot**: Python 3, `python-telegram-bot`
*   **Web UI**: Streamlit
*   **Visualizations**: Plotly Express (custom layout and templates)
*   **Database**: JSON-based file storage
*   **Configuration**: Dotenv (.env)

---

## ⚙️ Setup and Installation

### 1. Prerequisite
Ensure you have **Python 3.10+** installed.

### 2. Install Dependencies
Initialize your virtual environment (if not already done) and install the required libraries:
```bash
# Activate your venv (Windows)
.\venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

### 3. Environment Configuration
Create a `.env` file in the root directory (or edit the existing one) and add your Telegram bot token:
```env
BOT_TOKEN=your_telegram_bot_token_here
```

---

## 🏃 Running the Application

### Start the Telegram Bot
To start listening for expense commands:
```bash
python bot/telegram_bot.py
```

### Start the Web Dashboard
To launch the interactive dashboard in your browser:
```bash
streamlit run dashboard/app.py
```
*The dashboard will launch automatically at `http://localhost:8501`.*

---

## 🤖 Bot Commands Guide

*   `/start` - Initialize the bot and show help guidelines.
*   `/add` - Start the step-by-step interactive conversational flow to add a new expense (Date, Person, Category, Amount, Description).
*   `/list` - Show the 10 most recent transactions.
*   `/total` - View your total lifetime spending.
*   `/month` - View total spending for the current calendar month.
*   `/summary` - Display a summary of spending per person.
*   `/delete` - Choose and delete a recent transaction.
*   `/cancel` - Abort the current active command.
