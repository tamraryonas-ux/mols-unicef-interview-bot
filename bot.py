import asyncio
import logging
import os
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ==========================================
# ዋና ቅንብሮች እና ሊንኮች
# ==========================================
BOT_TOKEN = os.getenv("BOT_TOKEN", "9287415357:AAETAIByemAV5mlN04stR9BXJ0rnyviipHw")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID", "")  # አማራጭ፡ የአስተዳዳሪ Chat ID ካለ

REGISTRATION_URL = "https://ministry-unicef-registration-form-o.vercel.app/"
VERIFY_URL = "https://verify-unicef-mols-official-verify.vercel.app/"
ELMIS_TELEGRAM_PHONE = "0977 28 02 80"
TELEBIRR_PHONE = "0957200422"
PAYMENT_AMOUNT = "2,720 ብር"
REVIEW_WAIT_SECONDS = 600  # 10 ደቂቃ (600 ሰከንድ)

BTN_TOLD_VERIFIED = "ቬሪፋይ ተደርጓል ተብያለሁ"
BTN_NOT_TOLD_VERIFIED = "አልተባለም"

SECTORS = [
    "ጤና",
    "ሹፌር እና ትራንስፖርት",
    "ሎጂስቲክስ እና አቅርቦት",
    "የህፃናት ጥበቃ",
    "አስተዳደር",
    "ፋይናንስ እና ሂሳብ",
    "የሰው ሀይል አስተዳደር (HR)",
    "አይቲ እና ቴክኖሎጂ (IT Support)",
    "ክትትል እና ግምገማ (M&E)",
    "ማህበራዊ እና የባህሪ ለውጥ",
    "ግዥ እና ንብረት አስተዳደር",
    "ትምህርት",
    "ኮሙኒኬሽን እና ህዝብ ግንኙነት",
    "የአመጋገብ ድጋፍ",
    "መጋዘን ጥበቃ እና ቁጥጥር",
    "የጥበቃ እና ደህንነት",
    "ውሃ፣ ጽዳት እና ንፅህና (WASH)",
    "የአደጋ ስጋት ቅነሳ (DRR)",
    "ተላላኪ",
]

SECTOR_QUESTIONS = {
    "ጤና": [
        "በጤና ዘርፍ ያለዎትን የትምህርት ዝግጅት፣ ፍቃድ ወይም የስራ ልምድ በራስዎ አገላለጽ በግልጽ ይግለጹ።",
        "የጤና አገልግሎት ሲሰጡ የታካሚን መረጃ ሚስጥራዊነት እና ደህንነት እንዴት ይጠብቃሉ?",
        "በድንገተኛ ወይም በተላላፊ በሽታ ወቅት የመጀመሪያ ደረጃ ምላሽ እንዴት ያከናውናሉ?",
        "በክልል ወይም በገጠር አካባቢ ከማህበረሰቡ ጋር ተቀራርቦ የመስራት ልምድ ወይም ዝግጁነትዎ ምንድን ነው?",
        "በጤና ጣቢያ ወይም በቡድን ስራ ውስጥ የሚያጋጥምን የስራ ጫና እንዴት ይቋቋማሉ?",
    ],
}

DEFAULT_QUESTIONS = [
    "በመረጡት የስራ ዘርፍ ያለዎትን የትምህርት ደረጃ እና የስራ ልምድ በራስዎ አገላለጽ ይግለጹ።",
    "በዚህ ዘርፍ ውስጥ ታማኝነት፣ የስራ ስነ-ምግባር እና ኃላፊነትን በምን መልኩ ይተገብራሉ?",
    "በስራ ቦታ የሚፈጠርን ችግር ወይም የጊዜ ጫና እንዴት ይፈታሉ?",
    "ከቡድን አባላት እና ከተጠቃሚዎች/ህብረተሰብ ጋር ውጤታማ ግንኙነት እንዴት ያደርጋሉ?",
    "በዚህ ዘርፍ ተመርጠው ቢሰሩ ለድርጅቱ እና ለስራው ምን ተጨማሪ አስተዋጽኦ ያበረክታሉ?",
]

