import requests
from datetime import datetime, timedelta
from PIL import Image, ImageDraw, ImageFont

TEACHERS_MATH_INF_56 =  {
    'шевыряева с.н': 1265,
    'вихорев м.с': 1314,
    'голенищев а.б': 1315,
    'гончарова е.и': 1269,
    'горшенина е.и': 1247,
    'кондрашкин в.и': 405,
    'корогод н.а': 1306,
    'маскайкин е.п': 554,
    'олейников а.а': 1232,
    'солович в.о': 1293,
    'суздалев а.с': 967,
    'шафикова г.а': 1241,
}

T_M_U_48 = {
    "голышев и.д": 1160,
    "давыдов д.в": 1319,
    "дерябичева м.о": 549,
    "жигарь о.в": 1267,
    "здунов в.и": 1263,
    "зубков м.с": 1284,
    "ионова ю.в": 1295,
    "камдина л.в": 1261,
    "костенок п.и": 1322,
    "кулаков а.б": 171,
    "кулакова ю.н": 187,
    "макаренко е.в": 1304,
    "маскайкин е.п": 554,
    "маскайкина е.в": 347,
    "осташевский с.м": 957,
    "репникова л.н": 92,
    "сотников а.с": 1318,
    "чивильский а.в": 492,
    "шагеев д.а": 1258,
    "ярушина ": 1176,
}

TEACHERS_OBSH_GUM_55 = {
    "артишевский": 1288,
    "балынская": 1273,
    "болдырева": 1242,
    "власова": 823,
    "гресь": 1296,
    "добрынина": 1280,
    "казаченок": 1289,
    "киуру": 997,
    "коваль": 1285,
    "Колесников": 482,
    "колесникова": 1312,
    "курочкина": 1305,
    "лаптев": 1300,
    "линьков": 1302,
    "лукашевич": 1221,
    "маскайкин": 554,
    "миниханов": 1317,
    "мудряков": 1310,
    "оринина": 1311,
    "погудина": 1264,
    "приходько": 1290,
    "пушкарева": 1248,
    "рогозина": 723,
    "сивкова": 1309,
    "спирина": 142,
    "стукалов": 1294,
    "тифанюк": 1308,
    "ульянова": 1106,
    "фефелова": 992,
    "шафикова": 1241,
    "шахматов": 1236,
    "ярушина": 1176,
}

TEACHERS_EKON_BLYA_47 = {
    "бардин": 438,
    "галкина": 629,
    "голованова": 1125,
    "долгих": 547,
    "жилина": 292,
    "зубкова": 367,
    "кабытова": 1303,
    "киреева": 12,
    "лобанов": 1307,
    "моторин": 1321,
    "нестеренко": 110,
    "осташевский": 957,
    "пастернак": 524,
    "пряхин": 1320,
    "пушкарева": 1248,
    "романова": 434,
    "сельницына": 6,
    "сергеичева": 416,
    "стародубова": 490,
    "степанова": 1210,
    "худяков": 1301,
    "ческидова": 590,
    "чивильский": 492
}


def get_cur_week_teachers(name):

    teach_id = None
    departid = None

    if name in TEACHERS_MATH_INF_56:
        teach_id = TEACHERS_MATH_INF_56[name]
        departid = 56
    elif name in T_M_U_48:
        teach_id = T_M_U_48[name]
        departid = 48
    elif name in TEACHERS_OBSH_GUM_55:
        teach_id = TEACHERS_OBSH_GUM_55[name]
        departid = 55
    elif name in TEACHERS_EKON_BLYA_47:
        teach_id = TEACHERS_EKON_BLYA_47[name]
        departid = 47


    today = datetime.now().date()
    days_since_monday = today.weekday()
    monday = today - timedelta(days=days_since_monday)

    week_date = []
    for i in range(7):
        day_date = monday + timedelta(days=i)
        week_date.append(day_date.strftime("%d.%m.%Y"))
    mon = week_date[0]
    jesus = week_date[6]

    url = f'https://old.ursei.su/Services/GetTeacherSched?departid={departid}&empid={teach_id}&dstart={mon}&dend={jesus}'
    response = requests.get(url)
    data = response.json()

    res = []
    for month in data:
        for day in month['DateDay']:
            if day['DatePair'] in week_date:
                res.append(day)
    return res


