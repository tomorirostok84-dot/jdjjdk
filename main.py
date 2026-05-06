import asyncio
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder
from aiogram.enums import ParseMode

# --- ТВОИ ДАННЫЕ ---
TOKEN = "8795568877:AAHU0Vg4F6ycHSXz5tB8r1IQxDOROICI13I"
ADMINS = [8777986259] # Твой ID

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Глобальное хранилище данных в памяти
storage = {
    "user_balances": {},
    "user_modes": {},
    "used_retries": set(),
    "all_users": set(),
    "banned_users": set(),
    "active_codes": set(),
    "kazna": 736.00,
    "price": 5.00,
    "hold": 5, 
    "status": "РАБОТАЕТ 🟢",
    "queue": 0,
    "logs_count": 550,
    "rent_count": 2
}

# --- ГЛАВНОЕ МЕНЮ ---
def main_menu(user_id):
    builder = ReplyKeyboardBuilder()
    builder.row(types.KeyboardButton(text="Сдать номер", style="primary", icon_custom_emoji_id="5453965363286925977"))
    builder.row(types.KeyboardButton(text="Профиль", style="success", icon_custom_emoji_id="5275979556308674886"))
    builder.row(types.KeyboardButton(text="Реферальная система", style="success", icon_custom_emoji_id="5944970130554359187"))
    builder.row(types.KeyboardButton(text="Техническая поддержка", style="danger", icon_custom_emoji_id="5467715628070608538"))
    if user_id in ADMINS:
        builder.row(types.KeyboardButton(text="Админка", style="danger", icon_custom_emoji_id="6253517256794311831"))
    return builder.as_markup(resize_keyboard=True)

# --- КОМАНДА /START ---
@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    uid = message.from_user.id
    if uid in storage["banned_users"]: return
    if "СТОП" in storage["status"] and uid not in ADMINS:
        await message.answer("🛠 Бот временно отключен администратором. Попробуйте позже.")
        return

    storage["all_users"].add(uid)
    storage["user_modes"][uid] = None
    if uid not in storage["user_balances"]: storage["user_balances"][uid] = 0
    
    user_name = message.from_user.full_name
    welcome_text = (
        f"<tg-emoji emoji-id='5456371000239212004'>👋</tg-emoji> Здравствуйте, {user_name}! Вы попали в бота Juss Hell.\n"
        f"<tg-emoji emoji-id='5251435583443587818'>🏷</tg-emoji> Price {storage['price']}<tg-emoji emoji-id='5197434882321567830'>💵</tg-emoji> - {storage['hold']} минут\n\n"
        f"<tg-emoji emoji-id='5388746744458662591'>📊</tg-emoji> Актуальная очередь номеров: {storage['queue']}"
    )
    await message.answer(welcome_text, reply_markup=main_menu(uid), parse_mode=ParseMode.HTML)

