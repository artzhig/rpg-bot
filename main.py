import datetime
import sqlite3
import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def get_current_day():
    day_number = datetime.datetime.now().weekday()
    return day_number

def init_db():
    conn = sqlite3.connect("rpg_system.db")
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS profile (
            user_id INTEGER PRIMARY KEY,
            level INTEGER DEFAULT 1,
            exp_str INTEGER DEFAULT 0,
            exp_int INTEGER DEFAULT 0,
            exp_crt INTEGER DEFAULT 0,
            exp_soc INTEGER DEFAULT 0,
            exp_mnd INTEGER DEFAULT 0
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS completed_quests (
            user_id INTEGER,
            quest_title TEXT,
            completion_date TEXT,
            PRIMARY KEY (user_id, quest_title, completion_date)
        )
    """)
    
    conn.commit()
    conn.close()
    print(" [БАЗА ДАННЫХ]: Обе таблицы успешно инициализированы!")


WEEK_SCHEDULE = {
    0: {
        "focus": "Креативный штурм и Психология",
        "quests": [
            {"title": "Математика и Русский", "xp": 50, "skill": "exp_int"},
            {"title": "Сценарное мастерство (в стиле Науки)", "xp": 30, "skill": "exp_crt"},
            {"title": "Психология + импровизация", "xp": 15, "skill": "exp_soc"},
            {"title": "Стадион", "xp": 25, "skill": "exp_str"},
            {"title": "Поток сознания", "xp": 5, "skill": "exp_mnd"}
        ]
    },
    1: {
        "focus": "Съемка Экшена и Кодинг",
        "quests": [
            {"title": "Информатика и Русский", "xp": 50, "skill": "exp_int"},
            {"title": "Съемка и Действие", "xp": 30, "skill": "exp_crt"},
            {"title": "Игра на гитаре", "xp": 25, "skill": "exp_soc"},
            {"title": "Силовая калистеника", "xp": 25, "skill": "exp_str"},
            {"title": "Поток сознания", "xp": 5, "skill": "exp_mnd"}
        ]
    },
    2: {
        "focus": "Монтаж Креатива и Эстетика",
        "quests": [
            {"title": "ПОЛНЫЙ ВЫХОДНОЙ ОТ ЕГЭ", "xp": 50, "skill": "exp_int"},
            {"title": "Эстетика и Цветокоррекция", "xp": 30, "skill": "exp_crt"},
            {"title": "Развитие кругозора", "xp": 15, "skill": "exp_soc"},
            {"title": "Стадион", "xp": 25, "skill": "exp_str"},
            {"title": "Поток сознания", "xp": 5, "skill": "exp_mnd"}
        ]
    },
    3: {
        "focus": "Жесткий Монтаж и Дисциплина",
        "quests": [
            {"title": "Информатика и Русский", "xp": 50, "skill": "exp_int"},
            {"title": "Технический монтаж", "xp": 30, "skill": "exp_crt"},
            {"title": "Тайм-менеджмент", "xp": 15, "skill": "exp_soc"},
            {"title": "Силовая калистеника", "xp": 25, "skill": "exp_str"},
            {"title": "Поток сознания", "xp": 5, "skill": "exp_mnd"}
        ]
    },
    4: {
        "focus": "Плотный Звук и Реальное Общение",
        "quests": [
            {"title": "Математика и Русский", "xp": 50, "skill": "exp_int"},
            {"title": "Работа со звуком", "xp": 30, "skill": "exp_crt"},
            {"title": "Игра на гитаре", "xp": 25, "skill": "exp_soc"},
            {"title": "Стадион", "xp": 25, "skill": "exp_str"},
            {"title": "Поток сознания", "xp": 5, "skill": "exp_mnd"}
        ]
    },
    5: {
        "focus": "Динамическая Графика и Английский",
        "quests": [
            {"title": "Информатика и Русский", "xp": 50, "skill": "exp_int"},
            {"title": "Моушен-дизайн в After Effects", "xp": 30, "skill": "exp_crt"},
            {"title": "Английский язык + импровизация", "xp": 20, "skill": "exp_soc"},
            {"title": "Силовая калистеника", "xp": 25, "skill": "exp_str"},
            {"title": "Поток сознания", "xp": 5, "skill": "exp_mnd"}
        ]
    },
    6: {
        "focus": "День полного ТО",
        "quests": []
    }
}

menu_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🎯 Квесты на сегодня"), KeyboardButton(text="📊 Мой профиль")]
    ],
    resize_keyboard=True
)

bot = Bot(token='8159725260:AAEoiHrFgHLiGPfODnXINS-YS4ul3iGS2cU')
dp = Dispatcher()


#============================================ФУНКЦИИ============================================================

def register_user(user_id):
    conn = sqlite3.connect("rpg_system.db")
    cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM profile WHERE user_id = ?", (user_id,))
    user = cursor.fetchone() 
    if user is None:
        cursor.execute("INSERT INTO profile (user_id) VALUES (?)", (user_id,))
        conn.commit()
        print(f"Зарегистрирован новый игрок с ID: {user_id}")
    conn.close()

def get_user_level(user_id):
    conn = sqlite3.connect("rpg_system.db")
    cursor = conn.cursor()
    cursor.execute("SELECT level FROM profile WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    if row:
        return row[0]
    return 1

def add_xp_to_user(user_id, skill_column, xp_amount):
    conn = sqlite3.connect("rpg_system.db")
    cursor = conn.cursor()
    if skill_column == "exp_str":
        cursor.execute("UPDATE profile SET exp_str = exp_str + ? WHERE user_id = ?", (xp_amount, user_id))
    elif skill_column == "exp_int":
        cursor.execute("UPDATE profile SET exp_int = exp_int + ? WHERE user_id = ?", (xp_amount, user_id))
    elif skill_column == "exp_crt":
        cursor.execute("UPDATE profile SET exp_crt = exp_crt + ? WHERE user_id = ?", (xp_amount, user_id))
    elif skill_column == "exp_soc":
        cursor.execute("UPDATE profile SET exp_soc = exp_soc + ? WHERE user_id = ?", (xp_amount, user_id))
    elif skill_column == "exp_mnd":
        cursor.execute("UPDATE profile SET exp_mnd = exp_mnd + ? WHERE user_id = ?", (xp_amount, user_id))
        
    conn.commit()
    conn.close()
    print(f" База обновлена железобетонно! Начислено +{xp_amount} в {skill_column}")


def update_user_level(user_id):
    conn = sqlite3.connect("rpg_system.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT exp_str, exp_int, exp_crt, exp_soc, exp_mnd 
        FROM profile 
        WHERE user_id = ?
    """, (user_id,))
    row = cursor.fetchone()
    
    if row:
        total_xp = sum(row)
        new_level = (total_xp // 100) + 1
        cursor.execute("UPDATE profile SET level = ? WHERE user_id = ?", (new_level, user_id))
        conn.commit()
        print(f"Перерасчет уровня для {user_id}: Суммарный XP = {total_xp}, Текущий уровень = {new_level}")
    conn.close()

def get_user_profile(user_id):
  conn = sqlite3.connect('rpg_system.db')
  cursor = conn.cursor()
  cursor.execute("""
        SELECT level, exp_str, exp_int, exp_crt, exp_soc, exp_mnd 
        FROM profile 
        WHERE user_id = ?
    """, (user_id,))
  row = cursor.fetchone()
  conn.close() 
  if row:
        return {
            "level": row[0],
            "str": row[1],
            "int": row[2],
            "crt": row[3],
            "soc": row[4],
            "mnd": row[5]
        }
  return None

def is_quest_done_today(user_id, quest_title):
    today_date = datetime.datetime.now().strftime("%Y-%m-%d")
    
    conn = sqlite3.connect("rpg_system.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 1 FROM completed_quests 
        WHERE user_id = ? AND quest_title = ? AND completion_date = ?
    """, (user_id, quest_title, today_date))
    row = cursor.fetchone()
    conn.close()
    
    return row is not None

def log_completed_quest(user_id, quest_title):
    today_date = datetime.datetime.now().strftime("%Y-%m-%d")
    
    conn = sqlite3.connect("rpg_system.db")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT OR IGNORE INTO completed_quests (user_id, quest_title, completion_date) 
        VALUES (?, ?, ?)
    """, (user_id, quest_title, today_date))
    conn.commit()
    conn.close()

#===============================================================================================================

@dp.message(F.text == "/start")
async def welcome(message: Message):
    register_user(message.from_user.id)
    user_level = get_user_level(message.from_user.id)
    today = get_current_day()
    day_data = WEEK_SCHEDULE.get(today)
    text = f"🧙‍♂️ Твой уровень: {user_level} lvl\n"
    text += f"🎯 Фокус дня: {day_data['focus']}\n\n📜 Твои квесты:\n"
    buttons = []
    for index, quest in enumerate(day_data['quests']):
        btn = InlineKeyboardButton(text=quest['title'], callback_data=f"complete_{index}")
        buttons.append(btn)

    if buttons:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[[btn] for btn in buttons])
        await message.answer(text, reply_markup=keyboard)
    else:
        await message.answer(text)
    await message.answer("🕹 Меню управления игрой активировано:", reply_markup=menu_keyboard)


