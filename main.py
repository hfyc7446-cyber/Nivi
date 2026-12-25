import json, os, asyncio
from highrise import BaseBot, User, Position
from highrise.models import SessionMetadata, Item

with open("config.json", "r", encoding="utf-8") as f:
    CONFIG = json.load(f)

CREATOR, OWNER, HAYAM = "n_i_f", "navy_03", "girl1_.x"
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
        "notifications": [],
        "floor2": {"x": 10.0, "y": 5.0, "z": 10.0},
        "floor1": {"x": 10.0, "y": 0.0, "z": 10.0}
    }

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

DATA = load_data()

EMOTES = {
    "1": ("dance-tiktok8", 10.9), "2": ("dance-tiktok2", 10.3), "3": ("dance-tiktok9", 11.8),
    "4": ("dance-tiktok10", 8.2), "5": ("dance-blackpink", 7.1), "6": ("dance-macarena", 12.2),
    "7": ("dance-russian", 10.2), "8": ("dance-shoppingcart", 4.3), "9": ("dance-weird", 21.5),
    "10": ("dance-pennywise", 1.2), "11": ("idle-loop-sitfloor", 22.3), "12": ("idle-dance-casual", 9.0),
    "13": ("idle-dance-tiktok4", 15.5), "14": ("idle-loop-annoyed", 17.0), "15": ("idle-loop-tapdance", 6.2),
    "16": ("idle-loop-sad", 6.0), "17": ("idle-loop-happy", 18.7), "18": ("idle-loop-shy", 16.4),
    "19": ("idle-loop-tired", 21.9), "20": ("idle-sleep", 22.6), "21": ("emote-pose7", 4.5),
    "22": ("emote-pose8", 4.8), "23": ("emote-pose1", 2.8), "24": ("emote-pose3", 5.1),
    "25": ("emote-pose5", 4.6), "26": ("emote-cute", 6.1), "27": ("emote-curtsy", 2.4),
    "28": ("emote-bow", 3.3), "29": ("emote-kiss", 3.0), "30": ("emote-wave", 2.9),
    "31": ("emote-happy", 3.4), "32": ("emote-shy", 4.4), "33": ("emote-superpose", 1.9),
    "34": ("emote-snowangel", 6.2), "35": ("emote-hot", 4.3), "36": ("emote-hello", 2.7),
    "37": ("emote-no", 2.7), "38": ("emote-yes", 2.5), "39": ("emote-laughing", 2.6),
    "40": ("emote-sad", 5.4), "41": ("emote-tired", 4.6), "42": ("emote-angry", 5.7),
    "43": ("emote-confused", 8.5), "44": ("emote-charging", 8.0), "45": ("emote-telekinesis", 10.4),
    "46": ("emote-float", 8.9), "47": ("emote-teleporting", 11.7), "48": ("emote-swordfight", 5.9),
    "49": ("emote-maniac", 4.9), "50": ("emote-energyball", 7.5)
}

FLAGS = {
    "🇸🇦": "السعودية 🇸🇦", "🇦🇪": "الإمارات 🇦🇪", "🇰🇼": "الكويت 🇰🇼", "🇶🇦": "قطر 🇶🇦",
    "🇧🇭": "البحرين 🇧🇭", "🇴🇲": "عُمان 🇴🇲", "🇾🇪": "اليمن 🇾🇪", "🇮🇶": "العراق 🇮🇶",
    "🇯🇴": "الأردن 🇯🇴", "🇵🇸": "فلسطين 🇵🇸", "🇱🇧": "لبنان 🇱🇧", "🇸🇾": "سوريا 🇸🇾",
    "🇪🇬": "مصر 🇪🇬", "🇸🇩": "السودان 🇸🇩", "🇱🇾": "ليبيا 🇱🇾", "🇹🇳": "تونس 🇹🇳",
    "🇩🇿": "الجزائر 🇩🇿", "🇲🇦": "المغرب 🇲🇦", "🇲🇷": "موريتانيا 🇲🇷", "🇹🇷": "تركيا 🇹🇷",
    "🇺🇸": "أمريكا 🇺🇸", "🇬🇧": "بريطانيا 🇬🇧", "🇫🇷": "فرنسا 🇫🇷", "🇩🇪": "ألمانيا 🇩🇪"
}

def clean_user(text: str) -> str:
    return text.strip().replace("@", "").strip().lower()

