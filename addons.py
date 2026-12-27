import time, asyncio, urllib.request, urllib.parse
from highrise import Position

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
            if u.username.lower() == creator:
                await bot.highrise.send_whisper(u.id, f"🚨 [حماية]: {text}")
                break
    except Exception:
        pass
    await bot.highrise.chat(f"🚨 [حماية @{creator}]: {text}")

def _ask_ai(prompt: str, uname: str) -> str:
    import json
    s, d = chr(47), chr(46)
    sys_p = f"أنت مساعد ذكي وخفيف دم في Highrise اسمك Navy_Gazelle، أجب عن أي سؤال عام بالعربية باختصار (أقل من 150 حرف) لـ {uname}."
    hdr = {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}
    try:
        u1 = "https:" + s + s + "text" + d + "pollinations" + d + "ai" + s + "openai"
        b1 = json.dumps({"model": "openai", "messages": [{"role": "system", "content": sys_p}, {"role": "user", "content": prompt}]}).encode("utf-8")
        r1 = json.loads(urllib.request.urlopen(urllib.request.Request(u1, data=b1, headers=hdr), timeout=8).read().decode("utf-8"))
        ans = r1["choices"][0]["message"]["content"].strip()
        if ans and "<html" not in ans.lower(): return ans[:175]
    except Exception: pass
    try:
        st_u = "https:" + s + s + "duckduckgo" + d + "com" + s + "duckchat" + s + "v1" + s + "status"
        st_req = urllib.request.Request(st_u, headers={"User-Agent": "Mozilla/5.0", "x-vqd-accept": "1"})
        vqd = urllib.request.urlopen(st_req, timeout=6).headers.get("x-vqd-4", "")
        if vqd:
            ch_u = "https:" + s + s + "duckduckgo" + d + "com" + s + "duckchat" + s + "v1" + s + "chat"
            ch_h = {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0", "x-vqd-4": vqd}
            ch_b = json.dumps({"model": "gpt-4o-mini", "messages": [{"role": "user", "content": f"{sys_p}\n{prompt}"}]}).encode("utf-8")
            raw = urllib.request.urlopen(urllib.request.Request(ch_u, data=ch_b, headers=ch_h), timeout=8).read().decode("utf-8")
            parts_txt = [json.loads(ln[6:]).get("message", "") for ln in raw.splitlines() if ln.startswith("data: {")]
            ans = "".join(parts_txt).strip()
            if ans: return ans[:175]
    except Exception: pass
    try:
        u3 = "https:" + s + s + "www" + d + "blackbox" + d + "ai" + s + "api" + s + "chat"
        b3 = json.dumps({"messages": [{"role": "user", "content": f"{sys_p}\n{prompt}"}], "codeModelMode": False}).encode("utf-8")
        ans = urllib.request.urlopen(urllib.request.Request(u3, data=b3, headers=hdr), timeout=8).read().decode("utf-8").strip()
        if ans and len(ans) > 1 and "<html" not in ans.lower(): return ans[:175]
    except Exception: pass
    try:
        q = urllib.parse.quote(f"{sys_p} السؤال: {prompt}")
        u4 = "https:" + s + s + "text" + d + "pollinations" + d + "ai" + s + q
        ans = urllib.request.urlopen(urllib.request.Request(u4, headers={"User-Agent": "Mozilla/5.0"}), timeout=8).read().decode("utf-8").strip()
        if ans and len(ans) > 1 and "<html" not in ans.lower(): return ans[:175]
    except Exception: pass
    return f"تعذر الاتصال بسيرفرات AI حالياً يا @{uname}، جرب بعد لحظة ✨"


async def apply_safe_outfit(bot, preset_idx: int = 0) -> int:
    inv = (await bot.highrise.get_inventory()).items
    cur = list((await bot.highrise.get_my_outfit()).outfit)
    cats = {}
    for it in inv:
        c = it.id.split("-")[0]
        if c in ["hair_front", "hair_back", "shirt", "pants", "shoes", "dress", "skirt", "bag", "glasses", "hat"]:
            cats.setdefault(c, []).append(it)
    work = list(cur)
    applied = 0
    for c, items in cats.items():
        if preset_idx in [1, 3] and c == "pants":
            continue
        if preset_idx in [2, 4] and c in ["dress", "skirt"]:
            continue
        cand = items[preset_idx % len(items)]
        drop = ["dress", "shirt", "pants", "skirt"] if c == "dress" else (["dress", c] if c in ["shirt", "pants", "skirt"] else [c])
        test = [i for i in work if i.id.split("-")[0] not in drop] + [cand]
        try:
            await bot.highrise.set_outfit(outfit=test)
            after = (await bot.highrise.get_my_outfit()).outfit
            if any(x.id == cand.id for x in after):
                work = list(after)
                applied += 1
            else:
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
    # Part 3A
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
    # Part 3B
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

    if is_m and cmd in ["لبس", "لبس_بنت"]:
        idx = int(parts[1]) if (len(parts) >= 2 and parts[1] in ["1", "2", "3", "4"]) else 0
        try:
            cnt = await apply_safe_outfit(bot, idx)
            await bot.highrise.chat(f"👗✨ تم تغيير طقم البوت ({cnt} قطع) مع ثبات الوجه والبشرة!")
        except Exception as e:
            await bot.highrise.chat(f"❌ خطأ: {e}")
        return True

    if user.id in bot.ai_users and not msg.isdigit() and cmd not in ["0", "وقف", "ترجم", "وقف_ترجمة", "وقف_ai", "ايقاف_ai"]:
        reply = await asyncio.to_thread(_ask_ai, msg, user.username)
        await bot.highrise.chat(f"🤖 {reply}")
        return True

    return False