@dp.callback_query(F.data.startswith("complete_"))
async def process_quest_complete(callback: CallbackQuery):
    try:
        # Твой текущий код
        quest_index = int(callback.data.split("_")[1])
        
        today = get_current_day()
        day_data = WEEK_SCHEDULE.get(today)
        chosen_quest = day_data['quests'][quest_index]
        
        user_id = callback.from_user.id
        quest_title = chosen_quest['title']
        
        if is_quest_done_today(user_id, quest_title):
            await callback.answer(f"🛑 Квест '{quest_title}' сегодня уже выполнен! Не читери.", show_alert=True)
            return  

        earned_xp = chosen_quest['xp']
        target_skill = chosen_quest['skill']
        
        add_xp_to_user(user_id, target_skill, earned_xp)
        update_user_level(user_id)
        log_completed_quest(user_id, quest_title)
        
        await callback.answer(f"✅ Квест '{quest_title}' выполнен! +{earned_xp} XP", show_alert=False)

    except Exception as e:
        # Если код сломается, бот не зависнет, а пришлет ошибку тебе в чат!
        await callback.message.answer(f"❌ Ошибка в коде кнопок:\n`{str(e)}`", parse_mode="Markdown")
        await callback.answer() # Снимаем зависание с кнопки



@dp.message(F.text == "🎯 Квесты на сегодня")
async def menu_quests(message: Message):
    await welcome(message)

@dp.message(F.text == "📊 Мой профиль")
async def menu_profile(message: Message):
    profile_data = get_user_profile(message.from_user.id)
    if profile_data:
        text = f"🧙‍♂️ **ПРОФИЛЬ ИГРОКА**\n\n"
        text += f"📊 **Общий уровень:** {profile_data['level']} lvl\n"
        text += f"━━━━━━━━━━━━━━━\n"
        text += f"💪 **Сила (STR):** {profile_data['str']} XP\n"
        text += f"🧠 **Интеллект (INT):** {profile_data['int']} XP\n"
        text += f"🎬 **Креатив (CRT):** {profile_data['crt']} XP\n"
        text += f"🗣 **Социум (SOC):** {profile_data['soc']} XP\n"
        text += f"🧘‍♂️ **Менталка (MND):** {profile_data['mnd']} XP\n"
        text += f"━━━━━━━━━━━━━━━\n"
        
        await message.answer(text, parse_mode="Markdown")

async def main():
    init_db()
    print("База данных проверена. Бот успешно запущен!")
    await dp.start_polling(bot)

if __name__ == '__main__':
    await main()