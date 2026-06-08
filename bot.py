import logging
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    ContextTypes, MessageHandler, filters
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = os.getenv("BOT_TOKEN", "8762306682:AAGTvjks8egh0D7IBNtnu1yJiPkwGvQoMsI")
MANAGER_USERNAME = "@footshop_manager"

PRODUCTS = {
    "butsy": [
        {"id": "b1", "name": "Nike Mercurial Vapor 16", "type": "Бутсы FG (натуральный газон)", "price": 12900, "emoji": "🟡", "brand": "Nike", "sizes": [39,40,41,42,43,44,45]},
        {"id": "b2", "name": "Adidas Predator Elite", "type": "Бутсы FG/AG", "price": 14500, "emoji": "🔴", "brand": "Adidas", "sizes": [40,41,42,43,44,45]},
        {"id": "b3", "name": "Puma Future 7 Pro", "type": "Бутсы FG/AG", "price": 11200, "emoji": "🟠", "brand": "Puma", "sizes": [39,40,41,42,43,44,45,46]},
    ],
    "sorok": [
        {"id": "s1", "name": "Nike Phantom GX 2", "type": "Сороконожки TF", "price": 9800, "emoji": "🟢", "brand": "Nike", "sizes": [39,40,41,42,43,44]},
        {"id": "s2", "name": "Adidas Copa Pure TF", "type": "Сороконожки AG/TF", "price": 8200, "emoji": "⚫", "brand": "Adidas", "sizes": [40,41,42,43,44,45]},
        {"id": "s3", "name": "New Balance Furon v7 TF", "type": "Сороконожки TF", "price": 8900, "emoji": "🔵", "brand": "New Balance", "sizes": [39,40,41,42,43,44,45]},
    ],
    "futsal": [
        {"id": "f1", "name": "Nike React Gato", "type": "Футзалки (зал/манеж)", "price": 7500, "emoji": "🔵", "brand": "Nike", "sizes": [39,40,41,42,43,44,45,46]},
        {"id": "f2", "name": "Puma King Match IT", "type": "Футзалки Indoor", "price": 6800, "emoji": "🟤", "brand": "Puma", "sizes": [40,41,42,43,44,45]},
        {"id": "f3", "name": "Adidas Predator Accuracy.3 IN", "type": "Футзалки Indoor", "price": 7200, "emoji": "⚪", "brand": "Adidas", "sizes": [39,40,41,42,43,44,45]},
    ]
}

CAT_NAMES = {"butsy": "⚽ Бутсы", "sorok": "🔵 Сороконожки", "futsal": "🏟 Футзалки"}

def get_product_by_id(pid):
    for items in PRODUCTS.values():
        for p in items:
            if p["id"] == pid:
                return p
    return None

def get_user_cart(context):
    if "cart" not in context.user_data:
        context.user_data["cart"] = []
    return context.user_data["cart"]

def format_cart(cart):
    if not cart:
        return "🛒 Корзина пуста"
    lines = []
    total = 0
    for i, item in enumerate(cart, 1):
        lines.append(f"{i}. {item['emoji']} {item['name']} — р.{item['size']} — {item['price']:,} ₽".replace(",", " "))
        total += item["price"]
    lines.append(f"\n💰 Итого: {total:,} ₽".replace(",", " "))
    return "\n".join(lines)

# ─── MAIN MENU ────────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = [
        [InlineKeyboardButton("👟 Каталог", callback_data="menu_catalog")],
        [InlineKeyboardButton("🛒 Корзина", callback_data="menu_cart"),
         InlineKeyboardButton("💬 Менеджер", callback_data="menu_manager")],
        [InlineKeyboardButton("ℹ️ О нас", callback_data="menu_about")],
    ]
    text = (
        "👟 Привет! Добро пожаловать в *FootShop* — магазин профессиональной футбольной обуви!\n\n"
        "Мы продаём:\n"
        "⚽ Бутсы (натуральный и искусственный газон)\n"
        "🔵 Сороконожки (AG/TF)\n"
        "🏟 Футзалки (зал, манеж)\n\n"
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
    cart = get_user_cart(context)
    text = f"{CAT_NAMES[cat]} — выберите модель:\n\n"
    for p in items:
        text += f"{p['emoji']} *{p['name']}*\n{p['type']}\n💰 {p['price']:,} ₽\n\n".replace(",", " ")
    kb = [[InlineKeyboardButton(f"{p['emoji']} {p['name']}", callback_data=f"prod_{p['id']}")] for p in items]
    kb.append([InlineKeyboardButton("← Назад к категориям", callback_data="menu_catalog")])
    await update.callback_query.edit_message_text(
        text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb)
    )

async def show_product(update: Update, context: ContextTypes.DEFAULT_TYPE, pid: str):
    p = get_product_by_id(pid)
    if not p:
        return
    context.user_data["current_product"] = pid
    cat = next(k for k, v in PRODUCTS.items() if any(x["id"] == pid for x in v))
    text = (
        f"{p['emoji']} *{p['name']}*\n"
        f"_{p['type']}_\n\n"
        f"🏷 Бренд: {p['brand']}\n"
        f"💰 Цена: {p['price']:,} ₽\n\n"
        f"Выберите размер:".replace(",", " ")
    )
    size_buttons = []
    row = []
    for s in p["sizes"]:
        row.append(InlineKeyboardButton(str(s), callback_data=f"size_{pid}_{s}"))
        if len(row) == 4:
            size_buttons.append(row)
            row = []
    if row:
        size_buttons.append(row)
    size_buttons.append([InlineKeyboardButton(f"← Назад", callback_data=f"cat_{cat}")])
    await update.callback_query.edit_message_text(
        text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(size_buttons)
    )