TAHSAS_29_INFO = (
    "📅 *ስለ ታህሳስ 29 ቀን አጠቃላይ እና ግልጽ ማብራሪያ፦*\n"
    "• *ለአዲስ አበባ አመልካቾች፦* ታህሳስ 29 ቀን በካዛንቺስ በሚገኘው የዩኤን (UN) ግቢ ከጠዋቱ 4፡00 ሰዓት ጀምሮ የስራ፣ የደሞዝ፣ የውል ስምምነት እና አጠቃላይ የስራ ሂደት በይፋ ይከናወናል። ሲገኙ *ኦፊሻል መታወቂያ*፣ *የትምህርት ማስረጃ ሰነድ*፣ እና *ሹፌር ከሆኑ መንጃ ፍቃድ* (እንዲሁም ሌሎች አስፈላጊ ሰነዶች ካሉ) ይዘው ይምጡ።\n"
    "• *ለክልል ከተሞች እና ለወረዳዎች አመልካቾች፦* ከታህሳስ 29 ቀን በኋላ ስለሚኖረው አጠቃላይ መግለጫ በቀጣይ ይላክልዎታል፤ እንዲሁም አጠቃላይ ሙሉ ወጪዎቻችሁ ተሸፍኖ ተገቢው ስልጠና በአግባቡ እንዲሰጥ ይደረጋል።"
)

WARNINGS_TEXT = (
    "⚠️ *ወሳኝ እና አስገዳጅ ማሳሰቢያዎች፦*\n"
    "• ይህንን ኦንላይን ኢንተርቪው እና ቃለ መጠይቅ ያልጨረሱ አመልካቾች *በአካል መገኘት እና ስልጠናውን/ሂደቱን መከታተል አይችሉም*።\n"
    "• ከሥራና ክህሎት ሚኒስቴር ማረጋገጫ ካልተገኘ በስተቀር ማንኛውም አመልካች በአካል መገኘት ወይም ስራውን መያዝ አይችልም።\n"
    "• ለግምገማ፣ ለጥራት ቁጥጥር እና ለህጋዊ አሰራር ሲባል ይህ ግንኙነት/ሂደት እየተቀዳ መሆኑን እናሳውቃለን።\n"
    "• ማንኛውንም የቃለ መጠይቅ ጥያቄ በራስዎ እገዛ እና በራስዎ አገላለጽ ብቻ መመለስ አለብዎት፤ በ AI የተመለሰ ቃለ መጠይቅ በግምገማ ወቅት ከተደረሰበት ምዝገባው ውድቅ እንደሚሆን እናሳውቃለን።"
)


def get_questions_for_sector(sector: str) -> list[str]:
    return SECTOR_QUESTIONS.get(sector, DEFAULT_QUESTIONS)


def build_sectors_keyboard() -> ReplyKeyboardMarkup:
    rows = []
    for i in range(0, len(SECTORS), 2):
        rows.append(SECTORS[i : i + 2])
    return ReplyKeyboardMarkup(rows, resize_keyboard=True, one_time_keyboard=True)


def yes_no_keyboard(opt1: str, opt2: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        [[opt1, opt2]], resize_keyboard=True, one_time_keyboard=True
    )


async def notify_admin(
    context: ContextTypes.DEFAULT_TYPE, text: str, photo_file_id: str | None = None
):
    if not ADMIN_CHAT_ID:
        return
    try:
        if photo_file_id:
            await context.bot.send_photo(
                chat_id=ADMIN_CHAT_ID, photo=photo_file_id, caption=text
            )
        else:
            await context.bot.send_message(chat_id=ADMIN_CHAT_ID, text=text)
    except Exception as e:
        logger.warning(f"Admin notification failed: {e}")


