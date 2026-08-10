from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

def get_main_menu():
    kb = [
        [KeyboardButton(text="🛒 Купить"), KeyboardButton(text="📦 Продать")],
        [KeyboardButton(text="🗂 Мои объявления"), KeyboardButton(text="🏙 Сменить город")],
        [KeyboardButton(text="🆘 Техподдержка"), KeyboardButton(text="💎 Поддержать автора")]
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)

def get_cancel_menu():
    return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="❌ Отмена")]], resize_keyboard=True)

def get_yes_no_kb():
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="🟢 Да", callback_data="phone_yes"),
        InlineKeyboardButton(text="🔴 Нет", callback_data="phone_no")
    ]])

def get_photo_done_kb():
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="📝 Приступить к описанию", callback_data="photos_done")
    ]])

def get_browse_kb(item_id, index, total, photos_count):
    buttons = []
    if photos_count > 1:
        buttons.append([InlineKeyboardButton(text=f"🖼 Посмотреть все фото ({photos_count})", callback_data=f"album_{item_id}")])
    buttons.append([
        InlineKeyboardButton(text="⬅️ Назад", callback_data=f"prev_{index}"),
        InlineKeyboardButton(text=f"📄 {index + 1}/{total}", callback_data="ignore"),
        InlineKeyboardButton(text="Вперед ➡️", callback_data=f"next_{index}")
    ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_my_item_kb(item_id, photos_count):
    buttons = []
    if photos_count > 1:
        buttons.append([InlineKeyboardButton(text=f"🖼 Посмотреть все фото ({photos_count})", callback_data=f"album_{item_id}")])
    buttons.append([InlineKeyboardButton(text="✅ Продано (Удалить)", callback_data=f"sold_{item_id}")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_donate_kb():
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="📋 Скопировать карту", callback_data="copy_card")
    ]])
