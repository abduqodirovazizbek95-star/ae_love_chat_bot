import telebot, json, os, random
from telebot import types

TOKEN = '8772138105:AAGr1ykFeyzNONx1v8OD9d4Yn1d1c3BLKsM'
ADMIN = 5695162403
bot = telebot.TeleBot(TOKEN)
DB = 'users.json'

def load():
    if os.path.exists(DB):
        with open(DB) as f:
            return json.load(f)
    return {}

def save(d):
    with open(DB, 'w') as f:
        json.dump(d, f)

users = load()
INTERESTS = ['🎵 Musiqa', '🚶 Sayr', '📚 Kitob', '🎮 Oynash', '18+']

def main_menu():
    mk = types.ReplyKeyboardMarkup(resize_keyboard=True)
    mk.row('🔍 Qidirish', '👤 Profilim')
    mk.row('⚙️ Sozlamalar')
    return mk

def settings_menu():
    mk = types.ReplyKeyboardMarkup(resize_keyboard=True)
    mk.row('📝 Bio ozgartirish', '📸 Rasm ozgartirish')
    mk.row('🎂 Yosh ozgartirish', '📍 Shahar ozgartirish')
    mk.row('💫 Qiziqishlar', '🔙 Orqaga')
    return mk

@bot.message_handler(commands=['start'])
def start(m):
    uid = str(m.from_user.id)
    if uid in users and users[uid].get('step') == 'done':
        bot.send_message(m.chat.id, 'Siz allaqachon royzatdan otgansiz!', reply_markup=main_menu())
        return
    users[uid] = {'step': 'name', 'chat_id': m.chat.id}
    save(users)
    bot.send_message(m.chat.id, '💝 Salom! Tanishuv botiga xush kelibsiz!\n\nIsmingizni yozing:')

@bot.message_handler(commands=['admin'])
def admin_cmd(m):
    if m.from_user.id != ADMIN:
        return
    total = len(users)
    done = len([u for u in users.values() if u.get('step') == 'done'])
    text = f'👑 Admin panel:\nJami foydalanuvchi: {total}\nRoyzatdan otgan: {done}\n\n'
    for uid, u in users.items():
        if u.get('step') == 'done':
            text += f"👤 {u.get('name')}, {u.get('age')}, {u.get('city')} | @{u.get('username', '-')}\n"
    bot.send_message(m.chat.id, text)

@bot.message_handler(content_types=['photo'])
def photo(m):
    uid = str(m.from_user.id)
    if uid in users and users[uid].get('step') in ['photo', 'change_photo']:
        users[uid]['photo'] = m.photo[-1].file_id
        users[uid]['step'] = 'done'
        save(users)
        try:
            bot.send_message(ADMIN, f"Yangi foydalanuvchi: {users[uid].get('name')}, {users[uid].get('age')}, {users[uid].get('city')}")
        except:
            pass
        show_profile(m.chat.id, uid)

@bot.message_handler(content_types=['location'])
def location(m):
    uid = str(m.from_user.id)
    if uid not in users:
        return
    st = users[uid].get('step')
    # Koordinatadan shahar nomi olish
    try:
        import urllib.request
        lat = m.location.latitude
        lon = m.location.longitude
        url = f'https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=json&accept-language=uz'
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        res = urllib.request.urlopen(req, timeout=5)
        data = json.loads(res.read())
        addr = data.get('address', {})
        city = addr.get('city') or addr.get('town') or addr.get('county') or addr.get('state') or 'Noaniq'
    except:
        city = '📍 Joylashuv'
    
    users[uid]['city'] = city
    if st == 'city':
        users[uid]['step'] = 'gender'
        save(users)
        mk = types.ReplyKeyboardMarkup(resize_keyboard=True)
        mk.row('Yigit 👨', 'Qiz 👩')
        bot.send_message(m.chat.id, f'📍 {city} - saqlandi!\n\nJinsingiz?', reply_markup=mk)
    elif st == 'change_city':
        users[uid]['step'] = 'done'
        save(users)
        bot.send_message(m.chat.id, f'📍 {city} - yangilandi!', reply_markup=main_menu())

