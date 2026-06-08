import logging
import os
import json
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, InputMediaPhoto
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    ContextTypes, MessageHandler, filters
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = os.getenv("BOT_TOKEN", "")
MANAGER_USERNAME = "@footshop_manager"

# Фото товаров (реальные ссылки на изображения)
PRODUCTS = {
    "butsy": [
        {
            "id": "b1", "name": "Nike Mercurial Vapor 16",
            "type": "Бутсы FG (натуральный газон)", "price": 12900,
            "emoji": "🟡", "brand": "Nike", "sizes": [39,40,41,42,43,44,45],
            "photo": "https://static.nike.com/a/images/t_PDP_1280_v1/f_auto,q_auto:eco/dcde294e-7851-4350-9c50-2870e89fbd50/NIKE+MERCURIAL+VAPOR+16+ELITE+FG.png",
            "desc": "Скоростные бутсы для натурального газона. Карбоновая пластина, узкий носок."
        },
        {
            "id": "b2", "name": "Adidas Predator Elite",
            "type": "Бутсы FG/AG", "price": 14500,
            "emoji": "🔴", "brand": "Adidas", "sizes": [40,41,42,43,44,45],
            "photo": "https://assets.adidas.com/images/h_840,f_auto,q_auto,fl_lossy,c_fill,g_auto/fbaf0513e8994b30b825af7800ed18fb_9366/Predator_Elite_Firm_Ground_Boots_Black_IG6449_01_standard.jpg",
            "desc": "Контрольные бутсы с технологией Controlskin. Идеальный пас и удар."
        },
        {
            "id": "b3", "name": "Puma Future 7 Pro",
            "type": "Бутсы FG/AG", "price": 11200,
            "emoji": "🟠", "brand": "Puma", "sizes": [39,40,41,42,43,44,45,46],
            "photo": "https://images.puma.com/image/upload/f_auto,q_auto,b_rgb:fafafa/global/107707/01/sv01/fnd/PNA/fmt/png/FUTURE-7-PRO-FG/AG-Men%27s-Football-Boots",
            "desc": "Адаптивная шнуровка FUZIONFIT+. Идеально облегает стопу."
        },
    ],
    "sorok": [
        {
            "id": "s1", "name": "Nike Phantom GX 2",
            "type": "Сороконожки TF", "price": 9800,
            "emoji": "🟢", "brand": "Nike", "sizes": [39,40,41,42,43,44],
            "photo": "https://static.nike.com/a/images/t_PDP_1280_v1/f_auto,q_auto:eco/u_126ab356-44d8-4a80-b4a3-359e6fe0bd5e,c_fit,fl_relative,w_1.0,h_1.0,x_0.0,y_0.0/13f2e1e1-3e03-4b1e-a8bc-dc3b9f1bc6cc/PHANTOM+GX+2+ACADEMY+TF.png",
            "desc": "Сороконожки для искусственного покрытия. Точный пас, мягкое касание."
        },
        {
            "id": "s2", "name": "Adidas Copa Pure TF",
            "type": "Сороконожки AG/TF", "price": 8200,
            "emoji": "⚫", "brand": "Adidas", "sizes": [40,41,42,43,44,45],
            "photo": "https://assets.adidas.com/images/h_840,f_auto,q_auto,fl_lossy,c_fill,g_auto/5a3e1e8f92004e8dac75af7800f19a46_9366/Copa_Pure_2_Club_Turf_Boots_Black_ID4323_01_standard.jpg",
            "desc": "Классика Adidas. Кожаный верх, мягкое касание мяча."
        },
        {
            "id": "s3", "name": "New Balance Furon v7 TF",
            "type": "Сороконожки TF", "price": 8900,
            "emoji": "🔵", "brand": "New Balance", "sizes": [39,40,41,42,43,44,45],
            "photo": "https://nb.scene7.com/is/image/NB/msf1tb75_nb_02_i?$pdpflexf2$&qlt=80&fmt=webp&wid=880&hei=880",
            "desc": "Лёгкая и адаптивная колодка. Отличное сцепление на TF."
        },
    ],
    "futsal": [
        {
            "id": "f1", "name": "Nike React Gato",
            "type": "Футзалки (зал/манеж)", "price": 7500,
            "emoji": "🔵", "brand": "Nike", "sizes": [39,40,41,42,43,44,45,46],
            "photo": "https://static.nike.com/a/images/t_PDP_1280_v1/f_auto,q_auto:eco/5c559f69-f70c-44da-8938-b3bbb1abc46b/REACT+GATO+IC.png",
            "desc": "Пеновая подошва React для максимального комфорта в зале."
        },
        {
            "id": "f2", "name": "Puma King Match IT",
            "type": "Футзалки Indoor", "price": 6800,
            "emoji": "🟤", "brand": "Puma", "sizes": [40,41,42,43,44,45],
            "photo": "https://images.puma.com/image/upload/f_auto,q_auto,b_rgb:fafafa/global/107259/01/sv01/fnd/PNA/fmt/png/KING-MATCH-IT-Men%27s-Football-Boots",
            "desc": "Легендарная модель King. Мягкая кожа, отличное чувство мяча."
        },
        {
            "id": "f3", "name": "Adidas Predator Accuracy.3 IN",
            "type": "Футзалки Indoor", "price": 7200,
            "emoji": "⚪", "brand": "Adidas", "sizes": [39,40,41,42,43,44,45],
            "photo": "https://assets.adidas.com/images/h_840,f_auto,q_auto,fl_lossy,c_fill,g_auto/d4905b1efbf0486b8257af5e015e6959_9366/Predator_Accuracy.3_Indoor_Boots_White_GW4596_01_standard.jpg",
            "desc": "Зональные накладки для точного контроля. Нескользящая подошва."
        },
    ]
}

