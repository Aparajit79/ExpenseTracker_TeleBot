
import os
import sys
from datetime import datetime


sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from dotenv import load_dotenv
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)
from bot.storage import add_expense, load_expenses, get_total, get_total_by_person, delete_expense, get_monthly_total


load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))
BOT_TOKEN = os.getenv("BOT_TOKEN")


DATE, PERSON, CATEGORY, AMOUNT, DESCRIPTION = range(5)


CATEGORY_OPTIONS = ["Food", "Rent", "Transport", "Shopping", "Bills", "Entertainment", "Health", "Travel", "Other"]



async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send a welcome message when the user types /start."""
    welcome_text = (
        "💰 *Welcome to Expense Tracker Bot!*\n\n"
        "Here are the commands you can use:\n\n"
        "📝 /add - Log a new expense\n"
        "📋 /list - View last 10 expenses\n"
        "💵 /total - See total spending\n"
        "📅 /month - See current month's spending\n"
        "👥 /summary - See spending by person\n"
        "🗑️ /delete - Delete a recent expense\n"
        "❌ /cancel - Cancel current operation\n\n"
        "Let's start tracking your expenses! 🚀"
    )
    await update.message.reply_text(welcome_text, parse_mode="Markdown")




async def add_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Step 1: Ask for the date."""
    today = datetime.now().strftime("%Y-%m-%d")
    await update.message.reply_text(
        f"📅 *Step 1/5: Date*\n\n"
        f"Enter the expense date in `YYYY-MM-DD` format.\n"
        f"Or type `today` to use today's date ({today}).",
        parse_mode="Markdown",
    )
    return DATE


async def get_date(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Step 2: Receive date, ask for person name."""
    user_input = update.message.text.strip().lower()

    if user_input == "today":
        date_str = datetime.now().strftime("%Y-%m-%d")
    else:
  
        try:
            datetime.strptime(user_input, "%Y-%m-%d")
            date_str = user_input
        except ValueError:
            await update.message.reply_text(
                "❌ Invalid date format. Please use `YYYY-MM-DD` or type `today`.",
                parse_mode="Markdown",
            )
            return DATE  

    # Store the date in conversation context
    context.user_data["date"] = date_str

    await update.message.reply_text(
        "👤 *Step 2/5: Person*\n\nWho spent this money? Enter the person's name.",
        parse_mode="Markdown",
    )
    return PERSON


async def get_person(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Step 3: Receive person, ask for category."""
    person = update.message.text.strip()
    if not person:
        await update.message.reply_text("❌ Name cannot be empty. Try again.")
        return PERSON

    context.user_data["person"] = person

    # Show category buttons
    keyboard = []
    for i in range(0, len(CATEGORY_OPTIONS), 3):
        row = [InlineKeyboardButton(cat, callback_data=f"cat_{cat}") for cat in CATEGORY_OPTIONS[i:i+3]]
        keyboard.append(row)
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "📂 *Step 3/5: Category*\n\nSelect a category or type your own.",
        parse_mode="Markdown",
        reply_markup=reply_markup,
    )
    return CATEGORY


async def category_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Step 4 (via callback): Receive category, ask for amount."""
    query = update.callback_query
    await query.answer()
    category = query.data.replace("cat_", "")
    context.user_data["category"] = category

    await query.edit_message_text(
        f"📂 Category selected: {category}\n\n"
        "💵 *Step 4/5: Amount*\n\nEnter the amount spent (numbers only).",
        parse_mode="Markdown",
    )
    return AMOUNT


async def get_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Step 4: Receive category, ask for amount."""
    category = update.message.text.strip()
    if not category:
        await update.message.reply_text("❌ Category cannot be empty. Try again.")
        return CATEGORY

    context.user_data["category"] = category

    await update.message.reply_text(
        "💵 *Step 4/5: Amount*\n\nEnter the amount spent (numbers only).",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove(),
    )
    return AMOUNT


