import openai
import os
from PyPDF2 import PdfReader
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
    ContextTypes
)

# ✅ Insert your keys below
BOT_TOKEN = "8461923011:AAFaH1JzhdVWYIspVSaKc_VtPQivf0rtFD0"
OPENAI_API_KEY = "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"

openai.api_key = OPENAI_API_KEY

# 🟢 /start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Welcome to Career Counselling Bot!\n\n"
        "Use:\n"
        "/quiz - Discover your career interest\n"
        "/roadmap - Get a career roadmap\n"
        "/resume - Upload your resume for review"
    )

# 🟢 /quiz command
async def quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🧑‍💻 Software Development", callback_data='software')],
        [InlineKeyboardButton("🎨 Design", callback_data='design')],
        [InlineKeyboardButton("⚙️ Engineering", callback_data='engineering')],
        [InlineKeyboardButton("💼 Business", callback_data='business')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("What are you most interested in?", reply_markup=reply_markup)

# 🟢 /roadmap command
async def roadmap(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🔬 Science", callback_data='science')],
        [InlineKeyboardButton("📊 Commerce", callback_data='commerce')],
        [InlineKeyboardButton("🎭 Arts", callback_data='arts')],
        [InlineKeyboardButton("🖥️ Computer Science", callback_data='cs')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("Choose your stream to see the roadmap:", reply_markup=reply_markup)

# 🔄 Button Click Response
async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    # Responses
    responses = {
        'software': "💡 Software: Learn Python, Web Dev, or AI. Explore Backend, ML, Data Science.",
        'design': "🎨 Design: Learn UI/UX, Adobe tools. Roles: Product Designer, UX Researcher.",
        'engineering': "⚙️ Engineering: Pick a field (Mech, Civil). Learn core tools & CAD.",
        'business': "💼 Business: Study marketing, finance, or entrepreneurship. Do internships.",
        'science': "🔬 Science Roadmap:\n1. Choose PCM/PCB\n2. Entrance exams\n3. Courses\n4. Projects",
        'commerce': "📊 Commerce Roadmap:\n1. Learn accounting\n2. CA/CS/B.Com\n3. Internships",
        'arts': "🎭 Arts Roadmap:\n1. Literature & Psychology\n2. Journalism, UPSC\n3. Freelance",
        'cs': "🖥️ CS Roadmap:\n1. Learn Python\n2. Build projects\n3. Join GitHub\n4. Job prep"
    }

    await query.edit_message_text(text=responses.get(query.data, "❓ Unknown selection."))

# 🟢 /resume command
async def resume(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📄 Please upload your resume as a PDF file...")

# 📄 PDF Resume Handler
async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    file = update.message.document
    if file.mime_type != "application/pdf":
        await update.message.reply_text("❗ Please send a PDF file only.")
        return

    file_path = await file.get_file()
    downloaded_file_path = await file_path.download_to_drive()

    try:
        # Extract text from PDF
        with open(downloaded_file_path, "rb") as f:
            reader = PdfReader(f)
            text = ""
            for page in reader.pages:
                text += page.extract_text()

        # Send to OpenAI
        prompt = (
            "You're a career expert. Review this resume and provide:\n"
            "- A score out of 10\n"
            "- Key strengths\n"
            "- Weaknesses\n"
            "- Suggestions to improve\n\n"
            f"Resume:\n{text[:3000]}"  # Limit to 3K chars for GPT-3.5
        )

        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )

        reply = response['choices'][0]['message']['content']
        await update.message.reply_text(f"📊 *Resume Analysis:*\n\n{reply}", parse_mode="Markdown")

    except Exception as e:
        await update.message.reply_text(f"❌ Error analyzing resume: {e}")
    finally:
        os.remove(downloaded_file_path)

# 🚀 Start Bot
app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("quiz", quiz))
app.add_handler(CommandHandler("roadmap", roadmap))
app.add_handler(CommandHandler("resume", resume))
app.add_handler(CallbackQueryHandler(button_click))
app.add_handler(MessageHandler(filters.Document.PDF, handle_document))

app.run_polling()
