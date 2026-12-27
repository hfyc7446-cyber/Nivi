import time
import random
import re
from highrise import Position
from highrise.models import Item

_MSG_HIST = {}

def resolve_user(token: str, data: dict) -> str:
    clean = token.strip().replace("@", "").strip().lower()
    return data.get("aliases", {}).get(clean, clean)

HACK_PATTERNS = [
    r"import\s+", r"eval\(", r"exec\(", r"os\.system", r"subprocess",
    r"__import__", r"http[s]?://", r"discord\.gg", r"token", r"api_key",
    r"<script", r"drop\s+table", r"\\x[0-9a-fA-F]{2}"
]

def _is_crash_or_hack(text: str) -> str | None:
    if len(text) > 350:
        return "رسالة ضخمة لتعليق الشات"
    if sum(1 for c in text if 0x0300 <= ord(c) <= 0x036F or 0x0483 <= ord(c) <= 0x0489) > 15:
        return "رموز تعليق مشوهة"
    if sum(1 for c in text if ord(c) < 32 and c not in (10, 13, 9)) > 3:
        return "أكواد تحكم خفية"
    for pat in HACK_PATTERNS:
        if re.search(pat, text, re.IGNORECASE):
            return "محاولة إرسال كود أو رابط اختراق"
    return None

async def _alert(bot, data: dict, creator: str, text: str):
    data.setdefault("notifications", []).append(text)
    data["notifications"] = data["notifications"][-25:]
    try:
        ru = (await bot.highrise.get_room_users()).content
        for u, _ in ru:
            if u.username.lower() == creator.lower():
                await bot.highrise.send_whisper(u.id, f"🚨 [حماية]: {text}"[:195])
                break
    except Exception:
        pass
    conv_id = data.get("creator_conv_id")
    if conv_id:
        try:
            await bot.highrise.send_message(conv_id, f"🚨 [إشعار حماية]: {text}")
        except Exception:
            pass

def _ensure_valid_body_and_face(items: list[Item], fallback_outfit: list[Item]) -> list[Item]:
    by_cat = {}
    for it in items:
        cat = it.id.split("-")[0]
        by_cat[cat] = it

    skin = by_cat["body"].active_palette if "body" in by_cat else 27
    if skin is None or skin < 10 or skin > 40:
        skin = 27
    by_cat["body"] = Item(type="clothing", amount=1, id="body-flesh", account_bound=False, active_palette=skin)

    fb_map = {it.id.split("-")[0]: it for it in fallback_outfit}
    defaults = {
        "eye": Item(type="clothing", amount=1, id="eye-n_basic2018femaleeyes1", account_bound=False, active_palette=0),
        "eyebrow": Item(type="clothing", amount=1, id="eyebrow-n_basic2018eyebrows1", account_bound=False, active_palette=0),
        "nose": Item(type="clothing", amount=1, id="nose-n_basic2018newnose1", account_bound=False, active_palette=0),
        "mouth": Item(type="clothing", amount=1, id="mouth-basic2018lipfull", account_bound=False, active_palette=0),
        "shirt": Item(type="clothing", amount=1, id="shirt-n_starteritems2019tshirtwhite", account_bound=False, active_palette=0),
        "pants": Item(type="clothing", amount=1, id="pants-n_starteritems2019cuffedjeansblue", account_bound=False, active_palette=0),
        "shoes": Item(type="clothing", amount=1, id="shoes-n_starteritems2019flatswhite", account_bound=False, active_palette=0),
    }

    for req in ["eye", "eyebrow", "nose", "mouth"]:
        if req not in by_cat:
            by_cat[req] = fb_map.get(req, defaults[req])

    has_full = ("dress" in by_cat) or ("fullsuit" in by_cat)
    if not has_full:
        if "shirt" not in by_cat:
            by_cat["shirt"] = fb_map.get("shirt", defaults["shirt"])
        if "pants" not in by_cat and "skirt" not in by_cat:
            by_cat["pants"] = fb_map.get("pants", fb_map.get("skirt", defaults["pants"]))
    else:
        by_cat.pop("shirt", None)
        by_cat.pop("pants", None)
        by_cat.pop("skirt", None)

    if "shoes" not in by_cat:
        by_cat["shoes"] = fb_map.get("shoes", defaults["shoes"])

    return list(by_cat.values())

