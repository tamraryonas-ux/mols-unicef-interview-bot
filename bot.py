import os
import re
import time
import logging
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

# ==============================================================================
# 1. LOGGING & CONFIGURATION / የሎግ እና የማዋቀሪያ ክፍል
# ==============================================================================
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
ADMIN_CHAT_ID_RAW = os.environ.get("ADMIN_CHAT_ID", "").strip()

try:
    ADMIN_CHAT_ID = int(ADMIN_CHAT_ID_RAW) if ADMIN_CHAT_ID_RAW else None
except ValueError:
    ADMIN_CHAT_ID = None

# 10 minutes interview duration in seconds / የ 10 ደቂቃ ቃለ-መጠይቅ ጊዜ በሰከንድ
INTERVIEW_DURATION_SECONDS = 10 * 60

# Conversation states / የምዝገባ እና የቃለ-መጠይቅ ደረጃዎች
(
    FULL_NAME,
    PHONE,
    CITY_REGION,
    ELMIS_CODE,
    EDUCATION_EXPERIENCE,
    INTERVIEW_Q1,
    INTERVIEW_Q2,
    INTERVIEW_Q3,
) = range(8)

# In-memory applicant store for admin inspection & commands
# የተመዝጋቢዎች መረጃ ማከማቻ (ለአስተዳዳሪ ፍተሻ እና ትዕዛዞች)
APPLICANTS_DB = {}


def is_admin(user_id: int) -> bool:
    return ADMIN_CHAT_ID is not None and int(user_id) == int(ADMIN_CHAT_ID)


def get_remaining_interview_time(context: ContextTypes.DEFAULT_TYPE) -> str:
    start_ts = context.user_data.get("interview_start_ts")
    if not start_ts:
        return "10:00"
    elapsed = int(time.time() - start_ts)
    remaining = max(0, INTERVIEW_DURATION_SECONDS - elapsed)
    mins, secs = divmod(remaining, 60)
    return f"{mins:02d}:{secs:02d}"


def is_interview_expired(context: ContextTypes.DEFAULT_TYPE) -> bool:
    start_ts = context.user_data.get("interview_start_ts")
    if not start_ts:
        return False
    return (time.time() - start_ts) > INTERVIEW_DURATION_SECONDS


# ==============================================================================
# 2. APPLICANT REGISTRATION & 10-MINUTE INTERVIEW FLOW
#    የአመልካች ምዝገባ እና የ 10 ደቂቃ ቃለ-መጠይቅ ፍሰት
# ==============================================================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    user = update.effective_user
    greeting_name = user.first_name or "Applicant / ተመዝጋቢ"

    welcome_text = (
        f"👋 ሰላም **{greeting_name}**! / Hello **{greeting_name}**!\n\n"
        "ወደ **የቃለ-መጠይቅ እና የምዝገባ ስርዓት** እንኳን ደህና መጡ።\n"
        "Welcome to the **Interview & Registration System**.\n\n"
        "📌 **ማሳሰቢያ / Notice:**\n"
        "• የቃለ-መጠይቁ ጠቅላላ ጊዜ **10 ደቂቃ** ነው።\n"
        "• Total interview time is **10 minutes**.\n"
        "• በማንኛውም ሰዓት ምዝገባውን ለማቋረጥ `/cancel` ይጠቀሙ፤ የቀረውን ጊዜ ለማየት `/time` ይበሉ።\n"
        "• Use `/cancel` anytime to stop, or `/time` to check remaining interview time.\n\n"
        "1️⃣ እባክዎ **ሙሉ ስምዎን** ያስገቡ፦\n"
        "Please enter your **Full Name**:"
    )
    await update.message.reply_text(welcome_text, parse_mode="Markdown")
    return FULL_NAME


