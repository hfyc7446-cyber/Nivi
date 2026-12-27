import os, json, time, random, asyncio, urllib.request, urllib.parse
from highrise import Position
from highrise.models import Item

_MSG_HIST = {}

def resolve_user(token: str, data: dict) -> str:
    clean = token.strip().replace("@", "").strip().lower()
    return data.get("aliases", {}).get(clean, clean)

def _is_crash(text: str) -> str | None:
    if len(text) > 350:
        return "رسالة ضخمة لتعليق الشات (Flood)"
    if sum(1 for c in text if 0x0300 <= ord(c) <= 0x036F or 0x0483 <= ord(c) <= 0x0489) > 15:
        return "رموز تعليق مشوهة (Zalgo Crash)"
    if sum(1 for c in text if ord(c) < 32 and c not in (10, 13, 9)) > 3:
        return "أكواد تحكم خفية (Exploit)"
    return None

async def _alert(bot, data, creator, text):
    data.setdefault("notifications", []).append(text)
    data["notifications"] = data["notifications"][-20:]
    try:
        ru = (await bot.highrise.get_room_users()).content
        for u, _ in ru:
            if u.username.lower() == creator.lower():
                await bot.highrise.send_whisper(u.id, f"🚨 [إشعار حماية]: {text}")
                break
    except Exception:
        pass
    await bot.highrise.chat(f"🚨 [حماية @{creator}]: {text}")

def _ask_ai(prompt: str, uname: str) -> str:
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    sys_p = f"أنتِ مساعدة ذكية وخفيفة دم في لعبة Highrise اسمك Navy_Gazelle، أجيبي بالعربية باختصار (أقل من 155 حرف) لـ {uname}."
    headers = {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}
    err_code = "NoKey"
    p1 = "https:" + chr(47) + chr(47)
    if key:
        body = json.dumps({"contents": [{"parts": [{"text": f"{sys_p}\nالسؤال: {prompt}"}]}]}).encode("utf-8")
        host = "".join(["generativelanguage", ".", "googleapis", ".", "com"])
        for m in ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash"]:
            try:
                u = f"{p1}{host}/v1beta/models/{m}:generateContent?key={key}"
                req = urllib.request.Request(u, data=body, headers=headers)
                res = json.loads(urllib.request.urlopen(req, timeout=12).read().decode("utf-8"))
                ans = res["candidates"][0]["content"]["parts"][0]["text"].strip()
                if ans:
                    return ans[:175]
            except urllib.error.HTTPError as e:
                err_code = f"G{e.code}"
            except Exception:
                err_code = "GTime"
    try:
        q = urllib.parse.quote(f"{sys_p} السؤال: {prompt}")
        h2 = "".join(["text", ".", "pollinations", ".", "ai"])
        u2 = f"{p1}{h2}/{q}"
        ans2 = urllib.request.urlopen(urllib.request.Request(u2, headers=headers), timeout=12).read().decode("utf-8").strip()
        if ans2 and len(ans2) > 1 and "<html" not in ans2.lower():
            return ans2[:175]
    except Exception:
        pass
    return f"⚠️ السيرفر مشغول ({err_code})، جربي بعد لحظة يا @{uname}."

async def apply_safe_outfit(bot, preset_idx: int = 0) -> int:
    inv = (await bot.highrise.get_inventory()).items
    cur = list((await bot.highrise.get_my_outfit()).outfit)
    work = list(cur)
    applied = 0

    girl_hairs = [
        "n_basic2019wavybob", "n_basic2019straightlong",
        "n_basic2019ponytail", "n_basic2018sidepart", "n_malenew02", "n_malenew04"
    ]
    inv_hairs = [it.id.split("-", 1)[1] for it in inv if it.id.startswith("hair_front-")]
    all_hairs = list(dict.fromkeys(inv_hairs + girl_hairs))
    random.Random(preset_idx + 1).shuffle(all_hairs)

    for hname in all_hairs:
        hf = Item(type="clothing", amount=1, id=f"hair_front-{hname}", account_bound=False, active_palette=0)
        hb = Item(type="clothing", amount=1, id=f"hair_back-{hname}", account_bound=False, active_palette=0)
        test = [i for i in work if not i.id.startswith("hair_front-") and not i.id.startswith("hair_back-")] + [hf, hb]
        try:
            await bot.highrise.set_outfit(outfit=test)
            after = (await bot.highrise.get_my_outfit()).outfit
            if any(x.id == hf.id for x in after):
                work = list(after)
                applied += 1
                break
            await bot.highrise.set_outfit(outfit=work)
        except Exception:
            pass

    pools = {
        "eye": ["eye-n_basic2018femaleeyes1", "eye-n_basic2018femaleeyes2", "eye-n_basic2018femaleeyes3"],
        "eyebrow": ["eyebrow-n_basic2018eyebrows1", "eyebrow-n_basic2018eyebrows2", "eyebrow-n_basic2018eyebrows3"],
        "nose": ["nose-n_basic2018newnose1", "nose-n_basic2018newnose2"],
        "mouth": ["mouth-basic2018lipfull", "mouth-n_basic2018smirk"],
        "shirt": [
            "shirt-n_starteritems2019raglanwhite", "shirt-n_starteritems2019tshirtwhite",
            "shirt-n_room12019sweaterwithbuttondownwhite", "shirt-n_basic2018hoodiepink",
            "shirt-n_basic2018tshirtwhite", "shirt-n_room32019denimjackethoodie"
        ],
        "pants": [
            "pants-n_starteritems2019cuffedjeanswhite", "pants-n_starteritems2019cuffedjeansblue",
            "pants-n_basic2018jeansblack", "pants-n_room12019rippedjeansblue"
        ],
        "shoes": [
            "shoes-n_starteritems2019flatswhite", "shoes-n_starteritems2019flatsblack",
            "shoes-n_room32019socksneakersgrey", "shoes-n_basic2018sneakerswhite"
        ],
        "glasses": ["glasses-n_starteritems2019roundframesblack", "glasses-n_room12019aviators"]
    }

    for cat in ["eye", "eyebrow", "nose", "mouth", "shirt", "pants", "shoes", "glasses"]:
        inv_c = [it for it in inv if it.id.startswith(f"{cat}-")]
        free_c = [Item(type="clothing", amount=1, id=fid, account_bound=False, active_palette=0) for fid in pools[cat]]
        candidates = inv_c + free_c
        random.Random(preset_idx + len(cat)).shuffle(candidates)
        for cand in candidates:
            drop = ["dress", "shirt", "pants", "skirt"] if cat in ["shirt", "pants"] else [cat]
            test = [i for i in work if i.id.split("-")[0] not in drop] + [cand]
            try:
                await bot.highrise.set_outfit(outfit=test)
                after = (await bot.highrise.get_my_outfit()).outfit
                if any(x.id == cand.id for x in after):
                    work = list(after)
                    applied += 1
                    break
                await bot.highrise.set_outfit(outfit=work)
            except Exception:
                pass
    return applied
