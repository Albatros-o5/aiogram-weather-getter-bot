from aiogram import Router, F
from aiogram.types import Message, FSInputFile, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
import asyncio
import aiohttp
from dotenv import load_dotenv
load_dotenv()


router = Router()
API = "0b847e80500088ff5cdae610f0ea5247"


@router.message(Command("start"))
async def start(message: Message):
    await message.answer(f"Salom {message.from_user.first_name} botga xush kelibsiz.", reply_markup=reply_markup())


def inline_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(
                text="More info", url="https://openweathermap.org/weathermap")]
        ]
    )
    return keyboard


def reply_markup():
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="info")]
        ],
        resize_keyboard=True
    )
    return keyboard


@router.message(lambda x: x.text == "info")
async def info(message: Message):
    await message.answer("""🌤 Ob-Havo Bot

Salom! Men ob-havo botiman 🤖

📌 Qanday ishlaydi:
Siz istalgan shahar nomini kiriting — men sizga o'sha shahardagi hozirgi ob-havo ma'lumotlarini ko'rsataman.

🌍 Qaysi shaharlar:
Dunyodagi istalgan shahar nomini yozsa bo'ladi!

- Toshkent
- London
- New York
- Tokyo
- Dubai
- va boshqalar...

📊 Qanday ma'lumotlar ko'rsatiladi:
🌡 Harorat (°C)
💨 Shamol tezligi (km/h)
💧 Namlik darajasi (%)
🌤 Ob-havo holati

⚡ Foydalanish juda oson:
Shunchaki shahar nomini yozing va menga yuboring !

Misol: Toshkent ✍️""")


@router.message(F.text)
async def city(message: Message):
    city = message.text.strip().lower()

    temp_msg = await message.answer("⏳ Ma'lumot olinmoqda...")

    async with aiohttp.ClientSession() as session:
        async with session.get(f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API}&units=metric") as res:
            if res.status != 200:
                await temp_msg.delete()
                await message.answer("❌ Shahar topilmadi, qayta kiriting.")
                return
            data = await res.json()
            temp = data["main"]["temp"]
            feels_like = data["main"]["feels_like"]
            humidity = data["main"]["humidity"]
            wind = data["wind"]["speed"]
            description = data["weather"][0]["description"]
            city_name = data["name"]
            country = data["sys"]["country"]

            sent_photos = []
            if temp > 15:
                photo = await message.answer_photo(FSInputFile(r"D:\weather_getter_bot\images\sun.png"))
                sent_photos.append(photo)
            elif temp < 15:   # elif ishlatildi, aks holda bir nechta rasm ketadi
                photo = await message.answer_photo(FSInputFile(r"D:\weather_getter_bot\images\sunny.png"))
                sent_photos.append(photo)
            if humidity > 70:
                photo = await message.answer_photo(FSInputFile(r"D:\weather_getter_bot\images\rain.png"))
                sent_photos.append(photo)
            if temp < 2:
                photo = await message.answer_photo(FSInputFile(r"D:\weather_getter_bot\images\snow.png"))
                sent_photos.append(photo)

            weather_text = (
                f"🌍 {city_name}, {country}\n"
                f"━━━━━━━━━━━━━━━\n"
                f"🌡 Harorat: {temp}°C\n"
                f"🤔 His qilinadi: {feels_like}°C\n"
                f"💧 Namlik: {humidity}%\n"
                f"💨 Shamol: {wind} m/s\n"
                f"🌤 Holat: {description}\n"
                f"━━━━━━━━━━━━━━━"
            )
            weather_msg = await message.answer(weather_text)

            info_msg = await message.answer(
                f"{message.from_user.first_name} ko'proq ma'lumot olish uchun havolaga o'ting",
                reply_markup=inline_keyboard()
            )

            await asyncio.sleep(15)
            await temp_msg.delete()
            for photo_msg in sent_photos:
                await photo_msg.delete()
            await weather_msg.delete()
            await info_msg.delete()


@router.message(F.video | F.photo | F.animation)
async def video(message: Message):
    await message.answer("Iltimos shahar nomini kirgizing !!!")