@bot.message_handler(func=lambda m: True)
def handle(m):
    uid = str(m.from_user.id)
    users.setdefault(uid, {'step': 'name', 'chat_id': m.chat.id})
    users[uid]['chat_id'] = m.chat.id
    users[uid]['username'] = m.from_user.username or ''
    save(users)
    st = users[uid].get('step')

    if st == 'name':
        users[uid]['name'] = m.text
        users[uid]['step'] = 'age'
        save(users)
        bot.send_message(m.chat.id, 'Yoshingiz?')

    elif st == 'age':
        users[uid]['age'] = m.text
        users[uid]['step'] = 'city'
        save(users)
        mk = types.ReplyKeyboardMarkup(resize_keyboard=True)
        mk.add(types.KeyboardButton('📍 Joylashuvni yuborish', request_location=True))
        mk.add('Shahar nomini yozish')
        bot.send_message(m.chat.id, 'Shahringiz?', reply_markup=mk)

    elif st == 'city':
        if m.text == 'Shahar nomini yozish':
            bot.send_message(m.chat.id, 'Shahar nomini yozing:', reply_markup=types.ReplyKeyboardRemove())
        else:
            users[uid]['city'] = m.text
            users[uid]['step'] = 'gender'
            save(users)
            mk = types.ReplyKeyboardMarkup(resize_keyboard=True)
            mk.row('Yigit 👨', 'Qiz 👩')
            bot.send_message(m.chat.id, 'Jinsingiz?', reply_markup=mk)

    elif st == 'gender':
        if m.text not in ['Yigit 👨', 'Qiz 👩']:
            bot.send_message(m.chat.id, 'Tugmadan tanlang!')
            return
        users[uid]['gender'] = m.text
        users[uid]['step'] = 'looking_for'
        save(users)
        mk = types.ReplyKeyboardMarkup(resize_keyboard=True)
        mk.row('Yigit qidiraman 👨', 'Qiz qidiraman 👩')
        mk.add('Farqi yoq 💫')
        bot.send_message(m.chat.id, 'Kimni qidiryapsiz?', reply_markup=mk)

    elif st == 'looking_for':
        if m.text not in ['Yigit qidiraman 👨', 'Qiz qidiraman 👩', 'Farqi yoq 💫']:
            bot.send_message(m.chat.id, 'Tugmadan tanlang!')
            return
        users[uid]['looking_for'] = m.text
        users[uid]['step'] = 'bio'
        save(users)
        bot.send_message(m.chat.id, 'Oz haqingizda yozing:', reply_markup=types.ReplyKeyboardRemove())

    elif st == 'bio':
        users[uid]['bio'] = m.text
        users[uid]['step'] = 'interests'
        users[uid]['interests'] = []
        save(users)
        mk = types.ReplyKeyboardMarkup(resize_keyboard=True)
        for i in INTERESTS:
            mk.add(i)
        mk.add('✅ Tayyor')
        bot.send_message(m.chat.id, 'Qiziqishlarni tanlang:', reply_markup=mk)

    elif st == 'interests':
        if m.text == '✅ Tayyor':
            users[uid]['step'] = 'photo'
            save(users)
            bot.send_message(m.chat.id, 'Rasm yuboring 📸', reply_markup=types.ReplyKeyboardRemove())
        elif m.text in INTERESTS:
            if m.text not in users[uid]['interests']:
                users[uid]['interests'].append(m.text)
            save(users)
            bot.send_message(m.chat.id, f"✅ {m.text} qoshildi! Yana tanlang yoki Tayyor bosing")

    elif st == 'done':
        if m.text == '🔍 Qidirish':
            send_next(m.chat.id, uid)
        elif m.text == '👤 Profilim':
            show_profile(m.chat.id, uid)
        elif m.text == '⚙️ Sozlamalar':
            bot.send_message(m.chat.id, 'Nimani ozgartirmoqchisiz?', reply_markup=settings_menu())
        elif m.text == '📝 Bio ozgartirish':
            users[uid]['step'] = 'change_bio'
            save(users)
            bot.send_message(m.chat.id, 'Yangi bio yozing:', reply_markup=types.ReplyKeyboardRemove())
        elif m.text == '📸 Rasm ozgartirish':
            users[uid]['step'] = 'change_photo'
            save(users)
            bot.send_message(m.chat.id, 'Yangi rasm yuboring:', reply_markup=types.ReplyKeyboardRemove())
        elif m.text == '🎂 Yosh ozgartirish':
            users[uid]['step'] = 'change_age'
            save(users)
            bot.send_message(m.chat.id, 'Yangi yoshingiz?', reply_markup=types.ReplyKeyboardRemove())
        elif m.text == '📍 Shahar ozgartirish':
            users[uid]['step'] = 'change_city'
            save(users)
            mk = types.ReplyKeyboardMarkup(resize_keyboard=True)
            mk.add(types.KeyboardButton('📍 Joylashuvni yuborish', request_location=True))
            mk.add('Shahar nomini yozish')
            bot.send_message(m.chat.id, 'Yangi shahringiz?', reply_markup=mk)
        elif m.text == '💫 Qiziqishlar':
            users[uid]['step'] = 'change_interests'
            users[uid]['interests'] = []
            save(users)
            mk = types.ReplyKeyboardMarkup(resize_keyboard=True)
            for i in INTERESTS:
                mk.add(i)
            mk.add('✅ Tayyor')
            bot.send_message(m.chat.id, 'Yangi qiziqishlarni tanlang:', reply_markup=mk)
        elif m.text == '🔙 Orqaga':
            bot.send_message(m.chat.id, 'Asosiy menyu:', reply_markup=main_menu())
        elif m.text == '❤️ Like':
            handle_like(m, uid)
        elif m.text == '👎 Skip':
            send_next(m.chat.id, uid)

    elif st == 'change_bio':
        users[uid]['bio'] = m.text
        users[uid]['step'] = 'done'
        save(users)
        bot.send_message(m.chat.id, '✅ Bio yangilandi!', reply_markup=main_menu())

    elif st == 'change_age':
        users[uid]['age'] = m.text
        users[uid]['step'] = 'done'
        save(users)
        bot.send_message(m.chat.id, '✅ Yosh yangilandi!', reply_markup=main_menu())

    elif st == 'change_city':
        if m.text == 'Shahar nomini yozish':
            bot.send_message(m.chat.id, 'Shahar nomini yozing:', reply_markup=types.ReplyKeyboardRemove())
        else:
            users[uid]['city'] = m.text
            users[uid]['step'] = 'done'
            save(users)
            bot.send_message(m.chat.id, '✅ Shahar yangilandi!', reply_markup=main_menu())

    elif st == 'change_interests':
        if m.text == '✅ Tayyor':
            users[uid]['step'] = 'done'
            save(users)
            bot.send_message(m.chat.id, '✅ Qiziqishlar yangilandi!', reply_markup=main_menu())
        elif m.text in INTERESTS:
            if m.text not in users[uid]['interests']:
                users[uid]['interests'].append(m.text)
            save(users)
            bot.send_message(m.chat.id, f'✅ Qoshildi!')

