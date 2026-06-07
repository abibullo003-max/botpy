from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

import requests

BOT_TOKEN = "8727576764:AAGhR4TWICIq4NPSXvPzBnf7vOcK3HyDtzg"
TMDB_API_KEY = "ef79476a80b13948470eb1bf47039a13"

# /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = """
🎬 Kino Bot

Команды:
/start - запуск
/help - помощь
/top - популярные фильмы

Просто напиши название фильма.
"""

    await update.message.reply_text(text)

# /help
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "Напиши название фильма и бот покажет информацию и трейлер 🎥"
    )

# /top
async def top_movies(update: Update, context: ContextTypes.DEFAULT_TYPE):

    url = "https://api.themoviedb.org/3/movie/popular"

    params = {
        "api_key": TMDB_API_KEY,
        "language": "ru-RU"
    }

    response = requests.get(url, params=params)

    data = response.json()

    movies = data["results"][:10]

    text = "🔥 Популярные фильмы:\n\n"

    for movie in movies:
        text += f"🎬 {movie['title']}\n"

    await update.message.reply_text(text)

# Поиск фильма
async def search_movie(update: Update, context: ContextTypes.DEFAULT_TYPE):

    movie_name = update.message.text

    search_url = "https://api.themoviedb.org/3/search/movie"

    params = {
        "api_key": TMDB_API_KEY,
        "query": movie_name,
        "language": "ru-RU"
    }

    response = requests.get(search_url, params=params)

    data = response.json()

    if not data["results"]:
        await update.message.reply_text("❌ Фильм не найден")
        return

    movie = data["results"][0]

    movie_id = movie["id"]

    title = movie["title"]
    rating = movie["vote_average"]
    overview = movie["overview"]
    release_date = movie["release_date"]

    poster_path = movie.get("poster_path")

    # Трейлер
    video_url = f"https://api.themoviedb.org/3/movie/{movie_id}/videos"

    video_params = {
        "api_key": "ef79476a80b13948470eb1bf47039a13",
        "language": "ru-RU"
    }

    video_response = requests.get(video_url, params=video_params)

    video_data = video_response.json()

    trailer_link = "Трейлер не найден"

    for video in video_data.get("results", []):
        if video["site"] == "YouTube":
            trailer_link = f"https://youtube.com/watch?v={video['key']}"
            break

    text = f"""
🎬 {title}

⭐ Рейтинг: {rating}

📅 Дата выхода: {release_date}

📝 Описание:
{overview}

🎥 Трейлер:
{trailer_link}
"""

    if poster_path:

        poster_url = f"https://image.tmdb.org/t/p/w500{poster_path}"

        await update.message.reply_photo(
            photo=poster_url,
            caption=text
        )

    else:
        await update.message.reply_text(text)

# Запуск бота
app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_command))
app.add_handler(CommandHandler("top", top_movies))

app.add_handler(
    MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        search_movie
    )
)

print("✅ Бот запущен...")

app.run_polling()