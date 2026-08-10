from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InputMediaPhoto
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
import database as db
import keyboards as kb
import json
import aiosqlite

router = Router()

class SellItemState(StatesGroup):
    city, phone, photos, msg_id, description, price = State(), State(), State(), State(), State(), State()

class BrowseState(StatesGroup):
    city = State()

class ChangeCityState(StatesGroup):
    city = State()
@router.message(F.text == "❌ Отмена")
async def cancel_handler(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Действие отменено.", reply_markup=kb.get_main_menu())

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    text = (
        f"Привет, {message.from_user.full_name}! Добро пожаловать.\n\n"
        f"Помимо этого бота у нас также есть другие группы:\n"
        f"🔹 ВК: https://vk.ru\n"
        f"🔹 Макс: https://max.ru\n"
        f"🔹 Telegram: https://t.me"
    )
    await message.answer(text, reply_markup=kb.get_main_menu())

@router.message(F.text == "🆘 Техподдержка")
async def support_msg(message: Message):
    await message.answer("По всем вопросам обращайтесь к администраторам:\n➡️ @pitbull_2282\n➡️ @Kolya_devays38")

@router.message(F.text == "💎 Поддержать автора")
async def donate_msg(message: Message):
    text = "<b>Спасибо за поддержку автора!</b>\n\nНажмите на номер карты ниже для автокопирования:\n<code>2204120137537441</code>"
    await message.answer(text, reply_markup=kb.get_donate_kb(), parse_mode="HTML")

@router.callback_query(F.data == "copy_card")
async def copy_card_callback(callback: CallbackQuery):
    await callback.message.answer("<code>2204120137537441</code>", parse_mode="HTML")
    await callback.answer(text="Номер карты отправлен!", show_alert=True)
@router.message(F.text == "🏙 Сменить город")
async def change_city_start(message: Message, state: FSMContext):
    await message.answer("Введите название вашего нового города:", reply_markup=kb.get_cancel_menu())
    await state.set_state(ChangeCityState.city)

@router.message(ChangeCityState.city)
async def change_city_save(message: Message, state: FSMContext):
    if message.text == "❌ Отмена": return
    city = message.text.strip().lower()
    await db.set_user_city(message.from_user.id, city)
    await message.answer(f"Город изменен на: {message.text.strip()}", reply_markup=kb.get_main_menu())
    await state.clear()

@router.message(F.text == "📦 Продать")
async def sell_start(message: Message, state: FSMContext):
    await state.clear()
    user_city = await db.get_user_city(message.from_user.id)
    text = "Где вы хотите разместить объявление? Введите город:" if not user_city else f"Где разместить объявление?\n(Напишите город или отправьте новый):"
    await message.answer(text, reply_markup=kb.get_cancel_menu())
    await state.set_state(SellItemState.city)

@router.message(SellItemState.city)
async def sell_city(message: Message, state: FSMContext):
    if message.text == "❌ Отмена": return
    await state.update_data(city=message.text.strip().lower())
    await message.answer("Введите ваш номер телефона или юзернейм для связи покупателей с вами:", reply_markup=kb.get_cancel_menu())
    await state.set_state(SellItemState.phone)

@router.message(SellItemState.phone)
async def sell_phone_input(message: Message, state: FSMContext):
    if message.text == "❌ Отмена": return
    await state.update_data(phone=message.text.strip())
    await state.update_data(photos=[], msg_id=None)
    await message.answer("Отправьте фото товара (по одному или альбомом, до 5 шт.):", reply_markup=kb.get_cancel_menu())
    await state.set_state(SellItemState.photos)

@router.message(SellItemState.photos)
async def sell_photos(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Действие отменено.", reply_markup=kb.get_main_menu())
        return
    if message.text and not message.photo:
        data = await state.get_data()
        if not data.get("photos"):
            await message.answer("Пожалуйста, отправьте хотя бы одно фото товара!")
            return
        await state.update_data(description=message.text.strip())
        await message.answer("Укажите цену товара (например: 1500 руб):", reply_markup=kb.get_cancel_menu())
        await state.set_state(SellItemState.price)
        return
    if not message.photo:
        await message.answer("Пожалуйста, отправьте фотографию товара или текст описания.")
        return
    data = await state.get_data()
    photos, msg_id = data.get("photos", []), data.get("msg_id")
    photos.append(message.photo[-1].file_id)
    await state.update_data(photos=photos)
    if len(photos) >= 5:
        await message.answer("Загружен лимит фото (5 шт.). Напишите описание товара в ответном сообщении:", reply_markup=kb.get_cancel_menu())
        await state.set_state(SellItemState.description)
        return
    text = f"Фото успешно загружено ({len(photos)}/5). Вы можете отправить еще фотографии или перейти к заполнению описания."
    if not msg_id:
        status_msg = await message.answer(text, reply_markup=kb.get_photo_done_kb())
        await state.update_data(msg_id=status_msg.message_id)
    else:
        try: await message.bot.edit_message_text(text=text, chat_id=message.chat.id, message_id=msg_id, reply_markup=kb.get_photo_done_kb())
        except:
            status_msg = await message.answer(text, reply_markup=kb.get_photo_done_kb())
            await state.update_data(msg_id=status_msg.message_id)
@router.callback_query(F.data == "photos_done")
async def sell_photos_done(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    if not data.get("photos"):
        await callback.answer("Загрузите хотя бы одно фото!", show_alert=True)
        return
    current_state = await state.get_state()
    if current_state == SellItemState.description.state:
        await callback.answer("Бот уже ждет описание товара! Просто введите его текстом.", show_alert=True)
        return
    try: await callback.message.delete()
    except: pass
    await callback.message.answer("Введите описание вашего товара:", reply_markup=kb.get_cancel_menu())
    await state.set_state(SellItemState.description)
    await callback.answer()

@router.message(SellItemState.description, F.text)
async def sell_desc(message: Message, state: FSMContext):
    if message.text == "❌ Отмена": return
    await state.update_data(description=message.text.strip())
    await message.answer("Укажите цену товара (например: 1500 руб):", reply_markup=kb.get_cancel_menu())
    await state.set_state(SellItemState.price)

@router.message(SellItemState.price, F.text)
async def sell_price(message: Message, state: FSMContext):
    if message.text == "❌ Отмена": return
    data = await state.get_data()
    city, phone, description, price, photos = data['city'], data['phone'], data['description'], message.text.strip(), data['photos']
    username = f"@{message.from_user.username}" if message.from_user.username else f"<a href='tg://user?id={message.from_user.id}'>{message.from_user.first_name}</a>"
    await db.add_item(message.from_user.id, username, phone, city, description, price, photos)
    await db.set_user_city(message.from_user.id, city)
    await message.answer(f"🎉 Готово! Объявление успешно выставлено в городе {city.capitalize()}.\nПосмотреть его можно во вкладке «Мои объявления»", reply_markup=kb.get_main_menu())
    await state.clear()
@router.message(F.text == "🛒 Купить")
async def browse_start(message: Message, state: FSMContext):
    await state.clear()
    user_city = await db.get_user_city(message.from_user.id)
    if user_city: await show_browse_page(message, state, user_city, 0)
    else:
        await message.answer("Из какого города вы хотите посмотреть объявления?", reply_markup=kb.get_cancel_menu())
        await state.set_state(BrowseState.city)

@router.message(BrowseState.city)
async def browse_city_input(message: Message, state: FSMContext):
    if message.text == "❌ Отмена": return
    city = message.text.strip().lower()
    await db.set_user_city(message.from_user.id, city)
    await show_browse_page(message, state, city, 0)

async def show_browse_page(message: Message, state: FSMContext, city: str, index: int, edit_message=False):
    items = await db.get_items_by_city(city)
    if not items:
        text = f"В городе {city.capitalize()} пока нет active объявлений."
        if edit_message:
            await message.message.answer(text, reply_markup=kb.get_main_menu())
            await message.answer()
        else:
            await message.answer(text, reply_markup=kb.get_main_menu())
        await state.clear()
        return
    if index < 0: index = len(items) - 1
    elif index >= len(items): index = 0
    item = items[index]
    photos = item['photos']
    main_photo = photos[0] if isinstance(photos, list) and photos else photos
    caption = f"🏙 Город: {city.capitalize()}\n💰 Цена: {item['price']}\n📝 Описание: {item['description']}\n\n👤 Продавец: {item['username']}\n📞 Контакты: {item['phone']}"
    reply_markup = kb.get_browse_kb(item['id'], index, len(items), len(photos) if isinstance(photos, list) else 1)
    if edit_message:
        try: await message.message.delete()
        except: pass
        await message.message.answer_photo(photo=main_photo, caption=caption, reply_markup=reply_markup, parse_mode="HTML")
    else:
        await message.answer_photo(photo=main_photo, caption=caption, reply_markup=reply_markup, parse_mode="HTML")

@router.callback_query(F.data.startswith("prev_"))
async def browse_prev(callback: CallbackQuery, state: FSMContext):
    index = int(callback.data.split("_")[1]) - 1
    user_city = await db.get_user_city(callback.from_user.id)
    await show_browse_page(callback, state, user_city, index, edit_message=True)
    await callback.answer()

@router.callback_query(F.data.startswith("next_"))
async def browse_next(callback: CallbackQuery, state: FSMContext):
    index = int(callback.data.split("_")[1]) + 1
    user_city = await db.get_user_city(callback.from_user.id)
    await show_browse_page(callback, state, user_city, index, edit_message=True)
    await callback.answer()

@router.message(F.text == "🗂 Мои объявления")
async def my_items_list(message: Message):
    items = await db.get_user_items(message.from_user.id)
    if not items:
        await message.answer("У вас пока нет активных объявлений.")
        return
    await message.answer(f"Загружаю ваши объявления ({len(items)} шт.)...")
    for item in items:
        photos = item['photos']
        main_photo = photos[0] if isinstance(photos, list) and photos else photos
        caption = (
            f"🏙 Город: {item['city'].capitalize()}\n"
            f"💰 Цена: {item['price']}\n"
            f"📝 Описание: {item['description']}\n\n"
            f"👤 Ваши контакты: {item['username']}\n"
            f"📞 Телефон: {item['phone']}"
        )
        reply_markup = kb.get_my_item_kb(item['id'], len(photos) if isinstance(photos, list) else 1)
        await message.answer_photo(photo=main_photo, caption=caption, reply_markup=reply_markup, parse_mode="HTML")

@router.callback_query(F.data.startswith("album_"))
async def show_full_album(callback: CallbackQuery):
    item_id = int(callback.data.split("_")[1])
    async with aiosqlite.connect(db.DB_NAME) as connection:
        async with connection.execute("SELECT photos FROM items WHERE id = ?", (item_id,)) as cursor:
            row = await cursor.fetchone()
            if row:
                photos = json.loads(row[0])
                media = [InputMediaPhoto(media=p) for p in photos]
                await callback.message.answer_media_group(media=media)
    await callback.answer()

@router.callback_query(F.data.startswith("sold_"))
async def process_delete_item(callback: CallbackQuery):
    item_id = int(callback.data.split("_")[1])
    await db.delete_item(item_id)
    await callback.answer(text="Объявление успешно удалено!", show_alert=True)
    try: await callback.message.delete()
    except: await callback.message.edit_text("❌ Объявление удалено (Товар Продан)")