async def get_full_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if len(text) < 2:
        await update.message.reply_text(
            "⚠️ እባክዎ ትክክለኛ ሙሉ ስም ያስገቡ። / Please enter a valid full name."
        )
        return FULL_NAME

    context.user_data["full_name"] = text
    await update.message.reply_text(
        "2️⃣ እባክዎ **ስልክ ቁጥርዎን** ያስገቡ (ለምሳሌ `+2519...` ወይም `09...`)፦\n"
        "Please enter your **Phone Number** (e.g. `+2519...` or `09...`):"
    )
    return PHONE


async def get_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    phone = update.message.text.strip()
    cleaned = re.sub(r"[\s\-()]", "", phone)
    if not re.match(r"^\+?\d{9,15}$", cleaned):
        await update.message.reply_text(
            "⚠️ እባክዎ ትክክለኛ ስልክ ቁጥር ያስገቡ። / Please enter a valid phone number."
        )
        return PHONE

    context.user_data["phone"] = phone
    await update.message.reply_text(
        "3️⃣ እባክዎ **ከተማዎን / ክልልዎን** ያስገቡ (ለምሳሌ Addis Ababa, Ayat / አዲስ አበባ፣ አያት)፦\n"
        "Please enter your **City / Region** (e.g. Addis Ababa, Ayat):"
    )
    return CITY_REGION


async def get_city_region(update: Update, context: ContextTypes.DEFAULT_TYPE):
    city = update.message.text.strip()
    if len(city) < 2:
        await update.message.reply_text(
            "⚠️ እባክዎ ከተማ ወይም ክልል ያስገቡ። / Please enter your city or region."
        )
        return CITY_REGION

    context.user_data["city_region"] = city
    await update.message.reply_text(
        "4️⃣ እባክዎ የ **E-LMIS ማረጋገጫ ኮድዎን (E-LMIS Verification Code)** ያስገቡ፦\n"
        "Please enter your **E-LMIS Verification Code**:"
    )
    return ELMIS_CODE


async def get_elmis_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    code = update.message.text.strip()
    if len(code) < 3:
        await update.message.reply_text(
            "⚠️ እባክዎ ትክክለኛ የ E-LMIS ማረጋገጫ ኮድ ያስገቡ። / Please enter a valid E-LMIS verification code."
        )
        return ELMIS_CODE

    context.user_data["elmis_code"] = code
    await update.message.reply_text(
        "5️⃣ እባክዎ **የትምህርት ደረጃዎን እና አጭር የስራ ልምድዎን** ይጻፉ፦\n"
        "Please share your **Education Level & Brief Work Experience**:"
    )
    return EDUCATION_EXPERIENCE


async def get_education_experience(update: Update, context: ContextTypes.DEFAULT_TYPE):
    edu_exp = update.message.text.strip()
    if len(edu_exp) < 3:
        await update.message.reply_text(
            "⚠️ እባክዎ አጭር ማብራሪያ ያስገቡ። / Please provide a brief answer."
        )
        return EDUCATION_EXPERIENCE

    context.user_data["education_experience"] = edu_exp
    context.user_data["interview_start_ts"] = time.time()

    await update.message.reply_text(
        "⏱️ **የ10 ደቂቃ ቃለ-መጠይቅ ተጀምሯል! / 10-Minute Interview Started!**\n\n"
        "**ጥያቄ 1/3 / Question 1/3:**\n"
        "ለዚህ ስራ/ቦታ ተስማሚ የሚያደርግዎ ዋና ክህሎት ምንድን ነው?\n"
        "What is your key skill that makes you suitable for this role?",
        parse_mode="Markdown",
    )
    return INTERVIEW_Q1