CAT_NAMES = {"butsy": "⚽ Бутсы", "sorok": "🔵 Сороконожки", "futsal": "🏟 Футзалки"}

def get_product_by_id(pid):
    for items in PRODUCTS.values():
        for p in items:
            if p["id"] == pid:
                return p
    return None

def get_cat_by_pid(pid):
    for cat, items in PRODUCTS.items():
        if any(p["id"] == pid for p in items):
            return cat
    return "butsy"

def get_cart(context):
    if "cart" not in context.user_data:
        context.user_data["cart"] = []
    return context.user_data["cart"]

def get_orders(context):
    if "orders" not in context.user_data:
        context.user_data["orders"] = []
    return context.user_data["orders"]

def format_cart(cart):
    if not cart:
        return "🛒 Корзина пуста"
    lines = []
    total = 0
    for i, item in enumerate(cart, 1):
        price_fmt = f"{item['price']:,}".replace(",", " ")
        lines.append(f"{i}. {item['emoji']} {item['name']} — р.{item['size']} — {price_fmt} ₽")
        total += item["price"]
    total_fmt = f"{total:,}".replace(",", " ")
    lines.append(f"\n💰 *Итого: {total_fmt} ₽*")
    return "\n".join(lines)

# ─── MAIN MENU ────────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = [
        [InlineKeyboardButton("👟 Каталог", callback_data="menu_catalog")],
        [InlineKeyboardButton("🛒 Корзина", callback_data="menu_cart"),
         InlineKeyboardButton("📋 Мои заказы", callback_data="menu_orders")],
        [InlineKeyboardButton("💬 Менеджер", callback_data="menu_manager"),
         InlineKeyboardButton("ℹ️ О нас", callback_data="menu_about")],
    ]
    text = (
        "👟 Привет! Добро пожаловать в *FootShop*!\n\n"
        "Мы продаём профессиональную футбольную обувь:\n"
        "⚽ Бутсы · 🔵 Сороконожки · 🏟 Футзалки\n\n"
        "Выберите раздел:"
    )
    if update.message:
        await update.message.reply_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb))
    else:
        await update.callback_query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb))

# ─── CATALOG ──────────────────────────────────────────────────
async def show_catalog(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = [
        [InlineKeyboardButton("⚽ Бутсы", callback_data="cat_butsy")],
        [InlineKeyboardButton("🔵 Сороконожки", callback_data="cat_sorok")],
        [InlineKeyboardButton("🏟 Футзалки", callback_data="cat_futsal")],
        [InlineKeyboardButton("🏠 Главное меню", callback_data="start")],
    ]
    await update.callback_query.edit_message_text(
        "📦 Выберите категорию:", reply_markup=InlineKeyboardMarkup(kb)
    )

async def show_category(update: Update, context: ContextTypes.DEFAULT_TYPE, cat: str):
    items = PRODUCTS[cat]
    text = f"{CAT_NAMES[cat]} — выберите модель:\n\n"
    for p in items:
        price_fmt = f"{p['price']:,}".replace(",", " ")
        text += f"{p['emoji']} *{p['name']}*\n{p['type']} — {price_fmt} ₽\n\n"
    kb = [[InlineKeyboardButton(f"{p['emoji']} {p['name']}", callback_data=f"prod_{p['id']}")] for p in items]
    kb.append([InlineKeyboardButton("← Назад", callback_data="menu_catalog")])
    await update.callback_query.edit_message_text(
        text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb)
    )