async def handle_join_addons(bot, user, data) -> bool:
    u = user.username.lower()
    welcomes = {k.lower(): v for k, v in data.get("custom_welcomes", {}).items()}
    if u in welcomes:
        await bot.highrise.chat(f"✨ {welcomes[u]} (@{user.username}) 👑"[:195])
        return True
    return False

async def handle_addons(bot, user, message, data, save_fn, royal_trio, creator):
    msg = " ".join(message.strip().split())
    parts = msg.split(" ")
    cmd, uname = parts[0].lower(), user.username.lower()
    is_t = uname in royal_trio
    is_m = (uname in data.get("mods", [])) or is_t
    is_v = (uname in data.get("vips", [])) or is_m

    if not is_v:
        reason = _is_crash(message)
        now = time.time()
        hist = _MSG_HIST.setdefault(user.id, [])
        hist.append((now, msg))
        _MSG_HIST[user.id] = [(t, m) for t, m in hist if now - t <= 2.5]
        if not reason and len(_MSG_HIST[user.id]) >= 6 and len(set(m for _, m in _MSG_HIST[user.id])) <= 2:
            reason = "سبام بوتات متكرر (Bot Flood)"
        if reason:
            try:
                await bot.highrise.moderate_room(user.id, "kick")
            except Exception:
                pass
            await _alert(bot, data, creator, f"طرد @{user.username} بسبب: {reason}")
            save_fn(data)
            return True

    if is_m and cmd in ["اختصار", "لقب", "اسم"] and len(parts) >= 3:
        real_u = parts[1].replace("@", "").strip().lower()
        aliases = data.setdefault("aliases", {})
        added = [k for al in parts[2:] if (k := al.replace("@", "").strip().lower())]
        for k in added:
            aliases[k] = real_u
        save_fn(data)
        await bot.highrise.chat(f"🏷️✨ تم ربط ({' ، '.join(added)}) بحساب @{real_u}!")
        return True

    if is_m and cmd in ["ترحيب_مخصص", "ترحيب", "اضف_ترحيب"] and len(parts) >= 3:
        t = resolve_user(parts[1], data)
        data.setdefault("custom_welcomes", {})[t] = " ".join(parts[2:])[:160]
        save_fn(data)
        await bot.highrise.chat(f"✅💖 تم حفظ الترحيب الدائم لـ @{t}!")
        return True

    if is_m and len(parts) >= 2 and cmd in ["زج", "سجن", "فك_زج", "فك_سجن"]:
        tname = resolve_user(parts[1], data)
        if tname in royal_trio:
            return True
        ru = (await bot.highrise.get_room_users()).content
        for u, _ in ru:
            if tname == u.username.lower() or tname in u.username.lower():
                if cmd in ["زج", "سجن"]:
                    await bot.highrise.teleport(u.id, Position(99.0, -10.0, 99.0))
                    await bot.highrise.chat(f"🕳️🔒 تم زج @{u.username} في الغرفة المجهولة!")
                else:
                    f1 = data.get("floor1", {"x": 10.0, "y": 0.0, "z": 10.0})
                    await bot.highrise.teleport(u.id, Position(f1["x"], f1["y"], f1["z"]))
                    await bot.highrise.chat(f"🔓✨ تم إخراج @{u.username} من الغرفة المجهولة!")
                return True
        return True

    if is_m and len(parts) >= 2 and cmd in ["فك_كتم", "unmute", "حظر", "ban", "فك_حظر", "unban"]:
        tname = resolve_user(parts[1], data)
        if tname in royal_trio:
            return True
        tid = None
        ru = (await bot.highrise.get_room_users()).content
        for u, _ in ru:
            if tname == u.username.lower() or tname in u.username.lower():
                tid, tname = u.id, u.username
                break
        if not tid:
            try:
                res = await bot.webapi.get_users(username=tname, limit=1)
                if res and res.users:
                    tid, tname = res.users[0].user_id, res.users[0].username
            except Exception:
                pass
        if not tid:
            await bot.highrise.chat(f"❌ لم أجد (@{tname}).")
            return True
        try:
            if cmd in ["فك_كتم", "unmute"]:
                await bot.highrise.moderate_room(tid, "unmute")
                await bot.highrise.chat(f"🔊 تم فك الكتم عن @{tname}.")
            elif cmd in ["حظر", "ban"]:
                await bot.highrise.moderate_room(tid, "ban", 3600)
                await bot.highrise.chat(f"⛔ تم حظر @{tname} ساعة.")
                await _alert(bot, data, creator, f"@{user.username} حظر @{tname}")
                save_fn(data)
            elif cmd in ["فك_حظر", "unban"]:
                await bot.highrise.moderate_room(tid, "unban")
                await bot.highrise.chat(f"✅ تم فك الحظر عن @{tname}!")
        except Exception as e:
            await bot.highrise.chat(f"❌ خطأ: {e}")
        return True

    if not hasattr(bot, "ai_users"):
        bot.ai_users = set()
    if is_m and cmd == "ai" and len(parts) == 1:
        bot.ai_users.add(user.id)
        await bot.highrise.chat(f"🤖✨ تم تفعيل AI لـ @{user.username}! (للإيقاف: وقف_ai).")
        return True
    if is_m and cmd in ["وقف_ai", "ايقاف_ai", "stop_ai"]:
        bot.ai_users.discard(user.id)
        await bot.highrise.chat(f"🛑 تم إيقاف وضع AI لـ @{user.username}.")
        return True

    if is_m and cmd == "تثبيت" and len(parts) >= 2:
        pname = parts[1].lower()
        ru = (await bot.highrise.get_room_users()).content
        pos = next((p for u, p in ru if u.id == user.id), None)
        if pos:
            data.setdefault("places", {})[pname] = {"x": pos.x, "y": pos.y, "z": pos.z}
            save_fn(data)
            await bot.highrise.chat(f"📍✨ تم حفظ ({pname})!")
        return True

    places = dict(data.get("places", {}))
    places["سرير"] = data.get("floor2", {"x": 10.0, "y": 5.0, "z": 10.0})
    places["فوق"] = places["سرير"]
    places["تحت"] = data.get("floor1", {"x": 10.0, "y": 0.0, "z": 10.0})
    places["حديقة"] = places["تحت"]
    places["سطح"] = data.get("roof", places["سرير"])
    places["avip"] = places["سطح"]

    if is_m and len(parts) == 2 and (parts[0].lower() in places or parts[1].lower() in places):
        p_first = parts[0].lower() in places
        pk = (parts[0] if p_first else parts[1]).lower()
        raw_t = parts[1] if p_first else parts[0]
        if raw_t.startswith("@") or raw_t.lower() in data.get("aliases", {}):
            tu = resolve_user(raw_t, data)
            pt = places[pk]
            ru = (await bot.highrise.get_room_users()).content
            for u, _ in ru:
                if tu == u.username.lower() or tu in u.username.lower():
                    await bot.highrise.teleport(u.id, Position(pt["x"], pt["y"], pt["z"]))
                    await bot.highrise.chat(f"🚀 تم نقل @{u.username} إلى ({pk})!")
                    return True

    if is_v and len(parts) == 1 and cmd in data.get("places", {}):
        pt = data["places"][cmd]
        await bot.highrise.teleport(user.id, Position(pt["x"], pt["y"], pt["z"]))
        return True

    if is_m and cmd in ["لبس", "لبس_بنت", "طقم", "غير_لبس", "غير"]:
        idx = int(parts[1]) if (len(parts) >= 2 and parts[1].isdigit()) else random.randint(1, 9999)
        try:
            cnt = await apply_safe_outfit(bot, idx)
            await bot.highrise.chat(f"👗✨ تم تغيير الملامح والشعر واللبس البناتي ({cnt} قطع) مع ثبات البشرة الطبيعية!")
        except Exception as e:
            await bot.highrise.chat(f"❌ خطأ في اللبس: {e}")
        return True

    if user.id in bot.ai_users and not msg.isdigit() and cmd not in ["0", "وقف", "ترجم", "وقف_ترجمة", "وقف_ai", "ايقاف_ai"]:
        reply = await asyncio.to_thread(_ask_ai, msg, user.username)
        await bot.highrise.chat(f"🤖 {reply}")
        return True

    return False