async def handle_interview_q1(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if is_interview_expired(context):
        await update.message.reply_text(
            "⌛ **የ10 ደቂቃ ቃለ-መጠይቅ ጊዜ አልቋል። / The 10-minute interview time has expired.**\n"
            "እንደገና ለመጀመር `/start` ይበሉ። / Type `/start` to try again.",
            parse_mode="Markdown",
        )
        return ConversationHandler.END

    context.user_data["q1"] = update.message.text.strip()
    rem = get_remaining_interview_time(context)

    await update.message.reply_text(
        f"⏳ የቀረ ጊዜ / Remaining Time: **{rem}**\n\n"
        "**ጥያቄ 2/3 / Question 2/3:**\n"
        "በጫና ውስጥ ወይም በተወሰነ የጊዜ ገደብ ውስጥ እንዴት ይሰራሉ?\n"
        "How do you handle deadlines or work under pressure?",
        parse_mode="Markdown",
    )
    return INTERVIEW_Q2


async def handle_interview_q2(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if is_interview_expired(context):
        await update.message.reply_text(
            "⌛ **የ10 ደቂቃ ቃለ-መጠይቅ ጊዜ አልቋል። / The 10-minute interview time has expired.**\n"
            "እንደገና ለመጀመር `/start` ይበሉ። / Type `/start` to try again.",
            parse_mode="Markdown",
        )
        return ConversationHandler.END

    context.user_data["q2"] = update.message.text.strip()
    rem = get_remaining_interview_time(context)

    await update.message.reply_text(
        f"⏳ የቀረ ጊዜ / Remaining Time: **{rem}**\n\n"
        "**ጥያቄ 3/3 / Question 3/3:**\n"
        "ስራውን መቼ መጀመር ይችላሉ? (አጭር ማብራሪያ ይስጡ)\n"
        "When can you start working? (Give a brief answer)",
        parse_mode="Markdown",
    )
    return INTERVIEW_Q3


async def handle_interview_q3(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if is_interview_expired(context):
        await update.message.reply_text(
            "⌛ **የ10 ደቂቃ ቃለ-መጠይቅ ጊዜ አልቋል። / The 10-minute interview time has expired.**\n"
            "እንደገና ለመጀመር `/start` ይበሉ። / Type `/start` to try again.",
            parse_mode="Markdown",
        )
        return ConversationHandler.END

    context.user_data["q3"] = update.message.text.strip()
    applicant = update.effective_user
    elapsed_sec = int(time.time() - context.user_data.get("interview_start_ts", time.time()))
    mins, secs = divmod(elapsed_sec, 60)
    duration_str = f"{mins:02d}:{secs:02d}"

    record = {
        "user_id": applicant.id,
        "username": applicant.username or "N/A",
        "full_name": context.user_data.get("full_name", "N/A"),
        "phone": context.user_data.get("phone", "N/A"),
        "city_region": context.user_data.get("city_region", "N/A"),
        "elmis_code": context.user_data.get("elmis_code", "N/A"),
        "education_experience": context.user_data.get("education_experience", "N/A"),
        "q1": context.user_data.get("q1", "N/A"),
        "q2": context.user_data.get("q2", "N/A"),
        "q3": context.user_data.get("q3", "N/A"),
        "duration": duration_str,
        "status": "PENDING",
        "submitted_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
    }
    APPLICANTS_DB[applicant.id] = record

    await update.message.reply_text(
        "✅ **ምዝገባዎ እና የ10 ደቂቃ ቃለ-መጠይቅዎ በተሳካ ሁኔታ ተጠናቋል!**\n"
        "✅ **Your registration and 10-minute interview have been submitted!**\n\n"
        f"⏱️ የተወሰደ ጊዜ / Time Taken: **{duration_str}**\n"
        "አስተዳዳሪው ውጤቱን ሲገመግም ማሳወቂያ ይደርስዎታል።\n"
        "You will be notified once the admin reviews your application.",
        parse_mode="Markdown",
    )

    if ADMIN_CHAT_ID:
        keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton(
                    "✅ አጽድቅ / Approve",
                    callback_data=f"approve:{applicant.id}",
                ),
                InlineKeyboardButton(
                    "❌ ውድቅ አድርግ / Reject",
                    callback_data=f"reject:{applicant.id}",
                ),
            ],
            [
                InlineKeyboardButton(
                    "⏳ በመጠባበቅ ላይ / Hold",
                    callback_data=f"hold:{applicant.id}",
                ),
            ],
        ])

        admin_summary = (
            "📩 **አዲስ የተመዝጋቢ እና የቃለ-መጠይቅ ማመልከቻ**\n"
            "📩 **NEW APPLICANT & INTERVIEW SUBMISSION**\n\n"
            f"👤 **ስም / Name:** {record['full_name']}\n"
            f"📞 **ስልክ / Phone:** {record['phone']}\n"
            f"📍 **ቦታ / Location:** {record['city_region']}\n"
            f"🔑 **E-LMIS Code:** `{record['elmis_code']}`\n"
            f"🎓 **ትምህርትና ልምድ / Edu & Exp:** {record['education_experience']}\n"
            f"⏱️ **የቃለ-መጠይቅ ጊዜ / Duration:** {duration_str}\n"
            f"🆔 **User ID:** `{applicant.id}` (@{record['username']})\n\n"
            "🗣️ **የቃለ-መጠይቅ መልሶች / Interview Answers:**\n"
            f"• **Q1:** {record['q1']}\n"
            f"• **Q2:** {record['q2']}\n"
            f"• **Q3:** {record['q3']}\n\n"
            f"📌 **ሁኔታ / Status:** {record['status']}"
        )

        try:
            await context.bot.send_message(
                chat_id=ADMIN_CHAT_ID,
                text=admin_summary,
                reply_markup=keyboard,
                parse_mode="Markdown",
            )
        except Exception as exc:
            logger.error("Failed to send summary to admin: %s", exc)

    return ConversationHandler.END