async def show_product(update: Update, context: ContextTypes.DEFAULT_TYPE, pid: str):
    p = get_product_by_id(pid)
    if not p:
        return
    cat = get_cat_by_pid(pid)
    price_fmt = f"{p['price']:,}".replace(",", " ")
    caption = (
        f"{p['emoji']} *{p['name']}*\n"
        f"_{p['type']}_\n\n"
        f"🏷 Бренд: {p['brand']}\n"
        f"💰 Цена: {price_fmt} ₽\n"
        f"📝 {p['desc']}\n\n"
        f"👇 Выберите размер:"
    )
    # Кнопки размеров — используем простой формат: sz|pid|размер
    size_buttons = []
    row = []
    for s in p["sizes"]:
        row.append(InlineKeyboardButton(str(s), callback_data=f"sz|{pid}|{s}"))
        if len(row) == 4:
            size_buttons.append(row)
            row = []
    if row:
        size_buttons.append(row)
    size_buttons.append([InlineKeyboardButton("← Назад", callback_data=f"cat_{cat}")])

    try:
        await update.callback_query.message.reply_photo(
            photo=p["photo"],
            caption=caption,
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(size_buttons)
        )
        await update.callback_query.message.delete()
    except Exception:
        await update.callback_query.edit_message_text(
            caption, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(size_buttons)
        )

async def add_to_cart(update: Update, context: ContextTypes.DEFAULT_TYPE, pid: str, size: int):
    p = get_product_by_id(pid)
    if not p:
        await update.callback_query.answer("Товар не найден!")
        return
    cart = get_cart(context)
    cart.append({**p, "size": size})
    cat = get_cat_by_pid(pid)
    price_fmt = f"{p['price']:,}".replace(",", " ")
    kb = [
        [InlineKeyboardButton("🛒 Перейти в корзину", callback_data="menu_cart")],
        [InlineKeyboardButton("← Продолжить покупки", callback_data=f"cat_{cat}")],
        [InlineKeyboardButton("🏠 Главное меню", callback_data="start")],
    ]
    await update.callback_query.answer(f"✅ Добавлено в корзину!")
    await update.callback_query.edit_message_caption(
        caption=(
            f"✅ *{p['name']}* размер {size} добавлен в корзину!\n\n"
            f"💰 {price_fmt} ₽\n"
            f"🛒 В корзине: {len(cart)} товар(ов)"
        ),
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(kb)
    )

# ─── CART ─────────────────────────────────────────────────────
async def show_cart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cart = get_cart(context)
    text = "🛒 *Ваша корзина:*\n\n" + format_cart(cart)
    kb = []
    if cart:
        for i, item in enumerate(cart):
            kb.append([InlineKeyboardButton(
                f"❌ {item['name']} р.{item['size']}",
                callback_data=f"rm|{i}"
            )])
        kb.append([InlineKeyboardButton("💳 Оформить заказ", callback_data="checkout")])
        kb.append([InlineKeyboardButton("🗑 Очистить корзину", callback_data="clear_cart")])
    kb.append([InlineKeyboardButton("👟 Каталог", callback_data="menu_catalog")])
    kb.append([InlineKeyboardButton("🏠 Главное меню", callback_data="start")])
    try:
        await update.callback_query.edit_message_text(
            text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb)
        )
    except Exception:
        await update.callback_query.message.reply_text(
            text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb)
        )

async def remove_item(update: Update, context: ContextTypes.DEFAULT_TYPE, idx: int):
    cart = get_cart(context)
    if 0 <= idx < len(cart):
        removed = cart.pop(idx)
        await update.callback_query.answer(f"Удалено: {removed['name']}")
    await show_cart(update, context)

async def clear_cart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["cart"] = []
    await update.callback_query.answer("Корзина очищена")
    await show_cart(update, context)

# ─── CHECKOUT ─────────────────────────────────────────────────
async def checkout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cart = get_cart(context)
    if not cart:
        await update.callback_query.answer("Корзина пуста!")
        return
    kb = [
        [InlineKeyboardButton("💳 Карта онлайн", callback_data="pay_card")],
        [InlineKeyboardButton("💵 Наличными при получении", callback_data="pay_cash")],
        [InlineKeyboardButton("← Назад в корзину", callback_data="menu_cart")],
    ]
    await update.callback_query.edit_message_text(
        "💳 Выберите способ оплаты:", reply_markup=InlineKeyboardMarkup(kb)
    )

