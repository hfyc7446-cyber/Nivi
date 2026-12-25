import json
import os
import asyncio
from highrise import BaseBot, User, Position
from highrise.models import SessionMetadata

with open("config.json", "r", encoding="utf-8") as f:
    CONFIG = json.load(f)

CREATOR = "n_i_f"
OWNER = "navy_03"
HAYAM = "girl1_.x"
ROYAL_TRIO = [CREATOR, OWNER, HAYAM]

DATA_FILE = "data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "mods": [CREATOR, OWNER],
        "vips": [CREATOR, OWNER, HAYAM],
        "custom_welcomes": {},
        "floor2": {"x": 10.0, "y": 5.0, "z": 10.0},
        "floor1": {"x": 10.0, "y": 0.0, "z": 10.0}
    }

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

DATA = load_data()

# 50 رقصة وحركة بناتية وعامة مجانية مضمونة 100% (تشتغل باستمرار بدون أي رقصة مدفوعة)
EMOTES = {
    "1": ("dance-tiktok8", 10.9),
    "2": ("dance-tiktok2", 10.3),
    "3": ("dance-tiktok9", 11.8),
    "4": ("dance-tiktok10", 8.2),
    "5": ("dance-blackpink", 7.1),
    "6": ("dance-macarena", 12.2),
    "7": ("dance-russian", 10.2),
    "8": ("dance-shoppingcart", 4.3),
    "9": ("dance-weird", 21.5),
    "10": ("dance-pennywise", 1.2),
    "11": ("idle-loop-sitfloor", 22.3),
    "12": ("idle-dance-casual", 9.0),
    "13": ("idle-dance-tiktok4", 15.5),
    "14": ("idle-loop-annoyed", 17.0),
    "15": ("idle-loop-tapdance", 6.2),
    "16": ("idle-loop-sad", 6.0),
    "17": ("idle-loop-happy", 18.7),
    "18": ("idle-loop-shy", 16.4),
    "19": ("idle-loop-tired", 21.9),
    "20": ("idle-sleep", 22.6),
    "21": ("emote-pose7", 4.5),
    "22": ("emote-pose8", 4.8),
    "23": ("emote-pose1", 2.8),
    "24": ("emote-pose3", 5.1),
    "25": ("emote-pose5", 4.6),
    "26": ("emote-cute", 6.1),
    "27": ("emote-curtsy", 2.4),
    "28": ("emote-bow", 3.3),
    "29": ("emote-kiss", 3.0),
    "30": ("emote-wave", 2.9),
    "31": ("emote-happy", 3.4),
    "32": ("emote-shy", 4.4),
    "33": ("emote-superpose", 1.9),
    "34": ("emote-snowangel", 6.2),
    "35": ("emote-hot", 4.3),
    "36": ("emote-hello", 2.7),
    "37": ("emote-no", 2.7),
    "38": ("emote-yes", 2.5),
    "39": ("emote-laughing", 2.6),
    "40": ("emote-sad", 5.4),
    "41": ("emote-tired", 4.6),
    "42": ("emote-angry", 5.7),
    "43": ("emote-confused", 8.5),
    "44": ("emote-charging", 8.0),
    "45": ("emote-telekinesis", 10.4),
    "46": ("emote-float", 8.9),
    "47": ("emote-teleporting", 11.7),
    "48": ("emote-swordfight", 5.9),
    "49": ("emote-maniac", 4.9),
    "50": ("emote-energyball", 7.5)
}