async def get_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Step 5: Receive amount, ask for description."""
    try:
        amount = float(update.message.text.strip())
        if amount <= 0:
            raise ValueError
    except ValueError:
        await update.message.reply_text(
            "❌ Please enter a valid positive number for the amount."
        )
        return AMOUNT

    context.user_data["amount"] = amount

    await update.message.reply_text(
        "📝 *Step 5/5: Description*\n\n"
        "Add a short description (or type `skip` to skip).",
        parse_mode="Markdown",
    )
    return DESCRIPTION


async def get_description(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Final step: Save the expense and confirm."""
    desc = update.message.text.strip()
    if desc.lower() == "skip":
        desc = ""

    # Retrieve all collected data
    date = context.user_data["date"]
    person = context.user_data["person"]
    category = context.user_data["category"]
    amount = context.user_data["amount"]

    # Save to the shared JSON file using our storage module
    new_expense = add_expense(date, person, category, amount, desc)

    # Send confirmation
    confirm_text = (
        "✅ *Expense Logged Successfully!*\n\n"
        f"📅 Date: {date}\n"
        f"👤 Person: {person}\n"
        f"📂 Category: {category}\n"
        f"💵 Amount: ₹{amount:.2f}\n"
        f"📝 Description: {desc or 'N/A'}\n"
    )
    await update.message.reply_text(confirm_text, parse_mode="Markdown")


    context.user_data.clear()
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cancel the current conversation."""
    context.user_data.clear()
    await update.message.reply_text(
        "❌ Operation cancelled.", reply_markup=ReplyKeyboardRemove()
    )
    return ConversationHandler.END



async def list_expenses(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show the last 10 expenses."""
    expenses = load_expenses()

    if not expenses:
        await update.message.reply_text("📂 No expenses logged yet!")
        return

    # Show last 10
    recent = expenses[-10:]
    lines = ["📋 *Last 10 Expenses:*\n"]
    for e in recent:
        lines.append(
            f"• {e['date']} | {e['person']} | {e['category']} | ₹{e['amount']:.2f}"
        )

    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def total(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show total spending."""
    total_amount = get_total()
    expenses = load_expenses()
    await update.message.reply_text(
        f"💰 *Total Spending*\n\n"
        f"📊 Total Expenses: {len(expenses)}\n"
        f"💵 Total Amount: ₹{total_amount:.2f}",
        parse_mode="Markdown",
    )


async def summary(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show spending per person."""
    person_totals = get_total_by_person()

    if not person_totals:
        await update.message.reply_text("📂 No expenses logged yet!")
        return

    lines = ["👥 *Spending Per Person:*\n"]
    for person, amount in sorted(person_totals.items()):
        lines.append(f"• {person}: ₹{amount:.2f}")

    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def month_summary(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show spending for the current month."""
    total = get_monthly_total()
    current_month = datetime.now().strftime("%B %Y")
    await update.message.reply_text(
        f"📅 *{current_month} Summary*\n\n"
        f"💵 Total Spent: ₹{total:.2f}",
        parse_mode="Markdown"
    )

async def delete_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start the delete process."""
    expenses = load_expenses()
    if not expenses:
        await update.message.reply_text("📂 No expenses to delete.")
        return
    
    recent = expenses[-10:]
    keyboard = []
    for e in recent:
        btn_text = f"{e['date']} | {e['category']} | ₹{e['amount']:.2f}"
        keyboard.append([InlineKeyboardButton(btn_text, callback_data=f"del_{e['id']}")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("🗑️ Select an expense to delete:", reply_markup=reply_markup)

async def delete_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle delete callback."""
    query = update.callback_query
    await query.answer()
    
    if query.data.startswith("del_"):
        expense_id = query.data.replace("del_", "")
        if delete_expense(expense_id):
            await query.edit_message_text("✅ Expense deleted successfully.")
        else:
            await query.edit_message_text("❌ Failed to delete expense or it doesn't exist.")




def main():
    if not BOT_TOKEN :
        print("=" * 50)
        print("ERROR: Bot token not set!")
        print("Please edit the .env file and add your token:")
        print('BOT_TOKEN=your_actual_token_here')
        print("=" * 50)
        return

    print("Starting Expense Tracker Bot...")

    
    app = Application.builder().token(BOT_TOKEN).build()

    add_handler = ConversationHandler(
        entry_points=[CommandHandler("add", add_start)],
        states={
            DATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_date)],
            PERSON: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_person)],
            CATEGORY: [
                CallbackQueryHandler(category_callback, pattern="^cat_"),
                MessageHandler(filters.TEXT & ~filters.COMMAND, get_category)
            ],
            AMOUNT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_amount)],
            DESCRIPTION: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, get_description)
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

   
    app.add_handler(CommandHandler("start", start))
    app.add_handler(add_handler)
    app.add_handler(CommandHandler("list", list_expenses))
    app.add_handler(CommandHandler("total", total))
    app.add_handler(CommandHandler("month", month_summary))
    app.add_handler(CommandHandler("summary", summary))
    app.add_handler(CommandHandler("delete", delete_start))
    app.add_handler(CallbackQueryHandler(delete_callback, pattern="^del_"))

   
    print("Bot is running! Press Ctrl+C to stop.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
