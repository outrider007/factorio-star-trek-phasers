# Canon / fan terminology overrides, applied by gen_locales.py AFTER tools/locale_data_*.py.
# Sources: Memory Alpha language editions (memory-alpha.fandom.com/<lang>/wiki/...), checked 2026-12-01:
#   cs  Phaser, Phaser typ I/II/III, phaserová puška, omráčit / zabít, Fotonové torpédo
#   de  Phaser Typ 1/2/3, Phasergewehr, betäuben, desintegrieren, Phaserüberladung, Phaserphalanx
#   es  Fáser, rifle fáser, "modo aturdir" / "modo matar", Torpedo de Fotón
#   fr  Phaseur, fusil phaseur, mode paralysie, Torpille à photons          (already matched, no change)
#   it  Phaser, fucile phaser, stordimento, disintegrazione                 (already matched, no change)
#   ja  フェイザー, タイプI/II/IIIフェイザー, 麻痺 (stun) ... 気化 (vaporise), フェイザー・タレット, 魚雷ランチャー
#   nl  Faser, Fotontorpedo
#   pl  Fazer, Fazer Typ-3 / fazer karabin, ogłuszyć, dezintegracja         (already matched, no change)
#   pt  Fêiser, Torpedo fotônico (Brazilian edition -> pt-BR)
# Without a Memory Alpha edition, common fan usage: zh-CN 相位枪 / 相位炮, zh-TW 相位槍 / 相位砲, fi faaseri.
# REPLACE: ordered substring replacements in every string of that language; OVERRIDE: exact values per key.

REPLACE = {
    "nl": [("Phasers", "Fasers"), ("phasers", "fasers"), ("Phaser", "Faser"), ("phaser", "faser")],
    "pt-BR": [("Phasers", "Fêiseres"), ("phasers", "fêiseres"), ("Phaser", "Fêiser"), ("phaser", "fêiser"),
              ("torpedos de fótons", "torpedos fotônicos"), ("Torpedos de fótons", "Torpedos fotônicos"),
              ("torpedo de fótons", "torpedo fotônico"), ("Torpedo de fótons", "Torpedo fotônico")],
    "es-ES": [("Lanzatorpedos de fotones", "Lanzatorpedos de fotón"), ("torpedos de fotones", "torpedos de fotón"),
              ("Torpedos de fotones", "Torpedos de fotón"), ("torpedo de fotones", "torpedo de fotón"),
              ("Torpedo de fotones", "Torpedo de fotón")],
    "fi": [("Fasseri", "Faaseri"), ("fasseri", "faaseri")],
    "zh-CN": [("相位器", "相位枪"), ("相位枪炮塔", "相位炮塔"), ("相位枪阵列", "相位炮阵列"), ("眩晕", "击晕")],
    "zh-TW": [("相位槍砲塔", "相位砲塔"), ("相位槍陣列", "相位砲陣列"), ("暈眩", "擊暈")],
    "de": [("Das Typ-3-Kompressionsphasergewehr", "Das Kompressions-Phasergewehr Typ 3"),
           ("einem überlasteten Phaser", "einem überladenen Phaser"),
           ("absichtlich überlasteter Phaser", "absichtlich überladener Phaser"),
           ("Phaserbank", "Phaserphalanx"), ("Phaserbänke", "Phaserphalanxen")],
    "ja": [("フェイザー・タワー", "フェイザー・タレット"), ("スタン", "麻痺"), ("分解", "気化")],
}

OVERRIDE = {
    "de": dict(t1="Handphaser Typ 1", t2="Phaserpistole Typ 2", t3="Kompressions-Phasergewehr Typ 3",
               gre="Phaserüberladungs-Granate", lgre="Überladungsgranate",
               lt1="Phaser Typ 1", lt2="Phaser Typ 2", lt3="Phasergewehr Typ 3",
               n3="Photonentorpedos und Phaserphalanxen"),
    "ja": dict(t1="タイプIフェイザー", t2="タイプIIフェイザー", t3="タイプIII圧縮フェイザー・ライフル",
               lt1="タイプIフェイザー", lt2="タイプIIフェイザー", lt3="タイプIIIフェイザー・ライフル",
               lau="光子魚雷ランチャー", stun="麻痺", kill="殺傷", dis="気化"),
}

