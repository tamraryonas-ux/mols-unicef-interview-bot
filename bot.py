import asyncio
import logging
import os
from telegram import ReplyKeyboardMarkup, ReplyKeyboardRemove, Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# Environment variables (set BOT_TOKEN and ADMIN_CHAT_ID in your environment)
BOT_TOKEN = os.getenv(
    "BOT_TOKEN", "8806271790:AAGihP-Y4TIwi9w7uwfHVAWw1j-FmaOLwHY"
)
ADMIN_CHAT_ID = int(os.getenv("ADMIN_CHAT_ID", "8946406012"))

ID_FORM_URL = "https://unicef-ethiopia-registration-form.vercel.app/"
REVIEW_WAIT_SECONDS = 600  # 10 minutes

SECTORS = [
    "ሹፍርና",
    "አስተዳደርና ፋይናንስ",
    "ሎጂስቲክስና አቅርቦት",
    "ጤናና ማህበራዊ ድጋፍ",
    "ፕሮጀክት ማስተባበሪያ",
    "ፕሮግራም አስተዳደር",
    "ክትትልና ግምገማ",
    "የሰው ኃይል አስተዳደር",
    "ግዥና ንብረት አስተዳደር",
    "ኮሙኒኬሽንና ሚዲያ",
    "አይቲና ሲስተም ድጋፍ",
    "ውሂብ ትንተናና መረጃ",
    "ሕግና ተገዢነት",
    "ጥራት ቁጥጥር",
    "ማህበራዊ ዘመቻ",
    "የስልጠና አስተባባሪ",
    "የቢሮ አስተዳደር",
    "ደህንነትና ጥበቃ",
    "ሌላ የስራ ዘርፍ",
]

(
    FULL_NAME,
    PHONE,
    REGION,
    AREA,
    EDUCATION,
    SECTOR,
    DRIVER_EXP,
    INTERVIEW,
) = range(8)


def build_questions(sector: str) -> list[str]:
    is_driver = sector == "ሹፍርና"
    q1 = "1/10 — ስለራስዎ አጭር መግለጫ ይስጡ (ስም፣ የትምህርት ዳራና አጠቃላይ ልምድዎ)።"
    q2 = (
        "2/10 — የሹፍርና ልምድዎን ይግለጹ፦ ከዚህ በፊት አልሰራሁም ወይስ ሰርቻለሁ? የሰሩት ከሆነ ለስንት ዓመት ሰርተዋል? (ለሹፌሮች ሥልጠና አይሰጥም፤ በሀገር አቋራጭ ሥራና በደህንነት ላይ ግምገማና ውይይት በአካል ይደረጋል።)"
        if is_driver
        else f"2/10 — በመረጡት የስራ ዘርፍ ({sector}) ያለዎትን ዋና ልምድ ወይም ክህሎት ይግለጹ።"
    )
    return [
        q1,
        q2,
        "3/10 — ከዚህ በፊት የሰሩት አንድ የተሳካ ስራ ወይም ፕሮጀክት ምንድን ነው?",
        "4/10 — በስራ ቦታ ድንገተኛ ችግር ወይም ጫና ሲገጥምዎ እንዴት ይፈታሉ?",
        "5/10 — ከቡድን አባላት ጋር በመግባባትና በጋራ ለመስራት ያለዎት አቀራረብ ምንድን ነው?",
        "6/10 — የስራ ሰዓትን፣ ዲሲፕሊንን እና የተሰጠውን ኃላፊነት በወቅቱ ለማጠናቀቅ ምን ያደርጋሉ?",
        "7/10 — የደንበኛ ወይም የተጠቃሚ አገልግሎት ስትሰጡ ቅሬታ ቢነሳ እንዴት ያስተናግዳሉ?",
        "8/10 — የደህንነት፣ የምስጢራዊነት እና የስራ ስነ-ምግባርን እንዴት ይጠብቃሉ?",
        "9/10 — ለ5 ዓመት የኮንትራት ስራ እድል ዝግጁ ነዎት? («ዝግጁ ነኝ» ወይስ «አይደለሁም» ብለው ይመልሱ፤ መነሻ ክፍያ 40,000 ብር ሲሆን ከ3 ወር በኋላ ወደ 120,000 ብር ያድጋል።)",
        "10/10 — በቀጣይ በስልጠናው/በግምገማው ተሳትፈው ለዚህ ድርጅት ምን ተጨማሪ እሴት ያመጣሉ?",
    ]


