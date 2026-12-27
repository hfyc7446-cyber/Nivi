import time, random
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
    sent_w = False
    try:
        ru = (await bot.highrise.get_room_users()).content
        for u, _ in ru:
            if u.username.lower() == creator.lower():
                await bot.highrise.send_whisper(u.id, f"🚨 [إشعار حماية]: {text}")
                sent_w = True
                break
    except Exception:
        pass
    if not sent_w:
        await bot.highrise.chat(f"🚨 [حماية @{creator}]: {text}")

async def apply_safe_outfit(bot, preset_idx: int = 0) -> int:
    cur = list((await bot.highrise.get_my_outfit()).outfit)
    inv = (await bot.highrise.get_inventory()).items
    skin = next((i.active_palette for i in cur if i.id.startswith("body-")), 27)
    if skin in (0, 1, -1):
        skin = 27
    body = Item(type="clothing", amount=1, id="body-flesh", account_bound=False, active_palette=skin)

    outfits = [
        ("n_basic2019wavybob", "eye-n_basic2018femaleeyes1", "eyebrow-n_basic2018eyebrows1", "nose-n_basic2018newnose1", "mouth-basic2018lipfull", "shirt-n_starteritems2019raglanwhite", "pants-n_starteritems2019cuffedjeansblue", "shoes-n_starteritems2019flatswhite"),
        ("n_basic2019straightlong", "eye-n_basic2018femaleeyes2", "eyebrow-n_basic2018eyebrows2", "nose-n_basic2018newnose2", "mouth-basic2018lipfull", "shirt-n_room12019sweaterwithbuttondownwhite", "pants-n_starteritems2019cuffedjeanswhite", "shoes-n_starteritems2019flatsblack"),
        ("n_basic2019ponytail", "eye-n_basic2018femaleeyes3", "eyebrow-n_basic2018eyebrows3", "nose-n_basic2018newnose1", "mouth-n_basic2018smirk", "shirt-n_starteritems2019tshirtwhite", "pants-n_room12019rippedjeansblue", "shoes-n_room32019socksneakersgrey"),
        ("n_basic2018sidepart", "eye-n_basic2018femaleeyes1", "eyebrow-n_basic2018eyebrows2", "nose-n_basic2018newnose2", "mouth-basic2018lipfull", "shirt-n_room32019denimjackethoodie", "pants-n_basic2018jeansblack", "shoes-n_basic2018sneakerswhite"),
        ("n_basic2019straightlong", "eye-n_basic2018femaleeyes2", "eyebrow-n_basic2018eyebrows1", "nose-n_basic2018newnose1", "mouth-basic2018lipfull", "shirt-n_basic2018hoodiepink", "pants-n_starteritems2019cuffedjeanswhite", "shoes-n_starteritems2019flatswhite"),
        ("n_malenew01", "eye-n_basic2018maleeyes1", "eyebrow-n_basic2018maleeyebrows1", "nose-n_basic2018newnose1", "mouth-basic2018thinlips", "shirt-n_starteritems2019tshirtblack", "pants-n_starteritems2019cuffedjeansblue", "shoes-n_starteritems2019sneakersblack"),
        ("n_malenew03", "eye-n_basic2018maleeyes2", "eyebrow-n_basic2018maleeyebrows2", "nose-n_basic2018newnose2", "mouth-n_basic2018smirk", "shirt-n_room32019denimjackethoodie", "pants-n_basic2018jeansblack", "shoes-n_basic2018sneakerswhite"),
        ("n_malenew05", "eye-n_basic2018maleeyes1", "eyebrow-n_basic2018maleeyebrows2", "nose-n_basic2018newnose1", "mouth-basic2018thinlips", "shirt-n_starteritems2019raglanblack", "pants-n_room12019rippedjeansblue", "shoes-n_room32019socksneakersgrey"),
        ("n_basic2019wavybob", "eye-n_basic2018femaleeyes3", "eyebrow-n_basic2018eyebrows1", "nose-n_basic2018newnose2", "mouth-basic2018lipfull", "shirt-n_starteritems2019tshirtblack", "pants-n_starteritems2019cuffedjeansblue", "shoes-n_starteritems2019flatsblack"),
        ("n_basic2019ponytail", "eye-n_basic2018femaleeyes1", "eyebrow-n_basic2018eyebrows3", "nose-n_basic2018newnose1", "mouth-basic2018lipfull", "shirt-n_room12019sweaterwithbuttondownwhite", "pants-n_basic2018jeansblack", "shoes-n_starteritems2019flatswhite"),
    ]

    idx = (preset_idx - 1) % len(outfits) if preset_idx > 0 else random.randrange(len(outfits))
    h, eye, brow, nose, mouth, top, bot_p, shoe = outfits[idx]
    full_set = [
        body,
        Item(type="clothing", amount=1, id=f"hair_front-{h}", account_bound=False, active_palette=0),
        Item(type="clothing", amount=1, id=f"hair_back-{h}", account_bound=False, active_palette=0),
        Item(type="clothing", amount=1, id=eye, account_bound=False, active_palette=0),
        Item(type="clothing", amount=1, id=brow, account_bound=False, active_palette=0),
        Item(type="clothing", amount=1, id=nose, account_bound=False, active_palette=0),
        Item(type="clothing", amount=1, id=mouth, account_bound=False, active_palette=0),
        Item(type="clothing", amount=1, id=top, account_bound=False, active_palette=0),
        Item(type="clothing", amount=1, id=bot_p, account_bound=False, active_palette=0),
        Item(type="clothing", amount=1, id=shoe, account_bound=False, active_palette=0),
    ]
    try:
        await bot.highrise.set_outfit(outfit=full_set)
        after = (await bot.highrise.get_my_outfit()).outfit
        if len(after) >= 7:
            return len(after)
    except Exception:
        pass

    work = [body if i.id.startswith("body-") else i for i in cur]
    applied = 0
    for it in inv:
        c = it.id.split("-")[0]
        if c in ["hair_front", "hair_back", "shirt", "pants", "shoes", "dress", "skirt", "glasses", "hat"]:
            drop = ["dress", "shirt", "pants", "skirt"] if c in ["dress", "shirt", "pants", "skirt"] else [c]
            test = [i for i in work if i.id.split("-")[0] not in drop] + [it]
            try:
                await bot.highrise.set_outfit(outfit=test)
                after = (await bot.highrise.get_my_outfit()).outfit
                if any(x.id == it.id for x in after):
                    work = [body if x.id.startswith("body-") else x for x in after]
                    applied += 1
            except Exception:
                pass
    await bot.highrise.set_outfit(outfit=work)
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

    if is_m and cmd in ["افحص", "فحص", "الاختراقات", "اشعارات"]:
        ru = (await bot.highrise.get_room_users()).content
        suspects = [f"@{u.username}" for u, _ in ru if _is_crash(u.username)]
        logs = data.get("notifications", [])[-5:]
        report = " | ".join(logs) if logs else "لا توجد محاولات اختراق مسجلة، الغرفة آمنة 100% 🛡️"
        if suspects:
            report = f"⚠️ أسماء مشبوهة: {', '.join(suspects)} | " + report
        try:
            await bot.highrise.send_whisper(user.id, f"🔍 [تقرير الفحص]: {report}"[:195])
            await bot.highrise.chat(f"🛡️ تم فحص الغرفة وإرسال تقرير الحماية في الخاص لـ @{user.username}!")
        except Exception:
            await bot.highrise.chat(f"🔍 [فحص @{user.username}]: {report}"[:195])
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

    if is_m and cmd in ["لبس", "طقم", "غير_لبس", "غير"]:
        idx = int(parts[1]) if (len(parts) >= 2 and parts[1].isdigit()) else 0
        try:
            cnt = await apply_safe_outfit(bot, idx)
            await bot.highrise.chat(f"👗✨ تم تغيير الملامح والشعر واللبس ({cnt} قطع) مع ثبات البشرة الطبيعية!")
        except Exception as e:
            await bot.highrise.chat(f"❌ خطأ في اللبس: {e}")
        return True

    return False