# Klingon setting description: the bracket now shows the name in the player's own language, not English.
KLINGON_NATIVE = {'af': ('met die Engelse term in hakies', 'met die naam in jou taal in hakies'),
    'ar': ('مع المصطلح الإنجليزي بين قوسين', 'مع الاسم بلغتك بين قوسين'),
    'be': ('з англійскім тэрмінам у дужках', 'з назвай на вашай мове ў дужках'),
    'bg': ('с английския термин в скоби', 'с името на вашия език в скоби'),
    'ca': ('amb el terme anglès entre parèntesis', 'amb el nom en el teu idioma entre parèntesis'),
    'da': ('med den engelske term i parentes', 'med navnet på dit sprog i parentes'),
    'de': ('mit dem englischen Begriff in Klammern', 'mit dem Namen in deiner Sprache in Klammern'),
    'el': ('με τον αγγλικό όρο σε παρένθεση', 'με το όνομα στη γλώσσα σας σε παρένθεση'),
    'eo': ('kun la angla termino en krampoj', 'kun la nomo en via lingvo en krampoj'),
    'es-ES': ('con el término inglés entre paréntesis', 'con el nombre en tu idioma entre paréntesis'),
    'et': ('ingliskeelne termin sulgudes', 'nimi sinu keeles sulgudes'),
    'eu': ('ingelesezko terminoa parentesi artean', 'zure hizkuntzako izena parentesi artean'),
    'fa': ('و واژه انگلیسی را در پرانتز می\u200cآورد', 'و نام را به زبان شما در پرانتز می\u200cآورد'),
    'fi': ('englanninkielinen termi sulkeissa', 'nimi omalla kielelläsi sulkeissa'),
    'fil': ('kasama ang terminong Ingles sa panaklong', 'kasama ang pangalan sa iyong wika sa panaklong'),
    'fr': ('avec le terme anglais entre parenthèses', 'avec le nom dans votre langue entre parenthèses'),
    'fy-NL': ('mei de Ingelske term tusken heakjes', 'mei de namme yn dyn taal tusken heakjes'),
    'ga-IE': ('leis an téarma Béarla idir lúibíní', 'leis an ainm i do theanga féin idir lúibíní'),
    'he': ('עם המונח באנגלית בסוגריים', 'עם השם בשפה שלכם בסוגריים'),
    'hr': ('s engleskim pojmom u zagradi', 's nazivom na vašem jeziku u zagradi'),
    'hu': ('az angol kifejezéssel zárójelben', 'a saját nyelveden szereplő névvel zárójelben'),
    'id': ('dengan istilah Inggris dalam tanda kurung', 'dengan nama dalam bahasa Anda di dalam tanda kurung'),
    'is': ('með enska heitinu í sviga', 'með heitinu á þínu tungumáli í sviga'),
    'it': ('con il termine inglese tra parentesi', 'con il nome nella tua lingua tra parentesi'),
    'ja': ('英語の用語を括弧内に併記します', 'あなたの言語での名称を括弧内に併記します'),
    'ka': ('ინგლისური ტერმინით ფრჩხილებში', 'თქვენს ენაზე სახელით ფრჩხილებში'),
    'kk': ('ағылшынша термин жақшада', 'сіздің тіліңіздегі атауы жақшада'),
    'ko': ('괄호 안에 영어 용어를 함께 적습니다', '괄호 안에 사용 중인 언어의 이름을 함께 적습니다'),
    'lt': ('angliškas terminas skliaustuose', 'pavadinimas jūsų kalba skliaustuose'),
    'lv': ('angļu termins iekavās', 'nosaukums jūsu valodā iekavās'),
    'nl': ('met de Engelse term tussen haakjes', 'met de naam in jouw taal tussen haakjes'),
    'no': ('med den engelske termen i parentes', 'med navnet på ditt språk i parentes'),
    'pl': ('z angielskim określeniem w nawiasie', 'z nazwą w twoim języku w nawiasie'),
    'pt-BR': ('com o termo em inglês entre parênteses', 'com o nome no seu idioma entre parênteses'),
    'pt-PT': ('com o termo inglês entre parênteses', 'com o nome no seu idioma entre parênteses'),
    'ro': ('cu termenul englez între paranteze', 'cu numele în limba ta între paranteze'),
    'ru': ('с английским термином в скобках', 'с названием на вашем языке в скобках'),
    'sk': ('s anglickým pojmom v zátvorke', 's názvom vo vašom jazyku v zátvorke'),
    'sl': ('z angleškim izrazom v oklepaju', 'z imenom v vašem jeziku v oklepaju'),
    'sq': ('me termin anglisht në kllapa', 'me emrin në gjuhën tënde në kllapa'),
    'sr': ('са енглеским појмом у загради', 'са називом на вашем језику у загради'),
    'sv-SE': ('med den engelska termen inom parentes', 'med namnet på ditt språk inom parentes'),
    'th': ('พร้อมศัพท์ภาษาอังกฤษในวงเล็บ', 'พร้อมชื่อในภาษาของคุณในวงเล็บ'),
    'tr': ('İngilizce karşılığı parantez içinde yazılır', 'kendi dilinizdeki adı parantez içinde yazılır'),
    'uk': ('з англійським терміном у дужках', 'з назвою вашою мовою в дужках'),
    'vi': ('kèm thuật ngữ tiếng Anh trong ngoặc', 'kèm tên bằng ngôn ngữ của bạn trong ngoặc'),
    'zh-CN': ('并在括号中附上英文术语', '并在括号中附上你所用语言的名称'),
    'zh-TW': ('並在括號中附上英文術語', '並在括號中附上你所用語言的名稱')}
for _lang, _pair in KLINGON_NATIVE.items():
    REPLACE.setdefault(_lang, []).append(_pair)