FLAGS = {
    "🇸🇦": "السعودية 🇸🇦", "🇦🇪": "الإمارات 🇦🇪", "🇰🇼": "الكويت 🇰🇼",
    "🇶🇦": "قطر 🇶🇦", "🇧🇭": "البحرين 🇧🇭", "🇴🇲": "عُمان 🇴🇲",
    "🇾🇪": "اليمن 🇾🇪", "🇮🇶": "العراق 🇮🇶", "🇯🇴": "الأردن 🇯🇴",
    "🇵🇸": "فلسطين 🇵🇸", "🇱🇧": "لبنان 🇱🇧", "🇸🇾": "سوريا 🇸🇾",
    "🇪🇬": "مصر 🇪🇬", "🇸🇩": "السودان 🇸🇩", "🇱🇾": "ليبيا 🇱🇾",
    "🇹🇳": "تونس 🇹🇳", "🇩🇿": "الجزائر 🇩🇿", "🇲🇦": "المغرب 🇲🇦",
    "🇲🇷": "موريتانيا 🇲🇷", "🇹🇷": "تركيا 🇹🇷", "🇺🇸": "أمريكا 🇺🇸",
    "🇬🇧": "بريطانيا 🇬🇧", "🇫🇷": "فرنسا 🇫🇷", "🇩🇪": "ألمانيا 🇩🇪"
}

