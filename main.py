import json, os, asyncio
from highrise import BaseBot, User, Position
from highrise.models import SessionMetadata

with open("config.json", "r", encoding="utf-8") as f:
    CONFIG = json.load(f)

CREATOR, OWNER, HAYAM = "n_i_f", "navy_03", "girl1_.x"
ROYAL_TRIO = [CREATOR, OWNER, HAYAM]
DATA_FILE = "data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"mods": [CREATOR, OWNER], "vips": [CREATOR, OWNER, HAYAM], "custom_welcomes": {}, "notifications": [], "floor2": {"x": 10.0, "y": 5.0, "z": 10.0}, "floor1": {"x": 10.0, "y": 0.0, "z": 10.0}}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

DATA = load_data()

EMOTES = {
    "1": ("dance-tiktok8", 10.9), "2": ("dance-tiktok2", 10.3), "3": ("dance-tiktok9", 11.8), "4": ("dance-tiktok10", 8.2), "5": ("dance-blackpink", 7.1),
    "6": ("dance-macarena", 12.2), "7": ("dance-russian", 10.2), "8": ("dance-shoppingcart", 4.3), "9": ("dance-weird", 21.5), "10": ("dance-pennywise", 1.2),
    "11": ("idle-loop-sitfloor", 22.3), "12": ("idle-dance-casual", 9.0), "13": ("idle-dance-tiktok4", 15.5), "14": ("idle-loop-annoyed", 17.0), "15": ("idle-loop-tapdance", 6.2),
    "16": ("idle-loop-sad", 6.0), "17": ("idle-loop-happy", 18.7), "18": ("idle-loop-shy", 16.4), "19": ("idle-loop-tired", 21.9), "20": ("idle-sleep", 22.6),
    "21": ("emote-pose7", 4.5), "22": ("emote-pose8", 4.8), "23": ("emote-pose1", 2.8), "24": ("emote-pose3", 5.1), "25": ("emote-pose5", 4.6),
    "26": ("emote-cute", 6.1), "27": ("emote-curtsy", 2.4), "28": ("emote-bow", 3.3), "29": ("emote-kiss", 3.0), "30": ("emote-wave", 2.9),
    "31": ("emote-happy", 3.4), "32": ("emote-shy", 4.4), "33": ("emote-superpose", 1.9), "34": ("emote-snowangel", 6.2), "35": ("emote-hot", 4.3),
    "36": ("emote-hello", 2.7), "37": ("emote-no", 2.7), "38": ("emote-yes", 2.5), "39": ("emote-laughing", 2.6), "40": ("emote-sad", 5.4),
    "41": ("emote-tired", 4.6), "42": ("emote-angry", 5.7), "43": ("emote-confused", 8.5), "44": ("emote-charging", 8.0), "45": ("emote-telekinesis", 10.4),
    "46": ("emote-float", 8.9), "47": ("emote-teleporting", 11.7), "48": ("emote-swordfight", 5.9), "49": ("emote-maniac", 4.9), "50": ("emote-energyball", 7.5)
}

def clean_user(t: str) -> str:
    return t.strip().replace("@", "").strip().lower()

class Bot(BaseBot):
    def __init__(self):
        super().__init__()
        self.user_loops, self.bot_loop_task = {}, None

    async def on_start(self, session_metadata: SessionMetadata) -> None:
        print(f"✅ {CONFIG['bot_username']} is online!")
        await self.highrise.chat("✨ Assistant is online! Type (اوامر) or !help 💙👑")

    async def notify(self, text: str):
        DATA.setdefault("notifications", []).append(text)
        DATA["notifications"] = DATA["notifications"][-20:]
        save_data(DATA)
        await self.highrise.chat(f"🔔 [إشعار @{CREATOR}]: {text}")

    async def loop_emote(self, eid: str, dur: float, uid: str):
        try:
            while True:
                await self.highrise.send_emote(eid, uid)
                await asyncio.sleep(dur)
        except Exception:
            pass