def get_next_week_teachers(name):

    teach_id = None
    departid = None

    if name in TEACHERS_MATH_INF_56:
        teach_id = TEACHERS_MATH_INF_56[name]
        departid = 56
    elif name in T_M_U_48:
        teach_id = T_M_U_48[name]
        departid = 48
    elif name in TEACHERS_OBSH_GUM_55:
        teach_id = TEACHERS_OBSH_GUM_55[name]
        departid = 55
    elif name in TEACHERS_EKON_BLYA_47:
        teach_id = TEACHERS_EKON_BLYA_47[name]
        departid = 47

    today = datetime.now().date()
    days_since_monday = today.weekday()
    monday = today - timedelta(days=days_since_monday)
    next_monday = monday + timedelta(days=7)

    week_date = []
    for i in range(7):
        day_date = next_monday + timedelta(days=i)
        week_date.append(day_date.strftime("%d.%m.%Y"))
    mon = week_date[0]
    jesus = week_date[6]

    url = f'https://old.ursei.su/Services/GetTeacherSched?departid={departid}&empid={teach_id}&dstart={mon}&dend={jesus}'
    response = requests.get(url)
    data = response.json()

    res = []
    for month in data:
        for day in month['DateDay']:
            if day['DatePair'] in week_date:
                res.append(day)
    return res


def create_teacher_schedule_image(schedule_data, title):
    if not schedule_data:
        image = Image.new('RGB', (600, 200), color=(30, 30, 40))
        draw = ImageDraw.Draw(image)
        try:
            # ШРИФТЫ LINUX КАК У ГРУПП
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
        except:
            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 24)
            except:
                font = ImageFont.load_default()
        draw.text((300, 100), "Нет расписания", fill=(200, 200, 220), font=font, anchor="mm")
        return image

    total_height = 80
    for day in schedule_data:
        day_height = 50 + len(day["Schedule"]) * 70
        total_height += day_height + 10
    total_height += 20

    image = Image.new('RGB', (1000, total_height), color=(30, 30, 40))
    draw = ImageDraw.Draw(image)

    try:
        # СТАНДАРТНЫЕ ШРИФТЫ LINUX КАК У ГРУПП
        title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
        date_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
        lesson_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
        detail_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
        groups_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    except:
        try:
            # АЛЬТЕРНАТИВНЫЕ ПУТИ
            title_font = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 26)
            date_font = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 22)
            lesson_font = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", 18)
            detail_font = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", 16)
            groups_font = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", 15)
        except:
            # ШРИФТЫ ПО УМОЛЧАНИЮ
            title_font = ImageFont.load_default()
            date_font = ImageFont.load_default()
            lesson_font = ImageFont.load_default()
            detail_font = ImageFont.load_default()
            groups_font = ImageFont.load_default()

    draw.rectangle([0, 0, 1000, 60], fill=(50, 80, 150))
    draw.text((500, 30), title, fill=(220, 220, 255), font=title_font, anchor="mm")

    y_position = 80
    for i, day in enumerate(schedule_data):
        day_height = 50 + len(day["Schedule"]) * 70

        card_color = (40, 40, 55) if i % 2 == 0 else (45, 45, 60)
        draw.rectangle([20, y_position, 980, y_position + day_height],
                       fill=card_color, outline=(70, 70, 90), width=1)

        day_text = f"{day['DatePair']} {day['DayWeek']}"
        draw.text((40, y_position + 15), day_text, fill=(120, 180, 255), font=date_font)

        lesson_y = y_position + 50
        for lesson in day["Schedule"]:
            lesson_text = f"{lesson['TimeStart']}   {lesson['SubjName']}"
            draw.text((40, lesson_y), lesson_text, fill=(240, 240, 240), font=lesson_font)

            detail_text = f"{lesson['LoadKindSN']}"
            draw.text((40, lesson_y + 25), detail_text, fill=(180, 180, 200), font=detail_font)

            groups_text = f"{lesson.get('GSName', '')}"
            draw.text((40, lesson_y + 45), groups_text, fill=(150, 200, 255), font=groups_font)

            if lesson.get('Aud'):
                draw.text((800, lesson_y), lesson['Aud'], fill=(100, 160, 255), font=lesson_font)

            lesson_y += 70

        y_position += day_height + 10

    return image