async def check_time_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if "interview_start_ts" not in context.user_data:
        await update.message.reply_text(
            "ℹ️ በአሁኑ ሰዓት የጀመሩት ቃለ-መጠይቅ የለም። / No active interview right now."
        )
        return
    rem = get_remaining_interview_time(context)
    await update.message.reply_text(
        f"⏳ የቀረ የቃለ-መጠይቅ ጊዜ / Remaining Time: **{rem}**",
        parse_mode="Markdown",
    )


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "🛑 ምዝገባው ተሰርዟል። እንደገና ለመጀመር `/start` ይበሉ።\n"
        "🛑 Registration cancelled. Send `/start` to begin again.",
        parse_mode="Markdown",
    )
    return ConversationHandler.END


# ==============================================================================
# 3. ADMIN COMMANDS & CALLBACK ACTIONS / የአስተዳዳሪ ትዕዛዞች እና ውሳኔዎች
# ==============================================================================
async def admin_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ ይህ ትዕዛዝ ለአስተዳዳሪ ብቻ ነው። / Admin only.")
        return

    help_text = (
        "🛠️ **የአስተዳዳሪ ትዕዛዞች / Admin Commands:**\n\n"
        "• `/admin` — ይህን የትዕዛዝ ዝርዝር ያሳያል / Show admin commands\n"
        "• `/stats` — አጠቃላይ የተመዝጋቢዎች ቁጥር እና ሁኔታ / Applicant counts & status\n"
        "• `/applicants` — የቅርብ ጊዜ ተመዝጋቢዎች ዝርዝር / Recent applicants list\n"
        "• `/inspect <user_id>` — የተወሰነ አመልካች ሙሉ መረጃ / Full details of an applicant\n"
        "• `/approve <user_id>` — አመልካች ማጽደቅ / Approve applicant by ID\n"
        "• `/reject <user_id>` — አመልካች ውድቅ ማድረግ / Reject applicant by ID\n"
        "• `/broadcast <message>` — ለተመዘገቡ አመልካቾች መልእክት መላክ / Message applicants"
    )
    await update.message.reply_text(help_text, parse_mode="Markdown")


async def admin_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ ይህ ትዕዛዝ ለአስተዳዳሪ ብቻ ነው። / Admin only.")
        return

    total = len(APPLICANTS_DB)
    approved = sum(1 for r in APPLICANTS_DB.values() if r["status"] == "APPROVED")
    rejected = sum(1 for r in APPLICANTS_DB.values() if r["status"] == "REJECTED")
    pending = sum(1 for r in APPLICANTS_DB.values() if r["status"] in ("PENDING", "HOLD"))

    await update.message.reply_text(
        "📊 **የምዝገባ ማጠቃለያ / Registration Stats:**\n\n"
        f"• ጠቅላላ / Total: **{total}**\n"
        f"• የጸደቁ / Approved: **{approved}**\n"
        f"• ውድቅ የተደረጉ / Rejected: **{rejected}**\n"
        f"• በመጠባበቅ ላይ / Pending & Hold: **{pending}**",
        parse_mode="Markdown",
    )