async def on_user_join(self, user: User, position: Position) -> None:
        u = user.username.lower()
        user_bio = ""
        try:
            user_info = await self.webapi.get_user(user.id)
            if user_info and user_info.user:
                user_bio = getattr(user_info.user, "bio", "") or ""
        except Exception:
            pass

        COUNTRY_PRAISES = {
            "🇸🇦": f"يا هلا ومليون غلا بأهل المملكة العربية السعودية 🇸🇦 دار العز والكرم والهيبة، نورتوا المكان بحضوركم يا @{user.username}! 👑✨",
            "🇴🇲": f"حيّ الله أهل سلطنة عُمان 🇴🇲 أهل الطيب والأصالة والتاريخ العريق، زاد نور الغرفة بطلتك يا @{user.username}! 🌹✨",
            "🇾🇪": f"يا مرحبا ترحيبة المطر بأهل اليمن السعيد 🇾🇪 أصل العرب ومنبع الكرم والشهامة، نورتنا يا @{user.username}! ⚔️✨",
            "🇰🇼": f"هلا وغلا بأهل الكويت 🇰🇼 دار الصباح وأهل الذوق والرقي، تشرفنا بحضورك يا @{user.username}! 💙✨",
            "🇦🇪": f"مرحبا الساع بأهل الإمارات 🇦🇪 دار زايد وأهل الفخر والإنجاز، نورت الغرفة يا @{user.username}! 🦅✨",
            "🇧🇭": f"يا هلا ومسهلا بأهل البحرين 🇧🇭 دار الطيب والمحبة، أسعدنا حضورك يا @{user.username}! ❤️✨",
            "🇶🇦": f"حيّ الله أهل قطر 🇶🇦 أهل العز والمجد والكرم، نورت غرفتنا يا @{user.username}! 🤎✨",
            "🇪🇬": f"أهلاً وسهلاً بأهل مصر أم الدنيا 🇪🇬 أهل خفة الدم والتاريخ العظيم، نورتنا يا @{user.username}! 🇪🇬✨",
            "🇮🇶": f"يا هلا بأهل العراق 🇮🇶 أهل الغيرة والكرم والشهامة، نورت المكان يا @{user.username}! 🌴✨",
            "🇯🇴": f"حيّ الله أهل الأردن 🇯🇴 أهل النشامى والنخوة، تشرفنا بوجودك يا @{user.username}! 🇯🇴✨",
            "🇵🇸": f"أهلاً وسهلاً بأهل فلسطين 🇵🇸 أهل العزة والصمود، نورت الغرفة بحضورك يا @{user.username}! 🫒✨",
            "🇱🇧": f"يا هلا بأهل لبنان 🇱🇧 أهل الذوق والجمال، نورتنا يا @{user.username}! 🌲✨",
            "🇸🇾": f"أهلاً وسهلاً بأهل سوريا 🇸🇾 أهل الكرم والأصالة، زاد نور المكان بوجودك يا @{user.username}! 🌸✨",
            "🇲🇦": f"مرحباً بأهل المغرب 🇲🇦 أهل الجود والتاريخ العريق، نورت الغرفة يا @{user.username}! ⭐✨",
            "🇩🇿": f"أهلاً بأهل الجزائر 🇩🇿 بلد المليون شهيد وأهل النخوة، نورتنا يا @{user.username}! 💚✨",
            "🇹🇳": f"يا هلا بأهل تونس الخضراء 🇹🇳 أهل الطيب والرقي، تشرفنا بحضورك يا @{user.username}! ❤️✨",
            "🇸🇩": f"حيّ الله أهل السودان 🇸🇩 أهل الكرم وطيبة القلب، نورت الغرفة يا @{user.username}! ✨",
        }

        if u == CREATOR:
            m = f"👑✨ {DATA['custom_welcomes'][u]} (@{user.username}) ⚡" if u in DATA["custom_welcomes"] else "<b><color=#FFD700>🦅⚡ أَفْسِحُوا الطَّرِيق.. حَضَرَ مَالِكُ القِمَّة وَمُنْشِئُ البُوت (@n_i_f) نَوَّرْتَ الرُّوم 👑🖤</color></b>"
            await self.highrise.chat(m)
        elif u == OWNER:
            await self.highrise.chat("<b><color=#00BFFF>👑✨ Make way! The Queen & Room Owner @Navy_03 has arrived 💙🌸</color></b>")
            try:
                out = (await self.highrise.get_user_outfit(user.id)).outfit
                cur = list((await self.highrise.get_my_outfit()).outfit)
                for item in out:
                    test = [i for i in cur if i.type != item.type] + [item]
                    try:
                        await self.highrise.set_outfit(outfit=test)
                        cur = test
                    except Exception:
                        pass
            except Exception:
                pass
        elif u == HAYAM:
            await self.highrise.chat("<b><color=#DC143C>🥀👑 وَصَلَتِ السُّلْطَانَة وَالغَالِيَة هُيَام (@girl1_.x).. تَزَيَّنَ الرُّوم بِحُضُورِكِ ✨🖤</color></b>")
        elif u in DATA["custom_welcomes"]:
            await self.highrise.chat(f"✨ {DATA['custom_welcomes'][u]} (@{user.username}) 👑")
        else:
            await self.highrise.chat(f"Welcome @{user.username} to @Navy_03's Room! ✨ منورين 💙")

        full_text = f"{user.username} {user_bio}"
        for flag, praise in COUNTRY_PRAISES.items():
            if flag in full_text:
                await self.highrise.chat(praise)
                break
    async def on_user_join(self, user: User, position: Position) -> None:
        u = user.username.lower()
        user_bio = ""
        try:
            user_info = await self.webapi.get_user(user.id)
            if user_info and user_info.user:
                user_bio = getattr(user_info.user, "bio", "") or ""
        except Exception:
            pass

        COUNTRY_PRAISES = {
            "🇸🇦": f"يا هلا ومليون غلا بأهل المملكة العربية السعودية 🇸🇦 دار العز والكرم والهيبة، نورتوا المكان بحضوركم يا @{user.username}! 👑✨",
            "🇴🇲": f"حيّ الله أهل سلطنة عُمان 🇴🇲 أهل الطيب والأصالة والتاريخ العريق، زاد نور الغرفة بطلتك يا @{user.username}! 🌹✨",
            "🇾🇪": f"يا مرحبا ترحيبة المطر بأهل اليمن السعيد 🇾🇪 أصل العرب ومنبع الكرم والشهامة، نورتنا يا @{user.username}! ⚔️✨",
            "🇰🇼": f"هلا وغلا بأهل الكويت 🇰🇼 دار الصباح وأهل الذوق والرقي، تشرفنا بحضورك يا @{user.username}! 💙✨",
            "🇦🇪": f"مرحبا الساع بأهل الإمارات 🇦🇪 دار زايد وأهل الفخر والإنجاز، نورت الغرفة يا @{user.username}! 🦅✨",
            "🇧🇭": f"يا هلا ومسهلا بأهل البحرين 🇧🇭 دار الطيب والمحبة، أسعدنا حضورك يا @{user.username}! ❤️✨",
            "🇶🇦": f"حيّ الله أهل قطر 🇶🇦 أهل العز والمجد والكرم، نورت غرفتنا يا @{user.username}! 🤎✨",
            "🇪🇬": f"أهلاً وسهلاً بأهل مصر أم الدنيا 🇪🇬 أهل خفة الدم والتاريخ العظيم، نورتنا يا @{user.username}! 🇪🇬✨",
            "🇮🇶": f"يا هلا بأهل العراق 🇮🇶 أهل الغيرة والكرم والشهامة، نورت المكان يا @{user.username}! 🌴✨",
            "🇯🇴": f"حيّ الله أهل الأردن 🇯🇴 أهل النشامى والنخوة، تشرفنا بوجودك يا @{user.username}! 🇯🇴✨",
            "🇵🇸": f"أهلاً وسهلاً بأهل فلسطين 🇵🇸 أهل العزة والصمود، نورت الغرفة بحضورك يا @{user.username}! 🫒✨",
            "🇱🇧": f"يا هلا بأهل لبنان 🇱🇧 أهل الذوق والجمال، نورتنا يا @{user.username}! 🌲✨",
            "🇸🇾": f"أهلاً وسهلاً بأهل سوريا 🇸🇾 أهل الكرم والأصالة، زاد نور المكان بوجودك يا @{user.username}! 🌸✨",
            "🇲🇦": f"مرحباً بأهل المغرب 🇲🇦 أهل الجود والتاريخ العريق، نورت الغرفة يا @{user.username}! ⭐✨",
            "🇩🇿": f"أهلاً بأهل الجزائر 🇩🇿 بلد المليون شهيد وأهل النخوة، نورتنا يا @{user.username}! 💚✨",
            "🇹🇳": f"يا هلا بأهل تونس الخضراء 🇹🇳 أهل الطيب والرقي، تشرفنا بحضورك يا @{user.username}! ❤️✨",
            "🇸🇩": f"حيّ الله أهل السودان 🇸🇩 أهل الكرم وطيبة القلب، نورت الغرفة يا @{user.username}! ✨",
        }

        if u == CREATOR:
            m = f"👑✨ {DATA['custom_welcomes'][u]} (@{user.username}) ⚡" if u in DATA["custom_welcomes"] else "<b><color=#FFD700>🦅⚡ أَفْسِحُوا الطَّرِيق.. حَضَرَ مَالِكُ القِمَّة وَمُنْشِئُ البُوت (@n_i_f) نَوَّرْتَ الرُّوم 👑🖤</color></b>"
            await self.highrise.chat(m)
        elif u == OWNER:
            await self.highrise.chat("<b><color=#00BFFF>👑✨ Make way! The Queen & Room Owner @Navy_03 has arrived 💙🌸</color></b>")
            try:
                out = (await self.highrise.get_user_outfit(user.id)).outfit
                cur = list((await self.highrise.get_my_outfit()).outfit)
                for item in out:
                    test = [i for i in cur if i.type != item.type] + [item]
                    try:
                        await self.highrise.set_outfit(outfit=test)
                        cur = test
                    except Exception:
                        pass
            except Exception:
                pass
        elif u == HAYAM:
            await self.highrise.chat("<b><color=#DC143C>🥀👑 وَصَلَتِ السُّلْطَانَة وَالغَالِيَة هُيَام (@girl1_.x).. تَزَيَّنَ الرُّوم بِحُضُورِكِ ✨🖤</color></b>")
        elif u in DATA["custom_welcomes"]:
            await self.highrise.chat(f"✨ {DATA['custom_welcomes'][u]} (@{user.username}) 👑")
        else:
            await self.highrise.chat(f"Welcome @{user.username} to @Navy_03's Room! ✨ منورين 💙")

        full_text = f"{user.username} {user_bio}"
        for flag, praise in COUNTRY_PRAISES.items():
            if flag in full_text:
                await self.highrise.chat(praise)
                break
    async def on_user_leave(self, user: User) -> None:
        if user.id in self.user_loops:
            self.user_loops[user.id].cancel()
            del self.user_loops[user.id]

    async def on_moderate(self, moderator_id: str, target_user_id: str, moderation_type: str, duration: int | None) -> None:
        if moderation_type in ["kick", "ban"]:
            await self.notify(f"تم طرد/حظر ({target_user_id}) بواسطة ({moderator_id}) 🚫")

    async def on_chat(self, user: User, message: str) -> None:
        msg = " ".join(message.strip().split())
        parts = msg.split(" ")
        cmd, uname = parts[0].lower(), user.username.lower()
        is_c, is_t = (uname == CREATOR), (uname in ROYAL_TRIO)
        is_m = (uname in DATA["mods"]) or is_t
        is_v = (uname in DATA["vips"]) or is_m

        if msg in EMOTES:
            if user.id in self.user_loops:
                self.user_loops[user.id].cancel()
            eid, dur = EMOTES[msg]
            self.user_loops[user.id] = asyncio.create_task(self.loop_emote(eid, dur, user.id))
            return

        if cmd in ["0", "وقف", "stop", "صحى", "اصحى"]:
            if user.id in self.user_loops:
                self.user_loops[user.id].cancel()
                del self.user_loops[user.id]
            return

        if cmd in ["!help", "help", "اوامر", "الأوامر"]:
            await self.highrise.chat("📌 1-100: رقص | 0: وقف | فوق/سرير/avip/تحت | رحب_خاص/رحب_حب | طرد/كتم/جيب/روح | بوسة/حضن/كف/مرجح")
            return

        if msg in ["بوت", "هلا بوت", "يا بوت"]:
            await self.highrise.chat(f"👑 لبيك يا منشئي وتاج راسي @{user.username}، تحت أمرك! ⚡" if is_c else f"✨ هلا والله @{user.username}، آمروني! 💙")
            return

        if cmd in ["فوق", "!f2", "طابق2"]:
            if is_v:
                f2 = DATA["floor2"]
                await self.highrise.teleport(user.id, Position(f2["x"], f2["y"], f2["z"]))
            else:
                await self.highrise.chat(f"⛔ عذراً @{user.username}، الطابق الثاني للـ VIP والمشرفين فقط.")
            return

        if cmd in ["تحت", "!f1", "طابق1"] and is_v:
            f1 = DATA["floor1"]
            await self.highrise.teleport(user.id, Position(f1["x"], f1["y"], f1["z"]))
            return

        if is_t and len(parts) >= 2:
            tr = parts[1].replace("@", "")
            if cmd == "رحب_خاص":
                await self.highrise.chat(f"<b><color=#FFD700>👑✨ تَرْحِيبٌ مَلَكِيٌّ خَاصٌّ بِالغَالِي @{tr}.. صَدْرُ المَجْلِسِ وَالقِمَّة لَك 🖤⚡</color></b>")
                return
            if cmd == "رحب_حب":
                await self.highrise.chat(f"<b><color=#DC143C>❤️‍🔥🥀 يَا هَلَا بِنَبْضِ القَلْبِ وَأَغْلَى الحَبَايِب @{tr}.. نَوَّرْتَ الدُّنْيَا وَالرُّوم كُلَّه ✨💋</color></b>")
                return

        if is_c:
            if cmd == "اشعارات":
                n = DATA.get("notifications", [])
                await self.highrise.chat("📋 " + (" | ".join(n[-3:]) if n else "لا توجد إشعارات حالياً."))
                return
            if cmd == "مشرف" and len(parts) >= 2:
                t = clean_user(parts[1])
                if t not in DATA["mods"]: DATA["mods"].append(t)
                if t not in DATA["vips"]: DATA["vips"].append(t)
                save_data(DATA)
                await self.highrise.chat(f"🛡️ تم تعيين @{t} مشرفاً!")
                return
            if cmd == "حذف_مشرف" and len(parts) >= 2:
                t = clean_user(parts[1])
                if t in DATA["mods"] and t not in ROYAL_TRIO:
                    DATA["mods"].remove(t)
                    save_data(DATA)
                    await self.highrise.chat(f"❌ تم إزالة @{t} من الإشراف.")
                return
            if cmd == "ترحيب_مخصص" and len(parts) >= 3:
                t = clean_user(parts[1])
                DATA["custom_welcomes"][t] = " ".join(parts[2:])
                save_data(DATA)
                await self.highrise.chat(f"✅ تم حفظ ترحيب دائم لـ @{t}!")
                return
            if cmd == "تعال":
                ru = (await self.highrise.get_room_users()).content
                pos = next((p for u, p in ru if u.id == user.id), None)
                bid = next((u.id for u, _ in ru if u.username.lower() == CONFIG["bot_username"].lower()), None)
                if pos:
                    target = Position(pos.x + 1.0, pos.y, pos.z, pos.facing)
                    try: await self.highrise.walk_to(target)
                    except Exception: pass
                    if bid:
                        try: await self.highrise.teleport(bid, target)
                        except Exception: pass
                    await self.highrise.chat("⚡ جيتك يا تاج راسي!")
                return
            if cmd == "ارقص" and len(parts) >= 2 and parts[1] in EMOTES:
                ru = (await self.highrise.get_room_users()).content
                bid = next((u.id for u, _ in ru if u.username.lower() == CONFIG["bot_username"].lower()), None)
                if bid:
                    if self.bot_loop_task: self.bot_loop_task.cancel()
                    eid, dur = EMOTES[parts[1]]
                    self.bot_loop_task = asyncio.create_task(self.loop_emote(eid, dur, bid))
                return
            if cmd == "وقف_بوت" and self.bot_loop_task:
                self.bot_loop_task.cancel()
                self.bot_loop_task = None
                return

        if is_m:
            ru = (await self.highrise.get_room_users()).content
            if cmd == "تثبيت_فوق":
                pos = next((p for u, p in ru if u.id == user.id), None)
                if pos:
                    DATA["floor2"] = {"x": pos.x, "y": pos.y, "z": pos.z}
                    save_data(DATA)
                    await self.highrise.chat("📍 تم حفظ الطابق الثاني!")
                return
            if cmd == "تثبيت_تحت":
                pos = next((p for u, p in ru if u.id == user.id), None)
                if pos:
                    DATA["floor1"] = {"x": pos.x, "y": pos.y, "z": pos.z}
                    save_data(DATA)
                    await self.highrise.chat("📍 تم حفظ الطابق الأول!")
                return
            if len(parts) >= 2:
                t, tr = clean_user(parts[1]), parts[1].replace("@", "")
                if cmd == "vip":
                    if t not in DATA["vips"]:
                        DATA["vips"].append(t)
                        save_data(DATA)
                    await self.highrise.chat(f"💎 تم منح @{t} رتبة VIP!")
                    return
                if cmd == "حذف_vip":
                    if t in DATA["vips"] and t not in ROYAL_TRIO:
                        DATA["vips"].remove(t)
                        save_data(DATA)
                        await self.highrise.chat(f"🗑️ تم سحب VIP من @{t}.")
                    return
                if cmd == "رحب":
                    await self.highrise.chat(f"<b><color=#00BFFF>✨ أَهْلاً وَسَهْلاً بِالغَالِي @{tr}، نَوَّرْتَ الرُّوم مَلَايِين 👑💙</color></b>")
                    return
                if cmd == "روح":
                    for u, p in ru:
                        if t in u.username.lower():
                            await self.highrise.teleport(user.id, p)
                            return
                if cmd == "جيب":
                    mp = next((p for u, p in ru if u.id == user.id), None)
                    if mp:
                        for u, _ in ru:
                            if t in u.username.lower():
                                await self.highrise.teleport(u.id, mp)
                                return
                if cmd == "كتم":
                    for u, _ in ru:
                        if t in u.username.lower() and u.username.lower() not in ROYAL_TRIO:
                            try:
                                await self.highrise.moderate_room(u.id, "mute", 600)
                                await self.highrise.chat(f"🔇 تم كتم @{u.username} 10 دقائق.")
                                await self.notify(f"@{user.username} كتم @{u.username}")
                            except Exception as e:
                                await self.highrise.chat(f"❌ تعذر الكتم: {e}")
                            return
                if cmd == "طرد":
                    for u, _ in ru:
                        if t in u.username.lower() and u.username.lower() not in ROYAL_TRIO:
                            try:
                                await self.highrise.moderate_room(u.id, "kick")
                                await self.highrise.chat(f"🚫 تم طرد @{u.username}.")
                                await self.notify(f"@{user.username} طرد @{u.username}")
                            except Exception as e:
                                await self.highrise.chat(f"❌ تعذر الطرد: {e}")
                            return

        if is_v and len(parts) >= 2:
            t = clean_user(parts[1])
            ru = (await self.highrise.get_room_users()).content
            if cmd == "مرجح":
                for u, _ in ru:
                    if t in u.username.lower() and u.username.lower() not in ROYAL_TRIO:
                        await self.highrise.send_emote("emote-float", u.id)
                        await self.highrise.chat(f"🎡 @{u.username} يتم مرجحته في الهواء بواسطة @{user.username}! 😂")
                        return
            if cmd in ["كف", "طيح"]:
                for u, _ in ru:
                    if t in u.username.lower() and u.username.lower() not in ROYAL_TRIO:
                        if u.id in self.user_loops:
                            self.user_loops[u.id].cancel()
                        await self.highrise.send_emote("emote-fail2", u.id)
                        await self.highrise.chat(f"💥👋 طراااخ! @{user.username} عطى @{u.username} كف طيّحه بالأرض! 🤣")
                        return

        if is_m and cmd in ["لبس", "لبس_بنت"]:
            try:
                inv = (await self.highrise.get_inventory()).items
                cur = list((await self.highrise.get_my_outfit()).outfit)
                by_cat = {}
                for it in inv:
                    cat = it.id.split("-")[0]
                    if cat in ["hair_front", "hair_back", "shirt", "pants", "shoes", "dress", "skirt", "eye", "mouth"]:
                        by_cat[cat] = it
                new_out = [i for i in cur if i.id.split("-")[0] not in by_cat] + list(by_cat.values())
                await self.highrise.set_outfit(outfit=new_out)
                await self.highrise.chat(f"👗✨ تم تغيير لبس البوت ({len(by_cat)} قطع) بنجاح!")
            except Exception as e:
                await self.highrise.chat(f"❌ تعذر تغيير اللبس: {e}")
            return

        if is_m and cmd == "تثبيت_سطح":
            ru = (await self.highrise.get_room_users()).content
            pos = next((p for u, p in ru if u.id == user.id), None)
            if pos:
                DATA["roof"] = {"x": pos.x, "y": pos.y, "z": pos.z}
                save_data(DATA)
                await self.highrise.chat("📍 تم حفظ زاوية السطح (avip) بنجاح!")
            return

        if is_m and cmd == "تثبيت_سرير":
            ru = (await self.highrise.get_room_users()).content
            pos = next((p for u, p in ru if u.id == user.id), None)
            if pos:
                DATA["floor2"] = {"x": pos.x, "y": pos.y, "z": pos.z}
                save_data(DATA)
                await self.highrise.chat("🛏️ تم حفظ زاوية السرير (فوق / سرير) بنجاح!")
            return

        if cmd in ["avip", "سطح", "السطح"]:
            if is_v:
                rf = DATA.get("roof", DATA["floor2"])
                await self.highrise.teleport(user.id, Position(rf["x"], rf["y"], rf["z"]))
            else:
                await self.highrise.chat(f"⛔ عذراً @{user.username}، السطح للـ VIP والمشرفين فقط.")
            return

        if cmd in ["سرير", "السرير", "bed"]:
            if is_v:
                f2 = DATA["floor2"]
                await self.highrise.teleport(user.id, Position(f2["x"], f2["y"], f2["z"]))
            else:
                await self.highrise.chat(f"⛔ عذراً @{user.username}، هذا المكان للـ VIP والمشرفين فقط.")
            return

        if cmd in ["حديقة", "الحديقة"] and is_v:
            f1 = DATA["floor1"]
            await self.highrise.teleport(user.id, Position(f1["x"], f1["y"], f1["z"]))
            return

        if is_v and cmd in ["جوست", "ghost", "اختفاء"]:
            await self.highrise.teleport(user.id, Position(99.0, -10.0, 99.0))
            await self.highrise.send_whisper(user.id, "👻 وضع الشبح مفعّل.. اكتب (رجوع) أو (تحت) للعودة.")
            return

        if is_v and cmd in ["رجوع", "back", "عودة"]:
            f1 = DATA["floor1"]
            await self.highrise.teleport(user.id, Position(f1["x"], f1["y"], f1["z"]))
            return

        GIRLS_AND_REAL = {
            "51": ("dance-breakdance", 17.6), "52": ("dance-floss", 21.3), "53": ("dance-fresh", 15.2),
            "54": ("dance-aerobics", 8.7), "55": ("dance-duckwalk", 11.7), "56": ("dance-handsup", 22.2),
            "57": ("dance-jinglebell", 11.0), "58": ("dance-kawai", 10.2), "59": ("dance-martial-artist", 13.2),
            "60": ("dance-orangejustice", 6.4), "61": ("dance-pinguin", 11.5), "62": ("dance-robotic", 17.8),
            "63": ("dance-smoothwalk", 6.6), "64": ("dance-spiritual", 15.7), "65": ("dance-tiktok11", 11.0),
            "66": ("dance-voguehands", 9.1), "67": ("dance-wrong", 12.4), "68": ("emote-celebrate", 3.4),
            "69": ("emote-dab", 2.7), "70": ("emote-hearteyes", 4.0), "71": ("dance-zombie", 12.9),
            "72": ("emote-bunnyhop", 12.3), "73": ("emote-chillin", 10.6), "74": ("emote-cold", 3.6),
            "75": ("emote-crying", 7.7), "76": ("emote-cutey", 3.2), "77": ("emote-embarrassed", 7.4),
            "78": ("emote-enthused", 15.9), "79": ("emote-fashionista", 5.6), "80": ("emote-flex", 2.0),
            "81": ("emote-gagging", 5.5), "82": ("emote-ghost-idle", 19.5), "83": ("emote-gordonshuffle", 8.0),
            "84": ("emote-gravity", 8.9), "85": ("emote-headball", 10.0), "86": ("emote-heartfingers", 4.0),
            "87": ("emote-heartshape", 6.2), "88": ("emote-hero", 21.8), "89": ("emote-hyped", 7.4),
            "90": ("emote-juggling", 3.0), "91": ("emote-jumpb", 3.5), "92": ("emote-kicking", 4.8),
            "93": ("emote-kneel", 5.4), "94": ("emote-levelup", 6.0), "95": ("emote-lust", 4.6),
            "96": ("emote-catwalk", 6.5), "97": ("emote-nervous", 21.7), "98": ("emote-peace", 5.7),
            "99": ("emote-propose", 4.2), "100": ("emote-punkguitar", 9.3),
            "نوم": ("idle-sleep", 22.6), "نام": ("idle-sleep", 22.6), "نايم": ("idle-sleep", 22.6), "نايمة": ("idle-sleep", 22.6),
            "ينسدح": ("idle-sleep", 22.6), "انسدح": ("idle-sleep", 22.6), "نوم_سرير": ("idle-sleep", 22.6), "غفوة": ("idle-sleep", 22.6),
            "مودل": ("emote-catwalk", 6.5), "مشية_مودل": ("emote-catwalk", 6.5), "عارضة": ("emote-catwalk", 6.5), "كات_ووك": ("emote-catwalk", 6.5),
            "فاشن": ("emote-fashionista", 5.6), "كشخة": ("emote-fashionista", 5.6), "مكياج": ("emote-fashionista", 5.6), "كعب": ("emote-fashionista", 5.6),
            "كيوت": ("emote-cute", 6.1), "دلع": ("emote-cutey", 3.2), "دلوعة": ("emote-cutey", 3.2), "براءة": ("emote-cutey", 3.2),
            "انمي": ("dance-kawai", 10.2), "كاواي": ("dance-kawai", 10.2), "قطوة": ("dance-kawai", 10.2),
            "ارنوب": ("emote-bunnyhop", 12.3), "أرنوب": ("emote-bunnyhop", 12.3), "نط": ("emote-bunnyhop", 12.3),
            "فراشة": ("emote-float", 8.9), "يوجا": ("emote-float", 8.9), "تأمل": ("emote-float", 8.9), "طيران": ("emote-float", 8.9),
            "أميرة": ("emote-curtsy", 2.4), "ملكة": ("emote-curtsy", 2.4), "سلام_ملكي": ("emote-curtsy", 2.4), "انحناء": ("emote-curtsy", 2.4),
            "قلوب": ("emote-heartshape", 6.2), "قلب": ("emote-heartfingers", 4.0), "عيون_قلوب": ("emote-hearteyes", 4.0), "حب": ("emote-heartshape", 6.2),
            "سيلفي": ("emote-pose7", 4.5), "تصوير": ("emote-pose7", 4.5), "بوز1": ("emote-pose7", 4.5),
            "قمر": ("emote-pose8", 4.8), "نجمة": ("emote-pose8", 4.8), "بوز2": ("emote-pose8", 4.8), "بوز3": ("emote-pose5", 4.6),
            "رقص_بنات": ("dance-blackpink", 7.1), "رقص_ناعم": ("dance-tiktok9", 11.8), "رقص_كيوت": ("dance-tiktok2", 10.3), "تيك_توك": ("dance-tiktok8", 10.9),
            "غمزة": ("emote-kiss", 3.0), "بوسة_هوا": ("emote-kiss", 3.0),
            "ريست": ("idle-loop-sitfloor", 22.3), "استراحة": ("idle-loop-sitfloor", 22.3), "جلسة": ("idle-loop-sitfloor", 22.3), "اجلس": ("idle-loop-sitfloor", 22.3),
            "ريلاكس": ("idle-loop-happy", 18.7), "استرخاء": ("idle-loop-happy", 18.7), "مبسوطة": ("idle-loop-happy", 18.7), "فرحانة": ("idle-loop-happy", 18.7),
            "خجل": ("idle-loop-shy", 16.4), "مستحية": ("idle-loop-shy", 16.4), "مستحي": ("idle-loop-shy", 16.4),
            "زعل": ("idle-loop-sad", 6.0), "زعلانة": ("idle-loop-sad", 6.0), "حزينة": ("idle-loop-sad", 6.0),
            "بكا": ("emote-crying", 7.7), "بكاء": ("emote-crying", 7.7), "دموع": ("emote-crying", 7.7),
            "تعب": ("idle-loop-tired", 21.9), "تعبانة": ("idle-loop-tired", 21.9), "نعسانة": ("idle-loop-tired", 21.9),
            "طفش": ("idle-loop-annoyed", 17.0), "طفشانة": ("idle-loop-annoyed", 17.0), "ملل": ("idle-loop-annoyed", 17.0),
            "روقان": ("idle-dance-casual", 9.0), "رايقة": ("idle-dance-casual", 9.0), "كول": ("idle-dance-casual", 9.0),
            "عزف": ("emote-punkguitar", 9.3), "جيتار": ("emote-punkguitar", 9.3), "بردانة": ("emote-cold", 3.6), "برد": ("emote-cold", 3.6),
            "تفكير": ("emote-confused", 8.5), "محتارة": ("emote-confused", 8.5), "حماس": ("emote-enthused", 15.9), "احتفال": ("emote-celebrate", 3.4),
            "ضحك": ("emote-laughing", 2.6), "غضب": ("emote-angry", 5.7), "معصبة": ("emote-angry", 5.7), "صدمة": ("emote-gagging", 5.5), "شبح": ("emote-ghost-idle", 19.5)
        }
        if cmd in GIRLS_AND_REAL:
            if user.id in self.user_loops:
                self.user_loops[user.id].cancel()
            eid, dur = GIRLS_AND_REAL[cmd]
            self.user_loops[user.id] = asyncio.create_task(self.loop_emote(eid, dur, user.id))
            return

        if len(parts) >= 2:
            t = clean_user(parts[1])
            ru = (await self.highrise.get_room_users()).content
            if cmd in ["بوسة", "بوسه", "بوس", "kiss"]:
                for u, _ in ru:
                    if t in u.username.lower():
                        await self.highrise.send_emote("emote-kiss", user.id)
                        await self.highrise.send_emote("emote-kiss", u.id)
                        await self.highrise.chat(f"💋✨ @{user.username} أرسل بوسة حارة لـ @{u.username}! ❤️")
                        return
            if cmd in ["حضن", "احضن", "حضنه", "hug"]:
                for u, _ in ru:
                    if t in u.username.lower():
                        await self.highrise.send_emote("emote-hug", user.id)
                        await self.highrise.send_emote("emote-hug", u.id)
                        await self.highrise.chat(f"🫂❤️ @{user.username} حضن @{u.username} بكل حب! ✨")
                        return