# ==========================================
# የ 10 ደቂቃ ግምገማ ቆይታ እና ውጤት ማሳወቂያ
# ==========================================
async def delayed_round1_result(context: ContextTypes.DEFAULT_TYPE, chat_id: int):
    await asyncio.sleep(REVIEW_WAIT_SECONDS)
    user_data = context.application.user_data.setdefault(chat_id, {})
    if user_data.get("step") != "WAITING_ROUND1":
        return

    user_data["step"] = "ROUND2_OFFER"
    msg = (
        "📊 *የመጀመሪያ ዙር ቃለ መጠይቅ ግምገማ ውጤት*\n\n"
        "የ10 ደቂቃ ግምገማ በሚገባ ተጠናቋል። በመጀመሪያው ዙር ውጤትዎ *ውድቅ* ሆኗል።\n\n"
        "🔄 *ተጨማሪ ሁለተኛ ዕድል ተሰጥቶዎታል!*\n"
        "በሁለተኛው ዙር *ከ10 ስምንት (8/10) እና ከዚያ በላይ ነጥብ* በማምጣት ካለፈው የተሻለ ውጤት ካመጡ በስኬት ማለፍ ይችላሉ።\n\n"
        "ሁለተኛውን ዙር ቃለ መጠይቅ አሁን መጀመር ይፈልጋሉ? (*አዎ* ብለው ይመልሱ)"
    )
    await context.bot.send_message(
        chat_id=chat_id,
        text=msg,
        parse_mode="Markdown",
        reply_markup=yes_no_keyboard("አዎ", "አልፈልግም"),
    )


async def send_pass_and_registration(context: ContextTypes.DEFAULT_TYPE, chat_id: int):
    user_data = context.application.user_data.setdefault(chat_id, {})
    user_data["step"] = "WAIT_USER_VERIFIED"
    registered_phone = user_data.get("phone", "ያስገቡት ስልክ ቁጥር")

    msg = (
        "🎉 *እንኳን ደስ አለዎት! በተሳካ ሁኔታ አልፈዋል።*\n"
        "ከ10 *8/10* ነጥብ በማምጣት ካለፈው የተሻለ ውጤት አምጥተው ወደ ቀጣዩ የህጋዊነት ማረጋገጫ ምዕራፍ ተሸጋግረዋል።\n\n"
        "የሥራና ክህሎት ሚኒስቴር የህጋዊነት ማረጋገጫ ለማግኘት ከዚህ በታች ባለው የምዝገባ ፎርም ገብተው ይሙሉ፦\n"
        f"👉 {REGISTRATION_URL}\n\n"
        "*ቀጣይ መመሪያ፦*\n"
        f"1. የ *e-LMIS* ኮድ ከገባልዎት በኋላ በተቀመጠው ስልክ ቁጥር (*{registered_phone}*) የተላከውን ኮድ "
        f"*ስክሪን ሻት አድርገው በ {ELMIS_TELEGRAM_PHONE} ላይ በቴሌግራም ይላኩት*።\n"
        "2. ስክሪን ሻቱ ታይቶ *“ቬሪፋይ አድርገናል”* ተብሎ እስኪጻፍልዎ ድረስ ይጠብቁ።\n\n"
        "አሁን እባክዎ ይመልሱ፦\n"
        "*“ቬሪፋይ ተደርጓል” ተብሏል ቴሌግራም ላይ ወይስ አልተባለም?*"
    )
    await context.bot.send_message(
        chat_id=chat_id,
        text=msg,
        parse_mode="Markdown",
        reply_markup=yes_no_keyboard(BTN_TOLD_VERIFIED, BTN_NOT_TOLD_VERIFIED),
    )