async def fix_bot_skin_if_white(bot):
    try:
        cur = list((await bot.highrise.get_my_outfit()).outfit)
        body = next((i for i in cur if i.id.startswith("body-")), None)
        if not body or body.active_palette is None or body.active_palette < 10 or body.active_palette > 40:
            fixed = _ensure_valid_body_and_face(cur, cur)
            await bot.highrise.set_outfit(outfit=fixed)
    except Exception:
        pass

def _is_item_free(meta_item) -> bool:
    if not meta_item:
        return False
    is_free = getattr(meta_item, "is_free", None)
    if is_free is True:
        return True
    if is_free is False:
        return False
    rarity = str(getattr(meta_item, "rarity", "")).lower()
    is_purchasable = getattr(meta_item, "is_purchasable", False)
    return (rarity in ("none", "rarity.none", "")) and not is_purchasable

async def copy_user_outfit_safe(bot, target_id: str) -> tuple[int, int]:
    cur = list((await bot.highrise.get_my_outfit()).outfit)
    inv_ids = {it.id for it in (await bot.highrise.get_inventory()).items}
    target_outfit = (await bot.highrise.get_user_outfit(target_id)).outfit

    allowed = []
    skipped_paid = 0
    for it in target_outfit:
        cat = it.id.split("-")[0]
        if cat == "body":
            pal = it.active_palette if (it.active_palette and 10 <= it.active_palette <= 40) else 27
            allowed.append(Item(type="clothing", amount=1, id="body-flesh", account_bound=False, active_palette=pal))
            continue
        if it.id in inv_ids:
            allowed.append(Item(type="clothing", amount=1, id=it.id, account_bound=False, active_palette=it.active_palette or 0))
            continue
        try:
            meta = await bot.webapi.get_item(item_id=it.id)
            if meta and _is_item_free(meta.item):
                allowed.append(Item(type="clothing", amount=1, id=it.id, account_bound=False, active_palette=it.active_palette or 0))
            else:
                skipped_paid += 1
        except Exception:
            skipped_paid += 1

    final_outfit = _ensure_valid_body_and_face(allowed, cur)
    await bot.highrise.set_outfit(outfit=final_outfit)
    return len(final_outfit), skipped_paid

async def apply_safe_outfit(bot, preset_idx: int = 0) -> int:
    custom_sets = [
        [
            "Red Off-Shoulder Track Jacket",
            "Pleated Black Skirt",
            "Black High Tops",
            "Afro Pom Poms",
            "Lifted Eyes",
            "Dainty Nose",
        ],
        [
            "Red Off-Shoulder Track Jacket",
            "Pleated Black Skirt",
            "Black High Tops",
            "Afro Pom Poms",
            "Sleepy Round (Fem)",
            "Slope Nose",
        ],
        [
            "Red Off-Shoulder Track Jacket",
            "Pleated Black Skirt",
            "Black High Tops",
            "Blown Back Waves",
            "Energetic Eyes",
            "Dainty Nose",
        ],
        [
            "Red Off-Shoulder Track Jacket",
            "Black High Tops",
            "Blown Back Waves",
            "Bishonen Eyes",
            "Slope Nose",
        ],
    ]

    idx = (preset_idx - 1) % len(custom_sets) if preset_idx > 0 else random.randrange(len(custom_sets))
    chosen_names = custom_sets[idx]

    cur = list((await bot.highrise.get_my_outfit()).outfit)
    picked_items = []

    for name in chosen_names:
        try:
            res = await bot.webapi.get_items(item_name=name, limit=3)
            if res and res.items:
                match = next((x for x in res.items if x.item_name.lower() == name.lower()), res.items[0])
                picked_items.append(
                    Item(type="clothing", amount=1, id=match.item_id, account_bound=False, active_palette=0)
                )
        except Exception:
            pass

    final_outfit = _ensure_valid_body_and_face(picked_items, cur)
    await bot.highrise.set_outfit(outfit=final_outfit)
    return len(final_outfit)