async def admin_applicants(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ ይህ ትዕዛዝ ለአስተዳዳሪ ብቻ ነው። / Admin only.")
        return

    if not APPLICANTS_DB:
        await update.message.reply_text("📭 እስካሁን የተመዘገበ አመልካች የለም። / No applicants yet.")
        return

    lines = ["📋 **የተመዝጋቢዎች ዝርዝር / Applicants List:**\n"]
    for uid, rec in list(APPLICANTS_DB.items())[-15:]:
        lines.append(
            f"• `{uid}` | **{rec['full_name']}** | `{rec['elmis_code']}` | *{rec['status']}*"
        )
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def admin_inspect(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ ይህ ትዕዛዝ ለአስተዳዳሪ ብቻ ነው። / Admin only.")
        return

    if not context.args:
        await update.message.reply_text("አጠቃቀም / Usage: `/inspect <user_id>`", parse_mode="Markdown")
        return

    try:
        uid = int(context.args[0])
    except ValueError:
        await update.message.reply_text("⚠️ ትክክለኛ ቁጥር ያለው User ID ያስገቡ። / Invalid User ID.")
        return

    rec = APPLICANTS_DB.get(uid)
    if not rec:
        await update.message.reply_text("⚠️ አመልካቹ አልተገኘም። / Applicant not found.")
        return

    details = (
        f"🔎 **የአመልካች ዝርዝር / Applicant Details (`{uid}`):**\n\n"
        f"• **ስም / Name:** {rec['full_name']}\n"
        f"• **ስልክ / Phone:** {rec['phone']}\n"
        f"• **ቦታ / Location:** {rec['city_region']}\n"
        f"• **E-LMIS Code:** `{rec['elmis_code']}`\n"
        f"• **ትምህርትና ልምድ / Edu & Exp:** {rec['education_experience']}\n"
        f"• **ጊዜ / Duration:** {rec['duration']}\n"
        f"• **ሁኔታ / Status:** **{rec['status']}**\n"
        f"• **Q1:** {rec['q1']}\n"
        f"• **Q2:** {rec['q2']}\n"
        f"• **Q3:** {rec['q3']}"
    )
    await update.message.reply_text(details, parse_mode="Markdown")


async def _apply_decision_to_user(
    context: ContextTypes.DEFAULT_TYPE, target_user_id: int, action: str
) -> str:
    if action == "approve":
        status_code = "APPROVED"
        status_label = "✅ ጸድቋል / Approved"
        applicant_msg = (
            "🎉 **እንኳን ደስ አለዎት! ማመልከቻዎ እና ቃለ-መጠይቅዎ ጸድቋል።**\n"
            "🎉 **Congratulations! Your application and interview have been APPROVED.**\n\n"
            "በቅርቡ በስልክ ወይም በመልእክት እናገኝዎታለን። / We will contact you shortly."
        )
    elif action == "reject":
        status_code = "REJECTED"
        status_label = "❌ ውድቅ ተደርጓል / Rejected"
        applicant_msg = (
            "ይቅርታ፣ በዚህ ዙር ማመልከቻዎ አልተሳካም።\n"
            "We regret to inform you that your application was not selected in this round."
        )
    elif action == "hold":
        status_code = "HOLD"
        status_label = "⏳ በመጠባበቅ ላይ / On Hold"
        applicant_msg = (
            "ማመልከቻዎ በተጨማሪ ግምገማ ላይ ይገኛል።\n"
            "Your application is currently under further review."
        )
    else:
        return "UNKNOWN"

    if target_user_id in APPLICANTS_DB:
        APPLICANTS_DB[target_user_id]["status"] = status_code

    try:
        await context.bot.send_message(
            chat_id=target_user_id,
            text=applicant_msg,
            parse_mode="Markdown",
        )
    except Exception as exc:
        logger.warning("Could not notify applicant %s: %s", target_user_id, exc)

    return status_label


async def admin_command_decision(update: Update, context: ContextTypes.DEFAULT_TYPE, action: str):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ ይህ ትዕዛዝ ለአስተዳዳሪ ብቻ ነው። / Admin only.")
        return

    if not context.args:
        await update.message.reply_text(
            f"አጠቃቀም / Usage: `/{action} <user_id>`", parse_mode="Markdown"
        )
        return

    try:
        uid = int(context.args[0])
    except ValueError:
        await update.message.reply_text("⚠️ ትክክለኛ User ID ያስገቡ። / Invalid User ID.")
        return

    label = await _apply_decision_to_user(context, uid, action)
    await update.message.reply_text(
        f"📌 User `{uid}` -> **{label}**", parse_mode="Markdown"
    )


async def approve_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await admin_command_decision(update, context, "approve")


async def reject_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await admin_command_decision(update, context, "reject")


async def admin_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ ይህ ትዕዛዝ ለአስተዳዳሪ ብቻ ነው። / Admin only.")
        return

    if not context.args:
        await update.message.reply_text(
            "አጠቃቀም / Usage: `/broadcast <your message>`", parse_mode="Markdown"
        )
        return

    msg_text = " ".join(context.args)
    sent_count = 0
    for uid in APPLICANTS_DB.keys():
        try:
            await context.bot.send_message(
                chat_id=uid,
                text=f"📢 **ማሳወቂያ / Announcement:**\n\n{msg_text}",
                parse_mode="Markdown",
            )
            sent_count += 1
        except Exception as exc:
            logger.warning("Broadcast failed for %s: %s", uid, exc)

    await update.message.reply_text(
        f"✅ መልእክቱ ለ **{sent_count}** አመልካቾች ተልኳል። / Sent to **{sent_count}** applicants.",
        parse_mode="Markdown",
    )


async def handle_admin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if not is_admin(query.from_user.id):
        await query.edit_message_reply_markup(reply_markup=None)
        return

    data = query.data or ""
    if ":" not in data:
        return

    action, target_id_str = data.split(":", 1)
    try:
        target_user_id = int(target_id_str)
    except ValueError:
        return

    status_label = await _apply_decision_to_user(context, target_user_id, action)
    base_text = query.message.text or ""
    updated_text = f"{base_text}\n\n📌 ውሳኔ / Decision: **{status_label}**"
    await query.edit_message_text(text=updated_text, parse_mode="Markdown")


# ==============================================================================
# 4. MAIN ENTRYPOINT / ዋና ማስነሻ
# ==============================================================================
def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN secret is missing.")

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            FULL_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_full_name)],
            PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_phone)],
            CITY_REGION: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_city_region)],
            ELMIS_CODE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_elmis_code)],
            EDUCATION_EXPERIENCE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, get_education_experience)
            ],
            INTERVIEW_Q1: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_interview_q1)],
            INTERVIEW_Q2: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_interview_q2)],
            INTERVIEW_Q3: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_interview_q3)],
        },
        fallbacks=[
            CommandHandler("cancel", cancel),
            CommandHandler("time", check_time_command),
        ],
    )

    app.add_handler(conv_handler)
    app.add_handler(CommandHandler("time", check_time_command))
    app.add_handler(CommandHandler("admin", admin_help))
    app.add_handler(CommandHandler("stats", admin_stats))
    app.add_handler(CommandHandler("applicants", admin_applicants))
    app.add_handler(CommandHandler("inspect", admin_inspect))
    app.add_handler(CommandHandler("approve", approve_cmd))
    app.add_handler(CommandHandler("reject", reject_cmd))
    app.add_handler(CommandHandler("broadcast", admin_broadcast))
    app.add_handler(CallbackQueryHandler(handle_admin_callback))

    logger.info("Bot polling started...")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