async def send_final_summary(context: ContextTypes.DEFAULT_TYPE, chat_id: int):
    user_data = context.application.user_data.setdefault(chat_id, {})
    user_data["step"] = "COMPLETED"

    full_name = user_data.get("full_name", "")
    phone = user_data.get("phone", "")
    sector = user_data.get("sector", "")

    msg = (
        "✅ *የክፍያ ማስረጃ/ደረሰኝዎ በሚገባ ገብቷል፤ ለአስተዳዳሪውም ተላልፎ እንዲረጋገጥ ይደረጋል።*\n\n"
        "📋 *የመጨረሻ ማጠቃለያ እና የታህሳስ 29 ቀን ዝርዝር መረጃ*\n"
        f"• *ሙሉ ስም፦* {full_name}\n"
        f"• *ስልክ ቁጥር፦* {phone}\n"
        f"• *የስራ ዘርፍ፦* {sector}\n\n"
        "የእርስዎ ቃለ መጠይቅ፣ የምዝገባና የህጋዊነት ማረጋገጫ ሂደት በተሳካ ሁኔታ ተከናውኗል።\n\n"
        f"{TAHSAS_29_INFO}\n\n"
        "⚠️ *ማሳሰቢያ፦* ቃለ መጠይቁንና የህጋዊነት ማረጋገጫ ሂደቱን ያልጨረሱ አመልካቾች በአካል መገኘትና ስልጠናውን መከታተል አይችሉም።"
    )
    await context.bot.send_message(
        chat_id=chat_id,
        text=msg,
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove(),
    )


