import asyncio
import logging
import os
from typing import Dict, Any, List, Optional

from telegram import (
    Update,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
)
from telegram.ext import (
    ApplicationBuilder,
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

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID", "").strip()

REGISTRATION_URL = "https://ministry-unicef-registration-form-o.vercel.app/"
VERIFY_URL = "https://verify-unicef-mols-official-verify.vercel.app/"

ELMIS_TELEGRAM_PHONE = "0977 28 02 80"
TELEBIRR_PHONE = "0957200422"
PAYMENT_AMOUNT = "2,720 ብር"

JOB_CATEGORIES: List[str] = [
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

SECTOR_QUESTIONS: Dict[str, List[str]] = {
    "ጤና": [
        "1/5 — በጤና ዘርፍ ያለዎትን የትምህርት ዝግጅት፣ ፍቃድ ወይም የስራ ልምድ በራስዎ አገላለጽ ይግለጹ።",
        "2/5 — የታካሚዎችን ወይም የተጠቃሚዎችን ደህንነት፣ ክብር እና የግል መረጃ ምስጢራዊነት እንዴት ይጠብቃሉ?",
        "3/5 — በድንገተኛ ወይም በተጨናነቀ የስራ ሁኔታ ውስጥ ሲሆኑ ውሳኔዎችን በምን ያህል መረጋጋትና ትክክለኛነት ይሰጣሉ?",
        "4/5 — የንፅህና እና የኢንፌክሽን መከላከያ መመሪያዎችን በዕለት ተዕለት ስራዎ እንዴት ተግባራዊ ያደርጋሉ?",
        "5/5 — አስፈላጊ ሰነዶችን ለማቅረብ እና በአዲስ አበባ ወይም በክልል/ወረዳ ለሚሰጡ ስልጠናዎችና የስራ መርሃ-ግብሮች ዝግጁ ነዎት?",
    ],
    "ሹፌር እና ትራንስፖርት": [
        "1/5 — የሚያሽከረክሩበት የተሽከርካሪ አይነት፣ የታደሰ መንጃ ፍቃድ መኖሩን እና በሹፌርነት ያለዎትን የስራ ልምድ በራስዎ አገላለጽ ይግለጹ።",
        "2/5 — በከተማም ሆነ በረጅም ርቀት መንገድ ላይ የትራፊክ ህጎችንና የመንገድ ደህንነትን በመጠበቅ ረገድ ያለዎትን ጥንቃቄ እንዴት ይገልጻሉ?",
        "3/5 — ከጉዞ በፊት እና በኋላ የሚደረጉ መሰረታዊ የተሽከርካሪ ፍተሻዎችን (ዘይት፣ ጎማ፣ ፍሬን፣ መብራት) እንዴት ያከናውናሉ?",
        "4/5 — የስራ ሰዓትን፣ የቀጠሮ ጊዜን እና የተሰጡ የትራንስፖርት ተልዕኮዎችን በሰዓቱና በታማኝነት ለመፈጸም ምን ያህል ዝግጁ ነዎት?",
        "5/5 — መታወቂያ፣ የትምህርት ማስረጃ፣ መንጃ ፍቃድ እና ፎቶ ለማቅረብ እንዲሁም በአዲስ አበባም ሆነ በክልል/ወረዳ ለሚደረጉ ሂደቶች ለመተባበር ዝግጁ ነዎት?",
    ],
    "ሎጂስቲክስ እና አቅርቦት": [
        "1/5 — በሎጂስቲክስ፣ በአቅርቦት ሰንሰለት ወይም በዕቃ ስርጭት ያለዎትን ልምድ ወይም ዝግጁነት በራስዎ አገላለጽ ይግለጹ።",
        "2/5 — የሚላኩ ወይም የሚቀበሉ ዕቃዎች ብዛት፣ ጥራት እና ሰነድ ትክክክኛ መሆኑን እንዴት ያረጋግጣሉ?",
        "3/5 — አስቸኳይ የአቅርቦት ፍላጎት ወይም የትራንስፖርት መዘግየት ሲያጋጥም ችግሩን እንዴት ይፈታሉ?",
        "4/5 — በአቅርቦት እና በክምችት ሂደት ውስጥ ብክነትን፣ መጉደልን ወይም ጉዳትን ለመከላከል ምን ጥንቃቄ ያደርጋሉ?",
        "5/5 — የመታወቂያና የትምህርት ሰነዶችን ለማቅረብ እና በአዲስ አበባ ወይም በክልል/ወረዳ ለሚደረጉ ሂደቶች ዝግጁ ነዎት?",
    ],
    "የህፃናት ጥበቃ": [
        "1/5 — ከህፃናት ጋር ወይም በህፃናት ጥበቃ ዙሪያ ያለዎትን ተሞክሮ፣ ጥንቃቄ ወይም ዝግጁነት በራስዎ አገላለጽ ይግለጹ።",
        "2/5 — የህፃናትን ደህንነት፣ ድህንነት እና ምስጢራዊነት በሁሉም ሁኔታዎች እንዴት ያስቀድማሉ?",
        "3/5 — ችግር ወይም ስጋት ውስጥ ያለ ህፃን ሲያጋጥምዎ በአክብሮትና በህግ/መመሪያ መሰረት ምን እርምጃ ይወስዳሉ?",
        "4/5 — ከቤተሰቦች፣ ከማህበረሰብ አባላት እና ከሚመለከታቸው አካላት ጋር በመተባበር እንዴት ይሰራሉ?",
        "5/5 — አስፈላጊ ማስረጃዎችን ለማቅረብ እና በአዲስ አበባ ወይም በክልል/ወረዳ ለሚካሄዱ ሂደቶች ዝግጁ ነዎት?",
    ],
    "አስተዳደር": [
        "1/5 — በቢሮ አስተዳደር፣ በሰነድ አደረጃጀት ወይም በዕለታዊ የስራ ማስተባበር ያለዎትን ልምድ ወይም ዝግጁነት ይግለጹ።",
        "2/5 — የቢሮ መረጃዎችን፣ ፋይሎችን እና ቀጠሮዎችን በስርዓትና በምስጢራዊነት እንዴት ይይዛሉ?",
        "3/5 — በርካታ ስራዎች በአንድ ጊዜ ሲበዙ ቅደም ተከተል ሰጥተው በሰዓቱ ለማጠናቀቅ እንዴት ይሰራሉ?",
        "4/5 — ከተገልጋዮች እና ከስራ ባልደረቦች ጋር በስነ-ምግባር እና በግልጽነት የመግባባት ልምድዎን ይግለጹ።",
        "5/5 — የመታወቂያ፣ የትምህርት ማስረጃ እና የፎቶ ሰነዶችን ለማቅረብ እና በአዲስ አበባ ወይም በክልል/ወረዳ ለሚደረጉ ሂደቶች ዝግጁ ነዎት?",
    ],
    "ፋይናንስ እና ሂሳብ": [
        "1/5 — በፋይናንስ፣ በሂሳብ አያያዝ ወይም በገንዘብ ሪፖርት ያለዎትን የትምህርት ወይም የስራ ዝግጅት በራስዎ አገላለጽ ይግለጹ።",
        "2/5 — በገንዘብ እና በደረሰኝ አያያዝ ላይ ትክክክኛነትንና ታማኝነትን እንዴት ያረጋግጣሉ?",
        "3/5 — በሂሳብ መዝገብ ወይም በክፍያ ሰነድ ላይ ልዩነት ወይም ስህተት ሲያስተውሉ ምን ያደርጋሉ?",
        "4/5 — የፋይናንስ መመሪያዎችንና የኦዲት ህጎችን በማክበር ረገድ ያለዎትን አቋም ይግለጹ።",
        "5/5 — አስፈላጊ ሰነዶችን ለማቅረብ እና በአዲስ አበባ ወይም በክልል/ወረዳ ለሚደረጉ ሂደቶች ዝግጁ ነዎት?",
    ],
    "የሰው ሀይል አስተዳደር (HR)": [
        "1/5 — በሰው ሀይል አስተዳደር፣ በመዝገብ አያያዝ ወይም በሰራተኛ ግንኙነት ያለዎትን ዝግጁነት ወይም ልምድ ይግለጹ።",
        "2/5 — የሰራተኞችን የግል መረጃ እና የቅጥር ሰነዶች ምስጢራዊነት እንዴት ይጠብቃሉ?",
        "3/5 — በስራ ቦታ የሚነሱ አለመግባባቶችን ወይም የአሰራር ጥያቄዎችን በፍትሃዊነትና በተረጋጋ መንገድ እንዴት ይፈታሉ?",
        "4/5 — የስራ ህጎችን እና የስነ-ምግባር መመሪያዎችን በማስከበር ረገድ ያለዎትን አቀራረብ ይግለጹ።",
        "5/5 — የመታወቂያ፣ የትምህርት ማስረጃ እና የፎቶ ሰነዶችን ለማቅረብ እና በአዲስ አበባ ወይም በክልል/ወረዳ ለሚደረጉ ሂደቶች ዝግጁ ነዎት?",
    ],
    "አይቲ እና ቴክኖሎጂ (IT Support)": [
        "1/5 — በኮምፒውተር፣ በኔትወርክ፣ በሶፍትዌር ወይም በቴክኒካል ድጋፍ ያለዎትን እውቀት ወይም ልምድ በራስዎ አገላለጽ ይግለጹ።",
        "2/5 — የተጠቃሚዎችን የቴክኖሎጂ ችግር ሲያጋጥምዎ ችግሩን በፍጥነት ለይተው እንዴት ይፈታሉ?",
        "3/5 — የመረጃ ደህንነትን፣ የባክአፕ (Backup) እና የመሳሪያ ጥንቃቄን እንዴት ያከናውናሉ?",
        "4/5 — ቴክኒካል ቃላትን ለማይረዳ ሰው በቀላሉ እና በትዕግስት የማስረዳት ልምድዎን ይግለጹ።",
        "5/5 — አስፈላጊ ሰነዶችን ለማቅረብ እና በአዲስ አበባ ወይም በክልል/ወረዳ ለሚደረጉ ሂደቶች ዝግጁ ነዎት?",
    ],
    "ክትትል እና ግምገማ (M&E)": [
        "1/5 — በመረጃ አሰባሰብ፣ በክትትል (Monitoring) ወይም በግምገማ (Evaluation) ያለዎትን ልምድ ወይም ዝግጁነት ይግለጹ።",
        "2/5 — ከመስክ ወይም ከፕሮግራም የሚሰበሰቡ መረጃዎች ትክክለኛና የተሟሉ መሆናቸውን እንዴት ያረጋግጣሉ?",
        "3/5 — የስራ አፈጻጸም ሪፖርቶችን በጊዜውና በግልጽ ለማዘጋጀት እንዴት ይሰራሉ?",
        "4/5 — በመረጃ ላይ የተመሰረተ ምክረ-ሃሳብ እና ግብረ-መልስ እንዴት ያቀርባሉ?",
        "5/5 — የመታወቂያ፣ የትምህርት ማስረጃ እና የፎቶ ሰነዶችን ለማቅረብ እና በአዲስ አበባ ወይም በክልል/ወረዳ ለሚደረጉ ሂደቶች ዝግጁ ነዎት?",
    ],
    "ማህበራዊ እና የባህሪ ለውጥ": [
        "1/5 — በማህበረሰብ ግንኙነት፣ በግንዛቤ ማስጨበጥ ወይም በባህሪ ለውጥ ስራ ያለዎትን ልምድ ወይም ዝግጁነት ይግለጹ።",
        "2/5 — የተለያዩ የማህበረሰብ ክፍሎችን ባህልና እሴት በማክበር መልዕክቶችን እንዴት ያደርሳሉ?",
        "3/5 — የማህበረሰቡን ተሳትፎ እና እምነት ለማሳደግ ምን አይነት አቀራረብ ይጠቀማሉ?",
        "4/5 — በመስክ ውይይት ወቅት የሚነሱ አሉታዊ አመለካከቶችን ወይም ጥያቄዎችን እንዴት ይመልሳሉ?",
        "5/5 — አስፈላጊ ሰነዶችን ለማቅረብ እና በአዲስ አበባ ወይም በክልል/ወረዳ ለሚደረጉ ሂደቶች ዝግጁ ነዎት?",
    ],
    "ግዥ እና ንብረት አስተዳደር": [
        "1/5 — በግዥ ሂደት፣ በአቅራቢዎች ግንኙነት ወይም በንብረት አያያዝ ያለዎትን ልምድ ወይም ዝግጁነት ይግለጹ።",
        "2/5 — የግዥ ግልጽነትን፣ ቁጠባን እና የንብረት ቆጠራ ትክክክኛነትን እንዴት ያረጋግጣሉ?",
        "3/5 — የንብረት ርክክብ፣ የመዝገብ ሰነድ እና የጥገና ክትትል እንዴት ያከናውናሉ?",
        "4/5 — የንብረት ብክነት ወይም አላግባብ መጠቀም እንዳይከሰት ምን ጥንቃቄ ያደርጋሉ?",
        "5/5 — የመታወቂያ፣ የትምህርት ማስረጃ እና የፎቶ ሰነዶችን ለማቅረብ እና በአዲስ አበባ ወይም በክልል/ወረዳ ለሚደረጉ ሂደቶች ዝግጁ ነዎት?",
    ],
    "ትምህርት": [
        "1/5 — በማስተማር፣ በትምህርት ድጋፍ ወይም በስልጠና ማመቻቸት ያለዎትን ልምድ ወይም ዝግጁነት በራስዎ አገላለጽ ይግለጹ።",
        "2/5 — የተማሪዎችን ወይም የተሰልጣኞችን የተለያየ የመማር ፍጥነትና ፍላጎት እንዴት ያስተናግዳሉ?",
        "3/5 — ደህንነቱ የተጠበቀ እና የሚያበረታታ የመማር/የስልጠና ከባቢ እንዴት ይፈጥራሉ?",
        "4/5 — የትምህርት/የስልጠና እቅድን እና የክትትል ሂደትን እንዴት ያዘጋጃሉ?",
        "5/5 — የመታወቂያ፣ የትምህርት ማስረጃ እና የፎቶ ሰነዶችን ለማቅረብ እና በአዲስ አበባ ወይም በክልል/ወረዳ ለሚደረጉ ሂደቶች ዝግጁ ነዎት?",
    ],
    "ኮሙኒኬሽን እና ህዝብ ግንኙነት": [
        "1/5 — በኮሙኒኬሽን፣ በህዝብ ግንኙነት፣ በጽሁፍ ወይም በመረጃ ስርጭት ያለዎትን ልምድ ወይም ዝግጁነት ይግለጹ።",
        "2/5 — ኦፊሻል መረጃዎችን ግልጽ፣ ትክክለኛ እና ለተቀባዩ ተስማሚ አድርገው እንዴት ያቀርባሉ?",
        "3/5 — አጣዳፊ ወይም ጥንቃቄ የሚጠይቅ መረጃ ሲኖር ፍጥነትና ትክክክኛነትን እንዴት ያመጣጥናሉ?",
        "4/5 — ከተለያዩ ባለድርሻ አካላት እና ሚዲያ/ማህበረሰብ ጋር ያለዎትን የግንኙነት ጥንካሬ ይግለጹ።",
        "5/5 — አስፈላጊ ሰነዶችን ለማቅረብ እና በአዲስ አበባ ወይም በክልል/ወረዳ ለሚደረጉ ሂደቶች ዝግጁ ነዎት?",
    ],
    "የአመጋገብ ድጋፍ": [
        "1/5 — በአመጋገብ ድጋፍ (Nutrition)፣ በምግብ ደህንነት ወይም በቤተሰብ/ህፃናት ምክር ያለዎትን ዝግጁነት ይግለጹ።",
        "2/5 — የምግብ/የአመጋገብ ቁሳቁሶችን የንፅህና እና የአጠቃቀም መመሪያዎችን እንዴት ያስረዳሉ?",
        "3/5 — የተመጣጠነ ምግብ እጥረት ወይም ልዩ ድጋፍ የሚሹ ሰዎችን በአክብሮት እንዴት ያገለግላሉ?",
        "4/5 — የድጋፍ መዝገቦችን እና የክትትል መረጃዎችን በትክክል የመያዝ ልምድዎን ይግለጹ።",
        "5/5 — የመታወቂያ፣ የትምህርት ማስረጃ እና የፎቶ ሰነዶችን ለማቅረብ እና በአዲስ አበባ ወይም በክልል/ወረዳ ለሚደረጉ ሂደቶች ዝግጁ ነዎት?",
    ],
    "መጋዘን ጥበቃ እና ቁጥጥር": [
        "1/5 — በመጋዘን ቁጥጥር፣ በዕቃ ርክክብ ወይም በመጋዘን ደህንነት ያለዎትን ልምድ ወይም ዝግጁነት ይግለጹ።",
        "2/5 — ወደ መጋዘን የሚገቡ እና ከመጋዘን የሚወጡ ዕቃዎችን በሰነድ እና በቆጠራ እንዴት ይቆጣጠራሉ?",
        "3/5 — የመጋዘን እርጥበት፣ ንፅህና፣ የእሳት አደጋ መከላከያ እና የመደርደር ስርዓት እንዴት ይጠብቃሉ?",
        "4/5 — ያልተፈቀደ እንቅስቃሴ ወይም የዕቃ ጉድለት ሲያጋጥም ምን ፈጣን እርምጃ ይወስዳሉ?",
        "5/5 — የመታወቂያ፣ የትምህርት ማስረጃ እና የፎቶ ሰነዶችን ለማቅረብ እና በአዲስ አበባ ወይም በክልል/ወረዳ ለሚደረጉ ሂደቶች ዝግጁ ነዎት?",
    ],
    "የጥበቃ እና ደህንነት": [
        "1/5 — በጥበቃ እና በደህንነት ስራ ያለዎትን ልምድ፣ ንቃት ወይም ዝግጁነት በራስዎ አገላለጽ ይግለጹ።",
        "2/5 — በፈረቃ ሰዓት ወይም በሌሊት/በቀን ንቃትን እና ህግ ማስከበርን እንዴት ይጠብቃሉ?",
        "3/5 — የደህንነት ስጋት፣ ብጥብጥ ወይም የድንገተኛ አደጋ ሲከሰት በህግና በስርዓት እንዴት ምላሽ ይሰጣሉ?",
        "4/5 — እንግዶችን፣ ሰራተኞችን እና ንብረትን በትህትና እና በጥብቅ ቁጥጥር የማስተናገድ ልምድዎን ይግለጹ።",
        "5/5 — የመታወቂያ፣ የትምህርት ማስረጃ እና የፎቶ ሰነዶችን ለማቅረብ እና በአዲስ አበባ ወይም በክልል/ወረዳ ለሚደረጉ ሂደቶች ዝግጁ ነዎት?",
    ],
    "ውሃ፣ ጽዳት እና ንፅህና (WASH)": [
        "1/5 — በውሃ፣ ጽዳት እና ንፅህና (WASH) ወይም በአካባቢ ጤና አጠባበቅ ያለዎትን ልምድ ወይም ዝግጁነት ይግለጹ።",
        "2/5 — የንጹህ ውሃ አቅርቦት፣ የመጸዳጃ ቤት ንፅህና እና የቆሻሻ አወጋገድ ስርዓትን እንዴት ይከታተላሉ?",
        "3/5 — የንፅህና መጠበቂያ ቁሳቁሶችን አጠቃቀም ለማህበረሰቡ ወይም ለተጠቃሚዎች እንዴት ያስተምራሉ?",
        "4/5 — የውሃ ብክለት ወይም የንፅህና ጉድለት ሲታይ ችግሩን በፍጥነት እንዴት ያሳውቃሉ/ይፈታሉ?",
        "5/5 — የመታወቂያ፣ የትምህርት ማስረጃ እና የፎቶ ሰነዶችን ለማቅረብ እና በአዲስ አበባ ወይም በክልል/ወረዳ ለሚደረጉ ሂደቶች ዝግጁ ነዎት?",
    ],
    "የአደጋ ስጋት ቅነሳ (DRR)": [
        "1/5 — በአደጋ ስጋት ቅነሳ (DRR)፣ በቅድመ ማስጠንቀቂያ ወይም በአደጋ ምላሽ ያለዎትን ልምድ ወይም ዝግጁነት ይግለጹ።",
        "2/5 — በአንድ አካባቢ ሊከሰቱ የሚችሉ የተፈጥሮ ወይም ሰው ሰራሽ ስጋቶችን እንዴት አስቀድመው ይለያሉ?",
        "3/5 — አደጋ በሚከሰትበት ወቅት ህዝብን በመረጋጋትና በደህንነት ለማስተባበር እንዴት ይሰራሉ?",
        "4/5 — ከአደጋ በኋላ የሚደረግ የመልሶ ማቋቋም እና የስጋት ቅነሳ እንቅስቃሴን እንዴት ይደግፋሉ?",
        "5/5 — የመታወቂያ፣ የትምህርት ማስረጃ እና የፎቶ ሰነዶችን ለማቅረብ እና በአዲስ አበባ ወይም በክልል/ወረዳ ለሚደረጉ ሂደቶች ዝግጁ ነዎት?",
    ],
    "ተላላኪ": [
        "1/5 — በተላላኪነት፣ በሰነድ/መልዕክት ማድረስ ወይም በከተማ ውስጥ የመንቀሳቀስ ልምድዎንና ዝግጁነትዎን ይግለጹ።",
        "2/5 — የሚላኩ ሰነዶችን ወይም እቃዎችን በሰዓቱ፣ በአስተማማኝ ሁኔታ እና በምስጢራዊነት እንዴት ያደርሳሉ?",
        "3/5 — አድራሻ ሲቀየር ወይም መንገድ ሲዘጋ ችግሩን በፍጥነት እንዴት ይፈታሉ?",
        "4/5 — በመንገድ ላይ የትራፊክ ደህንነትን እና የግል ጥንቃቄን እንዴት ይጠብቃሉ?",
        "5/5 — የመታወቂያ፣ የትምህርት ማስረጃ እና የፎቶ ሰነዶችን ለማቅረብ እና በአዲስ አበባ ወይም በክልል/ወረዳ ለሚደረጉ ሂደቶች ዝግጁ ነዎት?",
    ],
}

USER_SESSIONS: Dict[int, Dict[str, Any]] = {}
TEN_MIN_TASKS: Dict[int, asyncio.Task] = {}


def is_admin(user_id: Optional[int]) -> bool:
    if not user_id or not ADMIN_CHAT_ID:
        return False
    return str(user_id) == str(ADMIN_CHAT_ID).strip()


def get_session(user_id: int) -> Dict[str, Any]:
    if user_id not in USER_SESSIONS:
        USER_SESSIONS[user_id] = {
            "user_id": user_id,
            "step": "IDLE",
            "full_name": "",
            "phone": "",
            "address": "",
            "education": "",
            "job_category": "",
            "q_index": 0,
            "answers_round1": [],
            "answers_round2": [],
            "status_note": "Pending",
        }
    return USER_SESSIONS[user_id]


def build_jobs_keyboard() -> ReplyKeyboardMarkup:
    rows = []
    for i in range(0, len(JOB_CATEGORIES), 2):
        rows.append(JOB_CATEGORIES[i : i + 2])
    return ReplyKeyboardMarkup(rows, resize_keyboard=True, one_time_keyboard=True)


async def notify_admin(context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    if ADMIN_CHAT_ID:
        try:
            await context.bot.send_message(chat_id=int(str(ADMIN_CHAT_ID).strip()), text=text)
        except Exception as exc:
            logger.warning("Failed to notify admin: %s", exc)


async def send_second_chance_prompt(context: ContextTypes.DEFAULT_TYPE, user_id: int) -> None:
    session = get_session(user_id)
    session["step"] = "ROUND_2_Q"
    session["q_index"] = 0
    session["answers_round2"] = []
    session["status_note"] = "Second Chance"

    questions = SECTOR_QUESTIONS.get(session["job_category"], SECTOR_QUESTIONS["ጤና"])
    msg = (
        "የሰጡት ቃለ መጠይቅ ውድቅ ሆኗል፤ ነገር ግን ከአድሚኖች ቤት በተሰጠን መረጃ መሰረት "
        "ለሁለተኛ ጊዜ ይህንን ቃለ መጠይቅ በሚገባ ሁኔታ እንዲመልሱ ዕድል ተሰጥቶዎታል።\n\n"
        "እባክዎ በራስዎ እገዛ ብቻ በድጋሚ ይመልሱ (AI ክልክል ነው)፦\n\n"
        f"{questions[0]}"
    )
    await context.bot.send_message(chat_id=user_id, text=msg)


async def delayed_ten_min_job(context: ContextTypes.DEFAULT_TYPE, user_id: int) -> None:
    try:
        await asyncio.sleep(600)
        session = get_session(user_id)
        if session.get("step") == "WAITING_10_MIN_REVIEW":
            await send_second_chance_prompt(context, user_id)
    except asyncio.CancelledError:
        logger.info("10-min task cancelled for user %s", user_id)


async def send_registration_and_elmis_instructions(update: Update, session: Dict[str, Any]) -> None:
    session["step"] = "WAIT_ELMIS_SCREENSHOT_AND_NAME"
    session["status_note"] = "Passed Round 2 - Waiting e-LMIS"
    text = (
        "አሁን አልፈዋል።\n\n"
        "የሥራና ክህሎት ሚኒስቴር የህጋዊነት ማረጋገጫ ለማግኘት ከዚህ በታች ባለው ፎርም ይሙሉ፦\n"
        f"{REGISTRATION_URL}\n\n"
        "ፎርሙን ሞልተው ካጠናቀቁ በኋላ ከሥራና ክህሎት ሚኒስቴር (**e-LMIS**) በስልክዎ "
        "አጭር **ባለ ስድስት (6-አሃዝ) ቬሪፊኬሽን ኮድ** ይደርሳል።\n"
        "ያንን ኮድ **ስክሪን ሻት** አድርገው ይዘው እና የተመዘገቡበትን **ሙሉ ስም** አብረው (attach አድርገው) "
        f"በ **{ELMIS_TELEGRAM_PHONE}** ላይ በቴሌግራም ያጋሩ / ያሳውቁ።\n\n"
        "ስክሪን ሻቱን እና ሙሉ ስምዎን ከላኩ በኋላ ኮዱ ገብቶ **“ቬሪፋይ ተደርጓል”** ወይም "
        "**“ኮድዎን ያረጋግጡ”** እስኪባሉ ድረስ ይጠብቁ። ቴሌግራም ላይ **“ቬሪፋይ ተደርጓል”** ተብሎ ከተላከልዎ "
        "በኋላ ወደ ማረጋገጫው ሊንክ ይላካሉ፤ ሊንኩ ከተላከልዎ በኋላ ኮድዎን አስገብተው ያረጋግጡ።\n\n"
        "አሁን የ e-LMIS ኮድ ስክሪን ሻት እና ሙሉ ስምዎን እዚህ ይላኩ (ከዚያ “ቬሪፋይ ተደርጓል” እስኪባል ድረስ ይጠብቁ)።"
    )
    await update.message.reply_text(text, parse_mode="Markdown")


async def send_final_appointment_message(update: Update) -> None:
    text = (
        "ክፍያዎን አጠናቀው ማረጋገጥዎን በማረጋገጣችን እንኳን ደስ አሎት! "
        "የቀጣይ ዝርዝር የቀጠሮ እና የመግቢያ መመሪያዎች እንደሚከተለው ቀርበዋል፦\n\n"
        "• **ለአዲስ አበባ አመልካቾች፦**\n"
        "**ታህሳስ 29 ቀን** በ **ካዛንቺስ** በሚገኘው **የዩኤን (UN) ግቢ**፣ **ከጠዋቱ 4፡00 ሰዓት** ጀምሮ "
        "የስራ፣ የደሞዝ፣ የውል ስምምነት እና አጠቃላይ የስራ ሂደት ይከናወናል።\n\n"
        "• **ሲገኙ መያዝ የሚገባዎት ሰነዶች፦**\n"
        "ኦፊሻል **መታወቂያ**፣ የ**ትምህርት ማስረጃ ሰነድ**፣ እና **ሹፌር ከሆኑ መንጃ ፍቃዱን** "
        "(እንዲሁም ሌሎች አስፈላጊ ሰነዶች ካሉ) ይዘው መምጣት አይርሱ።\n\n"
        "• **ለክልል ከተሞች እና ለወረዳዎች አመልካቾች፦**\n"
        "ከ **ታህሳስ 29 ቀን በኋላ** ስለሚኖረው አጠቃላይ መግለጫ በቀጣይ ይላክልዎታል። "
        "እንዲሁም በክልል ከተሞች እና በወረዳዎች ለሚገኙ አመልካቾች **አጠቃላይ ሙሉ ወጪዎቻችሁ ተሸፍኖ** "
        "ተገቢው **ስልጠና እንዲሰጥ** ይደረጋል።"
    )
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=ReplyKeyboardRemove())


async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if user.id in TEN_MIN_TASKS:
        TEN_MIN_TASKS[user.id].cancel()
        TEN_MIN_TASKS.pop(user.id, None)

    USER_SESSIONS[user.id] = {
        "user_id": user.id,
        "step": "WAIT_FULL_NAME",
        "full_name": "",
        "phone": "",
        "address": "",
        "education": "",
        "job_category": "",
        "q_index": 0,
        "answers_round1": [],
        "answers_round2": [],
        "status_note": "Started",
    }

    welcome_text = (
        "ሰላም! እንኳን በደህና መጡ። ይህ ከ **ሥራና ክህሎት ሚኒስቴር** እና ከ **ዩኒሴፍ ኢትዮጵያ** "
        "ጋር በተያያዘ የህጋዊነት ማረጋገጫ ለማግኘት የሚደረግ የኦንላይን ምዝገባ እና የቃለ መጠይቅ ሂደት ነው።\n\n"
        "⚠️ **ወሳኝ ማሳሰቢያዎች፦**\n"
        "• ይህ ቃለ መጠይቅ እና ውይይት እንዲሁም ከሥራና ክህሎት ሚኒስቴር ማረጋገጫ ካልተገኘ በስተቀር "
        "**ማንኛውም አመልካች በአካል መገኘት አይችልም ወይም ስራውን መያዝ አይችልም**።\n"
        "• ለግምገማ፣ ለጥራት ቁጥጥር እና ለህጋዊ አሰራር ሲባል **ይህ ግንኙነት/ሂደት እየተቀዳ መሆኑን** እናሳውቃለን።\n"
        "• ማንኛውንም የቃለ መጠይቅ ጥያቄ **በራስዎ እገዛ እና በራስዎ አገላለጽ ብቻ** መመለስ አለብዎት። "
        "**በ AI የተመለሰ ቃለ መጠይቅ** በግምገማ ወቅት ከተደረሰበት **እስካሁን የተደረገው ምዝገባ ውድቅ እንደሚሆን** እናሳውቃለን።\n\n"
        "ሂደቱን ደረጃ በደረጃ እንጀምራለን። መጀመሪያ **ሙሉ ስምዎን** ይጻፉ።"
    )
    await update.message.reply_text(welcome_text, parse_mode="Markdown", reply_markup=ReplyKeyboardRemove())


async def users_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        return
    if not USER_SESSIONS:
        await update.message.reply_text("እስካሁን የተመዘገበ አመልካች የለም።")
        return
    lines = ["📋 **የተመዘገቡ አመልካቾች ዝርዝር፦**"]
    for uid, s in USER_SESSIONS.items():
        lines.append(
            f"• ID: `{uid}` | ስም: *{s.get('full_name') or '—'}* | "
            f"ዘርፍ: *{s.get('job_category') or '—'}* | ደረጃ: `{s.get('step')}`"
        )
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        return
    if not context.args:
        await update.message.reply_text("አጠቃቀም፦ `/status <user_id>`", parse_mode="Markdown")
        return
    try:
        target_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("ትክክለኛ የ user_id ቁጥር ያስገቡ።")
        return

    s = USER_SESSIONS.get(target_id)
    if not s:
        await update.message.reply_text("ተጠቃሚው አልተገኘም።")
        return

    info = (
        f"👤 **የአመልካች ሁኔታ**\n"
        f"• User ID: `{target_id}`\n"
        f"• ስም: {s.get('full_name')}\n"
        f"• ስልክ: {s.get('phone')}\n"
        f"• አድራሻ: {s.get('address')}\n"
        f"• ትምህርት: {s.get('education')}\n"
        f"• ዘርፍ: {s.get('job_category')}\n"
        f"• ደረጃ: `{s.get('step')}`\n"
        f"• Round 1 መልሶች: {len(s.get('answers_round1', []))}/5\n"
        f"• Round 2 መልሶች: {len(s.get('answers_round2', []))}/5"
    )
    await update.message.reply_text(info, parse_mode="Markdown")


async def skip10_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        return
    if not context.args:
        await update.message.reply_text("አጠቃቀም፦ `/skip10 <user_id>`", parse_mode="Markdown")
        return
    try:
        target_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("ትክክለኛ የ user_id ቁጥር ያስገቡ።")
        return

    if target_id in TEN_MIN_TASKS:
        TEN_MIN_TASKS[target_id].cancel()
        TEN_MIN_TASKS.pop(target_id, None)

    await send_second_chance_prompt(context, target_id)
    await update.message.reply_text(f"✅ የ10 ደቂቃ ቆይታ ተቋርጦ ሁለተኛ ዕድል ለ `{target_id}` ተልኳል።", parse_mode="Markdown")


async def approve_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        return
    if not context.args:
        await update.message.reply_text("አጠቃቀም፦ `/approve <user_id>`", parse_mode="Markdown")
        return
    try:
        target_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("ትክክለኛ የ user_id ቁጥር ያስገቡ።")
        return

    s = get_session(target_id)
    s["step"] = "WAIT_VERIFY_ANSWER"
    s["status_note"] = "Verified by Admin"

    kb = ReplyKeyboardMarkup(
        [["ተረጋግጧል", "አልተረጋገጠም"]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
    user_msg = (
        "✅ **ቬሪፋይ ተደርጓል** — ኮድዎን ያረጋግጡ!\n\n"
        "የማረጋገጫ ሊንክ፦\n"
        f"{VERIFY_URL}\n\n"
        "ሊንኩን ተጠቅመው ኮድዎን ካረጋገጡ በኋላ፦\n"
        "ቬሪፋይ አድርገዋል? በማረጋገጫ ገጹ ላይ **ተረጋግጧል** ወይስ **አልተረጋገጠም**?"
    )
    await context.bot.send_message(chat_id=target_id, text=user_msg, parse_mode="Markdown", reply_markup=kb)
    await update.message.reply_text(f"✅ ለ `{target_id}` “ቬሪፋይ ተደርጓል” እና የማረጋገጫ ሊንክ ተልኳል።", parse_mode="Markdown")


async def reject_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        return
    if not context.args:
        await update.message.reply_text("አጠቃቀም፦ `/reject <user_id> [ምክንያት]`", parse_mode="Markdown")
        return
    try:
        target_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("ትክክለኛ የ user_id ቁጥር ያስገቡ።")
        return

    reason = " ".join(context.args[1:]).strip()
    s = get_session(target_id)
    s["status_note"] = f"Rejected: {reason}" if reason else "Rejected"

    msg = "❌ የቀረበው መረጃ/ሂደት ውድቅ ተደርጓል።"
    if reason:
        msg += f"\nምክንያት፦ {reason}"
    msg += "\nእባክዎ ትክክለኛ መረጃ በራስዎ እገዛ ብቻ ያስገቡ ወይም /start በመጠቀም ይከታተሉ።"

    await context.bot.send_message(chat_id=target_id, text=msg)
    await update.message.reply_text(f"🚫 ለ `{target_id}` ውድቅ መልዕክት ተልኳል።", parse_mode="Markdown")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return

    user = update.effective_user
    session = get_session(user.id)
    step = session.get("step", "IDLE")
    txt = (update.message.text or "").strip()
    has_media = bool(update.message.photo) or bool(update.message.document)

    if step == "IDLE":
        await start_cmd(update, context)
        return

    if step == "WAIT_FULL_NAME":
        if not txt:
            await update.message.reply_text("እባክዎ ሙሉ ስምዎን በጽሁፍ ያስገቡ።")
            return
        session["full_name"] = txt
        session["step"] = "WAIT_PHONE"
        await update.message.reply_text("አመሰግናለሁ። አሁን የሚሰራ **ስልክ ቁጥርዎን (`09...`)** ያስገቡ።", parse_mode="Markdown")
        return

    if step == "WAIT_PHONE":
        if not txt:
            await update.message.reply_text("እባክዎ ስልክ ቁጥርዎን ያስገቡ።")
            return
        session["phone"] = txt
        session["step"] = "WAIT_ADDRESS"
        await update.message.reply_text("በሚገባ ተይዟል። የሚገኙበትን **ክልል፣ ዞን/ከተማ እና ወረዳ/ቀበሌ** ይግለጹ።", parse_mode="Markdown")
        return

    if step == "WAIT_ADDRESS":
        if not txt:
            await update.message.reply_text("እባክዎ አድራሻዎን ያስገቡ።")
            return
        session["address"] = txt
        session["step"] = "WAIT_EDUCATION"
        await update.message.reply_text(
            "ጥሩ ነው። አሁን **የትምህርት ደረጃዎን** ይጥቀሱ (ለምሳሌ፦ 1-8፣ 9-10፣ 11-12፣ ሰርተፍኬት/TVET፣ ዲፕሎማ፣ ዲግሪ እና በላይ)።",
            parse_mode="Markdown",
        )
        return

    if step == "WAIT_EDUCATION":
        if not txt:
            await update.message.reply_text("እባክዎ የትምህርት ደረጃዎን ያስገቡ።")
            return
        session["education"] = txt
        session["step"] = "WAIT_JOB_CATEGORY"
        await update.message.reply_text(
            "የተመዘገቡበትን የስራ ዘርፍ ይምረጡ፦",
            reply_markup=build_jobs_keyboard(),
        )
        return

    if step == "WAIT_JOB_CATEGORY":
        matched = None
        for cat in JOB_CATEGORIES:
            if cat.lower() == txt.lower() or cat in txt:
                matched = cat
                break
        if not matched:
            await update.message.reply_text(
                "እባክዎ ከተዘረዘሩት ውስጥ የተመዘገቡበትን የስራ ዘርፍ ይምረጡ።",
                reply_markup=build_jobs_keyboard(),
            )
            return
        session["job_category"] = matched
        session["step"] = "ROUND_1_Q"
        session["q_index"] = 0
        session["answers_round1"] = []
        questions = SECTOR_QUESTIONS[matched]
        await update.message.reply_text(
            f"የተመረጠው የስራ ዘርፍ፦ **{matched}**\n\n"
            "በዚህ ዘርፍ ላይ ብቻ ያተኮሩ 5 የቃለ መጠይቅ ጥያቄዎችን በራስዎ እገዛ ብቻ ይመልሱ "
            "(በ AI መመለስ የተከለከለ ነው፤ ከታወቀ ምዝገባው ውድቅ ይሆናል)፦\n\n"
            f"{questions[0]}",
            parse_mode="Markdown",
            reply_markup=ReplyKeyboardRemove(),
        )
        return

    if step == "ROUND_1_Q":
        if not txt:
            await update.message.reply_text("እባክዎ የቃለ መጠይቅ መልስዎን በራስዎ እገዛ በጽሁፍ ያስገቡ።")
            return
        session["answers_round1"].append(txt)
        questions = SECTOR_QUESTIONS.get(session["job_category"], SECTOR_QUESTIONS["ጤና"])
        idx = session["q_index"] + 1
        if idx < len(questions):
            session["q_index"] = idx
            await update.message.reply_text(questions[idx])
        else:
            session["step"] = "WAITING_10_MIN_REVIEW"
            await update.message.reply_text(
                "5ቱን የቃለ መጠይቅ ጥያቄዎች መልሰዋል። መልሶችዎ በግምገማ ላይ ናቸው፤ "
                "ቢያንስ ከ10 ደቂቃ በኋላ ውጤቱ ይገለጻል።"
            )
            await notify_admin(
                context,
                f"📝 Round 1 ቃለ መጠይቅ ተጠናቋል\n"
                f"ID: {user.id}\n"
                f"ስም: {session['full_name']}\n"
                f"ስልክ: {session['phone']}\n"
                f"ዘርፍ: {session['job_category']}\n"
                f"መልሶች: {session['answers_round1']}\n\n"
                f"ወዲያው ሁለተኛ ዕድል ለመላክ: /skip10 {user.id}",
            )
            task = asyncio.create_task(delayed_ten_min_job(context, user.id))
            TEN_MIN_TASKS[user.id] = task
        return

    if step == "WAITING_10_MIN_REVIEW":
        await update.message.reply_text(
            "ግምገማው እየተካሄደ ነው፤ እባክዎ የ10 ደቂቃ የግምገማ ጊዜ እስኪጠናቀቅ ይጠብቁ።"
        )
        return

    if step == "ROUND_2_Q":
        if not txt:
            await update.message.reply_text("እባክዎ ለሁለተኛ ዕድል የተሰጠውን ጥያቄ በራስዎ እገዛ ይመልሱ።")
            return
        session["answers_round2"].append(txt)
        questions = SECTOR_QUESTIONS.get(session["job_category"], SECTOR_QUESTIONS["ጤና"])
        idx = session["q_index"] + 1
        if idx < len(questions):
            session["q_index"] = idx
            await update.message.reply_text(questions[idx])
        else:
            await notify_admin(
                context,
                f"✅ Round 2 ቃለ መጠይቅ ተጠናቋል\n"
                f"ID: {user.id}\n"
                f"ስም: {session['full_name']}\n"
                f"ዘርፍ: {session['job_category']}\n"
                f"መልሶች: {session['answers_round2']}",
            )
            await send_registration_and_elmis_instructions(update, session)
        return

    if step == "WAIT_ELMIS_SCREENSHOT_AND_NAME":
        if has_media or txt:
            session["step"] = "WAITING_ADMIN_TELEGRAM_VERIFY"
            await notify_admin(
                context,
                f"📸 የ e-LMIS ስክሪን ሻት / መረጃ ገብቷል\n"
                f"ID: {user.id}\n"
                f"ስም: {session['full_name']}\n"
                f"ጽሁፍ: {txt or '[ፎቶ/ሰነድ ተልኳል]'}\n\n"
                f"ለማጽደቅ: /approve {user.id}",
            )
            if has_media and ADMIN_CHAT_ID:
                try:
                    await update.message.copy(chat_id=int(str(ADMIN_CHAT_ID).strip()))
                except Exception:
                    pass
            await update.message.reply_text(
                "መረጃዎ/ስክሪን ሻትዎ ተቀብሏል።\n\n"
                "እባክዎ ኮዱ ገብቶ በቴሌግራም **“ቬሪፋይ ተደርጓል”** ወይም **“ኮድዎን ያረጋግጡ”** "
                "እስኪባሉ ድረስ ይጠብቁ።\n"
                "ቴሌግራም ላይ **“ቬሪፋይ ተደርጓል”** ተብሎ ከተላከልዎ በኋላ ወደ ማረጋገጫው ሊንክ ይላካሉ፤ "
                "ሊንኩ ከተላከልዎ በኋላ ኮድዎን አስገብተው ያረጋግጡ።",
                parse_mode="Markdown",
                reply_markup=ReplyKeyboardRemove(),
            )
        else:
            await update.message.reply_text("እባክዎ የ e-LMIS ኮድ ስክሪን ሻት እና የተመዘገቡበትን ሙሉ ስም ይላኩ።")
        return

    if step == "WAITING_ADMIN_TELEGRAM_VERIFY":
        await update.message.reply_text(
            "እባክዎ በቴሌግራም **“ቬሪፋይ ተደርጓል”** ተብሎ እስኪላክልዎ ድረስ ይጠብቁ፤ "
            "ከተላከልዎ በኋላ በማረጋገጫው ሊንክ ገብተው ያረጋግጡ።"
        )
        return

    if step == "WAIT_VERIFY_ANSWER":
        if "ተረጋግጧል" in txt:
            session["step"] = "WAIT_PAYMENT_DONE_ANSWER"
            kb = ReplyKeyboardMarkup(
                [["አዎ / ጨርሻለሁ", "አይ / አልጨረስኩም"]],
                resize_keyboard=True,
                one_time_keyboard=True,
            )
            await update.message.reply_text(
                f"የሥራና ክህሎት ሚኒስቴር የህጋዊነት ማረጋገጫ ክፍያ **{PAYMENT_AMOUNT}** ክፍያ ጨርሰዋል ወይ?",
                parse_mode="Markdown",
                reply_markup=kb,
            )
        elif "አልተረጋገጠም" in txt:
            await update.message.reply_text(
                "እባክዎ ኮዱ በቴሌግራም **“ቬሪፋይ ተደርጓል”** መባሉን እና በማረጋገጫ ሊንኩ "
                f"({VERIFY_URL}) ላይ በትክክል መረጋገጡን አረጋግጠው እንደገና ይምረጡ።",
                parse_mode="Markdown",
            )
        else:
            await update.message.reply_text("እባክዎ **ተረጋግጧል** ወይስ **አልተረጋገጠም** የሚለውን ይምረጡ።", parse_mode="Markdown")
        return

    if step == "WAIT_PAYMENT_DONE_ANSWER":
        if "አዎ" in txt or "ጨርሻለሁ" in txt:
            session["step"] = "WAIT_PAYMENT_SCREENSHOT_AND_NAME"
            await update.message.reply_text(
                "በጣም ጥሩ። እባክዎ የክፍያውን **ስክሪን ሻት** ብቻ ሳይሆን የተመዘገቡበትን **ሙሉ ስም** "
                "አብረው (attach አድርገው) ይላኩ።",
                reply_markup=ReplyKeyboardRemove(),
            )
        elif "አይ" in txt or "አልጨረስኩም" in txt:
            session["step"] = "WAIT_TELEBIRR_RECEIPT"
            await update.message.reply_text(
                f"በ **{TELEBIRR_PHONE}** ላይ በቴሌብር ከፍለው **ደረሰኝ አሁን እዚህ ያስገቡ**። "
                "ደረሰኙ ሲገባ ወደ ቀጣይ ሂደት እናልፋለን።",
                parse_mode="Markdown",
                reply_markup=ReplyKeyboardRemove(),
            )
        else:
            await update.message.reply_text("እባክዎ **አዎ / ጨርሻለሁ** ወይስ **አይ / አልጨረስኩም** የሚለውን ይምረጡ።", parse_mode="Markdown")
        return

    if step == "WAIT_TELEBIRR_RECEIPT":
        if has_media or txt:
            await notify_admin(
                context,
                f"🧾 የቴሌብር ደረሰኝ ገብቷል\n"
                f"ID: {user.id}\n"
                f"ስም: {session['full_name']}\n"
                f"ስልክ: {session['phone']}\n"
                f"መረጃ: {txt or '[ፎቶ/ደረሰኝ ተልኳል]'}",
            )
            if has_media and ADMIN_CHAT_ID:
                try:
                    await update.message.copy(chat_id=int(str(ADMIN_CHAT_ID).strip()))
                except Exception:
                    pass
            session["step"] = "COMPLETED"
            await send_final_appointment_message(update)
        else:
            await update.message.reply_text(f"እባክዎ በ **{TELEBIRR_PHONE}** ላይ በቴሌብር ከፍለው ደረሰኙን እዚህ ያስገቡ።", parse_mode="Markdown")
        return

    if step == "WAIT_PAYMENT_SCREENSHOT_AND_NAME":
        if has_media or txt:
            await notify_admin(
                context,
                f"💳 የክፍያ ስክሪን ሻት እና ሙሉ ስም ገብቷል\n"
                f"ID: {user.id}\n"
                f"ስም: {session['full_name']}\n"
                f"ስልክ: {session['phone']}\n"
                f"መረጃ: {txt or '[ፎቶ/ሰነድ ተልኳል]'}",
            )
            if has_media and ADMIN_CHAT_ID:
                try:
                    await update.message.copy(chat_id=int(str(ADMIN_CHAT_ID).strip()))
                except Exception:
                    pass
            session["step"] = "COMPLETED"
            await send_final_appointment_message(update)
        else:
            await update.message.reply_text("እባክዎ የክፍያውን ስክሪን ሻት እና የተመዘገቡበትን ሙሉ ስም አብረው ይላኩ።")
        return

    if step == "COMPLETED":
        await update.message.reply_text("ሂደትዎ ተጠናቋል። ከመጀመሪያ ለመጀመር /start ይጻፉ።")


def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN environment variable is missing.")

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("users", users_cmd))
    app.add_handler(CommandHandler("status", status_cmd))
    app.add_handler(CommandHandler("skip10", skip10_cmd))
    app.add_handler(CommandHandler("approve", approve_cmd))
    app.add_handler(CommandHandler("reject", reject_cmd))

    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, handle_message))

    logger.info("Bot polling started...")
    app.run_polling()


if __name__ == "__main__":
    main()