async def handle_join_addons(bot, user, data: dict) -> bool:
    u = user.username.lower()
    if u in ["navy_03", "n_i_f", "girl1_.x"]:
        await fix_bot_skin_if_white(bot)

    welcomes = {k.lower(): v for k, v in data.get("custom_welcomes", {}).items()}
    if u in welcomes:
        await bot.highrise.chat(f"✨ {welcomes[u]} (@{user.username}) 👑"[:195])
        return True
    return False
async def handle_addons(bot, user, message: str, data: dict, save_fn, royal_trio: list, creator: str) -> bool:
    msg = " ".join(message.strip().split())
    parts = msg.split(" ")
    cmd = parts[0].lower()
    uname = user.username.lower()

    is_c = (uname == creator.lower())
    is_t = (uname in [r.lower() for r in royal_trio])
    is_m = (uname in [m.lower() for m in data.get("mods", [])]) or is_t
    is_v = (uname in [v.lower() for v in data.get("vips", [])]) or is_m

    if not is_v:
        reason = _is_crash_or_hack(message)
        now = time.time()
        hist = _MSG_HIST.setdefault(user.id, [])
        hist.append((now, msg))
        _MSG_HIST[user.id] = [(t, m) for t, m in hist if now - t <= 2.5]
        if not reason and len(_MSG_HIST[user.id]) >= 6 and len(set(m for _, m in _MSG_HIST[user.id])) <= 2:
            reason = "سبام بوتات متكرر"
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
        total_users = len(ru)
        suspects = [f"@{u.username}" for u, _ in ru if _is_crash_or_hack(u.username)]
        logs = data.get("notifications", [])[-3:]
        if suspects:
            status_txt = f"⚠️ أسماء مشبوهة بالروم: {', '.join(suspects)}"
        elif logs:
            status_txt = f"🛡️ الروم آمن ({total_users} متصل) | آخر سجل: {logs[-1]}"
        else:
            status_txt = f"✅ تم الفحص: الغرفة آمنة 100% ولا يوجد أي هكر ({total_users} متصل)."
        try:
            await bot.highrise.send_whisper(user.id, f"🔍 [إشعار الفحص]: {status_txt}"[:195])
            await bot.highrise.chat(f"📩 تم فحص الغرفة وإرسال التقرير في الخاص لـ @{user.username}.")
        except Exception:
            await bot.highrise.chat(f"🔍 [تقرير @{user.username}]: {status_txt}"[:195])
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

    if is_m and len(parts) >= 2 and cmd in ["زج", "سجن", "فك_زج", "فك_سجن", "رجوع"]:
        tname = resolve_user(parts[1], data)
        if tname in [r.lower() for r in royal_trio]:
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

    if is_m and len(parts) >= 2 and cmd in ["فك_كتم", "الغاء_كتم", "unmute", "حظر", "ban", "فك_حظر", "الغاء_حظر", "unban"]:
        tname = resolve_user(parts[1], data)
        if tname in [r.lower() for r in royal_trio]:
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
            if cmd in ["فك_كتم", "الغاء_كتم", "unmute"]:
                await bot.highrise.moderate_room(tid, "unmute")
                await bot.highrise.chat(f"🔊 تم فك الكتم عن @{tname} بنجاح.")
            elif cmd in ["حظر", "ban"]:
                await bot.highrise.moderate_room(tid, "ban", 3600)
                await bot.highrise.chat(f"⛔ تم حظر @{tname} ساعة.")
                await _alert(bot, data, creator, f"@{user.username} حظر @{tname}")
                save_fn(data)
            elif cmd in ["فك_حظر", "الغاء_حظر", "unban"]:
                await bot.highrise.moderate_room(tid, "unban")
                await bot.highrise.chat(f"✅ تم فك الحظر عن @{tname} بنجاح!")
        except Exception as e:
            await bot.highrise.chat(f"❌ خطأ في التنفيذ: {e}")
        return True
    if is_m and cmd == "تثبيت" and len(parts) >= 2:
        pname = parts[1].lower()
        ru = (await bot.highrise.get_room_users()).content
        pos = next((p for u, p in ru if u.id == user.id), None)
        if pos:
            data.setdefault("places", {})[pname] = {"x": pos.x, "y": pos.y, "z": pos.z}
            save_fn(data)
            await bot.highrise.chat(f"📍✨ تم حفظ مكان ({pname}) بشكل مستقل بنجاح!")
        return True

    if is_m and cmd == "حذف_مكان" and len(parts) >= 2:
        pname = parts[1].lower()
        if pname in data.get("places", {}):
            del data["places"][pname]
            save_fn(data)
            await bot.highrise.chat(f"🗑️ تم حذف مكان ({pname}).")
        else:
            await bot.highrise.chat(f"⚠️ المكان ({pname}) غير موجود.")
        return True

    places = {
        "تحت": data.get("floor1", {"x": 10.0, "y": 0.0, "z": 10.0}),
        "حديقة": data.get("floor1", {"x": 10.0, "y": 0.0, "z": 10.0}),
        "باب": data.get("floor1", {"x": 5.0, "y": 0.0, "z": 5.0}),
        "صالة": data.get("floor1", {"x": 12.0, "y": 0.0, "z": 12.0}),
        "مسرح": data.get("floor1", {"x": 15.0, "y": 1.0, "z": 10.0}),
        "مسبح": data.get("floor1", {"x": 8.0, "y": 0.0, "z": 15.0}),
        "سرير": data.get("floor2", {"x": 10.0, "y": 5.0, "z": 10.0}),
        "فوق": data.get("floor2", {"x": 10.0, "y": 5.0, "z": 10.0}),
        "vip": data.get("roof", {"x": 12.0, "y": 8.0, "z": 12.0}),
        "سطح": data.get("roof", {"x": 10.0, "y": 10.0, "z": 10.0}),
        "avip": data.get("roof", {"x": 10.0, "y": 10.0, "z": 10.0}),
    }
    for k, v in data.get("places", {}).items():
        places[k.lower()] = v

    if is_v and cmd in ["الاماكن", "أماكن", "مواقع"]:
        await bot.highrise.chat(f"🗺️ الأماكن المتاحة: {' ، '.join(places.keys())}"[:195])
        return True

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

    if is_v and len(parts) == 1 and cmd in places:
        pt = places[cmd]
        await bot.highrise.teleport(user.id, Position(pt["x"], pt["y"], pt["z"]))
        return True

    if is_m and cmd in ["انسخ", "نسخ", "لبس_يوزر"] and len(parts) >= 2:
        tname = resolve_user(parts[1], data)
        ru = (await bot.highrise.get_room_users()).content
        target_u = next((u for u, _ in ru if tname == u.username.lower() or tname in u.username.lower()), None)
        if not target_u:
            await bot.highrise.chat(f"❌ يجب أن يكون @{tname} داخل الغرفة لنسخ لبسه.")
            return True
        try:
            cnt, skipped = await copy_user_outfit_safe(bot, target_u.id)
            note = f" (تم تجاهل {skipped} قطع بقولد)" if skipped else ""
            await bot.highrise.chat(f"🪞✨ تم نسخ القطع المجانية من @{target_u.username}{note}!")
        except Exception as e:
            await bot.highrise.chat(f"❌ تعذر نسخ اللبس: {e}")
        return True

    if is_m and cmd in ["لبس", "طقم", "غير_لبس", "غير"]:
        if len(parts) >= 2 and (parts[1].startswith("@") or not parts[1].isdigit()):
            tname = resolve_user(parts[1], data)
            ru = (await bot.highrise.get_room_users()).content
            target_u = next((u for u, _ in ru if tname == u.username.lower() or tname in u.username.lower()), None)
            if target_u:
                try:
                    cnt, skipped = await copy_user_outfit_safe(bot, target_u.id)
                    note = f" (تجاهل {skipped} بقولد)" if skipped else ""
                    await bot.highrise.chat(f"🪞✨ تم نسخ لبس @{target_u.username} المجاني{note}!")
                except Exception as e:
                    await bot.highrise.chat(f"❌ خطأ: {e}")
                return True

        idx = int(parts[1]) if (len(parts) >= 2 and parts[1].isdigit()) else 0
        try:
            cnt = await apply_safe_outfit(bot, idx)
            await bot.highrise.chat(f"👗✨ تم تغيير اللبس ({cnt} قطع) مع ثبات البشرة الطبيعية والقميص!")
        except Exception as e:
            await bot.highrise.chat(f"❌ خطأ في اللبس: {e}")
        return True

    if is_m and cmd in ["عدد", "المتواجدين"]:
        ru = (await bot.highrise.get_room_users()).content
        await bot.highrise.chat(f"👥 المتواجدون حالياً بالروم: {len(ru)} شخص.")
        return True

    if is_m and cmd in ["اعلان", "تنبيه"] and len(parts) >= 2:
        text = " ".join(parts[1:])
        await bot.highrise.chat(f"<b><color=#FFD700>📢 إدارة الروم: {text} ✨</color></b>")
        return True

    if is_c and cmd in ["سحب_الكل", "تجميع"]:
        ru = (await bot.highrise.get_room_users()).content
        my_pos = next((p for u, p in ru if u.id == user.id), None)
        if my_pos:
            for u, _ in ru:
                if u.id != user.id and u.id != bot.highrise.my_id:
                    try:
                        await bot.highrise.teleport(u.id, my_pos)
                    except Exception:
                        pass
            await bot.highrise.chat("⚡ تم سحب الجميع إلى موقعك!")
        return True
    if is_m and cmd in ["تقرير", "فحص_خاص", "اشعار_خاص"]:
        ru = (await bot.highrise.get_room_users()).content
        suspects = [f"@{u.username}" for u, _ in ru if _is_crash_or_hack(u.username)]
        logs = data.get("notifications", [])[-3:]
        txt = f"⚠️ مشبوهين: {', '.join(suspects)}" if suspects else (logs[-1] if logs else f"✅ الغرفة آمنة 100% ({len(ru)} متصل)")
        await bot.highrise.send_whisper(user.id, f"🔍 {txt}"[:195])
        if data.get("creator_conv_id"):
            await bot.highrise.send_message(data["creator_conv_id"], f"🔍 [تقرير خاص]: {txt}")
        await bot.highrise.chat(f"📩 تم إرسال التقرير الخاص لـ @{user.username}.")
        return True
        if is_m and cmd in ["صلح_البوت", "تجهيز_البوت"]:
        cur = list((await bot.highrise.get_my_outfit()).outfit)
        inv = list((await bot.highrise.get_inventory()).items)
        step = int(parts[1]) if (len(parts) >= 2 and parts[1].isdigit()) else 1

        fem_first = sorted(inv, key=lambda x: 0 if any(w in x.id.lower() for w in ["female", "fem", "dress", "skirt", "wavy", "ponytail", "pink", "heels", "flats"]) else 1)

        grouped = {}
        for it in fem_first:
            grouped.setdefault(it.id.split("-")[0], []).append(it)

        by_cat = {}
        for it in (cur + fem_first):
            cat = it.id.split("-")[0]
            pal = 27 if cat == "body" else (it.active_palette or 0)
            by_cat[cat] = Item(type="clothing", amount=1, id=it.id, account_bound=False, active_palette=pal)

        for cat, items_list in grouped.items():
            if cat == "body":
                continue
            chosen = items_list[(step - 1) % len(items_list)]
            by_cat[cat] = Item(type="clothing", amount=1, id=chosen.id, account_bound=False, active_palette=chosen.active_palette or 0)

        if step % 2 == 1 and "dress" in by_cat:
            by_cat.pop("shirt", None)
            by_cat.pop("pants", None)
            by_cat.pop("skirt", None)
        else:
            by_cat.pop("dress", None)

        await bot.highrise.set_outfit(outfit=list(by_cat.values()))
        await bot.highrise.chat(f"👗✨ تم تلبيس طقم بناتي رقم ({step}) من حقيبة البوت ببشرة (27)!")
        return True

    return False