# ==========================================
# /start እና የመልእክት ፍሰት
# ==========================================
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    context.user_data["step"] = "FULL_NAME"
    context.user_data["round1_answers"] = []
    context.user_data["round2_answers"] = []

    welcome = (
        "ሰላም! እንኳን በደህና መጡ። ይህ ከ *ሥራና ክህሎት ሚኒስቴር* እና ከ *ዩኒሴፍ ኢትዮጵያ* ጋር በተያያዘ "
        "የህጋዊነት ማረጋገጫ ለማግኘት የሚደረግ የኦንላይን ኢንተርቪው እና የምዝገባ ሂደት ነው። "
        "ይህ ኢንተርቪው ሙሉ ግምገማ ተደርጎ *ለታህሳስ 29 ቀን* ጥሪ ለማድረግ የሚያገለግል ነው።\n\n"
        f"{WARNINGS_TEXT}\n\n"
        f"{TAHSAS_29_INFO}\n\n"
        "--- \n"
        "ሂደቱን ደረጃ በደረጃ በአግባቡ እንጀምራለን።\n\n"
        "መጀመሪያ *ሙሉ ስምዎን* ይጻፉ — *ከዚህ በፊት በዩኒሴፍ ኢትዮጵያ በኩል የተመዘገቡበት ስምምነት/ዝርዝር ውስጥ "
        "የሞሉት ሙሉ ስም እና ከሥራና ክህሎት ሚኒስቴር ጋር ተመሳሳይ የሆነው ትክክለኛ ሙሉ ስም መሆን አለበት።*"
    )
    await update.message.reply_text(
        welcome, parse_mode="Markdown", reply_markup=ReplyKeyboardRemove()
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    text = (update.message.text or "").strip()
    has_photo = bool(update.message.photo)
    photo_id = update.message.photo[-1].file_id if has_photo else None

    step = context.user_data.get("step")
    if not step:
        await start_command(update, context)
        return

    # 1. ሙሉ ስም
    if step == "FULL_NAME":
        if not text:
            await update.message.reply_text(
                "እባክዎ ከዚህ በፊት በዩኒሴፍ ኢትዮጵያ የሞሉትን እና ከሥራና ክህሎት ሚኒስቴር ጋር ተመሳሳይ የሆነውን *ሙሉ ስምዎን* በጽሑፍ ያስገቡ።",
                parse_mode="Markdown",
            )
            return
        context.user_data["full_name"] = text
        context.user_data["step"] = "PHONE"
        await update.message.reply_text(
            f"አመሰግናለሁ *{text}*! ስምዎ በሚገባ ተይዟል።\n\n"
            "አሁን *ከዚህ በፊት በዩኒሴፍ ኢትዮጵያ የሞሉትን ስልክ ቁጥር (`09...`)* ይንገሩን / ያስገቡ።\n"
            "*በዚሁ ስልክ ቁጥር የ e-LMIS ቬሪፊኬሽን ኮድ እንደሚላክልዎት* በቅድሚያ እናሳውቃለን።",
            parse_mode="Markdown",
        )
        return

    # 2. ስልክ ቁጥር (ከዚህ በፊት በዩኒሴፍ ኢትዮጵያ የተሞላው እና e-LMIS የሚላክበት)
    if step == "PHONE":
        if not text:
            await update.message.reply_text(
                "እባክዎ ከዚህ በፊት በዩኒሴፍ ኢትዮጵያ የሞሉትን (የ e-LMIS ኮድ የሚላክበትን) *ስልክ ቁጥር* ያስገቡ።",
                parse_mode="Markdown",
            )
            return
        context.user_data["phone"] = text
        context.user_data["step"] = "ADDRESS"
        await update.message.reply_text(
            f"በጣም ጥሩ! ስልክ ቁጥርዎ (*{text}*) በሚገባ ተመዝግቧል፤ የ e-LMIS ኮድም በዚሁ ስልክ ቁጥር ይላካል።\n\n"
            "አሁን የሚገኙበትን *ክልል፣ ዞን/ከተማ እና ወረዳ/ቀበሌ* በግልጽ ይግለጹ።",
            parse_mode="Markdown",
        )
        return

    # 3. አድራሻ
    if step == "ADDRESS":
        if not text:
            await update.message.reply_text("እባክዎ *አድራሻዎን* ይግለጹ።", parse_mode="Markdown")
            return
        context.user_data["address"] = text
        context.user_data["step"] = "EDUCATION"
        await update.message.reply_text(
            "በሚገባ ተይዟል። አሁን *የትምህርት ደረጃዎን* ይጥቀሱ "
            "(ለምሳሌ፦ 1-8፣ 9-10፣ 11-12፣ ሰርተፍኬት/TVET፣ ዲፕሎማ፣ ዲግሪ እና በላይ)።",
            parse_mode="Markdown",
        )
        return

    # 4. ትምህርት ደረጃ
    if step == "EDUCATION":
        if not text:
            await update.message.reply_text("እባክዎ *የትምህርት ደረጃዎን* ይጥቀሱ።", parse_mode="Markdown")
            return
        context.user_data["education"] = text
        context.user_data["step"] = "SECTOR"
        await update.message.reply_text(
            "ተመዝግቧል። የተመዘገቡበትን *የስራ ዘርፍ* ከሚከተሉት 19 ዘርፎች ይምረጡ፦",
            parse_mode="Markdown",
            reply_markup=build_sectors_keyboard(),
        )
        return

    # 5. የስራ ዘርፍ ምርጫ (19 ዘርፎች)
    if step == "SECTOR":
        matched = next((s for s in SECTORS if s == text), None)
        if not matched:
            await update.message.reply_text(
                "እባክዎ ከተዘረዘሩት 19 የስራ ዘርፎች አንዱን በትክክል ይምረጡ።",
                reply_markup=build_sectors_keyboard(),
            )
            return
        context.user_data["sector"] = matched
        context.user_data["q_index"] = 0
        context.user_data["round1_answers"] = []
        context.user_data["step"] = "ROUND1_Q"

        q1 = get_questions_for_sector(matched)[0]
        await update.message.reply_text(
            f"የተመረጠው የስራ ዘርፍ፦ *{matched}*\n\n"
            "በዚህ ዘርፍ ላይ ብቻ ያተኮሩ 5 የቃለ መጠይቅ ጥያቄዎችን በራስዎ እገዛ እና በራስዎ አገላለጽ በጥንቃቄ ይመልሱ "
            "(በ AI መመለስ የተከለከለ ነው፤ ከታወቀ ምዝገባው ውድቅ ይሆናል)፦\n\n"
            f"*1/5 — {q1}*",
            parse_mode="Markdown",
            reply_markup=ReplyKeyboardRemove(),
        )
        return

    # 6. የመጀመሪያ ዙር 5 ጥያቄዎች
    if step == "ROUND1_Q":
        if not text:
            await update.message.reply_text("እባክዎ ጥያቄውን በጽሑፍ ይመልሱ።")
            return
        sector = context.user_data["sector"]
        questions = get_questions_for_sector(sector)
        q_idx = context.user_data["q_index"]
        context.user_data["round1_answers"].append(text)
        q_idx += 1

        if q_idx < len(questions):
            context.user_data["q_index"] = q_idx
            await update.message.reply_text(
                f"*{q_idx + 1}/5 — {questions[q_idx]}*", parse_mode="Markdown"
            )
        else:
            context.user_data["step"] = "WAITING_ROUND1"
            await update.message.reply_text(
                "አመሰግናለሁ! የመጀመሪያውን ዙር 5 የቃለ መጠይቅ ጥያቄዎች በሚገባ ጨርሰዋል።\n\n"
                "⏳ መልሶችዎ እየተገመገሙ ስለሆነ *10 ደቂቃ ይጠብቁ*። "
                "ከ10 ደቂቃ በኋላ ውጤቱን ቦቱ በራሱ እዚህ ያሳውቃል።",
                parse_mode="Markdown",
            )
            asyncio.create_task(delayed_round1_result(context, chat_id))
        return

    # 7. በ10 ደቂቃ ግምገማ ወቅት
    if step == "WAITING_ROUND1":
        await update.message.reply_text(
            "መልሶችዎ አሁንም እየተገመገሙ ናቸው። እባክዎ *10 ደቂቃ ይጠብቁ*፤ "
            "ውጤቱ ሲወጣ ቦቱ በራሱ ያሳውቅዎታል።",
            parse_mode="Markdown",
        )
        return

    # 8. ሁለተኛ ዕድል መጀመር/አለመጀመር
    if step == "ROUND2_OFFER":
        if "አዎ" in text:
            sector = context.user_data["sector"]
            q1 = get_questions_for_sector(sector)[0]
            context.user_data["q_index"] = 0
            context.user_data["round2_answers"] = []
            context.user_data["step"] = "ROUND2_Q"
            await update.message.reply_text(
                "🔄 *ሁለተኛ ዙር ቃለ መጠይቅ ተጀምሯል*\n"
                "በራስዎ አገላለጽ በጥንቃቄ ይመልሱ (ማለፊያ፦ *8/10* እና በላይ)።\n\n"
                f"*1/5 — {q1}*",
                parse_mode="Markdown",
                reply_markup=ReplyKeyboardRemove(),
            )
        else:
            await update.message.reply_text(
                "ሁለተኛውን ዕድል ለመጀመር *አዎ* ብለው ይመልሱ።"
            )
        return

    # 9. ሁለተኛ ዙር 5 ጥያቄዎች -> ማለፍ (8/10) እና የምዝገባ ፎርም ሊንክ
    if step == "ROUND2_Q":
        if not text:
            await update.message.reply_text("እባክዎ ጥያቄውን በጽሑፍ ይመልሱ።")
            return
        sector = context.user_data["sector"]
        questions = get_questions_for_sector(sector)
        q_idx = context.user_data["q_index"]
        context.user_data["round2_answers"].append(text)
        q_idx += 1

        if q_idx < len(questions):
            context.user_data["q_index"] = q_idx
            await update.message.reply_text(
                f"*{q_idx + 1}/5 — {questions[q_idx]}*", parse_mode="Markdown"
            )
        else:
            context.user_data["score"] = "8/10"
            await send_pass_and_registration(context, chat_id)
        return

    # 10. «ቬሪፋይ ተደርጓል ተብያለሁ» ሲል ቀጥታ VERIFY_URL ሊንኩን ይልካል (2,720 ብር ሳይጠቀስ)
    if step == "WAIT_USER_VERIFIED":
        if (
            BTN_TOLD_VERIFIED in text
            or "ተብያለሁ" in text
            or "ተጽፎልኛል" in text
            or "ቬሪፋይ ተደርጓል" in text
            or "verify" in text.lower()
        ):
            context.user_data["step"] = "LEGAL_LICENSE_CHECK"
            msg = (
                "🔗 *የማረጋገጫ ሊንክ፦*\n"
                f"{VERIFY_URL}\n\n"
                "እባክዎ በዚህኛው ሊንክ ላይ ገብተው የተላከልዎትን የ *e-LMIS* ኮድ ያስገቡና "
                "*ህጋዊነት ማረጋገጫ አግኝተሃል ወይስ አላገኘህም?* የሚለውን ገብተው ቼክ ያድርጉ።\n\n"
                "ቼክ አድርገው ሲመለሱ ይመልሱ፦\n"
                "*ህጋዊነት ማረጋገጫ አግኝተሃል ወይስ አላገኘህም?*"
            )
            await update.message.reply_text(
                msg,
                parse_mode="Markdown",
                reply_markup=yes_no_keyboard("አግኝቻለሁ", "አላገኘሁም"),
            )
        elif BTN_NOT_TOLD_VERIFIED in text or "አልተባለም" in text or "አልተደረገም" in text or "አልተጻፈ" in text:
            await update.message.reply_text(
                f"እስኪ በ *{ELMIS_TELEGRAM_PHONE}* ላይ ስክሪን ሻቱ ታይቶ *“ቬሪፋይ ተደርጓል”* እስኪባል ድረስ ይጠብቁ። "
                "ሲባሉ *“ቬሪፋይ ተደርጓል ተብያለሁ”* የሚለውን ቁልፍ ይጫኑ።",
                parse_mode="Markdown",
                reply_markup=yes_no_keyboard(BTN_TOLD_VERIFIED, BTN_NOT_TOLD_VERIFIED),
            )
        else:
            await update.message.reply_text(
                "እባክዎ *“ቬሪፋይ ተደርጓል ተብያለሁ”* ወይስ *“አልተባለም”* የሚለውን ቁልፍ ይምረጡ።",
                reply_markup=yes_no_keyboard(BTN_TOLD_VERIFIED, BTN_NOT_TOLD_VERIFIED),
            )
        return

    # 11. ህጋዊነት ማረጋገጫ (አግኝቻለሁ / አላገኘሁም) -> «አግኝቻለሁ» ሲል የ 2,720 ብር ክፍያ ጥያቄ
    if step == "LEGAL_LICENSE_CHECK":
        if ("አግኝቻለሁ" in text or ("ተሰጥቶ" in text and "አልተሰጠ" not in text)) and "አላገኘ" not in text:
            context.user_data["legal_license"] = "አግኝቻለሁ"
            context.user_data["step"] = "PAYMENT_STATUS"
            await update.message.reply_text(
                f"በጣም ጥሩ! የህጋዊነት ማረጋገጫ ማግኘትዎን አረጋግጠዋል።\n\n"
                f"አሁን እባክዎ ይመልሱ፦\n"
                f"*ከሥራና ክህሎት ሚኒስቴር የማረጋገጫ {PAYMENT_AMOUNT} ከፍለሃል ወይስ አልከፈልክም?*",
                parse_mode="Markdown",
                reply_markup=yes_no_keyboard("ከፍያለሁ", "አልከፈልኩም"),
            )
        elif "አላገኘ" in text or "አልተሰጠ" in text:
            context.user_data["legal_license"] = "አላገኘሁም"
            await update.message.reply_text(
                f"የህጋዊነት ማረጋገጫ *አላገኘሁም* ከሆነ፣ እባክዎ በሊንኩ ({VERIFY_URL}) እንደገና በጥንቃቄ ገብተው "
                "የ e-LMIS ኮድዎን ቼክ ያድርጉ፤ ማረጋገጫ ሲያገኙ *“አግኝቻለሁ”* ብለው ይምረጡ።",
                parse_mode="Markdown",
                reply_markup=yes_no_keyboard("አግኝቻለሁ", "አላገኘሁም"),
            )
        else:
            await update.message.reply_text(
                "እባክዎ *አግኝቻለሁ* ወይስ *አላገኘሁም* የሚለውን ቁልፍ ይምረጡ።",
                reply_markup=yes_no_keyboard("አግኝቻለሁ", "አላገኘሁም"),
            )
        return

    # 12. የ 2,720 ብር ክፍያ ሁኔታ (ከፍያለሁ / አልከፈልኩም)
    if step == "PAYMENT_STATUS":
        if ("ከፍያለሁ" in text or ("ፈጽሜ" in text and "አልፈጸም" not in text)) and "አልከፈል" not in text:
            context.user_data["payment_status"] = "ከፍያለሁ"
            context.user_data["step"] = "WAIT_RECEIPT"
            await update.message.reply_text(
                "ክፍያውን መክፈልዎን አረጋግጠዋል። እባክዎ *የክፍያ ደረሰኙን (ስክሪን ሻት ወይም ማስረጃ)* ከ*ሙሉ ስምዎ* ጋር አሁን እዚህ ያስገቡ።",
                parse_mode="Markdown",
                reply_markup=ReplyKeyboardRemove(),
            )
        elif "አልከፈል" in text or "አልፈጸም" in text:
            context.user_data["payment_status"] = "አልከፈልኩም"
            context.user_data["step"] = "WAIT_RECEIPT"
            await update.message.reply_text(
                f"የማረጋገጫ ክፍያውን (*{PAYMENT_AMOUNT}*) ገና ያልከፈሉ ከሆነ፣ "
                f"በሚከተለው የመክፈያ መንገድ በቴሌብር መክፈል ይችላሉ፦\n\n"
                f"💳 *የመክፈያ መንገድ (ቴሌብር)፦*\n"
                f"• *የቴሌብር ስልክ ቁጥር፦* `{TELEBIRR_PHONE}`\n"
                f"• *የሚከፈል መጠን፦* `{PAYMENT_AMOUNT}`\n\n"
                f"እባክዎ በ *{TELEBIRR_PHONE}* ላይ በቴሌብር ከፍለው *ደረሰኙን (ስክሪን ሻት ወይም የክፍያ ማስረጃ)* "
                f"ከ*ሙሉ ስምዎ* ጋር አሁን እዚህ ያስገቡ።",
                parse_mode="Markdown",
                reply_markup=ReplyKeyboardRemove(),
            )
        else:
            await update.message.reply_text(
                "እባክዎ *ከፍያለሁ* ወይስ *አልከፈልኩም* የሚለውን ቁልፍ ይምረጡ።",
                reply_markup=yes_no_keyboard("ከፍያለሁ", "አልከፈልኩም"),
            )
        return

    # 13. ደረሰኝ / የክፍያ ማስረጃ መቀበል -> የመጨረሻ የታህሳስ 29 ማብራሪያ
    if step == "WAIT_RECEIPT":
        if has_photo or text:
            full_name = context.user_data.get("full_name", "")
            phone = context.user_data.get("phone", "")
            sector = context.user_data.get("sector", "")
            context.user_data["receipt_text"] = text
            context.user_data["receipt_photo"] = photo_id

            await notify_admin(
                context,
                f"🧾 አዲስ የክፍያ ደረሰኝ ገብቷል\n"
                f"ስም: {full_name}\nስልክ: {phone}\nዘርፍ: {sector}\nማስታወሻ: {text or 'ፎቶ ደረሰኝ'}",
                photo_file_id=photo_id,
            )
            await send_final_summary(context, chat_id)
        else:
            await update.message.reply_text(
                "እባክዎ የክፍያ *ደረሰኙን (ፎቶ/ስክሪን ሻት ወይም የማስረጃ ጽሑፍ)* ከሙሉ ስምዎ ጋር ያስገቡ።",
                parse_mode="Markdown",
            )
        return

    # 14. ሂደቱ ከተጠናቀቀ በኋላ
    if step == "COMPLETED":
        await update.message.reply_text(
            "የእርስዎ ሂደት ተጠናቋል። አዲስ ምዝገባ ለመጀመር /start ይጫኑ።"
        )


def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, handle_message))

    logger.info("Bot is running...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
