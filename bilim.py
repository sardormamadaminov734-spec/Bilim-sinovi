import time
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

TOKEN = "9175848803:AAGI2drwI_CPCnt0esD8TlBM5SG8sej20BM"

SAVOLLAR = [
    {
        "fan": "Informatika",
        "mavzu": "Sikllar",
        "savol": "while (i <= 5) siklida i++ unutulsa nima bo‘ladi?",
        "variantlar": ["Xato beradi", "Cheksiz sikl", "1 marta ishlaydi", "Hech narsa"],
        "togri": "Cheksiz sikl",
        "izoh": "Shart o‘zgarmay qolgani uchun sikl cheksiz aylanadi.",
    },
    {
        "fan": "Informatika",
        "mavzu": "Sikllar",
        "savol": "for sikli nechta asosiy qismdan iborat bo‘ladi (C/JS/Java)?",
        "variantlar": ["2 ta", "3 ta", "4 ta", "1 ta"],
        "togri": "3 ta",
        "izoh": "Boshlash, shart va qadam (o‘zgartirish) qismlari bo‘ladi.",
    },
    {
        "fan": "Matematika",
        "mavzu": "Kvadrat tenglama",
        "savol": "x^2 - 9 = 0 tenglamaning ildizlari qaysilar?",
        "variantlar": ["3 va -3", "Faqat 3", "9 va -9", "0 va 9"],
        "togri": "3 va -3",
        "izoh": "(x - 3)(x + 3) = 0 bo‘lgani uchun x = 3 yoki x = -3.",
    },
]

# foydalanuvchi holati: user_id -> {"idx": 0, "ball": 0, "vaqt": 0.0}
HOLAT = {}
# umumiy ballar: user_id -> {"ism": "...", "ball": 0}
REYting = {}

def savol_yuborish_matni(idx: int, total: int, s: dict) -> str:
    return (
        f"{s['fan']} · {idx + 1}-savol ({total} tadan)\n"
        f"{s['savol']}"
    )

def variant_klaviaturasi(idx: int, variantlar: list[str]) -> InlineKeyboardMarkup:
    qator1 = [
        InlineKeyboardButton(variantlar[0], callback_data=f"ans_{idx}_0"),
        InlineKeyboardButton(variantlar[1], callback_data=f"ans_{idx}_1"),
    ]
    qator2 = [
        InlineKeyboardButton(variantlar[2], callback_data=f"ans_{idx}_2"),
        InlineKeyboardButton(variantlar[3], callback_data=f"ans_{idx}_3"),
    ]
    return InlineKeyboardMarkup([qator1, qator2])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Bilim Sinovi botiga xush kelibsiz!\n"
        "Buyruqlar: /test, /natijam, /top"
    )

async def test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    ism = update.effective_user.first_name or "O‘quvchi"
    REYting.setdefault(uid, {"ism": ism, "ball": 0})
    HOLAT[uid] = {"idx": 0, "sessiya_ball": 0, "boshlandi": time.time()}

    s = SAVOLLAR[0]
    await update.message.reply_text(
        savol_yuborish_matni(0, len(SAVOLLAR), s),
        reply_markup=variant_klaviaturasi(0, s["variantlar"]),
    )

async def javob_tekshir(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    uid = query.from_user.id
    ism = query.from_user.first_name or "O‘quvchi"

    _, idx_str, var_str = query.data.split("_")
    idx = int(idx_str)
    var_idx = int(var_str)

    if uid not in HOLAT:
        await query.edit_message_text("Testni boshlash uchun /test yuboring.")
        return

    h = HOLAT[uid]
    if idx != h["idx"]:
        await query.answer("Bu eski savol tugmasi.", show_alert=False)
        return

    s = SAVOLLAR[idx]
    tanlangan = s["variantlar"][var_idx]
    ketgan_vaqt = time.time() - h["boshlandi"]

    REYting.setdefault(uid, {"ism": ism, "ball": 0})
    REYting[uid]["ism"] = ism

    if tanlangan == s["togri"]:
        # tez javobga bonus ball (10 ball asosiy + 5 gacha tezlik bonusi)
        bonus = max(0, 5 - int(ketgan_vaqt // 4))
        qushilgan = 10 + bonus
        h["sessiya_ball"] += qushilgan
        REYting[uid]["ball"] += qushilgan
        natija_qatori = f"To‘g‘ri! +{qushilgan} ball"
    else:
        natija_qatori = f"Xato! To‘g‘ri javob: {s['togri']}\nIzoh: {s['izoh']}"

    jami = REYting[uid]["ball"]
    saralangan = sorted(REYting.items(), key=lambda x: x[1]["ball"], reverse=True)
    orin = next((i + 1 for i, (k, _) in enumerate(saralangan) if k == uid), 1)

    await query.edit_message_text(
        f"Siz tanladingiz: {tanlangan}\n\n"
        f"{natija_qatori}\n"
        f"Jami: {jami} ball · Reytingda {orin}-o‘rin"
    )

    keyingi_idx = idx + 1
    if keyingi_idx < len(SAVOLLAR):
        h["idx"] = keyingi_idx
        h["boshlandi"] = time.time()
        ks = SAVOLLAR[keyingi_idx]
        await query.message.reply_text(
            savol_yuborish_matni(keyingi_idx, len(SAVOLLAR), ks),
            reply_markup=variant_klaviaturasi(keyingi_idx, ks["variantlar"]),
        )
    else:
        del HOLAT[uid]
        await query.message.reply_text(
            f"Test yakunlandi! Bu testda {h['sessiya_ball']} ball to‘pladingiz.\n"
            "Reytingni ko‘rish: /top"
        )

async def natijam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    ball = REYting.get(uid, {}).get("ball", 0)
    await update.message.reply_text(f"Sizning jami balingiz: {ball} ball.")

async def top(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not REYting:
        await update.message.reply_text("Hali reyting bo‘sh. /test buyrug‘i bilan boshlang!")
        return
    saralangan = sorted(REYting.items(), key=lambda x: x[1]["ball"], reverse=True)[:10]
    qatorlar = [f"{i + 1}. {d['ism']} — {d['ball']} ball" for i, (_, d) in enumerate(saralangan)]
    await update.message.reply_text("🏆 Top 10 reyting:\n" + "\n".join(qatorlar))

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("test", test))
app.add_handler(CommandHandler("natijam", natijam))
app.add_handler(CommandHandler("top", top))
app.add_handler(CallbackQueryHandler(javob_tekshir, pattern="^ans_"))

print("Bilim Sinovi boti ishga tushdi...")
app.run_polling()