async def add_size_to_cart(update: Update, context: ContextTypes.DEFAULT_TYPE, pid: str, size: int):
    p = get_product_by_id(pid)
    cart = get_user_cart(context)
    cart.append({**p, "size": size})
    cat = next(k for k, v in PRODUCTS.items() if any(x["id"] == pid for x in v))
    kb = [
        [InlineKeyboardButton("🛒 Перейти в корзину", callback_data="menu_cart")],
        [InlineKeyboardButton("← Продолжить покупки", callback_data=f"cat_{cat}")],
        [InlineKeyboardButton("🏠 Главное меню", callback_data="start")],
    ]
    await update.callback_query.edit_message_text(
        f"✅ *{p['name']}* размер {size} добавлен в корзину!\n\n"
        f"В корзине: {len(cart)} товар(ов)",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(kb)
    )

# ─── CART ─────────────────────────────────────────────────────
async def show_cart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cart = get_user_cart(context)
    text = "🛒 *Ваша корзина:*\n\n" + format_cart(cart)
    kb = []
    if cart:
        for i, item in enumerate(cart):
            kb.append([InlineKeyboardButton(f"❌ Удалить: {item['name']} р.{item['size']}", callback_data=f"remove_{i}")])
        kb.append([InlineKeyboardButton("💳 Оформить заказ", callback_data="checkout")])
        kb.append([InlineKeyboardButton("🗑 Очистить корзину", callback_data="clear_cart")])
    kb.append([InlineKeyboardButton("👟 Каталог", callback_data="menu_catalog")])
    kb.append([InlineKeyboardButton("🏠 Главное меню", callback_data="start")])
    await update.callback_query.edit_message_text(
        text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb)
    )

async def remove_from_cart(update: Update, context: ContextTypes.DEFAULT_TYPE, idx: int):
    cart = get_user_cart(context)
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
    cart = get_user_cart(context)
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
    cart = get_user_cart(context)
    total = sum(i["price"] for i in cart)
    user = update.callback_query.from_user
    order_text = format_cart(cart)

    if method == "card":
        pay_text = "💳 Оплата картой онлайн"
        msg = (
            f"✅ *Заказ оформлен!*\n\n{order_text}\n\n"
            f"💳 Способ оплаты: карта онлайн\n\n"
            f"📲 Менеджер отправит ссылку на оплату в течение 5 минут.\n"
            f"Связь: {MANAGER_USERNAME}"
        )
    else:
        pay_text = "💵 Наличными при получении"
        msg = (
            f"✅ *Заказ оформлен!*\n\n{order_text}\n\n"
            f"💵 Оплата: наличными при получении\n\n"
            f"📲 Менеджер свяжется для уточнения адреса доставки.\n"
            f"Связь: {MANAGER_USERNAME}"
        )

    context.user_data["cart"] = []
    kb = [[InlineKeyboardButton("🏠 Главное меню", callback_data="start")]]
    await update.callback_query.edit_message_text(
        msg, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb)
    )

# ─── OTHER PAGES ──────────────────────────────────────────────
async def show_manager(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = [[InlineKeyboardButton("🏠 Главное меню", callback_data="start")]]
    await update.callback_query.edit_message_text(
        f"💬 *Связь с менеджером*\n\n"
        f"👤 Телеграм: {MANAGER_USERNAME}\n"
        f"📞 Телефон: +7 (900) 000-00-00\n"
        f"🕐 Режим работы: Пн–Сб 9:00–20:00\n\n"
        f"Менеджер поможет с выбором, наличием и доставкой!",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(kb)
    )

async def show_about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = [[InlineKeyboardButton("🏠 Главное меню", callback_data="start")]]
    await update.callback_query.edit_message_text(
        "ℹ️ *О нас — FootShop*\n\n"
        "Мы специализируемся на профессиональной футбольной обуви.\n\n"
        "✅ Оригинальные бренды: Nike, Adidas, Puma, New Balance\n"
        "✅ Размеры: 35–48 (EU)\n"
        "✅ Доставка по всей России\n"
        "✅ Возврат в течение 14 дней\n"
        "✅ Оплата: наличными и картой онлайн",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(kb)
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
    elif data == "menu_manager":
        await show_manager(update, context)
    elif data == "menu_about":
        await show_about(update, context)
    elif data.startswith("cat_"):
        await show_category(update, context, data[4:])
    elif data.startswith("prod_"):
        await show_product(update, context, data[5:])
    elif data.startswith("size_"):
        parts = data.split("_")
        pid = parts[1] + "_" + parts[2]
        size = int(parts[3])
        await add_size_to_cart(update, context, pid, size)
    elif data.startswith("remove_"):
        await remove_from_cart(update, context, int(data[7:]))
    elif data == "clear_cart":
        await clear_cart(update, context)
    elif data == "checkout":
        await checkout(update, context)
    elif data == "pay_card":
        await process_payment(update, context, "card")
    elif data == "pay_cash":
        await process_payment(update, context, "cash")

async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Используйте /start для начала работы с ботом.")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, unknown))
    logger.info("FootShop Bot запущен!")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