# --- ОБРАБОТЧИК СООБЩЕНИЙ ---
@dp.message(F.text)
async def handle_messages(message: types.Message):
    uid = message.from_user.id
    text = message.text

    if uid in storage["banned_users"]: return
    if "СТОП" in storage["status"] and uid not in ADMINS: return

    # --- КНОПКИ МЕНЮ ---
    if text == "Профиль":
        kb = InlineKeyboardBuilder().button(text="Вывести деньги", callback_data="withdraw", icon_custom_emoji_id="5251435583443587818").as_markup()
        profile_msg = (f"<tg-emoji emoji-id='5275979556308674886'>👤</tg-emoji> <b>Твой профиль:</b>\n\n"
                       f"<tg-emoji emoji-id='5203960621271363538'>🆔</tg-emoji> ID: <code>{uid}</code>\n"
                       f"<tg-emoji emoji-id='5251435583443587818'>💰</tg-emoji> Баланс: {storage['user_balances'].get(uid, 0)}<tg-emoji emoji-id='5197434882321567830'>💵</tg-emoji>")
        await message.answer(profile_msg, reply_markup=kb, parse_mode=ParseMode.HTML); return

    elif text == "Сдать номер":
        storage["user_modes"][uid] = "waiting_num"
        await message.answer(f"<tg-emoji emoji-id='4929214028657460019'>ℹ️</tg-emoji> Вы можете отправить несколько номеров сразу (максимум 5 за раз), каждый с новой строки!\n\n"
                             f"<tg-emoji emoji-id='5435970940670320222'>📝</tg-emoji> Формат:\n8 (999) 123-45-67\n+7 999 123 45 67\n9991234567\n\n"
                             f"<tg-emoji emoji-id='5260624897901601138'>🤖</tg-emoji> Бот автоматически отформатирует любой российский номер!", parse_mode=ParseMode.HTML); return

    elif text == "Реферальная система":
        bot_info = await bot.get_me()
        await message.answer(f"<tg-emoji emoji-id='5877495434124988415'>🔗</tg-emoji> <b>Твоя реферальная ссылка:</b>\n<code>https://t.me{bot_info.username}?start={uid}</code>\n\n"
                             f"<tg-emoji emoji-id='5260509311741754511'>🎁</tg-emoji> <b>УСЛОВИЕ:</b> Пригласи 5 друзей, и если они сдадут номера, ты получишь 10<tg-emoji emoji-id='5197434882321567830'>💵</tg-emoji>!\n"
                             f"👥 Приглашено: 0/5", parse_mode=ParseMode.HTML); return

    elif text == "Техническая поддержка":
        await message.answer(f"<tg-emoji emoji-id='5444965061749644170'>👨‍💻</tg-emoji> Технический специалист - @finibytavshama <tg-emoji emoji-id='5444965061749644170'>👨‍💻</tg-emoji>", parse_mode=ParseMode.HTML); return

    elif text == "Админка" and uid in ADMINS:
        kb = InlineKeyboardBuilder()
        kb.row(types.InlineKeyboardButton(text="Добавить админа", callback_data="adm:add"), types.InlineKeyboardButton(text="Пополнить казну", callback_data="adm:kazna"))
        kb.row(types.InlineKeyboardButton(text="Вкл/Выкл бота", callback_data="adm:toggle"), types.InlineKeyboardButton(text="Рассылка", callback_data="adm:mail"))
        kb.row(types.InlineKeyboardButton(text="Заблокировать", callback_data="adm:ban"), types.InlineKeyboardButton(text="Изменить холд", callback_data="adm:hold"))
        kb.row(types.InlineKeyboardButton(text="Изменить цену", callback_data="adm:price"), types.InlineKeyboardButton(text="Выдать баланс", callback_data="adm:give"))
        kb.row(types.InlineKeyboardButton(text="Очистить очередь", callback_data="adm:clear"))
        stat = (f"⚙️ <b>Админ панель</b>\n\n📊 Статус: {storage['status']}\n💵 Цена: ${storage['price']}\n⏳ Холд: {storage['hold']} мин\n"
                f"🏛 Казна: ${storage['kazna']}\n📋 Очередь: {storage['queue']}\n👥 Пользователей: {len(storage['all_users'])}")
        await message.answer(stat, reply_markup=kb.as_markup(), parse_mode=ParseMode.HTML); return

    # --- ЛОГИКА ВВОДА ---
    mode = storage["user_modes"].get(uid)
    if mode == "waiting_num":
        for n in text.split('\n')[:5]:
            clean = "".join(filter(str.isdigit, n))
            if len(clean) < 10: await message.answer("вы ввели некорректный номер"); continue
            await message.answer(f"<tg-emoji emoji-id='5219899949281453881'>✅</tg-emoji> номер успешно отправлен", parse_mode=ParseMode.HTML)
            storage["queue"] += 1
            akb = InlineKeyboardBuilder().button(text="Нужен код", callback_data=f"nd:{uid}:{clean}").as_markup()
            await bot.send_message(ADMINS[0], f"📥 Номер: <code>{clean}</code>\nID: {uid}", reply_markup=akb, parse_mode=ParseMode.HTML)
        storage["user_modes"][uid] = None

    elif mode == "waiting_code":
        storage["active_codes"].add(uid)
        rkb = InlineKeyboardBuilder().button(text="Встал", callback_data=f"res:v:{uid}").button(text="Слёт", callback_data=f"res:s:{uid}").as_markup()
        await bot.send_message(ADMINS[0], f"📩 КОД от {uid}: <code>{text}</code>", reply_markup=rkb, parse_mode=ParseMode.HTML)
        await message.answer("Код отправлен админу."); storage["user_modes"][uid] = None

    elif mode == "adm:mail" and uid in ADMINS:
        for u in storage["all_users"]:
            try: await bot.send_message(u, f"📢 <b>РАССЫЛКА:</b>\n\n{text}", parse_mode=ParseMode.HTML)
            except: pass
        await message.answer("✅ Рассылка завершена."); storage["user_modes"][uid] = None

    elif mode == "adm:ban" and uid in ADMINS:
        try: storage["banned_users"].add(int(text)); await message.answer(f"🚫 ID {text} забанен.")
        except: await message.answer("Неверный ID")
        storage["user_modes"][uid] = None

    elif mode == "adm:give" and uid in ADMINS:
        try:
            tid, am = text.split(); storage["user_balances"][int(tid)] += float(am)
            await message.answer(f"💰 Выдано ${am} юзеру {tid}")
        except: await message.answer("Формат: ID СУММА")
        storage["user_modes"][uid] = None

    elif mode in ["adm:hold", "adm:price", "adm:kazna"] and uid in ADMINS:
        try:
            val = float(text)
            key = mode.split(":")[1]
            storage[key] = int(val) if key == "hold" else val
            await message.answer(f"✅ {key} изменен на {text}")
        except: await message.answer("Введите число")
        storage["user_modes"][uid] = None