class Bot(BaseBot):
    def __init__(self):
        super().__init__()
        self.user_loops = {}
        self.bot_loop_task = None

    async def on_start(self, session_metadata: SessionMetadata) -> None:
        print(f"✅ {CONFIG['bot_username']} is online!")
        await self.highrise.chat("✨ Assistant is online! Type (اوامر) or !help 💙👑")

    async def notify_creator(self, text: str):
        DATA.setdefault("notifications", []).append(text)
        if len(DATA["notifications"]) > 20:
            DATA["notifications"] = DATA["notifications"][-20:]
        save_data(DATA)
        await self.highrise.chat(f"🔔 [إشعار @{CREATOR}]: {text}")

    async def loop_emote(self, emote_id: str, duration: float, user_id: str):
        try:
            while True:
                await self.highrise.send_emote(emote_id, user_id)
                await asyncio.sleep(duration)
        except Exception:
            pass

    async def on_user_join(self, user: User, position: Position) -> None:
        uname = user.username.lower()
        if uname == CREATOR:
            if uname in DATA["custom_welcomes"]:
                await self.highrise.chat(f"👑✨ {DATA['custom_welcomes'][uname]} (@{user.username}) ⚡")
            else:
                await self.highrise.chat("<b><color=#FFD700>🦅⚡ أَفْسِحُوا الطَّرِيق.. حَضَرَ مَالِكُ القِمَّة وَمُنْشِئُ البُوت (@n_i_f) نَوَّرْتَ الرُّوم 👑🖤</color></b>")
            return
        if uname == OWNER:
            await self.highrise.chat("<b><color=#00BFFF>👑✨ Make way! The Queen & Room Owner @Navy_03 has arrived 💙🌸</color></b>")
            try:
                out = (await self.highrise.get_user_outfit(user.id)).outfit
                cur = (await self.highrise.get_my_outfit()).outfit
                valid = list(cur)
                for item in out:
                    test = [i for i in valid if i.type != item.type] + [item]
                    try:
                        await self.highrise.set_outfit(outfit=test)
                        valid = test
                    except Exception:
                        pass
            except Exception:
                pass
            return
        if uname == HAYAM:
            await self.highrise.chat("<b><color=#DC143C>🥀👑 وَصَلَتِ السُّلْطَانَة وَالغَالِيَة هُيَام (@girl1_.x).. تَزَيَّنَ الرُّوم بِحُضُورِكِ ✨🖤</color></b>")
            return
        if uname in DATA["custom_welcomes"]:
            await self.highrise.chat(f"✨ {DATA['custom_welcomes'][uname]} (@{user.username}) 👑")
            return
        country_text = ""
        try:
            bio = (await self.highrise.get_user_info(user.id)).bio or ""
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

    async def on_moderate(self, moderator_id: str, target_user_id: str, moderation_type: str, duration: int | None) -> None:
        if moderation_type in ["kick", "ban"]:
            await self.notify_creator(f"تم طرد/حظر مستخدم (ID: {target_user_id}) بواسطة المشرف (ID: {moderator_id}) 🚫")

    async def on_chat(self, user: User, message: str) -> None:
        msg = " ".join(message.strip().split())
        parts = msg.split(" ")
        cmd = parts[0].lower()
        uname = user.username.lower()

        is_creator = (uname == CREATOR)
        is_trio = (uname in ROYAL_TRIO)
        is_mod = (uname in DATA["mods"]) or is_trio
        is_vip = (uname in DATA["vips"]) or is_mod

        if msg in EMOTES:
            if user.id in self.user_loops:
                self.user_loops[user.id].cancel()
            eid, dur = EMOTES[msg]
            self.user_loops[user.id] = asyncio.create_task(self.loop_emote(eid, dur, user.id))
            return

        if cmd in ["0", "وقف", "stop"]:
            if user.id in self.user_loops:
                self.user_loops[user.id].cancel()
                del self.user_loops[user.id]
            return

        if cmd in ["!help", "help", "اوامر", "الأوامر"]:
            await self.highrise.chat("📌 1-50: رقص | 0: وقف | فوق/تحت: طابق2 | رحب / رحب_خاص / رحب_حب | روح / جيب / كتم / طرد / انسخ / لبس_بنت")
            return

        if msg in ["بوت", "هلا بوت", "يا بوت"]:
            if is_creator:
                await self.highrise.chat(f"👑 لبيك يا منشئي وتاج راسي @{user.username}، تحت أمرك! ⚡")
            elif is_trio:
                await self.highrise.chat(f"✨ هلا والله بالملوك @{user.username}، آمروني! 💙")
            else:
                await self.highrise.chat(f"هلا @{user.username}، اكتب (اوامر) لعرض القائمة ✨")
            return

        if cmd in ["فوق", "!f2", "طابق2"]:
            if is_vip:
                f2 = DATA["floor2"]
                await self.highrise.teleport(user.id, Position(f2["x"], f2["y"], f2["z"]))
            else:
                await self.highrise.chat(f"⛔ عذراً @{user.username}، الطابق الثاني للـ VIP والمشرفين فقط.")
            return

        if cmd in ["تحت", "!f1", "طابق1"] and is_vip:
            f1 = DATA["floor1"]
            await self.highrise.teleport(user.id, Position(f1["x"], f1["y"], f1["z"]))
            return

        if is_trio and len(parts) >= 2:
            t_raw = parts[1].replace("@", "")
            if cmd == "رحب_خاص":
                await self.highrise.chat(f"<b><color=#FFD700>👑✨ تَرْحِيبٌ مَلَكِيٌّ خَاصٌّ بِالغَالِي @{t_raw}.. صَدْرُ المَجْلِسِ وَالقِمَّة لَك 🖤⚡</color></b>")
                return
            if cmd == "رحب_حب":
                await self.highrise.chat(f"<b><color=#DC143C>❤️‍🔥🥀 يَا هَلَا بِنَبْضِ القَلْبِ وَأَغْلَى الحَبَايِب @{t_raw}.. نَوَّرْتَ الدُّنْيَا وَالرُّوم كُلَّه ✨💋</color></b>")
                return

        if is_creator:
            if cmd == "اشعارات":
                notes = DATA.get("notifications", [])
                if not notes:
                    await self.highrise.chat("📭 لا توجد إشعارات مسجلة حالياً.")
                else:
                    last_three = " | ".join(notes[-3:])
                    await self.highrise.chat(f"📋 آخر الإشعارات: {last_three}")
                return
            if cmd == "مشرف" and len(parts) >= 2:
                t = clean_user(parts[1])
                if t not in DATA["mods"]:
                    DATA["mods"].append(t)
                if t not in DATA["vips"]:
                    DATA["vips"].append(t)
                save_data(DATA)
                await self.highrise.chat(f"🛡️ تم تعيين @{t} مشرفاً!")
                return