async def process_payment(update: Update, context: ContextTypes.DEFAULT_TYPE, method: str):
    cart = get_cart(context)
    if not cart:
        return
    total = sum(i["price"] for i in cart)
    total_fmt = f"{total:,}".replace(",", " ")
    orders = get_orders(context)
    order = {
        "num": len(orders) + 1,
        "date": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "items": list(cart),
        "total": total,
        "payment": "💳 Карта" if method == "card" else "💵 Наличные",
        "status": "⏳ В обработке"
    }
    orders.append(order)
    context.user_data["cart"] = []

    pay_info = "📲 Ссылка на оплату придёт в течение 5 минут." if method == "card" else "📲 Менеджер уточнит адрес доставки."
    msg = (
        f"✅ *Заказ №{order['num']} оформлен!*\n\n"
        f"{format_cart(order['items'])}\n\n"
        f"💳 Оплата: {order['payment']}\n"
        f"📅 Дата: {order['date']}\n\n"
        f"{pay_info}\n"
        f"Менеджер: {MANAGER_USERNAME}"
    )
    kb = [
        [InlineKeyboardButton("📋 Мои заказы", callback_data="menu_orders")],
        [InlineKeyboardButton("🏠 Главное меню", callback_data="start")],
    ]
    try:
        await update.callback_query.edit_message_text(
            msg, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb)
        )
    except Exception:
        await update.callback_query.message.reply_text(
            msg, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb)
        )

# ─── ORDERS HISTORY ───────────────────────────────────────────
async def show_orders(update: Update, context: ContextTypes.DEFAULT_TYPE):
    orders = get_orders(context)
    kb = [[InlineKeyboardButton("🏠 Главное меню", callback_data="start")]]
    if not orders:
        text = "📋 *Мои заказы*\n\nУ вас пока нет заказов."
    else:
        text = "📋 *Мои заказы:*\n\n"
        for o in reversed(orders):
            items_str = ", ".join(f"{i['name']} р.{i['size']}" for i in o["items"])
            total_fmt = f"{o['total']:,}".replace(",", " ")
            text += (
                f"*Заказ №{o['num']}* — {o['date']}\n"
                f"{items_str}\n"
                f"💰 {total_fmt} ₽ · {o['payment']} · {o['status']}\n\n"
            )
    try:
        await update.callback_query.edit_message_text(
            text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb)
        )
    except Exception:
        await update.callback_query.message.reply_text(
            text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb)
        )

# ─── OTHER ────────────────────────────────────────────────────
async def show_manager(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = [[InlineKeyboardButton("🏠 Главное меню", callback_data="start")]]
    await update.callback_query.edit_message_text(
        f"💬 *Связь с менеджером*\n\n"
        f"👤 Телеграм: {MANAGER_USERNAME}\n"
        f"📞 Телефон: +7 (900) 000-00-00\n"
        f"🕐 Режим работы: Пн–Сб 9:00–20:00\n\n"
        f"Менеджер поможет с выбором, наличием и доставкой!",
        parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb)
    )

async def show_about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = [[InlineKeyboardButton("🏠 Главное меню", callback_data="start")]]
    await update.callback_query.edit_message_text(
        "ℹ️ *О нас — FootShop*\n\n"
        "✅ Оригинальные бренды: Nike, Adidas, Puma, New Balance\n"
        "✅ Размеры: 35–48 (EU)\n"
        "✅ Доставка по всей России\n"
        "✅ Возврат в течение 14 дней\n"
        "✅ Оплата: наличными и картой онлайн",
        parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb)
    )

# ─── CALLBACK ROUTER ──────────────────────────────────────────
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "start":
        await start(update, context)
    elif data == "menu_catalog":
        await show_catalog(update, context)
    elif data == "menu_cart":
        await show_cart(update, context)
    elif data == "menu_orders":
        await show_orders(update, context)
    elif data == "menu_manager":
        await show_manager(update, context)
    elif data == "menu_about":
        await show_about(update, context)
    elif data.startswith("cat_"):
        await show_category(update, context, data[4:])
    elif data.startswith("prod_"):
        await show_product(update, context, data[5:])
    elif data.startswith("sz|"):
        # формат: sz|pid|size  (например sz|b1|42)
        _, pid, size_str = data.split("|")
        await add_to_cart(update, context, pid, int(size_str))
    elif data.startswith("rm|"):
        await remove_item(update, context, int(data[3:]))
    elif data == "clear_cart":
        await clear_cart(update, context)
    elif data == "checkout":
        await checkout(update, context)
    elif data == "pay_card":
        await process_payment(update, context, "card")
    elif data == "pay_cash":
        await process_payment(update, context, "cash")

async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Напишите /start для начала работы.")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, unknown))
    logger.info("FootShop Bot запущен!")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