def show_profile(chat_id, uid):
    u = users[uid]
    lf = u.get('looking_for', '-')
    text = (
        f"👤 {u.get('name')}, {u.get('age')}\n"
        f"📍 {u.get('city')}\n"
        f"⚧ {u.get('gender')}\n"
        f"🔍 {lf}\n"
        f"📝 {u.get('bio')}\n"
        f"💫 {' '.join(u.get('interests', []))}"
    )
    if u.get('photo'):
        bot.send_photo(chat_id, u['photo'], caption=text, reply_markup=main_menu())
    else:
        bot.send_message(chat_id, text, reply_markup=main_menu())

def send_next(chat_id, uid):
    u = users[uid]
    lf = u.get('looking_for', 'Farqi yoq 💫')
    seen = u.get('seen', [])
    candidates = []
    for k, v in users.items():
        if k == uid or v.get('step') != 'done' or k in seen:
            continue
        if lf == 'Farqi yoq 💫':
            candidates.append(k)
        elif lf == 'Yigit qidiraman 👨' and v.get('gender') == 'Yigit 👨':
            candidates.append(k)
        elif lf == 'Qiz qidiraman 👩' and v.get('gender') == 'Qiz 👩':
            candidates.append(k)
    if not candidates:
        users[uid]['seen'] = []
        save(users)
        bot.send_message(chat_id, '😔 Profillar tugadi! Qaytadan boshlanadi...', reply_markup=main_menu())
        return
    tid = random.choice(candidates)
    t = users[tid]
    users[uid].setdefault('seen', []).append(tid)
    users[uid]['current'] = tid
    save(users)
    text = (
        f"💌 {t.get('name')}, {t.get('age')}\n"
        f"📍 {t.get('city')}\n"
        f"📝 {t.get('bio')}\n"
        f"💫 {' '.join(t.get('interests', []))}"
    )
    mk = types.ReplyKeyboardMarkup(resize_keyboard=True)
    mk.row('❤️ Like', '👎 Skip')
    mk.row('👤 Profilim')
    if t.get('photo'):
        bot.send_photo(chat_id, t['photo'], caption=text, reply_markup=mk)
    else:
        bot.send_message(chat_id, text, reply_markup=mk)

def handle_like(m, uid):
    tid = users[uid].get('current')
    if not tid:
        send_next(m.chat.id, uid)
        return
    users[uid].setdefault('liked', []).append(tid)
    save(users)
    if uid in users.get(tid, {}).get('liked', []):
        t = users[tid]
        u = users[uid]
        bot.send_message(m.chat.id, f"🎉 MATCH! {t.get('name')} ham sizni yoqtirdi!")
        if t.get('chat_id'):
            bot.send_message(int(t['chat_id']), f"🎉 MATCH! {u.get('name')} ham sizni yoqtirdi!")
    else:
        bot.send_message(m.chat.id, '❤️ Like bosildi!')
        if users.get(tid, {}).get('chat_id'):
            mk = types.InlineKeyboardMarkup()
            mk.add(types.InlineKeyboardButton('👤 Profilini kor', callback_data='see_' + uid))
            bot.send_message(int(users[tid]['chat_id']), '💌 Sizga like keldi!', reply_markup=mk)
    send_next(m.chat.id, uid)

@bot.callback_query_handler(func=lambda c: c.data.startswith('see_'))
def see_liker(c):
    uid = c.data[4:]
    u = users.get(uid, {})
    text = (
        f"👤 {u.get('name')}, {u.get('age')}\n"
        f"📍 {u.get('city')}\n"
        f"📝 {u.get('bio')}\n"
        f"💫 {' '.join(u.get('interests', []))}"
    )
    if u.get('photo'):
        bot.send_photo(c.message.chat.id, u['photo'], caption=text)
    else:
        bot.send_message(c.message.chat.id, text)
    bot.answer_callback_query(c.id)

print('Bot ishga tushdi!')
bot.infinity_polling()