class Bot(BaseBot):
    def __init__(self):
        super().__init__()
        self.user_loops = {}
        self.bot_loop_task = None

    async def on_start(self, session_metadata: SessionMetadata) -> None:
        print(f"✅ {CONFIG['bot_username']} is online!")
        await self.highrise.chat("✨ Assistant is online! Type (اوامر) or !help 💙👑")

    async def loop_user_emote(self, user_id: str, emote_id: str, duration: float):
        try:
            while True:
                await self.highrise.send_emote(emote_id, user_id)
                await asyncio.sleep(duration)
        except asyncio.CancelledError:
            pass
        except Exception:
            pass

    async def loop_bot_emote(self, emote_id: str, duration: float):
        try:
            while True:
                await self.highrise.send_emote(emote_id)
                await asyncio.sleep(duration)
        except asyncio.CancelledError:
            pass
        except Exception:
            pass

    async def on_user_join(self, user: User, position: Position) -> None:
        uname = user.username.lower()

        if uname == CREATOR:
            await self.highrise.chat(
                "<b><color=#FFD700>🦅⚡ أَفْسِحُوا الطَّرِيق.. حَضَرَ مَالِكُ القِمَّة وَمُنْشِئُ البُوت (@n_i_f) نَوَّرْتَ الرُّوم 👑🖤</color></b>"
            )
            return

        if uname == OWNER:
            await self.highrise.chat(
                "<b><color=#00BFFF>👑✨ Make way! The Queen & Room Owner @Navy_03 has arrived 💙🌸</color></b>"
            )
            try:
                outfit = await self.highrise.get_user_outfit(user.id)
                await self.highrise.set_outfit(outfit=outfit.outfit)
            except Exception:
                pass
            return

        if uname == HAYAM:
            await self.highrise.chat(
                "<b><color=#DC143C>🥀👑 وَصَلَتِ السُّلْطَانَة وَالغَالِيَة هُيَام (@girl1_.x).. تَزَيَّنَ الرُّوم بِحُضُورِكِ ✨🖤</color></b>"
            )
            return

        if uname in DATA["custom_welcomes"]:
            await self.highrise.chat(f"✨ {DATA['custom_welcomes'][uname]} (@{user.username}) 👑")
            return

        country_text = ""
        try:
            info = await self.highrise.get_user_info(user.id)
            bio = info.bio or ""
            for flag, name in FLAGS.items():
                if flag in bio:
                    country_text = f" من {name}"
                    break
        except Exception:
            pass

        await self.highrise.chat(f"Welcome @{user.username}{country_text} to @Navy_03's Room! ✨ منورين 💙")

    async def on_user_leave(self, user: User) -> None:
        if user.id in self.user_loops:
            self.user_loops[user.id].cancel()
            del self.user_loops[user.id]

    async def on_chat(self, user: User, message: str) -> None:
        msg = message.strip()
        uname = user.username.lower()
        is_creator = (uname == CREATOR)
        is_trio = (uname in ROYAL_TRIO)
        is_mod = (uname in DATA["mods"]) or is_trio
        is_vip = (uname in DATA["vips"]) or is_mod

        # 1. الرقصات المستمرة (1 إلى 50)
        if msg in EMOTES:
            if user.id in self.user_loops:
                self.user_loops[user.id].cancel()
            emote_id, duration = EMOTES[msg]
            self.user_loops[user.id] = asyncio.create_task(self.loop_user_emote(user.id, emote_id, duration))
            return

        if msg in ["0", "وقف", "stop"]:
            if user.id in self.user_loops:
                self.user_loops[user.id].cancel()
                del self.user_loops[user.id]
            return

        # 2. قائمة الأوامر
        if msg.lower() in ["!help", "help", "اوامر", "الأوامر"]:
            await self.highrise.chat(
                "📌 الأوامر:\n"
                "• 1-50: رقص مستمر | 0: وقف\n"
                "• فوق / تحت: الطابق الثاني (VIP)\n"
                "• رحب / رحب_خاص / رحب_حب @يوزر\n"
                "• روح / جيب / كتم / طرد @يوزر"
            )
            return

        # 3. التنقل بين الدورين
        if msg.lower() in ["فوق", "!f2", "طابق2"]:
            if is_vip:
                f2 = DATA["floor2"]
                await self.highrise.teleport(user.id, Position(f2["x"], f2["y"], f2["z"]))
            else:
                await self.highrise.chat(f"⛔ عذراً @{user.username}، الطابق الثاني للـ VIP والمشرفين فقط.")
            return

        if msg.lower() in ["تحت", "!f1", "طابق1"]:
            if is_vip:
                f1 = DATA["floor1"]
                await self.highrise.teleport(user.id, Position(f1["x"], f1["y"], f1["z"]))
            return

        # 4. أوامر الترحيب الخاصة بالثلاثة فقط (نايف، نيفي، هيام)
        if is_trio:
            if msg.startswith("رحب_خاص "):
                target = msg.split(" ")[1].replace("@", "")
                await self.highrise.chat(
                    f"<b><color=#FFD700>👑✨ تَرْحِيبٌ مَلَكِيٌّ خَاصٌّ بِالغَالِي @{target}.. صَدْرُ المَجْلِسِ وَالقِمَّة لَك 🖤⚡</color></b>"
                )
                return

            elif msg.startswith("رحب_حب "):
                target = msg.split(" ")[1].replace("@", "")
                await self.highrise.chat(
                    f"<b><color=#DC143C>❤️‍🔥🥀 يَا هَلَا بِنَبْضِ القَلْبِ وَأَغْلَى الحَبَايِب @{target}.. نَوَّرْتَ الدُّنْيَا وَالرُّوم كُلَّه ✨💋</color></b>"
                )
                return

        # 5. أوامر المنشئ فقط (@n_i_f)
        if is_creator:
            if msg.startswith("مشرف "):
                target = msg.split(" ")[1].replace("@", "").lower()
                if target not in DATA["mods"]:
                    DATA["mods"].append(target)
                    if target not in DATA["vips"]:
                        DATA["vips"].append(target)
                    save_data(DATA)
                await self.highrise.chat(f"🛡️ تم تعيين @{target} مشرفاً في البوت!")
                return

            elif msg.startswith("حذف_مشرف "):
                target = msg.split(" ")[1].replace("@", "").lower()
                if target in DATA["mods"] and target not in ROYAL_TRIO:
                    DATA["mods"].remove(target)
                    save_data(DATA)
                    await self.highrise.chat(f"❌ تم إزالة @{target} من الإشراف.")
                return

            elif msg.startswith("ترحيب_مخصص "):
                parts = msg.split(" ", 2)
                if len(parts) == 3:
                    target = parts[1].replace("@", "").lower()
                    DATA["custom_welcomes"][target] = parts[2]
                    save_data(DATA)
                    await self.highrise.chat(f"✅ تم حفظ ترحيب دائم لـ @{target}!")