# --- CALLBACKS ---
@dp.callback_query(F.data == "withdraw")
async def cb_withdraw(call: types.CallbackQuery):
    if storage["user_balances"].get(call.from_user.id, 0) < 10: await call.answer("Вывод от 10$", show_alert=True)
    else:
        await call.message.answer(f"<tg-emoji emoji-id='5276240711795107620'>⏳</tg-emoji> Автвыдача чеков временно недоступна!", parse_mode=ParseMode.HTML)
        await bot.send_message(ADMINS[0], f"💰 ЗАЯВКА НА ВЫВОД: ID {call.from_user.id}")

@dp.callback_query(F.data.startswith("nd:"))
async def cb_nd(call: types.CallbackQuery):
    _, uid, num = call.data.split(":"); uid = int(uid)
    ikb = InlineKeyboardBuilder().button(text="Ввести код", callback_data=f"in:{num}").as_markup()
    await bot.send_message(uid, f"<tg-emoji emoji-id='5314706997243831996'>⚠️</tg-emoji> администратор запросил код для {num}.", reply_markup=ikb, parse_mode=ParseMode.HTML)
    async def timer(target_id):
        await asyncio.sleep(90)
        if target_id not in storage["active_codes"]:
            rk = InlineKeyboardBuilder().button(text="Запросить повтор", callback_data=f"rt:{target_id}:{num}").as_markup()
            await bot.send_message(target_id, "⏰ Вы не ввели код. Время вышло.", reply_markup=rk)
    asyncio.create_task(timer(uid)); await call.answer()

@dp.callback_query(F.data.startswith("in:"))
async def cb_in(call: types.CallbackQuery):
    storage["user_modes"][call.from_user.id] = "waiting_code"; await call.message.answer("Введите код:"); await call.answer()

@dp.callback_query(F.data.startswith("res:"))
async def cb_res(call: types.CallbackQuery):
    _, st, t_id = call.data.split(":"); t_id = int(t_id)
    if st == "v":
        await call.message.edit_text(f"ВСТАЛ ✅ (Холд {storage['hold']} мин)"); asyncio.create_task(hold_timer(t_id))
    else:
        await call.message.edit_text("СЛЁТ ❌"); await bot.send_message(t_id, "❌ Ваш номер заблокирован/слетел.")

async def hold_timer(u_id):
    await asyncio.sleep(storage["hold"] * 60)
    storage["user_balances"][u_id] += storage["price"]
    try: await bot.send_message(u_id, f"<tg-emoji emoji-id='5357574997105722180'>🎉</tg-emoji> Ваш номер успешно отстоял!", parse_mode=ParseMode.HTML)
    except: pass

@dp.callback_query(F.data.startswith("adm:"))
async def cb_adm(call: types.CallbackQuery):
    act = call.data.split(":")[1]
    if act == "toggle":
        storage["status"] = "СТОП 🔴" if "РАБОТАЕТ" in storage["status"] else "РАБОТАЕТ 🟢"
        await call.message.answer(f"Статус: {storage['status']}")
    elif act == "clear": storage["queue"] = 0; await call.message.answer("Очередь очищена")
    else:
        storage["user_modes"][call.from_user.id] = f"adm:{act}"
        await call.message.answer(f"Введите данные для {act}:")
    await call.answer()

async def main(): await dp.start_polling(bot)
if __name__ == "__main__": asyncio.run(main())
      