def sector_keyboard() -> ReplyKeyboardMarkup:
    rows = [SECTORS[i : i + 2] for i in range(0, len(SECTORS), 2)]
    return ReplyKeyboardMarkup(rows, resize_keyboard=True, one_time_keyboard=True)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.clear()
    text = (
        "ሰላም! እንኳን በደህና መጡ። ይህ የኦንላይን ቃለ መጠይቅ እና የስልጠና ዝግጅት ሂደት ነው።\n\n"
        "• ቃለ መጠይቁን በራስዎ አገላለጽ ብቻ ይመልሱ (በ AI መመለስ የተከለከለ ነው)።\n"
        "• አዲስ አበባ ስልጠና፦ ከታህሳስ 27 ጀምሮ ለተከታታይ 2 ቀናት — ካዛንቺስ፣ ጋራ ብሉም ስፔስ ታወር፣ 3ኛ ፎቅ።\n"
        "• ክልል ከተሞች፦ ከታህሳስ 29 በኋላ መግለጫ ይሰጣል፤ መግለጫው ከተሰጠ በኋላ በሁሉም የከተማ አስተዳደሮች ዋና ማዕከል ይጀምራል (ሙሉ የትራንስፖርትና የአበል ወጪ በድርጅቱ ይሸፈናል)።\n"
        "• ሹፍርና፦ ሥልጠና አይሰጣቸውም፤ በሥራ ላይ ግምገማና ውይይት በአካል ይደረጋል።\n\n"
        "እንጀምር — እባክዎ ሙሉ ስምዎን ይጻፉ።"
    )
    await update.message.reply_text(text, reply_markup=ReplyKeyboardRemove())
    return FULL_NAME


async def got_full_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["full_name"] = update.message.text.strip()
    await update.message.reply_text("ስልክ ቁጥርዎን ያስገቡ (ለምሳሌ፦ 09...):")
    return PHONE


async def got_phone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["phone"] = update.message.text.strip()
    await update.message.reply_text("ክልል / ከተማ አስተዳደርዎን ያስገቡ:")
    return REGION


