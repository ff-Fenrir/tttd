import os
import logging
import random
from datetime import datetime
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

from filters import add_vintage_effect, get_random_old_date

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Создаем папку для временных файлов
TEMP_DIR = Path("temp_images")
TEMP_DIR.mkdir(exist_ok=True)

# 🔴🔴🔴 ВСТАВЬТЕ СВОЙ ТОКЕН СЮДА 🔴🔴🔴
BOT_TOKEN = "7811186119:AAEUz1JDv8k_iHdXidYzbmb5rpelJ-L961I"  # ← ЗАМЕНИТЕ ЭТО!

# Арт-комментарии
ART_COMMENTS = [
    "Это мгновение застыло во времени, как воспоминание о прошлом лете",
    "В этой фотографии чувствуется дыхание эпохи аналоговой фотографии",
    "Каждая царапина на этом снимке — часть его уникальной истории",
    "Эта фотография могла бы быть сделана на закате XX века",
    "Винтажная эстетика подчеркивает вневременность момента",
    "Этот кадр словно из старого семейного альбома"
]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📸 **Винтажный Фотограф**\n\n"
        "Привет! Я превращаю твои фото в старые снимки.\n\n"
        "📤 Просто отправь мне любое фото!\n"
        "/art - Включить арт-комментарии\n"
        "/info - Узнать больше",
        parse_mode='Markdown'
    )

async def info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📖 Бот применяет 15 винтажных эффектов:\n"
        "• Зернистость, сепия, виньетка\n"
        "• Царапины, выцветание, Polaroid\n"
        "• И другие эффекты старой пленки\n\n"
        "Каждое фото получает дату из 1950-1999 годов!",
        parse_mode='Markdown'
    )

async def toggle_art(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if 'art_mode' not in context.bot_data:
        context.bot_data['art_mode'] = {}
    
    current = context.bot_data['art_mode'].get(user_id, False)
    context.bot_data['art_mode'][user_id] = not current
    
    status = "включен ✅" if not current else "выключен ❌"
    await update.message.reply_text(f"🎨 Режим арт-комментариев {status}")

async def process_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        processing_msg = await update.message.reply_text("🎞️ Обрабатываю фото...")
        
        photo = update.message.photo[-1]
        file = await photo.get_file()
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        original_path = TEMP_DIR / f"original_{timestamp}.jpg"
        processed_path = TEMP_DIR / f"processed_{timestamp}.jpg"
        
        await file.download_to_drive(original_path)
        
        # Применяем эффект
        vintage_image = add_vintage_effect(str(original_path))
        
        # Добавляем дату
        random_date = get_random_old_date()
        draw = ImageDraw.Draw(vintage_image)
        
        try:
            font = ImageFont.truetype("arial.ttf", 20)
        except:
            font = ImageFont.load_default()
        
        text_bbox = draw.textbbox((0, 0), random_date, font=font)
        text_width = text_bbox[2] - text_bbox[0]
        text_height = text_bbox[3] - text_bbox[1]
        
        x = vintage_image.width - text_width - 20
        y = vintage_image.height - text_height - 20
        
        draw.rectangle([x-5, y-5, x+text_width+5, y+text_height+5], fill=(255, 255, 255, 128))
        draw.text((x, y), random_date, fill=(0, 0, 0), font=font)
        
        vintage_image.save(processed_path, "JPEG", quality=90)
        
        # Готовим подпись
        effects = ["Зернистость", "Сепия", "Виньетка", "Царапины", "Выцветание", "Polaroid", "Пленка"]
        caption = f"📷 *Винтажный снимок*\n🕰️ *Дата:* {random_date}\n🎞️ *Эффект:* {random.choice(effects)}"
        
        # Арт-комментарий
        user_id = update.effective_user.id
        if context.bot_data.get('art_mode', {}).get(user_id, False):
            caption += f"\n\n🖼️ *{random.choice(ART_COMMENTS)}*"
        
        with open(processed_path, 'rb') as f:
            await update.message.reply_photo(photo=f, caption=caption, parse_mode='Markdown')
        
        await processing_msg.delete()
        
        # Чистим файлы
        original_path.unlink()
        processed_path.unlink()
        
    except Exception as e:
        logger.error(f"Ошибка: {e}")
        await update.message.reply_text("❌ Ошибка при обработке. Попробуйте другое фото.")

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.error(f"Ошибка: {context.error}")

def main():
    application = Application.builder().token(BOT_TOKEN).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("info", info))
    application.add_handler(CommandHandler("art", toggle_art))
    application.add_handler(MessageHandler(filters.PHOTO, process_photo))
    application.add_error_handler(error_handler)
    
    print("🤖 Бот запущен!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()