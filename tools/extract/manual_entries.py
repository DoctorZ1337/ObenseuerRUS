"""
Строки, которые игра собирает так, что автоматически их не извлечь: "Taste: " + "Good",
подсказки клавиш карточных игр, значения Lua-вставок (TellTimeResponse и др.), модификаторы станков,
удобство кровати, заголовки счетов, названия навыков (enum.ToString()).
Источник — декомпилированный код игры (ToolTip.cs, ModifierUI.cs, Sleep.cs, Item.cs, InvoiceController.cs,
PlayerStats.cs, PlayerSkillIncreaseUI.cs, CardGameUI.cs, TellTime.cs, Crime.cs, Bank.cs), а также названия из объектов,
которые UnityPy не читает (build/raw_strings.json от tools/extract/scan_raw.py).
Запуск пересоздаёт translations/manual.json; переводы задаются здесь же.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import catalog_io  # noqa: E402

TASTE = {"Fantastic": "фантастический", "Good": "хороший", "Okay": "нормальный", "Terrible": "ужасный",
         "Bad": "плохой", "Poor": "слабый", "Bland": "пресный"}
EFFICACY = {"Fantastic": "фантастическая", "Fine": "отличная", "Good": "хорошая", "Okay": "нормальная",
            "Passable": "сносная", "Poor": "слабая", "None": "нет"}
# Остальные качества ("Quality: Crap" и т.д.) — в таблице ObjectName; Perfect (0.5.17+) в таблицах нет.
QUALITY = {"Bad": "плохое", "Good": "хорошее", "Perfect": "идеальное"}
CARD_KEYS = {"Request Card": "Попросить карту", "Sort Cards": "Сортировать карты", "Call Ready": "Объявить готовность",
             "Pickup Pile": "Забрать стопку", "Risk Draw": "Рискнуть взять карту", "Pass Turn": "Пасовать",
             "Show Hints": "Показать подсказки", "Hold to View Table": "Удерживайте, чтобы осмотреть стол",
             "Hold to Leave": "Удерживайте, чтобы уйти"}
DAYS = {"Monday": "Понедельник", "Tuesday": "Вторник", "Wednesday": "Среда", "Thursday": "Четверг",
        "Friday": "Пятница", "Saturday": "Суббота", "Sunday": "Воскресенье"}
# RecipeCondition — модификатор станка (ModifierUI: "Modifier: Clean"); мужской род, как у слова «модификатор».
MODIFIERS = {"None": "нет", "Clean": "чистый", "Dirty": "грязный", "Infested": "заражённый", "Makeshift": "самодельный",
             "Crude": "грубый", "Normal": "обычный", "Upgraded": "улучшенный", "Advanced": "продвинутый",
             "Industrial": "промышленный", "Special": "особый", "Wasteland": "пустошь", "Water": "вода",
             "Electricity": "электричество", "Steam": "пар", "Sun": "солнце", "Moist": "влажный", "Large": "большой",
             "Small": "маленький", "Variant1": "вариант 1", "Variant2": "вариант 2", "Variant3": "вариант 3",
             "Variant4": "вариант 4"}
# Те же модификаторы без "Modifier: " — список рецепта (RecipeInfoUI: "Excluded modifiers:\nMakeshift, crude.";
# со второго слова игра пишет строчными, переводчик сохраняет регистр). Clean, None, Normal, Special, Water,
# Electricity и Small уже переведены в других местах тем же или близким словом.
CONDITIONS = {"Dirty": "Грязный", "Infested": "Заражённый", "Makeshift": "Самодельный", "Crude": "Грубый",
              "Upgraded": "Улучшенный", "Advanced": "Продвинутый", "Industrial": "Промышленный", "Wasteland": "Пустошь",
              "Steam": "Пар", "Sun": "Солнце", "Moist": "Влажный", "Large": "Большой", "Variant1": "Вариант 1",
              "Variant2": "Вариант 2", "Variant3": "Вариант 3", "Variant4": "Вариант 4"}
# Уровни улучшений доходного дома (UpgradeType.*: TenementUpgrade.GetName возвращает имя значения): мужской род,
# как у слова «уровень». Строчными игра пишет их в названиях задач ремонта ("Apt 1 shabby bathroom").
LEVELS = {"None": "Нет", "Bare": "Голый", "Makeshift": "Самодельный", "Shabby": "Убогий", "Decent": "Приличный",
          "Fine": "Неплохой", "Luxurious": "Роскошный", "Off": "Выкл.", "On": "Вкл.", "Dirty": "Грязный", "Good": "Хороший",
          "Best": "Лучший", "Shit": "Дерьмо", "Central": "Центральный", "District": "Районный", "Small": "Маленький",
          "Medium": "Средний", "Large": "Большой", "Huge": "Огромный"}
# Уже переведены в других местах (таблицы, StoragePanelUI) — отдельные строки не нужны.
LEVELS_ELSEWHERE = {"None", "Makeshift", "Decent", "Fine", "Off", "On", "Dirty", "Good", "Shit", "Small", "Medium", "Large"}
# Подписи собеседников, которые не являются именами (имена людей — в names-people.json): заголовки InteractableTalk
# и имена актёров Dialogue System над репликой (игра показывает часть после последнего "/": "Start/Interviewer").
TALK_TITLES = {"Hole": "Дыра", "Interviewers": "Интервьюеры", "Max's evil door": "Злая дверь Max", "Newsreader": "Диктор",
               "Pizza Hatch": "Окошко пиццерии", "Priest": "Священник", "Tape recorder": "Магнитофон",
               "Warden": "Надзиратель", "Woman in bed": "Женщина в кровати",
               "Interviewer": "Интервьюер", "Prison guard": "Тюремный охранник", "Automated message": "Автоматическое сообщение",
               "Emergency services": "Экстренные службы",
               "Hobbyprof Publishing Customer Service": "Служба поддержки Hobbyprof Publishing",
               "Osmo Olut customer service": "Служба поддержки Osmo Olut",
               "Stalburg Bank customer service": "Служба поддержки банка Stalburg",
               "Swamp Publishing customer service": "Служба поддержки Swamp Publishing",
               "Hazmat Guy": "Человек в химзащите", "Patient": "Пациент", "Shadow woman": "Женщина-тень",
               "Shadow Burnt Apartment": "Тень из сгоревшей квартиры", "Shadow Lagerfeld 1": "Тень Lagerfeld 1",
               "Shadow Lagerfeld 2": "Тень Lagerfeld 2", "Shadow Lagerfeld 3": "Тень Lagerfeld 3"}
# Владельцы вещей, которые не являются людьми с именами (Character.FullName в подсказке "Stolen - <владелец>",
# "Owned - <владелец>"; ui_rules пропускает класс Character, потому что в нём имена людей).
OWNER_NAMES = {"Bazaar Police": "Полиция Базара", "Bazaar Bank": "Банк Базара",
               "Gold Store Police": "Полиция ювелирного магазина", "Slum Police": "Полиция трущоб",
               "Tenement Backyard Police": "Полиция двора доходного дома",
               "Tenement Market Square Police": "Полиция рыночной площади доходного дома",
               "Hostel Placeholder guy": "Парень из хостела", "Junk trader": "Старьёвщик", "Tenant": "Жилец",
               "The doctor": "Доктор", "Private Lötjönen": "Рядовой Lötjönen"}
# Sleep.GetTitle: удобство кровати и безопасность места.
COMFORT = {"Torturous": "мучительно", "Aching": "всё ломит", "Uncomfortable": "неудобно", "Okay": "сносно",
           "Pleasant": "приятно", "Relaxing": "расслабляет", "Comfy": "уютно"}
SAFETY = {"Unsafe": "опасно", "Safeish": "относительно безопасно"}
# Названия улучшений в уведомлении об уборке перед ремонтом (TenementController.GetApartmentUpgradeName,
# GetGeneralUpgradeName: имя категории строчными или особое название) — в родительном падеже после «ремонта».
# Каждое — внутри своей фразы "the <имя> renovation…": отдельные "water", "mine" перевели бы и чужие строки.
RENOVATIONS = {
    "electricity": "электрики", "water": "водопровода", "plumbing": "водопровода", "heating": "отопления",
    "bathroom": "ванной", "walls": "стен", "kitchen": "кухни", "balcony": "балкона", "extension": "пристройки",
    "heating room": "котельной", "stairwell": "лестничной клетки", "elevator": "лифта", "facade": "фасада",
    "basement": "подвала", "basement sauna": "сауны в подвале", "basement mushroom farm": "грибной фермы в подвале",
    "rooftop greenhouse": "теплицы на крыше", "sauna and pier": "сауны и причала", "workshop": "мастерской",
    "mine": "шахты", "courtyard": "двора", "fence": "забора",
}
# Врач: состояние психического здоровья (TreatmentMentalHealth.Status*.description) и фразы, которые код дописывает
# к заключению через пробел (утиная зависимость, кровотечение). Переводы — те же, что у самих фраз в ui.json.
DOCTOR_MENTAL = {
    "You are fine now": "Сейчас вы в порядке",
    "Just some mild mental health problems right now": "Сейчас лишь лёгкие проблемы с психическим здоровьем",
    "You're not feeling very well now": "Сейчас вы чувствуете себя не очень хорошо",
    "You are very unwell now": "Сейчас вам очень плохо",
}
DOCTOR_APPEND = {
    "You also seem to have an addiction to ducks, maybe that affects your mood.":
        "Похоже, у вас ещё и зависимость от уток — может, это влияет на настроение.",
    "You're bleeding. Apply get bandages to stop the bleeding.": "У вас кровотечение. Наложите повязку, чтобы остановить кровь.",
    "You're bleeding a little. Adhesive bandages should do the trick.": "У вас небольшое кровотечение. Пластыри должны помочь.",
}
SKILLS = {"Lockpicking": "Взлом замков", "Drinking": "Выпивка", "Cooking": "Готовка", "Mashing": "Браговарение",
          "Brewing": "Пивоварение", "Distilling": "Дистилляция", "Farming": "Фермерство", "Malting": "Соложение",
          "Manufacturing": "Производство", "Paperwork": "Бумажная работа", "Chemistry": "Химия",
          "Carpentry": "Плотничество", "Machining": "Станочное дело", "Engineering": "Инженерия", "Bribery": "Подкуп",
          "Cleaning": "Чистка", "Sewing": "Шитьё", "Electronics": "Электроника", "Mining": "Горное дело",
          "Music": "Музыка", "Smithing": "Кузнечное дело", "Medical": "Медицина", "Computers": "Компьютеры",
          "Sauna": "Сауна"}
# Видимые названия из объектов, которые не читает UnityPy (build/raw_strings.json, tools/extract/scan_raw.py).
RAW_TITLES = {
    # RandommailSender.randomInvoiceNames — кому выставлен случайный счёт ("Invoice - <имя>: ...").
    "invoice": {
        "Chad's Chadlery Service": "Услуги Chadlery от Chad", "Pertti's Suprise Invoice": "Внезапный счёт от Pertti",
        "Jasmine's Support Fund": "Фонд поддержки Jasmine",
        "Stalburg Phonebook Service Listing": "Размещение в телефонном справочнике Stalburg",
        "Orphaned Cats and Dogs Charity": "Фонд помощи бездомным кошкам и собакам", "Davidcorp": "Davidcorp",
        "Junk Subscription": "Мусорная подписка", "Ellie's Social Media Subscription": "Подписка на соцсети Ellie",
        "Only Bans": "Only Bans", "Blackmail Letter": "Письмо с шантажом", "Not Taxes": "Не налоги",
        "Help Me!": "Помогите!", "I want to buy a new car, so here's an invoice.": "Хочу купить новую машину, так что вот счёт.",
        "Jonne's Beer and Lonkero Fund": "Фонд Jonne на пиво и Lonkero",
        "Cybersecurity Protection Renewal": "Продление защиты от киберугроз", "Just a Scam": "Просто развод",
        "Hello, I though you could help me to achieve my dreams.": "Здравствуйте, мне показалось, что вы поможете мне исполнить мечту.",
        "Suprise Invoice": "Внезапный счёт", "Veeti's OS Energy Drink Fund": "Фонд Veeti на энергетик OS",
        "People's Manatee": "Народный ламантин", "Lund’s Bridge Maintenance Tax": "Налог Lund на содержание моста",
        "Tenement Association Membership Fee": "Членский взнос ассоциации доходного дома",
        "Manly Max’s Manly Support Fee": "Мужской взнос поддержки от Manly Max",
        "Honey, I need money to get to Obenseuer!": "Солнышко, мне нужны деньги, чтобы добраться до Obenseuer!",
        "Money! NOW!": "Деньги! НЕМЕДЛЕННО!", "Cryptocurrency Investment": "Инвестиции в криптовалюту",
    },
    # RandommailSender.randomMail[].mailNames — название случайного письма; PlayerMailSubscription — журналы.
    "mail": {"Random junk": "Всякий хлам", "Ads": "Реклама", "Junk mail": "Спам", "Lifehack-Pekka": "Lifehack-Pekka",
             "OpenSewer Magazine": "Журнал OpenSewer", "Very Good Friend": "Очень хороший друг"},
    # manufacturing / Generator / Dishwasher / InvoicePaymentMachine / BottleRecyclingPanel — названия станков и автоматов.
    "station": {"Brick stove": "Кирпичная печь", "Espresso Machine": "Эспрессо-машина", "Field kitchen": "Полевая кухня",
                "Gas stove": "Газовая плита", "Injection Machine": "Литьевая машина",
                "Makeshift Pizza Oven": "Самодельная печь для пиццы", "Ore Crusher": "Рудодробилка",
                "Pizza Oven": "Печь для пиццы", "Basement Sauna": "Сауна в подвале", "Campfire": "Костёр",
                "Tilestove": "Изразцовая печь", "Dishwashing powder": "Порошок для посудомойки",
                "Payment machine": "Платёжный автомат", "Apartment 7": "Квартира 7",
                # Generator.ManuName в 0.5.13 — с двумя пробелами; вариант с одним — на случай, если опечатку исправят.
                "Mobile  generator": "Передвижной генератор", "Mobile generator": "Передвижной генератор"},
    # Growing — грядки и растения.
    "growing": {"Greener mushrooms": "Грибы позеленее", "Greenest Mushrooms": "Самые зелёные грибы",
                "Leek plant": "Лук-порей (растение)", "Lettuce plant": "Салат (растение)", "Monstera plant": "Монстера",
                "Onion Plant": "Лук (растение)", "Orange mushrooms": "Оранжевые грибы", "Potato plant": "Картофель (растение)",
                "Sewer fish grow": "Разведение канализационной рыбы", "Small farm": "Маленькая ферма",
                "Sugarbeet Plant": "Сахарная свёкла (растение)", "Tire pot": "Горшок из шины",
                "Tomato plant": "Томат (растение)", "Turnip Plant": "Репа (растение)"},
    # DamageType.deathMessages — причина смерти под надписью «МЁРТВ» (PlayerStatsUI.ShowDeathEffect).
    # Глагольные — деепричастием, чтобы подходили и мужскому, и женскому персонажу.
    "death": {
        "Open Sewer claims an another victim": "Открытая Клоака забрала ещё одну жертву", "drown": "утонув",
        "due to exposure to a deadly fluid": "от контакта со смертельной жидкостью", "forgot to eat": "забыв поесть",
        "from an explosion": "от взрыва", "of SMV": "от СГВ", "of a deadly liquid": "от смертельной жидкости",
        "of a fatal liquid": "от гибельной жидкости", "of a lethal fluid": "от смертоносной жидкости",
        "of addiction": "от зависимости", "of beating": "от побоев", "of becoming a mushroom": "превратившись в гриб",
        "of bleeding": "от кровопотери", "of burn": "от ожогов", "of crash": "разбившись",
        "of dehydration": "от обезвоживания", "of desperation": "от отчаяния", "of electricity": "от удара током",
        "of fall": "от падения", "of gas": "от газа", "of high-velocity projectile": "от скоростной пули",
        "of hunger": "от голода", "of ignoring geigercounter": "не послушав счётчик Гейгера", "of impact": "от удара",
        "of lack of fat": "от нехватки жира", "of lack of intoxicant": "от нехватки дурмана",
        "of lack of turnips": "от нехватки репы", "of mushrooms": "от грибов", "of poison": "от яда",
        "of projectile": "от пули", "of radiation": "от радиации", "of self BBQ": "от самоподжарки",
        "of self removal": "от самоустранения", "of shit seizure": "от сраных судорог", "of starvation": "от истощения",
        "of suicide": "от самоубийства", "of terminal velocity": "от предельной скорости", "of thirst": "от жажды",
        "of toxins": "от токсинов", "of unspecified reason": "по неизвестной причине", "of violence": "от насилия",
        "of withdrawal symptons": "от ломки",
    },
    # Trade — торговые точки (имена владельцев и бренды остаются как есть).
    "shop": {"Henning's shop": "Лавка Henning", "One stop shop": "Всё в одном", "Seamus' potatoes": "Картошка Seamus",
             "Selmas's Stall": "Прилавок Selma", "Sirkku's Flower Stall": "Цветочный прилавок Sirkku",
             "Teuvo's alcohol stall": "Алкогольный прилавок Teuvo"},
    # Storage — полки и холодильники магазинов (название при наведении).
    "storage": {
        "Plastic Parts": "Пластиковые детали", "10L Plastic Bottles": "Пластиковые бутыли 10 л",
        "10L Spring Water Bottles": "Бутыли родниковой воды 10 л", "Alarm Clocks": "Будильники", "Apples": "Яблоки",
        "Ball Bearings": "Шарикоподшипники", "Bandages": "Бинты", "Big Flashlights": "Большие фонарики",
        "Bleaches": "Отбеливатели", "Borlmaro cigarette packs": "Пачки сигарет Borlmaro", "Bottles": "Бутылки",
        "Bricks": "Кирпичи", "Buckets": "Вёдра", "Cabbages": "Капуста", "Cables": "Кабели",
        "Camera in a Sales Package": "Фотоаппарат в упаковке", "Cameras": "Фотоаппараты", "Can Openers": "Консервные ножи",
        "Candles": "Свечи", "Canned Pea Soups": "Гороховый суп в банках", "Canned Peaches": "Персики в банках",
        "Canned Pineapples": "Ананасы в банках", "Canned Tomato Soups": "Томатный суп в банках",
        "Canned Tuna": "Консервированный тунец", "Canned meat": "Мясные консервы", "Canned sardines": "Сардины в банках",
        "Canned vendaces": "Ряпушка в банках", "Cans of Pea Soup": "Банки горохового супа", "Cans of Peaches": "Банки персиков",
        "Cans of Tomato Soup": "Банки томатного супа", "Carl Fatler Chocolate Bars": "Шоколадки Carl Fatler",
        "Carl Fatler chocolate bar": "Шоколадка Carl Fatler", "Carrots": "Морковь", "Chocolate Bars": "Шоколадки",
        "Cleaning sprays": "Чистящие спреи", "Cola drinks": "Кола", "Cooking oils": "Растительное масло",
        "Crowbars": "Монтировки", "Cucumbers": "Огурцы", "Cups": "Чашки", "Disinfectants": "Дезинфицирующие средства",
        "Doughnuts": "Пончики", "Drinks (Left)": "Напитки (слева)", "Drinks (Right)": "Напитки (справа)",
        "Ducky Strike cigarette packs": "Пачки сигарет Ducky Strike", "Duct Tapes": "Клейкая лента",
        "Egg Cartons": "Коробки яиц", "Eggs": "Яйца", "El Presidente Coffee bags": "Пачки кофе El Presidente",
        "Electronic Cigarettes": "Электронные сигареты", "Empty Cups": "Пустые чашки",
        "Empty Flowerpots": "Пустые цветочные горшки", "Empty Plastic Buckets": "Пустые пластиковые вёдра",
        "Empty Plastic Containers": "Пустые пластиковые контейнеры", "Envelopes": "Конверты",
        "Evil Bear Candy Bags": "Пакеты конфет Evil Bear", "Evotan Bottle": "Бутылка Evotan",
        "Facemask Packs": "Упаковки масок", "Fish Trap": "Рыболовная ловушка", "Flashlights": "Фонарики",
        "Flowerpots": "Цветочные горшки", "Fuse socket": "Гнездо предохранителя", "Gas Bottles": "Газовые баллоны",
        "Gas Mask Filters": "Фильтры противогазов", "Gas Masks": "Противогазы", "Glues": "Клей", "Grapes": "Виноград",
        "Green Mushroom Mycelium Injectors": "Инжекторы мицелия зелёных грибов", "Green orbs": "Зелёные шары",
        "Grill Coal Bags": "Мешки угля для гриля", "Gritbox": "Ящик с песком", "Hand soaps": "Мыло для рук",
        "Handheld Console in a Sales Package": "Портативная консоль в упаковке", "Handheld Consoles": "Портативные консоли",
        "Hardhats": "Каски", "Hop bags": "Мешки хмеля", "Hot Dog Bun Packs": "Упаковки булочек для хот-догов",
        "Hot Dog Weiner Pack": "Упаковка сосисок для хот-догов", "Hotdog Grill": "Гриль для хот-догов",
        "Hotdog buns": "Булочки для хот-догов", "Ice tea": "Холодный чай",
        "Industrial Fuses": "Промышленные предохранители", "Industrial fuse": "Промышленный предохранитель",
        "Insulation Wool": "Утеплитель", "Jars": "Банки", "Jubilee Mocca Coffee bags": "Пачки кофе Jubilee Mocca",
        "Juice Concentrate": "Концентрат сока", "Kitties Candy Bags": "Пакеты конфет Kitties",
        "Kitties candy bag": "Пакет конфет Kitties", "Laundry detergents": "Стиральный порошок",
        "Lies chip bags": "Пакеты чипсов Lies", "Lighters": "Зажигалки", "Macaroni bags": "Пачки макарон",
        "Malts bags": "Мешки солода", "Market Small Bottle Refigerator": "Маленький холодильник для бутылок",
        "Mason Jars": "Стеклянные банки", "Matchboxes": "Спичечные коробки", "Matches": "Спички", "Meshes": "Сетки",
        "Metal Slabs": "Металлические плиты", "Mobile Phone in a Sales Package": "Мобильный телефон в упаковке",
        "Mobile Phones": "Мобильные телефоны", "Moca Cola Can": "Банка Moca Cola",
        "Moca Cola Light Can": "Банка Moca Cola Light", "Mugs": "Кружки", "Multigrain breads": "Многозерновой хлеб",
        "Mushroom Substitute": "Заменитель грибов", "Mättöx Candy Bags": "Пакеты конфет Mättöx",
        "Mättöx candy bag": "Пакет конфет Mättöx", "Nort cigarette packs": "Пачки сигарет Nort",
        "Old Mobile Phone in a Sales Package": "Старый мобильный телефон в упаковке",
        "Old Mobile Phones": "Старые мобильные телефоны", "Onions": "Лук", "Ore Chute": "Рудный жёлоб",
        "Osmo Olut bottle": "Бутылка Osmo Olut", "Osmo olut (Left)": "Osmo Olut (слева)",
        "Osmo olut (Right)": "Osmo Olut (справа)", "Osmo-Olut Bottles": "Бутылки Osmo Olut", "Ovencloths": "Прихватки",
        "Pack of Bolrmaro Cigarettes": "Пачка сигарет Bolrmaro", "Packs of Nort Cigarettes": "Пачки сигарет Nort",
        "Packs of Winstead Cigarettes": "Пачки сигарет Winstead", "Papers": "Бумага", "Pea soup cans": "Банки горохового супа",
        "Peach cans": "Банки персиков", "Pekka Coffee bags": "Пачки кофе Pekka", "Peppers": "Перцы",
        "Pickaxes": "Кирки", "Planks": "Доски", "Plastic Buckets": "Пластиковые вёдра",
        "Plastic Containers": "Пластиковые контейнеры", "Plates": "Тарелки", "Pluto Candy Bars": "Батончики Pluto",
        "Pluto candy bar": "Батончик Pluto", "Potatoes": "Картофель", "Rails": "Рельсы", "Rat Traps": "Крысоловки",
        "Refrigerator (Butterine)": "Холодильник (маргарин)", "Refrigerator (Cheese)": "Холодильник (сыр)",
        "Refrigerator (Cream)": "Холодильник (сливки)", "Refrigerator (Fish)": "Холодильник (рыба)",
        "Refrigerator (Meat Products)": "Холодильник (мясные продукты)", "Refrigerator (Meat)": "Холодильник (мясо)",
        "Refrigerator (Milk)": "Холодильник (молоко)", "Refrigerator (Mämmi)": "Холодильник (Mämmi)",
        "Refrigerator (Pizza)": "Холодильник (пицца)", "Refrigerator (Prepared Foods)": "Холодильник (готовая еда)",
        "Refrigerator (Sausages)": "Холодильник (колбасы)", "Refrigerator (Wieners)": "Холодильник (сосиски)",
        "Refrigerator (Yeast)": "Холодильник (дрожжи)", "Rice bags": "Пачки риса", "Rye breads": "Ржаной хлеб",
        "Rye flour bags": "Мешки ржаной муки", "SLR Camera": "Зеркальный фотоаппарат",
        "SLR Camera in a Sales Package": "Зеркальный фотоаппарат в упаковке", "Scrapers": "Скребки",
        "Scratchcards": "Лотерейные билеты", "Sheet Metals": "Листовой металл", "Sledgehammers": "Кувалды",
        "Snacks (Left)": "Закуски (слева)", "Snacks (Right)": "Закуски (справа)", "Soft drinks (Left)": "Газировка (слева)",
        "Soft drinks (Right)": "Газировка (справа)", "Sour herring": "Квашеная сельдь", "Stainless Steel": "Нержавеющая сталь",
        "Sugar bags": "Пачки сахара", "Sugar beets": "Сахарная свёкла", "Sugar flakes": "Сахарные хлопья",
        "Tablet in a Sales Package": "Планшет в упаковке", "Tablets": "Планшеты", "Tarps": "Брезент",
        "Tea boxes": "Коробки чая", "Teddy bear": "Плюшевый мишка", "Teddy bears": "Плюшевые мишки",
        "Toilet Paper 6 Packs": "Туалетная бумага (6 рулонов)", "Tomato soup cans": "Банки томатного супа",
        "Tomatoes": "Помидоры", "Turnip chip bags": "Пакеты репных чипсов", "Turnips": "Репа", "Valve": "Вентиль",
        "Watermelons": "Арбузы", "Wheat flour bags": "Мешки пшеничной муки", "White breads": "Белый хлеб",
        "Windshield wiper fluids": "Омывающая жидкость", "Wine (Left)": "Вино (слева)", "Wine (Right)": "Вино (справа)",
        "Wineglasses": "Бокалы", "Winstead cigarette packs": "Пачки сигарет Winstead", "Wood Logs": "Брёвна",
        "Yarn rolls": "Мотки пряжи", "Zebra cigarette packs": "Пачки сигарет Zebra",
    },
}


def entries():
    out = []

    def text(i, s, t, ctx):
        out.append({"id": "manual/" + i, "kind": "text", "source": s, "target": t, "status": "translated", "context": ctx})

    def tpl(i, s, t, ctx, scope=None):
        e = {"id": "manual/" + i, "kind": "template", "source": s, "target": t, "status": "translated", "context": ctx}
        if scope:
            e["scope"] = scope
        out.append(e)

    def scoped(i, scope, s, t, ctx):
        out.append({"id": "manual/" + i, "kind": "text", "scope": scope, "source": s, "target": t, "status": "translated", "context": ctx})

    for k, v in TASTE.items():
        text("taste/" + k, "Taste: " + k, "Вкус: " + v, "ToolTip.MentalHealthConsumableDataToString")
    for k, v in EFFICACY.items():
        text("efficacy/" + k, "Efficacy: " + k, "Эффективность: " + v, "ToolTip.MentalHealthMedicineDataToString")
    for k, v in QUALITY.items():
        text("quality/" + k, "Quality: " + k, "Качество: " + v, "ToolTip.QualityDataToString")
    # Без "Quality: " (RecipeInfoUI, qualityOnly) — мужской род, как остальные в таблице ToolTip ("Excellent" — «Отличный»).
    text("quality-only/Perfect", "Perfect", "Идеальный", "ToolTip.QualityDataToString(qualityOnly: true)")
    for k, v in CARD_KEYS.items():
        tpl("cards/" + k, k + " ({0})", v + " ({0})", "CardGameUI: строка подсказки с клавишей")
    for k, v in DAYS.items():
        # Без scope: так же выглядят часы на экране ("Wednesday 11:33").
        tpl("time/at/" + k, k + " at {0}", v + ", {0}", "Lua TellTimeResponse (варианты 0–1)")
        tpl("time/day/" + k, k + " {0}", v + ", {0}", "Lua TellTimeResponse (вариант 3); часы на экране")
        tpl("time/oclock/" + k, "It's {0} o'clock at " + k.lower(), "Сейчас {0} ч, " + v.lower(), "Lua TellTimeResponse (вариант 2)", "lua")
    # ShowTime.DayOfWeek: часы без дня недели ("Time: 12:25" в углу экрана).
    tpl("time/hud", "Time: {0}", "Время: {0}", "ShowTime: часы на экране без дня недели")
    # QuickSlotBar (0.5.13): подсказка под панелью выбора (семена при посадке): "(E to plant)", "(Scroll to change)".
    for k, v in (("plant", "посадить"), ("select", "выбрать")):
        tpl("quickslot/" + k, "({0} to " + k + ")", "({0} — " + v + ")", "QuickSlotBar: клавиша и действие")
    text("quickslot/scroll", "(Scroll to change)", "(Колесо мыши — сменить)", "QuickSlotBar: смена варианта")
    text("quickslot/dpad", "(D-Pad to change)", "(Крестовина — сменить)", "QuickSlotBar: смена варианта на геймпаде")
    tpl("quickslot/skill", "(Skill: {0} {1})", "(Навык: {0} {1})", "QuickSlotBar: для семян нужен навык (Growing)")
    # Повтор действия при удержании (QuickSlotBar: "(LMB to plant) (Hold - Keep planting)"); имя повтора — аргумент
    # QuickSlotBar.Show в Growing.cs. Строчными: стоит после «удерживать —» в шаблоне "{0} (Hold - {1})" из code.json.
    text("quickslot/keep-planting", "Keep planting", "сажать дальше", "QuickSlotBar: повтор посадки при удержании")
    # Гостиница (Hotel.cs): кнопка номера — "<номер>: <цена> per night" или "Room: <цена> per night".
    # Строка управления в режиме перемещения предметов (BuildingSystemMenu.GetButtonInfo): "клавиша)ПОДПИСЬ" через три пробела;
    # обозначение клавиши остаётся как в игре, переводится подпись. "FREE" — только в этой строке (общее "Free" — «Бесплатно»).
    for k, v in (("USE SLOT", "ИСПОЛЬЗОВАТЬ СЛОТ"), ("CHANGE SLOT", "СМЕНИТЬ СЛОТ"),
                 ("HOLD AND MOVE TO ROTATE", "УДЕРЖИВАТЬ И ДВИГАТЬ ДЛЯ ПОВОРОТА"), ("ROTATE OBJECT", "ПОВЕРНУТЬ ОБЪЕКТ"),
                 ("REMOVE OBJECT", "УБРАТЬ ОБЪЕКТ"), ("ROTATION MODE:FREE", "РЕЖИМ ПОВОРОТА:СВОБОДНЫЙ")):
        text("building-hint/" + k, k, v, "BuildingSystemMenu: строка управления в режиме перемещения")
    tpl("building-hint/rotation-mode", "ROTATION MODE:{0}", "РЕЖИМ ПОВОРОТА:{0}", "BuildingSystemMenu: шаг поворота в градусах")
    # Взлом замка (PlayerLockpicking.ConstructLockpickMessage): шесть готовых подсказок; с 26349752 между словами
    # длинное тире. Целиком: иначе фраза собирается из обрывков кода (" — Easy)" и т. п.) по-разному.
    for k, v in (("Effortless", "Пустяк"), ("Easy", "Легко"), ("Moderate", "Средне"), ("Challenging", "Непросто"),
                 ("Difficult", "Сложно"), ("Impossible", "Невозможно")):
        text("lockpick/" + k, "(Lockpick — %s)" % k, "(Взлом — %s)" % v, "PlayerLockpicking: подсказка у запертой двери")
    tpl("lockpick/chance", "(Lockpick — {0})", "(Взлом — {0})", "PlayerLockpicking: на случай нового уровня сложности")
    # Подсказка к требованию улучшения (UpgradeRequirementUI): заголовок, ниже "Подвал: Самодельный".
    text("upgrade/required", "Minimum required upgrade", "Минимальное требуемое улучшение", "UpgradeRequirementUI: подсказка")
    for k, s, t in (("extension-front", "Extension front", "Передняя пристройка"),
                    ("extension-back", "Extension back", "Задняя пристройка"),
                    ("balcony-front", "Balcony front", "Передний балкон"),
                    ("balcony-back", "Balcony back", "Задний балкон")):
        text("upgrade/" + k, s, t, "ApartmentInfoUI: название улучшения")
    # Уведомления ремонта (TenementUpgradeCleanupArea.ReportCleanup, TenementController): ремонт склеивается из
    # "the <улучшение> renovation[ in apartment N]", название улучшения игра пишет строчными.
    text("renovation/cleanup", "Renovation cleanup", "Уборка перед ремонтом", "Notifications: заголовок")
    for k, v in RENOVATIONS.items():
        tpl("renovation/apartment/" + k, "the %s renovation in apartment {0}" % k, "ремонта %s в квартире {0}" % v,
            "TenementUpgradeCleanupArea.GetRenovationText")
        text("renovation/general/" + k, "the %s renovation" % k, "ремонта %s" % v, "TenementUpgradeCleanupArea.GetRenovationText")
    tpl("renovation/furniture", "Furniture moved to your furniture inventory to make way for {0}.",
        "Мебель перенесена в инвентарь мебели, чтобы освободить место для {0}.", "TenementUpgradeCleanupArea")
    tpl("renovation/item", "1 item was packed to make way for {0}.", "1 предмет упакован, чтобы освободить место для {0}.",
        "TenementUpgradeCleanupArea")
    tpl("renovation/items", "{0} items were packed to make way for {1}.", "Упаковано предметов: {0}, чтобы освободить место для {1}.",
        "TenementUpgradeCleanupArea")
    text("tenement/resident-moved", "Resident moved", "Жилец переехал", "TenementController: уведомление, ниже имя жильца")
    tpl("hotel/per-night", "{0} per night", "{0} за ночь", "Hotel: цена номера")
    tpl("hotel/room", "Room: {0} per night", "Номер: {0} за ночь", "Hotel: цена номера без названия")
    # Окно жильца (TenementResidentRentUI): подсказки к требованиям.
    text("tenant/preferred-size", "Preferred size", "Желаемый размер", "TenementResidentRentUI: требование к размеру квартиры")
    tpl("tenant/minimum", "Minimum requirement: {0}", "Минимальное требование: {0}", "TenementResidentRentUI: требование к удобствам")
    # Рецепт, лежащий как предмет, и книга рецептов: название рецепта + RecipeController.GetRecipeEndName.
    tpl("recipe/item", "{0} Recipe", "Рецепт: {0}", "CollectibleRecipe, CollectibleRecipeBook: название рецепта")
    tpl("recipe/3d-model", "{0} 3D Printer Model", "Модель для 3D-принтера: {0}", "CollectibleRecipe: рецепт 3D-принтера")
    tpl("time/clock", "Clock is {0}", "На часах {0}", "Lua TellTimeResponse (варианты 4–5)", "lua")
    tpl("time/now", "Now it's {0}", "Сейчас {0}", "Lua TellTimeResponse (варианты 6–7)", "lua")
    # Без scope: то же "3h" показывает окно предмета (ItemInfoPanel: время чтения, топливо).
    tpl("crime/hours", "{0}h", "{0} ч", "Lua GetSentenceLengthPreArrest; ItemInfoPanel")
    tpl("bank/loan", "{0} with a payment time of {1} months and an interest of {2}%",
        "{0} со сроком выплаты {1} мес. и ставкой {2}%", "Lua GetLoanDetailsDialogue", "lua")
    for k, s, t in (("deposit-denied", "Deposit not allowed", "Внести нельзя"),
                    ("account-frozen", "Account frozen", "Счёт заморожен"),
                    ("deposit-withdraw", "Deposit / Withdraw", "Внести / снять"),
                    ("deposit-and-withdraw", "Deposit And Withdraw", "Внести и снять")):
        text("bank/" + k, s, t, "BankUI.SliderOC / SliderRM: подпись кнопки")
    # Заключение врача о зависимостях (TreatmentAddictions.cs) собирается из этих частей; списки — через " and ".
    tpl("addiction/withdrawal", "Your {0} addiction widthdrawal symptoms are about to start soon", "Скоро начнётся ломка: {0}", "TreatmentAddictions")
    tpl("addiction/high", "You're very addicted to {0}", "Сильная зависимость: {0}", "TreatmentAddictions")
    tpl("addiction/moderate", "You have a moderate {0} addiction", "Умеренная зависимость: {0}", "TreatmentAddictions")
    tpl("addiction/normal", "You have {0}", "У вас {0}", "TreatmentAddictions")
    tpl("list/and", "{0} and {1}", "{0} и {1}", "перечисление из двух частей (TreatmentAddictions и др.)")
    # Врач (DoctorPanel): кнопки "название (цена валюта)" и заключения, которые код склеивает из готовых фраз.
    tpl("doctor/price-oc", "{0} ({1} OC)", "{0} ({1} КМ)", "DoctorPanelSelectionButton: обследование или лечение с ценой")
    tpl("doctor/price-rm", "{0} ({1} RM)", "{0} ({1} РД)", "DoctorPanelSelectionButton: обследование или лечение с ценой")
    for en, ru in DOCTOR_MENTAL.items():
        # TreatmentMentalHealth.GetStatus: состояние + " and "/" but " + рекомендация (она начинается со строчной).
        tpl("doctor/mental/and/" + en, en + " and {0}", ru + ", и {0}", "TreatmentMentalHealth: состояние и рекомендация")
        tpl("doctor/mental/but/" + en, en + " but {0}", ru + ", но {0}", "TreatmentMentalHealth: состояние и рекомендация")
    for en, ru in DOCTOR_APPEND.items():
        tpl("doctor/append/" + en[:40], "{0} " + en, "{0} " + ru, "DoctorPanel: фраза, которую код дописывает через пробел к заключению")
    tpl("doctor/dose-msv", "{0} It's {1} millisieverts.", "{0} {1} миллизиверт.", "TreatmentRadiation: заключение и доза")
    tpl("doctor/dose-sv", "{0} It's {1} sieverts.", "{0} {1} зиверт.", "TreatmentRadiation: заключение и доза")
    # Слоты сохранений (LoadMenu.GetSlotDisplayName): между словом и номером неразрывный пробел, как в игре.
    tpl("save/slot", "Slot {0}", "Слот {0}", "LoadMenu: название слота")
    tpl("save/autosave", "Autosave {0}", "Автосохр. {0}", "LoadMenu: название слота автосохранения")
    tpl("save/corrupted", "Corrupted: {0}", "Повреждено: {0}", "LoadMenu: панель сведений о слоте")

    # Подсказка предмета (ToolTip.cs): строки, которые код собирает сам.
    tpl("tooltip/liquid", "Contains: {0} {1}L/{2}L", "Содержит: {0} {1} л/{2} л", "ToolTip.LiquidDataToString")
    tpl("tooltip/package-ready", "Package {0} ready to be sent", "Посылка «{0}» готова к отправке", "ToolTip.MailableDataToString")
    tpl("tooltip/mail-ready", "Mail {0} ready to be sent", "Письмо «{0}» готово к отправке", "ToolTip.MailableDataToString")
    tpl("tooltip/total-oc", "TOTAL {0} OC", "ИТОГО {0} КМ", "ToolTip.ReceiptDataToString")
    tpl("tooltip/total-rm", "TOTAL {0} RM", "ИТОГО {0} РД", "ToolTip.ReceiptDataToString")
    tpl("tooltip/certificate", "Certificate for {0}", "Сертификат: {0}", "ToolTip.CertificateDataToString")
    tpl("tooltip/certificate-value", "Certificate for {0} at nominal value of {1} OC", "Сертификат: {0}, номинал {1} КМ",
        "ToolTip.CertificateDataToString")
    tpl("tooltip/connectivity", "{0} ,{1}", "{0}, {1}", "ToolTip.ConnectivityDataToString: сети через запятую без пробела")
    # ToolTip.MailableDataToString подставляет ItemMailableData.mailName — внутреннее имя письма из Items.json
    # ("Mail StalburgBankRequestLetter ready to be sent"). Названия короче названий предметов: «Письмо «Запрос…»».
    for k, v in {"StalburgBankRequestLetter": "Запрос в Stalburg Bank", "StalburgBankRequestForm": "Заполненный бланк Stalburg Bank",
                 "ScamInvoice": "Мошеннический счёт"}.items():
        text("mail-name/" + k, k, v, "Items.json: ItemMailableData.mailName")
    # ItemInfoPanel: значки читаемого предмета (интерес, время чтения, рецепты); ItemReadable.Name во всех предметах — "Read".
    for k, v in {"Fascinating": "Захватывающе", "Interesting": "Интересно", "Mildly interesting": "Довольно интересно",
                 "Depressive": "Удручающе", "Boring": "Скучно"}.items():
        text("readable/" + k, k, v, "ItemInfoPanel: подсказка значка интереса у читаемого предмета")
    tpl("readable/time", "Time to read: {0}", "Время чтения: {0}", "ItemInfoPanel: \"Time to \" + ItemReadable.Name + \": 1.5h\"")
    tpl("readable/recipes", "Contains ~{0} recipes", "Рецептов внутри: ~{0}", "ItemInfoPanel: число рецептов в книге")
    tpl("tooltip/required-skill", "Required skill: <b>{0} {1}</b>", "Нужный навык: <b>{0} {1}</b>", "ToolTip.Activate(TaskItem): чертёж")
    # Кнопка окна строительства (ShopBaseUI): то же с переводом строки после двоеточия.
    tpl("shop/required-skill", "Required skill: \n<b>{0} {1}</b>", "Нужный навык:\n<b>{0} {1}</b>",
        "ShopBaseUI: кнопка чертежа без нужного навыка")
    tpl("tooltip/required-in-apartment", "Required in: Apartment {0} {1}", "Нужно для: квартира {0}, {1}",
        "TenementController.CreateMarkedItemToolTipText: отмеченное улучшение квартиры")
    tpl("money/not-enough", "Not enough {0}", "Недостаточно {0}", "MoneySliderPanel")
    # Модификаторы станков (ModifierUI.cs): значок под окном станка и его подсказка.
    for k, v in MODIFIERS.items():
        text("modifier/" + k, "Modifier: " + k, "Модификатор: " + v, "ModifierUI.UpdateModifierInfo (RecipeCondition)")
    for k, v in CONDITIONS.items():
        text("condition/" + k, k, v, "RecipeInfoUI: список нужных и исключающих модификаторов (RecipeCondition)"
             + ("; уровень улучшения (UpgradeType)" if k in LEVELS else ""))
    # "Advanced" в создании персонажа — кнопка «Дополнительно»: строка ui.json со scope этого объекта.

    # Улучшения доходного дома (TenementUpgrade.GetName, TenementUpgradeProgress): имя уровня отдельно
    # (окно улучшения, "Current upgrade: Shabby") и в названии и описании задачи ремонта, где игра пишет его строчными
    # между номером квартиры и тем, что улучшается: "Apt 1 shabby bathroom", "Tenement shabby courtyard".
    for k, v in LEVELS.items():
        if k not in LEVELS_ELSEWHERE and k not in CONDITIONS:
            text("upgrade-level/" + k, k, v, "TenementUpgrade.GetName: уровень улучшения (UpgradeType)")
        low = k.lower()
        tpl("upgrade-task/tenement/" + k, "Tenement %s {0}" % low, "Доходный дом: {0} — «%s»" % v,
            "TenementUpgradeProgress.AddGeneral: название задачи ремонта")
        tpl("upgrade-task/apartment/" + k, "Apt {0} %s {1}" % low, "Кв. {0}: {1} — «%s»" % v,
            "TenementUpgradeProgress.AddApartment: название задачи ремонта")
        tpl("upgrade-task/tenement-ordered/" + k, "You ordered a tenement %s {0} upgrade from {1}" % low,
            "Вы заказали у {1} улучшение доходного дома: {0} — «%s»" % v, "TenementUpgradeProgress.AddGeneral: описание задачи ремонта")
        tpl("upgrade-task/apartment-ordered/" + k, "You ordered an apartment {0} %s {1} upgrade from {2}" % low,
            "Вы заказали у {2} улучшение квартиры {0}: {1} — «%s»" % v, "TenementUpgradeProgress.AddApartment: описание задачи ремонта")

    # Срок улучшения (TenementUpgrade.GetTimeString, окно улучшения): "2 days ", "1 day ", "12 hours ", "2d 5h ".
    # "{0} days" — общий шаблон из code.json; строки вида "Almost every day" переведены целиком и до шаблонов не доходят.
    tpl("upgrade-time/hours", "{0} hours", "{0} ч", "TenementUpgrade.GetTimeString: срок улучшения")
    tpl("upgrade-time/day", "{0} day", "{0} дн.", "TenementUpgrade.GetTimeString: срок улучшения")
    tpl("upgrade-time/days-hours", "{0}d {1}h", "{0} дн. {1} ч", "TenementUpgrade.GetTimeString: срок улучшения")
    # Остаток времени процесса (TimeOfDayAzure.GetCurrentTime): "2d", "5h", "52m", полная форма "1d 2h 5m".
    tpl("time-left/days", "{0}d", "{0} дн.", "TimeOfDayAzure.GetCurrentTime: остаток времени")
    tpl("time-left/minutes", "{0}m", "{0} мин", "TimeOfDayAzure.GetCurrentTime: остаток времени")
    tpl("time-left/hours-minutes", "{0}h {1}m", "{0} ч {1} мин", "TimeOfDayAzure.GetCurrentTime: остаток времени")
    tpl("time-left/full", "{0}d {1}h {2}m", "{0} дн. {1} ч {2} мин", "TimeOfDayAzure.GetCurrentTime: остаток времени")
    # Окно станка (ManufacturingProcessInfo, ManufacturingPowerUI): объём "5L", топливо "7,2h/12h", кнопка остановки.
    tpl("manufacturing/liters", "{0}L", "{0} л", "ManufacturingProcessInfo: количество жидкости")
    tpl("manufacturing/fuel", "{0}h/{1}h", "{0} ч/{1} ч", "ManufacturingPowerUI: остаток топлива")
    text("manufacturing/start", "Start", "Начать", "ManufacturingProcessPanel.SetImageAndButton: кнопка запуска процесса")
    text("manufacturing/abort", "Abort", "Прервать", "ManufacturingProcessPanel: кнопка остановки процесса")
    # Гостиница (Hotel.cs): срок аренды "1 night: 42 OC" … "7 nights: 294 OC".
    tpl("hotel/night-1", "1 night: {0}", "1 ночь: {0}", "Hotel: срок и цена номера")
    for n in range(2, 8):
        word = "ночи" if n < 5 else "ночей"
        tpl("hotel/nights-%d" % n, "%d nights: {0}" % n, "%d %s: {0}" % (n, word), "Hotel: срок и цена номера")
    # CollectiblePackage.UpdateTitle: название посылки и число предметов в ней ("Package (3 items)").
    tpl("package/items", "{0} ({1} items)", "{0} (предметов: {1})", "CollectiblePackage: посылка из нескольких предметов")
    # Minitrain.GetControlsText: "W)MOVE FORWARD   S)MOVE BACKWARDS   Left CTRL)NEUTRAL   Space)BRAKE   E)EXIT" (EXIT — в таблицах).
    # EditableSign: UseText "(Editing. Press '<клавиша>' to finish)" — правка надписи на табличке.
    tpl("sign/editing", "Editing. Press '{0}' to finish", "Редактирование. Нажмите «{0}», чтобы закончить",
        "EditableSign: подсказка во время правки надписи")
    # Crime.CreateNotifications: "Crime committed:" + "<вид> +<очки>"; вид — имя Crime.CrimeType или его [Description].
    # Шаблон на каждый вид: общий "{0} +{1}" подошёл бы любой строке с плюсом.
    for k, v in {"Unspecified": "Прочее", "Theft": "Кража", "Violence": "Насилие", "Fraud": "Мошенничество",
                 "Prison Escape": "Побег из тюрьмы", "Administrative": "Административное", "Animal Cruelty": "Жестокое обращение с животными",
                 "Trespassing": "Незаконное проникновение", "Burglary": "Кража со взломом", "Harassment": "Приставания",
                 "Vandalism": "Вандализм", "Terrorism": "Терроризм"}.items():
        tpl("crime/" + k, k + " +{0}", v + " +{0}", "Crime: уведомление о преступлении")
    for k, v in {"MOVE FORWARD": "ВПЕРЁД", "MOVE BACKWARDS": "НАЗАД", "NEUTRAL": "НЕЙТРАЛЬ", "BRAKE": "ТОРМОЗ"}.items():
        text("minitrain/" + k, k, v, "Minitrain: строка управления вагонеткой")
    # ManufacturingPowerUI.GetUnitString: text + power + " W" (знак "+" и число — одна склейка, code_strings её пропускает);
    # "{0} kW" — в code.json.
    tpl("power/W", "{0} W", "{0} Вт", "ManufacturingPowerUI.GetUnitString")
    tpl("power/MW", "{0} MW", "{0} МВт", "ManufacturingPowerUI.GetUnitString")
    # LiquidStoragePanelUI.UpdateFill: "External " + название жидкости строчными + " source" — без падежа, через двоеточие.
    tpl("liquid/external-source", "External {0} source", "Внешний источник: {0}", "LiquidStoragePanelUI: внешний источник жидкости")

    for k, v in TALK_TITLES.items():
        text("talk/" + k, k, v, "InteractableTalk.title или имя актёра диалога: подпись собеседника, не имя")
    for k, v in OWNER_NAMES.items():
        text("owner/" + k, k, v, "Character.FullName владельца в подсказке предмета: \"Stolen - <владелец>\", не имя человека")

    # Строки одного места (scope): общий перевод того же текста здесь не подходит.
    # Заставка интро: "OPEN SEWER" собрана из двух надписей с центрами под половинками английской фразы.
    # Русские слова длиннее — вторую половину сдвигают пробелы в начале (подобрано в игре: половинки потом разъезжаются).
    scoped("object/intro-open", "object:Text Screen/OPEN", "OPEN", "ОТКРЫТАЯ",
           "Интро (level1, Main/Text Screen/OPEN): левая половина надписи «OPEN SEWER»; вывеска \"OPEN\" — «ОТКРЫТО»")
    scoped("object/intro-sewer", "object:Text Screen/SEWER", "SEWER", "      КЛОАКА",
           "Интро (level1, Main/Text Screen/SEWER): правая половина надписи «OPEN SEWER»")
    # Круглая кнопка в окне предмета вмещает около пяти букв в строке.
    # Табличка "Private" на двери (level77, меловой шрифт): общий перевод «Личное» — от звания Private Lötjönen.
    scoped("object/private-sign", "object:apartment_sign_001_custom_text/text", "Private", "Не входить",
           "Табличка на двери (apartment_sign_001_custom_text)")
    scoped("object/drop-button", "object:Drop button/ButtonText", "Drop", "Бро-\nсить",
           "Окно предмета: круглая кнопка Drop (Info Panel/.../Buttons/Drop button)")
    # Подсказка UseText на лестнице "(Drop)"; у UseText scope action (см. TmpLocalizer).
    # WorkableResourceSource.actiontitle: "(Топор: Chop)" — действие инструмента; общее "Mine" — существительное «Шахта».
    scoped("action/resource-chop", "action", "Chop", "Рубить", "WorkableResourceSource: действие инструмента")
    scoped("action/resource-mine", "action", "Mine", "Добывать", "WorkableResourceSource: действие инструмента")
    scoped("action/ladder-drop", "action", "Drop", "Спрыгнуть", "InteractableLadder: UseText \"(Drop)\" — слезть с лестницы")
    # Игровой автомат: кнопки фиксации барабана (заголовок "Lock") подписаны именем SlotMachineHelper.LockStatuses;
    # в общем словаре "Left"/"Right" — направления управления («Влево»).
    for k, v in {"Left": "Левый барабан", "Center": "Центральный барабан", "Right": "Правый барабан"}.items():
        scoped("action/slot-lock/" + k, "action", k, v, "SlotMachineGameplay: подсказка кнопки фиксации барабана")
        scoped("action/slot-locked/" + k, "action", k + " locked", v + " зафиксирован", "SlotMachineGameplay: барабан зафиксирован")
    # Заголовок этих кнопок — "Lock"; в общем словаре это глагол для дверей «Запереть». У заголовка UseText scope usetitle.
    scoped("usetitle/slot-lock", "usetitle", "Lock", "Фиксация", "SlotMachineGameplay: заголовок кнопки фиксации барабана (UseText)")
    scoped("usetitle/iv-bag", "usetitle", "IV Bag", "Капельница", "level6: InteractableRelay:title")
    scoped("usetitle/parcel", "usetitle", "Parcel", "Посылка", "InteractableRelay:title (посылка в ячейке)")
    # InteractableFurnitureDisplay добавляет к названию цену и остаток товара.
    ctx = "InteractableFurnitureDisplay.UpdateUseMessage: ценник мебели"
    tpl("furniture-display/rm", "{0} - {1} RM", "{0} — {1} РД", ctx, "usetitle")
    tpl("furniture-display/oc", "{0} - {1} OC", "{0} — {1} КМ", ctx, "usetitle")
    tpl("furniture-display/both", "{0} - {1} RM, {2} OC", "{0} — {1} РД, {2} КМ", ctx, "usetitle")
    tpl("furniture-display/in-stock", "{0} - In stock: {1}", "{0} — в наличии: {1}", ctx, "usetitle")
    tpl("furniture-display/out-of-stock", "{0} - Out of Stock", "{0} — нет в наличии", ctx, "usetitle")
    scoped("furniture-display/cashier", "action", "See cashier to purchase", "Обратитесь к кассиру",
           "InteractableFurnitureDisplay: подсказка для выставочного товара")
    scoped("action/receipt-machine-empty", "action", "Nothing to Process", "Нечего обработать",
           "level111: Button:_Lock.overrideLockMessage (аппарат для чеков)")
    tpl("modifier/efficiency", "Efficiency: {0}%", "Эффективность: {0}%", "ModifierUI.UpdateQualityModifierInfo")
    text("modifier/efficiency-details", "Affects working speed, output quality and fuel economy",
         "Влияет на скорость работы, качество продукции и расход топлива", "ModifierUI.UpdateQualityModifierInfo")
    tpl("modifier/fuel", "Fuel efficiency: {0}%", "Экономия топлива: {0}%", "ModifierUI.UpdateBurnTimeFactorModifierInfo")
    tpl("modifier/capacity", "Capacity: {0} liters", "Объём: {0} л", "ModifierUI.UpdateCapacityModifierInfo")
    text("modifier/manual", "Manually operated (Requires player presence)", "Ручное управление (нужно присутствие игрока)",
         "ModifierUI.UpdateManualModifier")
    text("modifier/upgrades", "Applied upgrades:", "Установленные улучшения:", "ModifierUI.UpdateUpgradesModifierInfo")
    # Кровать (Sleep.GetTitle): "<название> — <удобство>[, <безопасность>]". Отдельные шаблоны, чтобы слова
    # вроде "Okay" не брали перевод из других мест.
    for k, v in COMFORT.items():
        tpl("sleep/" + k, "{0} — " + k, "{0} — " + v, "Sleep.GetTitle: удобство кровати")
        for s, sv in SAFETY.items():
            tpl("sleep/%s/%s" % (k, s), "{0} — %s, %s" % (k, s), "{0} — %s, %s" % (v, sv), "Sleep.GetTitle: удобство и безопасность")
    # Счета (Item.GetItemTitle, InvoiceController и др.): кому платить приходит из разных мест и хранится в сохранении.
    tpl("invoice/title", "Invoice - {0}: {1} {2}", "Счёт — {0}: {1} {2}", "Item.GetItemTitle: счёт")
    tpl("invoice/expired", "Expired Invoice - {0}", "Просроченный счёт — {0}", "Item.GetItemTitle: просроченный счёт")
    tpl("invoice/reminder", "REMINDER: {0}", "НАПОМИНАНИЕ: {0}", "InvoiceController.SendReminder")
    tpl("invoice/collateral", "Rent collateral: {0}", "Залог за аренду: {0}", "TenementController: залог жильца")
    tpl("invoice/downpayment", "{0}: Debt Downpayment", "{0}: взнос по долгу", "Money: банковский долг")
    text("invoice/jorma", "Jorma's protection services", "Охранные услуги Jorma", "SleepEventController: счёт за «охрану»")
    # Навыки (PlayerStats.PlayerSkillType): окно персонажа показывает skill.Type.ToString(), уведомления — тоже.
    for k, v in SKILLS.items():
        text("skill/" + k, k, v, "PlayerStats.PlayerSkillType: название навыка")
    text("skill/none-details", "You couldn't learn a new skills", "Не удалось изучить новые навыки", "PlayerStats.NoNewSkillsNotification")
    # Сложность (DifficultyController.difficulties[].difficultyName) — род как у «сложность».
    text("difficulty/casual", "Casual", "Лёгкая", "DifficultyUI: название сложности")
    # Подсказки взаимодействия (UseText оборачивает подпись в скобки). Отдельно от "Enter"/"Interact" — названий клавиш и действий.
    text("use/enter", "(Enter)", "(Войти)", "DoorChangelevel: useMessage = \"Enter\"")
    text("use/interact", "(Interact)", "(Взаимодействовать)", "InteractableTalk: useMessage = \"Interact\"")
    # Вкладка и кнопка меню модов (их добавляет Obenseuer Modding Framework) и заголовки титров.
    text("menu/mods", "Mods", "Моды", "ObenseuerCore: вкладка MODS в меню игры и кнопка главного меню")
    text("credits/loiste", "Loiste Interactive is:", "Loiste Interactive — это:", "Титры (Credits)")
    text("credits/thanks", "Thanks to the following contributors for participating in the development of this game:",
         "Спасибо всем, кто участвовал в разработке игры:", "Титры (Credits)")

    # Строки из объектов, у которых UnityPy не читает дерево типов (tools/extract/scan_raw.py). Имён полей там нет,
    # поэтому сюда отобраны только видимые названия: счета и письма RandommailSender, станки, грядки, полки магазинов,
    # причины смерти DamageType.
    for group, table in RAW_TITLES.items():
        for k, v in table.items():
            text("raw/%s/%s" % (group, k), k, v, "scan_raw.py: " + group)
    return out


def main():
    path = os.path.join(ROOT, "translations", "manual.json")
    catalog_io.write(path, "manual", entries(), "25969064")
    print("manual.json:", len(entries()))


if __name__ == "__main__":
    main()