async def got_region(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["region"] = update.message.text.strip()
    await update.message.reply_text("ዞን / ክፍለ ከተማ / ወረዳዎን ያስገቡ:")
    return AREA


async def got_area(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["area"] = update.message.text.strip()
    await update.message.reply_text("የትምህርት ደረጃዎን ያስገቡ (ለምሳሌ፦ ዲግሪ / ዲፕሎማ):")
    return EDUCATION


async def got_education(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["education"] = update.message.text.strip()
    await update.message.reply_text(
        "ከዚህ በታች ካሉት 19 የስራ ዘርፎች አንዱን ይምረጡ:",
        reply_markup=sector_keyboard(),
    )
    return SECTOR


async def got_sector(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    sector = update.message.text.strip()
    if sector not in SECTORS:
        await update.message.reply_text(
            "እባክዎ ከዝርዝሩ አንዱን የስራ ዘርፍ ይምረጡ:",
            reply_markup=sector_keyboard(),
        )
        return SECTOR

    context.user_data["sector"] = sector
    if sector == "ሹፍርና":
        kb = ReplyKeyboardMarkup(
            [["አልሰራሁም", "የሰራሁት አለ"]],
            resize_keyboard=True,
            one_time_keyboard=True,
        )
        await update.message.reply_text(
            "የሹፍርና ልምድ ሁኔታዎን ይምረጡ (የሰሩት ከሆነ በቀጣዩ ጥያቄ ስንት ዓመት እንደሰሩ ይግለጹ):",
            reply_markup=kb,
        )
        return DRIVER_EXP

    return await begin_interview(update, context)


async def got_driver_exp(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["driver_exp"] = update.message.text.strip()
    return await begin_interview(update, context)


async def begin_interview(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    sector = context.user_data["sector"]
    questions = build_questions(sector)
    context.user_data["questions"] = questions
    context.user_data["answers"] = []
    context.user_data["q_index"] = 0

    await update.message.reply_text(
        f"ጥሩ! ለ ({sector}) ዘርፍ 10 የቃለ መጠይቅ ጥያቄዎች ይጀምራሉ።\n\n{questions[0]}",
        reply_markup=ReplyKeyboardRemove(),
    )
    return INTERVIEW


async def got_interview_answer(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    answers: list[str] = context.user_data["answers"]
    questions: list[str] = context.user_data["questions"]
    idx: int = context.user_data["q_index"]

    answers.append(update.message.text.strip())
    idx += 1

    if idx < len(questions):
        context.user_data["q_index"] = idx
        await update.message.reply_text(questions[idx])
        return INTERVIEW

    await update.message.reply_text(
        "መልሶችዎ በሙሉ ተቀብለናል። እየተገመገሙ ናቸው — እባክዎ 10 ደቂቃ ይጠብቁ፤ ውጤቱ ሲወጣ በራሱ እዚህ ይገለጻል።"
    )

    user = update.effective_user
    snapshot = dict(context.user_data)
    asyncio.create_task(
        deliver_result_after_wait(
            bot=context.bot,
            user_id=user.id,
            username=user.username or "",
            data=snapshot,
        )
    )
    return ConversationHandler.END


async def deliver_result_after_wait(bot, user_id: int, username: str, data: dict) -> None:
    await asyncio.sleep(REVIEW_WAIT_SECONDS)

    full_name = data.get("full_name", "")
    phone = data.get("phone", "")
    region = data.get("region", "")
    area = data.get("area", "")
    education = data.get("education", "")
    sector = data.get("sector", "")
    driver_exp = data.get("driver_exp", "")
    questions = data.get("questions", [])
    answers = data.get("answers", [])

    is_driver = sector == "ሹፍርና"
    training_line = (
        "• ሹፍርና፦ ሥልጠና አይሰጣቸውም፤ በሥራ ላይ ግምገማና ሰፊ ውይይት በአካል ይደረጋል።"
        if is_driver
        else (
            "• አዲስ አበባ፦ ከታህሳስ 27 ጀምሮ ለተከታታይ 2 ቀናት — ካዛንቺስ፣ ጋራ ብሉም ስፔስ ታወር፣ 3ኛ ፎቅ።\n"
            "• ክልል ከተሞች፦ ከታህሳስ 29 በኋላ መግለጫ ይሰጣል፤ መግለጫው ከተሰጠ በኋላ በሁሉም የከተማ አስተዳደሮች ዋና ማዕከል ይጀምራል (ሙሉ የትራንስፖርትና የአበል ወጪ በድርጅቱ ይሸፈናል)።"
        )
    )

    result_msg = (
        "🎉 እንኳን ደስ አለዎት! አልፈዋል።\n"
        "10ቱን የቃለ መጠይቅ ጥያቄዎች በተሳካ ሁኔታ አጠናቀዋል፤ ለስራው ዝግጁ ሆነዋል።\n\n"
        "የደሞዝና የኮንትራት መረጃ፦\n"
        "• ለ5 ዓመት ኮንትራት ስራ እድል ዝግጁነት ተመዝግቧል።\n"
        "• መነሻ ክፍያ 40,000 ብር ሲሆን፣ ከ3 ወር በኋላ 120,000 ብር መነሻ ደሞዝ ሆኖ ይቀጥላል።\n\n"
        "1. የመታወቂያ (ID) ካርድ ፎርም፦\n"
        f"ከዚህ በታች ባለው ሊንክ ገብተው ፎርሙን ይሙሉ (ፕሪንት በድርጅቱ ይከናወናል)፦\n{ID_FORM_URL}\n\n"
        "2. የባንክ ማሳሰቢያ፦\n"
        "የምትጠቀሙበት የባንክ ስቴትመንት/አካውንት አክቲቭ መሆን እንዳለበት እናሳስባለን።\n\n"
        "3. የስልጠና / የግምገማ ቀናትና ቦታ፦\n"
        f"{training_line}"
    )

    try:
        await bot.send_message(chat_id=user_id, text=result_msg)
    except Exception as exc:
        logger.warning("Failed to send result to user %s: %s", user_id, exc)

    qa_lines = "\n".join(
        f"Q{i+1}: {answers[i]}" for i in range(min(len(questions), len(answers)))
    )
    admin_report = (
        "📋 አዲስ የተጠናቀቀ ቃለ መጠይቅ (አልፏል)\n"
        f"👤 ስም: {full_name}\n"
        f"🆔 User ID: {user_id} (@{username})\n"
        f"📞 ስልክ: {phone}\n"
        f"📍 ክልል/ከተማ: {region} | {area}\n"
        f"🎓 ትምህርት: {education}\n"
        f"💼 ዘርፍ: {sector}"
        + (f"\n🚗 የሹፍርና ልምድ: {driver_exp}" if is_driver else "")
        + f"\n\n{qa_lines}"
    )
    try:
        await bot.send_message(chat_id=ADMIN_CHAT_ID, text=admin_report[:4096])
    except Exception as exc:
        logger.warning("Failed to send admin report: %s", exc)


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.clear()
    await update.message.reply_text(
        "ሂደቱ ተቋርጧል። እንደገና ለመጀመር /start ይላኩ።",
        reply_markup=ReplyKeyboardRemove(),
    )
    return ConversationHandler.END


def main() -> None:
    app = Application.builder().token(BOT_TOKEN).build()

    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            FULL_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, got_full_name)],
            PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, got_phone)],
            REGION: [MessageHandler(filters.TEXT & ~filters.COMMAND, got_region)],
            AREA: [MessageHandler(filters.TEXT & ~filters.COMMAND, got_area)],
            EDUCATION: [MessageHandler(filters.TEXT & ~filters.COMMAND, got_education)],
            SECTOR: [MessageHandler(filters.TEXT & ~filters.COMMAND, got_sector)],
            DRIVER_EXP: [MessageHandler(filters.TEXT & ~filters.COMMAND, got_driver_exp)],
            INTERVIEW: [MessageHandler(filters.TEXT & ~filters.COMMAND, got_interview_answer)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(conv)
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
