from html import escape
from hashlib import sha256
from pathlib import Path

from content import (
    CARGO_CHECKLIST, CARGO_COST, CONTACT_CHECKLIST, CONTACT_FLOW, CONTACT_SCENARIOS,
    HOME_SCENARIOS, TERMS, TRANSFER_CHECKLIST,
    TRANSFER_COMPARISON, WALLET_CHECKLIST, WALLET_COMPARISON, WALLET_ISSUES,
)

DIST = Path(__file__).parent / "public"

ICONS = {
    "mark": '<path d="M3 18.5 10.2 5h4.5L7.5 18.5Z" fill="currentColor" stroke="none"/><path d="M11 18.5 18.1 5h2.7l-.2 5-4.3 8.5Z" fill="currentColor" stroke="none"/>',
    "telegram": '<path d="m21 4-3 16-6-4.5-3 3v-5.2L21 4 6 12.5l-3-1.2L21 4Z" stroke-linejoin="round"/>',
    "chat": '<path d="M20 11.5a7.8 7.8 0 0 1-7.8 7.8H5l1.3-3.4a7.8 7.8 0 1 1 13.7-4.4Z"/><path d="M9 12h6"/>',
    "chevron": '<path d="m9 5 7 7-7 7"/>',
    "menu": '<path d="M4 8h16M4 16h16"/>',
    "transfer": '<path d="M3 8h16m-4-4 4 4-4 4M21 16H5m4-4-4 4 4 4"/>',
    "wallet": '<rect x="5" y="2.5" width="14" height="19" rx="3"/><path d="M10 17.5h4m-4-11h4"/>',
    "cargo": '<path d="m12 3 8 4.5v9L12 21l-8-4.5v-9L12 3Zm0 9v9m-8-13.5 8 4.5 8-4.5m-12-2.3 8 4.5"/>',
    "calc": '<rect x="5" y="3" width="14" height="18" rx="3"/><path d="M8 7h8m-8 4h1m6 0h1m-8 4h1m6 0h1"/>',
    "pin": '<path d="M18.5 10c0 5-6.5 10-6.5 10s-6.5-5-6.5-10a6.5 6.5 0 1 1 13 0Z"/><circle cx="12" cy="10" r="2"/>',
    "brief": '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="M7 10h10m-10 4h6"/>',
    "check": '<path d="m5 12 4.5 4.5L19 7"/>',
    "plus": '<path d="M5 12h14M12 5v14"/>',
    "close": '<path d="m6 6 12 12M18 6 6 18"/>',
    "compass": '<circle cx="12" cy="12" r="9"/><path d="m15.6 8.4-2.2 5-5 2.2 2.2-5Z"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 2"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="m4 7 8 6 8-6"/>',
    "phone": '<path d="M7.2 3.5 10 7.3 8.2 9.5c1.3 2.5 3.8 4.9 6.3 6.2l2.2-1.8 3.8 2.9-.8 3c-.2.7-.9 1.2-1.7 1.2C9.7 20.5 3.5 14.3 3 6c0-.8.5-1.5 1.2-1.7l3-.8Z"/>',
}

SERVICES = {
    "transfers": {
        "name": "Переводы", "title": "Денежные переводы в Китай", "short": "Переводы в Китай", "category": "Платежи в Китай", "icon": "transfer",
        "description": "Инвойсы, 1688, Alibaba и банковские счета.",
        "intro": "Оплата поставщиков и переводы на китайские счета. Согласуем сумму до оплаты.",
        "image_alt": "Символы рубля и юаня",
        "options": [
            ("Оплата инвойса", "Пришлите счёт с суммой и данными получателя."),
            ("Перевод на банковский счёт", "Укажите сумму и тип получателя."),
            ("Заказы на 1688 и Alibaba", "Пришлите ссылку на заказ или счёт продавца."),
        ],
        "faq": [
            ("Что нужно для расчёта платежа?", "Укажите сумму, назначение платежа и тип получателя. Если поставщик выставил инвойс, сообщите это менеджеру."),
            ("Когда я узнаю курс и комиссию?", "Менеджер сообщит курс, возможную комиссию и итог в рублях до согласования оплаты."),
            ("Можно оплатить счёт от фабрики?", "Отправьте параметры инвойса. Менеджер проверит реквизиты и скажет, доступна ли оплата по этому счёту."),
        ],
    },
    "wallets": {
        "name": "Пополнения", "title": "Пополнение Alipay и WeChat Pay", "short": "Пополнение кошельков", "category": "Alipay и WeChat Pay", "icon": "wallet",
        "description": "Alipay и WeChat Pay для покупок и поездок.",
        "intro": "Выберите кошелёк и сумму в юанях. Рассчитаем стоимость в рублях.",
        "image_alt": "Alipay, WeChat Pay и обмен рублей на юани",
        "options": [
            ("Alipay", "Для покупок и переводов через Alipay."),
            ("WeChat Pay", "Для расходов и переводов в WeChat."),
            ("Пополнение для близких", "Пополнение кошелька студента или родственника."),
        ],
        "faq": [
            ("Нужен ли пароль от кошелька?", "Для расчёта и пополнения пароли и одноразовые коды не требуются."),
            ("Что делать, если кошелёк новый?", "Сообщите об этом в заявке. Возможность зачисления может зависеть от статуса аккаунта и ограничений платёжной системы."),
            ("Можно пополнить кошелёк другого человека?", "Укажите это в заявке. Менеджер уточнит, каким способом можно зачислить нужную сумму получателю."),
        ],
    },
    "cargo": {
        "name": "Карго", "title": "Карго из Китая в Россию", "short": "Карго из Китая", "category": "Доставка из Китая", "icon": "cargo",
        "description": "Доставка товаров от поставщика в ваш город.",
        "intro": "Укажите товар, города и параметры груза. Подберём маршрут и рассчитаем доставку.",
        "image_alt": "Контейнер, посылки и грузовой автомобиль",
        "options": [
            ("Доставка от поставщика", "Укажите города, товар и размеры упаковки."),
            ("Грузы от нескольких продавцов", "Уточним возможность объединить заказы разных продавцов."),
            ("Образцы и партии", "Рассчитаем образцы или оптовую партию по её параметрам."),
        ],
        "faq": [
            ("Как рассчитывается стоимость карго?", "На расчёт влияют маршрут, вид товара, вес, объём и упаковка. Если поставщик ещё не упаковал груз, начните с ориентировочных параметров."),
            ("Что делать, если я не знаю вес и объём?", "Попросите поставщика назвать вес брутто, число коробок и размеры каждой упаковки. Можно оставить заявку с теми данными, которые уже есть."),
            ("Когда станет известен срок доставки?", "Менеджер уточнит ориентир по срокам после проверки маршрута, параметров груза и условий отправки."),
        ],
    },
}

TG = "https://t.me/algo_cny"
EMAIL = "info@algocny.pro"
PHONE = "+7 934 401-06-94"
PHONE_HREF = "+79344010694"
RUSPROFILE = "https://www.rusprofile.ru/id/1264700013588"
COMPANY = "ООО «Алгоритм»"
INN = "4707064824"
KPP = "470701001"
OGRN = "1264700013588"
LEGAL_ADDRESS = "Ленинградская область, Ломоносовский район, д. Пески, пер. Складской, зд. 8, помещ. 18Н"

YANDEX_METRIKA = '''<!-- Yandex.Metrika counter -->
<script>
  (function(m,e,t,r,i,k,a){
    m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};
    m[i].l=1*new Date();
    for (var j=0;j<document.scripts.length;j++){if(document.scripts[j].src===r){return;}}
    k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a);
  })(window,document,'script','https://mc.yandex.ru/metrika/tag.js?id=114783833','ym');

  ym(114783833,'init',{ssr:true,webvisor:true,clickmap:true,ecommerce:'dataLayer',referrer:document.referrer,url:location.href,accurateTrackBounce:true,trackLinks:true});
</script>
<!-- /Yandex.Metrika counter -->'''

YANDEX_METRIKA_NOSCRIPT = '''<!-- Yandex.Metrika counter -->
<noscript><div><img src="https://mc.yandex.ru/watch/114783833" style="position:absolute;left:-9999px" alt=""></div></noscript>
<!-- /Yandex.Metrika counter -->'''


def icon(name, cls=""):
    return f'<svg class="{cls}" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'


def asset_url(name):
    digest = sha256((DIST / "assets" / name).read_bytes()).hexdigest()[:10]
    return f"assets/{name}?v={digest}"


def brand():
    return (
        '<a class="brand" href="./" aria-label="АлгоКитай, на главную">'
        '<img src="assets/algokitai-logo.png" alt="АлгоКитай" width="594" height="144">'
        '</a>'
    )


def navigation(active):
    links = "".join(
        f'<a href="{key}.html"{" aria-current=\"page\"" if active == key else ""}>{service["name"]}</a>'
        for key, service in SERVICES.items()
    )
    return links + f'<a href="contacts.html"{" aria-current=\"page\"" if active == "contacts" else ""}>Контакты</a>'


def header(active):
    return f'''
<a class="skip" href="#main">К содержанию</a>
<header class="site-header">
  <div class="shell header-inner">
    {brand()}
    <nav class="main-nav" id="main-nav" aria-label="Основное меню">{navigation(active)}</nav>
    <div class="header-actions">
      <a class="button compact telegram" href="{TG}" target="_blank" rel="noopener" data-telegram>{icon("telegram")} Telegram</a>
      <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="main-nav" aria-label="Открыть меню">{icon("menu")}</button>
    </div>
  </div>
</header>'''


def footer():
    return f'''
<footer class="site-footer">
  <div class="shell">
    <div class="footer-top">
      <div>{brand()}<p>Платежи в Китай и доставка грузов в Россию.</p></div>
      <nav aria-label="Услуги и контакты">{navigation("")}</nav>
      <div class="footer-contacts" aria-label="Контактные данные">
        <a class="footer-contact" href="tel:{PHONE_HREF}">{icon("phone")} {PHONE}</a>
        <a class="footer-contact" href="mailto:{EMAIL}">{icon("mail")} {EMAIL}</a>
        <a class="footer-contact" href="{TG}" target="_blank" rel="noopener" data-telegram>{icon("telegram")} @algo_cny</a>
        <a class="footer-contact max-link" href="#" target="_blank" rel="noopener" data-max hidden>{icon("chat")} MAX</a>
      </div>
    </div>
    <div class="footer-bottom">
      <div class="footer-company"><strong>{COMPANY}</strong><span>ИНН {INN} · ОГРН {OGRN}</span></div>
      <nav class="footer-documents" aria-label="Компания и документы">
        <a href="./#about">О нас</a>
        <a href="privacy.html">Политика обработки данных</a>
        <a href="consent.html">Согласие на обработку данных</a>
        <a href="terms.html">Условия использования</a>
      </nav>
    </div>
  </div>
</footer>'''


def page(active, title, description, body):
    return f'''<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#f0f3ec">
<meta name="description" content="{escape(description, quote=True)}">
<meta property="og:title" content="{escape(title, quote=True)}">
<meta property="og:description" content="{escape(description, quote=True)}">
<meta property="og:type" content="website">
<title>{escape(title)}</title>
<link rel="icon" href="{asset_url('favicon.ico')}" sizes="any">
<link rel="stylesheet" href="{asset_url('site.css')}">
<script src="{asset_url('config.js')}" defer></script>
<script src="{asset_url('site.js')}" defer></script>
<script src="{asset_url('sections.js')}" defer></script>
{YANDEX_METRIKA}
</head>
<body>{YANDEX_METRIKA_NOSCRIPT}{header(active)}
<main id="main">{body}</main>
{footer()}
</body>
</html>'''


def messenger_links():
    return f'''<div class="messenger-links">
      <a href="{TG}" class="button glass" target="_blank" rel="noopener" data-telegram>{icon("telegram")} Написать в Telegram</a>
      <a href="#" class="button glass" target="_blank" rel="noopener" data-max hidden>{icon("chat")} Написать в MAX</a>
    </div>'''


def field(label, input_html, cls=""):
    return f'<label class="field {cls}"><span>{label}</span>{input_html}</label>'


def request(preset="", standalone=False):
    service_options = "".join(
        f'<option value="{key}"{" selected" if key == (preset or "transfers") else ""}>{entry["short"]}</option>'
        for key, entry in SERVICES.items()
    )
    transfer = field("Тип платежа", '<select name="method"><option>Оплата инвойса</option><option>На банковский счёт</option><option>Заказ 1688 или Alibaba</option><option>Другой платёж</option></select>')
    wallet = field("Кошелёк", '<select name="wallet"><option>Alipay</option><option>WeChat Pay</option></select>')
    amount = field("Сумма в юанях", '<span class="input-unit"><input name="amount" inputmode="decimal" maxlength="16" placeholder="5 000" autocomplete="off"><span>CNY</span></span>')
    city_from = field("Откуда забрать", '<input name="cityFrom" maxlength="80" placeholder="Например, Иу">')
    city_to = field("Куда доставить", '<input name="cityTo" maxlength="80" placeholder="Например, Москва">')
    cargo = field("Что в грузе", '<input name="goods" maxlength="120" placeholder="Например, одежда">', "wide")
    weight = field("Вес брутто", '<input name="size" maxlength="60" placeholder="Например, 85 кг">')
    volume = field("Объём, м³", '<input name="volume" maxlength="40" placeholder="Например, 0,6">')
    comment = field("Комментарий", '<textarea name="comment" rows="2" maxlength="450" placeholder="Дополнительные детали, если есть"></textarea>', "wide")
    heading = "Обсудим вашу задачу" if standalone else "Запросить расчёт"
    title_tag = "h1" if standalone else "h2"
    return f'''
<section class="shell request-wrap" id="request">
  <div class="request-panel">
    <div class="request-copy">
      <span class="utility-icon">{icon("calc")}</span>
      <{title_tag}>{heading}</{title_tag}>
      <p>Выберите услугу и укажите параметры для расчёта.</p>
      <div class="request-fallback" data-request-fallback hidden>
        <p>Для запроса расчёта напишите менеджеру в Telegram.</p>
        {messenger_links()}
      </div>

    </div>
    <form class="request-form" data-request hidden>
      {field("Услуга", f'<select name="service">{service_options}</select>', "wide")}
      <div class="fields wide" data-fields="transfers">{transfer}{amount}</div>
      <div class="fields wide" data-fields="wallets" hidden>{wallet}{amount}</div>
      <div class="fields wide" data-fields="cargo" hidden>{city_from}{city_to}{cargo}{weight}{volume}</div>
      <details class="wide"><summary>Дополнительные детали</summary>{comment}</details>
      {field("Телефон или Telegram", '<input name="contact" required minlength="5" maxlength="100" autocomplete="tel" placeholder="+7… или @username">', "wide")}
      <div class="consent-field wide">
        <label><input type="checkbox" name="consent" required> <span>Даю согласие на обработку персональных данных для рассмотрения заявки.</span></label>
        <div class="consent-links"><a href="consent.html" target="_blank" rel="noopener">Текст согласия</a><a href="privacy.html" target="_blank" rel="noopener">Политика обработки данных</a></div>
      </div>
      <div class="form-actions wide">
        <button class="button primary" type="submit" data-lead-submit disabled>{icon("telegram")} Отправить заявку</button>
      </div>
      <p class="form-status wide" data-status role="status" hidden></p>
    </form>
  </div>
</section>'''


def faq(items):
    questions = "".join(
        f'<details><summary>{question}<span>{icon("plus")}</span></summary><p>{answer}</p></details>'
        for question, answer in items
    )
    return f'''
<section class="shell faq section-space" aria-labelledby="faq-heading">
  <div><h2 id="faq-heading">Частые вопросы</h2><p>Остальное подскажем в чате.</p></div>
  <div class="faq-list">{questions}</div>
</section>'''


def service_cards(exclude=""):
    cards = ""
    for key, service in SERVICES.items():
        if key == exclude:
            continue
        cards += f'''
<a class="service-card" href="{key}.html">
  <div class="service-image">
    <img src="assets/{key}.webp" alt="" width="1024" height="512" loading="lazy">
    <span class="service-image-icon">{icon(service["icon"])}</span>
  </div>
  <div class="service-copy">
    <div class="service-content"><h3>{service["short"]}</h3><p>{service["description"]}</p></div>
    <span class="card-more" aria-hidden="true">{icon("chevron")}</span>
  </div>
</a>'''
    return f'<div class="service-grid{" service-grid-two" if exclude else ""}">{cards}</div>'


def section_title(title, description=""):
    lead = f"<p>{description}</p>" if description else ""
    return f'<div class="editorial-heading"><h2>{title}</h2>{lead}</div>'


def feature_cards(title, description, items):
    cards = "".join(
        f'<article class="feature-tile"><span class="utility-icon">{icon(glyph)}</span><h3>{heading}</h3><p>{copy}</p></article>'
        for heading, glyph, copy in items
    )
    return f'''
<section class="shell section-space editorial">
  {section_title(title, description)}
  <div class="feature-grid" data-reveal-group>{cards}</div>
</section>'''


def info_panel(title, description, items, glyph, art_title, art_lines, theme="mint"):
    blocks = "".join(
        f'<div class="check-item">{icon("check")}<div><h3>{heading}</h3><p>{copy}</p></div></div>'
        for heading, copy in items
    )
    art_items = "".join(f'<li>{line}</li>' for line in art_lines)
    return f'''
<section class="shell section-space editorial info-panel">
  <div class="info-copy">{section_title(title, description)}<div class="check-list" data-reveal-group>{blocks}</div></div>
  <div class="info-art art-{theme}" aria-hidden="true">
    <div class="art-stroke art-stroke-wide"></div><div class="art-stroke art-stroke-narrow"></div>
    <div class="art-note">
      <div class="art-note-head"><span class="utility-icon">{icon(glyph)}</span><span>{art_title}</span></div>
      <ul>{art_items}</ul>
    </div>
  </div>
</section>'''


def scenarios(section_id, title, description, items):
    buttons = []
    panels = []
    for index, (label, heading, copy, action, href, *preset) in enumerate(items):
        tab_id = f"{section_id}-tab-{index}"
        panel_id = f"{section_id}-panel-{index}"
        buttons.append(f'<button id="{tab_id}" type="button" role="tab" aria-controls="{panel_id}" aria-selected="{str(index == 0).lower()}" tabindex="{0 if index == 0 else -1}">{label}</button>')
        service = f' data-preset-service="{preset[0]}"' if preset else ""
        panels.append(f'''
<div id="{panel_id}" class="scenario-panel" role="tabpanel" aria-labelledby="{tab_id}">
  <h3>{heading}</h3><p>{copy}</p><a class="button glass" href="{href}"{service}>{action}</a>
</div>''')
    return f'''
<section class="shell section-space editorial scenario-section" id="{section_id}">
  <div class="scenario-intro">{section_title(title, description)}
    <div class="scenario-art" aria-hidden="true"><span>{icon("compass")}</span><i></i><i></i></div>
  </div>
  <div class="scenario-body" data-tabs>
    <div class="scenario-tabs" role="tablist" aria-label="{title}" hidden>{"".join(buttons)}</div>
{"".join(panels)}
  </div>
</section>'''


def comparison(title, description, headers, rows):
    column_heads = "".join(f'<th scope="col">{heading}</th>' for heading in headers)
    table_rows = "".join(
        f'<tr><th scope="row">{label}</th><td>{context}</td><td>{required}</td></tr>'
        for label, context, required in rows
    )
    return f'''
<section class="shell section-space editorial comparison">
  {section_title(title, description)}
  <div class="table-surface">
    <table aria-label="{title}">
      <thead><tr>{column_heads}</tr></thead><tbody>{table_rows}</tbody>
    </table>
  </div>
</section>'''


def numeric_input(name, minimum, maximum, placeholder, step="any", decimal=True):
    mode = "decimal" if decimal else "numeric"
    hint = f' placeholder="{placeholder}"' if placeholder else ""
    default = ' value="1"' if name == "quantity" else ""
    return f'<input type="number" required name="{name}" min="{minimum}" max="{maximum}" step="{step}" inputmode="{mode}"{hint}{default}>'


def calculator(kind):
    if kind == "volume":
        title = "Рассчитайте объём груза"
        description = "Введите размеры и количество одинаковых коробок."
        fields = [
            field("Длина, см", numeric_input("length", 1, 10000, 60)),
            field("Ширина, см", numeric_input("width", 1, 10000, 40)),
            field("Высота, см", numeric_input("height", 1, 10000, 50)),
            field("Коробок, шт.", numeric_input("quantity", 1, 10000, "", step=1, decimal=False)),
        ]
        button = "Посчитать объём"
        result_label = "Объём груза"
        use_result = '<a href="#request" class="text-link" data-use-volume hidden>Добавить объём в заявку</a>'
    else:
        title = "Посчитайте сумму в рублях"
        description = "Введите сумму и курс. Итоговые условия уточнит менеджер."
        fields = [
            field("Сумма, CNY", numeric_input("yuan", .01, 1000000000, 5000)),
            field("Ваш курс, ₽ за 1 CNY", numeric_input("rate", .001, 10000, "Курс из расчёта")),
        ]
        button = "Посчитать сумму"
        result_label = "Сумма по вашему курсу"
        use_result = ""
    return f'''
<section class="shell section-space editorial calculator" id="calculator">
  <div class="calculator-copy">
    <span class="utility-icon">{icon("calc")}</span>
    {section_title(title, description)}
  </div>
  <form class="tool-form" data-calculator="{kind}" hidden>
    {"".join(fields)}
    <div class="wide calculator-actions"><button class="button primary" type="submit">{button}</button>{use_result}</div>
    <div class="tool-result wide" role="status"><span>{result_label}</span><output>—</output></div>
  </form>
</section>'''


def purchase_route():
    return f'''
<section class="shell section-space editorial purchase-route">
  <div class="purchase-copy">
    {section_title("От инвойса до доставки", "Оплата и доставка одной партии. Пришлите счёт и параметры груза.")}
    <a class="button glass" href="cargo.html">Условия доставки</a>
  </div>
  <ol class="purchase-track" data-reveal-group>
    <li><span>{icon("brief")}</span><strong>Счёт поставщика</strong><small>Сумма и получатель</small></li>
    <li><span>{icon("cargo")}</span><strong>Партия товара</strong><small>Габариты и вес</small></li>
    <li><span>{icon("pin")}</span><strong>Город назначения</strong><small>Куда доставить</small></li>
  </ol>
</section>'''


def service_extras(key):
    if key == "transfers":
        return (
            info_panel("Что нужно для платежа", "Проверьте три пункта до обращения. Так менеджеру проще сверить запрос с документами от поставщика.", TRANSFER_CHECKLIST, "brief", "Инвойс", ("Сумма и валюта", "Данные получателя", "Назначение"), "paper"),
            comparison("Какой способ оплаты выбрать", "Ориентируйтесь на то, что дал вам получатель — счёт, банковские реквизиты или номер заказа.", ("Способ", "Когда подходит", "Что подготовить"), TRANSFER_COMPARISON),
            calculator("currency"),
        )
    if key == "wallets":
        return (
            comparison("Alipay и WeChat Pay", "Выбирайте кошелёк, которым пользуется получатель. Возможность пополнения зависит от конкретного аккаунта.", ("Кошелёк", "Когда подходит", "Что уточнить"), WALLET_COMPARISON),
            info_panel("Перед пополнением", "Сверьте, кому и сколько хотите отправить, прежде чем согласовывать зачисление.", WALLET_CHECKLIST, "wallet", "Данные кошелька", ("Получатель", "Платёжная система", "Сумма в CNY"), "mint"),
            feature_cards("Если возникла проблема", "Что сообщить менеджеру зависит от того, на каком шаге возник вопрос.", WALLET_ISSUES),
        )
    return (
        feature_cards("Что влияет на цену доставки", "Для оценки перевозки нужны параметры уже упакованного груза и точки на маршруте.", CARGO_COST),
        calculator("volume"),
        info_panel("Что запросить у поставщика", "Попросите собрать данные, когда товар готов к отправке и упакован.", CARGO_CHECKLIST, "cargo", "Данные партии", ("Количество мест", "Вес брутто", "Габариты"), "clay"),
    )



def company_section():
    return f'''
<section class="shell section-space company-section" id="about" aria-labelledby="about-heading">
  <div class="company-copy">
    <h2 id="about-heading">О нас</h2>
    <p>АлгоКитай — проект {COMPANY} для частных клиентов и бизнеса, которые работают с Китаем.</p>
    <p>Помогаем с оплатой поставщикам, пополнением Alipay и WeChat Pay и доставкой грузов в Россию. Согласуем условия по заявке до начала работы.</p>
    <a class="button glass" href="{RUSPROFILE}" target="_blank" rel="noopener noreferrer">Карточка компании на Rusprofile</a>
  </div>
  <div class="company-details">
    <h3>Реквизиты</h3>
    <dl>
      <div><dt>Юридическое лицо</dt><dd>{COMPANY}</dd></div>
      <div><dt>ИНН</dt><dd>{INN}</dd></div>
      <div><dt>КПП</dt><dd>{KPP}</dd></div>
      <div><dt>ОГРН</dt><dd>{OGRN}</dd></div>
      <div class="wide"><dt>Юридический адрес</dt><dd>{LEGAL_ADDRESS}</dd></div>
    </dl>
  </div>
</section>'''


HOME = f'''
<section class="shell hero">
  <div class="hero-copy">
    <p class="eyebrow"><span></span> Платежи и логистика</p>
    <h1>Платежи в Китай.<br><em>Грузы из Китая.</em></h1>
    <p class="hero-description">Пополнение кошельков, оплата поставщиков и доставка в Россию.</p>
    <div class="hero-actions">
      <a class="button primary" href="#request">{icon("calc")} Получить расчёт</a>
      <a class="button glass" href="{TG}" target="_blank" rel="noopener" data-telegram>{icon("telegram")} Написать</a>
    </div>
  </div>
  <div class="hero-visual">
    <img src="assets/shanghai.webp" alt="Панорама Шанхая с реки Хуанпу" width="1536" height="1024" fetchpriority="high">
    <span class="photo-caption">{icon("pin")} Шанхай, Китай</span>
    <div class="route-card" aria-label="Платежи из России в Китай, грузы из Китая в Россию">
      <span class="route-point">Россия</span>
      <span class="route-line" aria-hidden="true"><i></i></span>
      <span class="route-point">Китай</span>
    </div>
  </div>
</section>
<section class="shell services section-space" id="services">
  <div class="section-heading"><h2>Выберите услугу</h2><p>Для личных платежей и оптовых закупок</p></div>
  {service_cards()}
</section>
{scenarios("home-scenarios", "С чего начать", "Подберите услугу под свою задачу.", HOME_SCENARIOS)}
{purchase_route()}
<section class="process section-space">
  <div class="shell">
    <div class="section-heading"><h2>Как проходит заявка</h2></div>
    <div class="process-grid">
      <article><span class="utility-icon">{icon("brief")}</span><h3>Расскажите о задаче</h3><p>Выберите услугу и оставьте контакт.</p></article>
      <article><span class="utility-icon">{icon("calc")}</span><h3>Получите расчёт</h3><p>Уточним детали, стоимость и сроки.</p></article>
      <article><span class="utility-icon">{icon("check")}</span><h3>Подтвердите условия</h3><p>Согласуйте расчёт с менеджером.</p></article>
    </div>
  </div>
</section>
{feature_cards("Что будет в расчёте", "", TERMS)}
{request()}
{faq([
    ("Можно оплатить товар и заказать доставку вместе?", "Да, укажите обе задачи в комментарии. Для расчёта пригодятся сумма заказа, город поставщика и параметры груза."),
    ("Где узнать актуальный курс юаня?", "Укажите сумму и способ получения. Менеджер рассчитает сделку по актуальному курсу и сообщит итог в рублях."),
    ("Как отправить заявку?", "Заполните форму или сразу откройте чат. Укажите параметры и контакт. Нажмите «Отправить заявку»."),
])}
{company_section()}
'''


def inner_service(key, service):
    first, second, third = service_extras(key)
    options = "".join(
        f'<article><span class="utility-icon">{icon(service["icon"])}</span><h3>{name}</h3><p>{description}</p></article>'
        for name, description in service["options"]
    )
    return f'''
<div class="shell breadcrumbs"><a href="./">Главная</a>{icon("chevron")}<span>{service["name"]}</span></div>
<section class="shell inner-hero">
  <div class="inner-copy">
    <p class="eyebrow"><span></span> {service["category"]}</p>
    <h1>{service["title"]}</h1>
    <p>{service["intro"]}</p>
    <a class="button primary" href="#request">{icon("calc")} Запросить расчёт</a>
  </div>
  <div class="inner-visual"><img src="assets/{key}.webp" alt="{service["image_alt"]}" width="1024" height="512" fetchpriority="high"></div>
</section>
<section class="shell section-space">
  <div class="section-heading"><h2>Варианты и условия</h2></div>
  <div class="option-grid">{options}</div>
</section>
{first}
{second}
{request(key)}
{third}
{faq(service["faq"])}
<section class="shell section-space related">
  <div class="section-heading"><h2>Другие услуги</h2></div>
  {service_cards(key)}
</section>'''


CONTACTS = f'''
<div class="shell breadcrumbs"><a href="./">Главная</a>{icon("chevron")}<span>Контакты</span></div>
{request(standalone=True)}
{scenarios("contact-scenarios", "Как описать задачу", "Примеры первого сообщения менеджеру.", CONTACT_SCENARIOS)}
{feature_cards("Как проходит общение", "", CONTACT_FLOW)}
{info_panel("Что приложить к сообщению", "Дополнительные сведения можно прислать в чате после первого обращения.", CONTACT_CHECKLIST, "chat", "К заявке", ("Счёт или заказ", "Данные кошелька", "Параметры груза"), "mint")}
<section class="shell contact-info section-space">
  <div class="contact-point"><span class="utility-icon">{icon("chat")}</span><h2>Связаться с нами</h2><p>Выберите удобный способ связи. По заявкам из формы менеджер ответит на указанный вами контакт.</p>
  <div class="contact-links"><a class="text-link" href="tel:{PHONE_HREF}">{PHONE}</a><a class="text-link" href="mailto:{EMAIL}">{EMAIL}</a><a class="text-link" href="{TG}" target="_blank" rel="noopener" data-telegram>@algo_cny</a></div></div>
  <div class="contact-point"><span class="utility-icon">{icon("brief")}</span><h2>Если заявка уже есть</h2><p>Ответьте на своё первое сообщение в Telegram и напишите, что изменилось. Так менеджер увидит контекст и уточнит расчёт.</p></div>
</section>
{company_section()}'''

def legal_page(title, sections):
    body = "".join(f'<section><h2>{heading}</h2><p>{copy}</p></section>' for heading, copy in sections)
    return f'''
<div class="shell breadcrumbs"><a href="./">Главная</a>{icon("chevron")}<span>{title}</span></div>
<article class="shell prose legal-page"><h1>{title}</h1>{body}</article>'''


PRIVACY = legal_page("Политика обработки персональных данных", [
    ("Оператор", f"{COMPANY}, ИНН {INN}, ОГРН {OGRN}. Юридический адрес — {LEGAL_ADDRESS}."),
    ("Какие данные обрабатываем", "Пользователь может указать телефон или имя пользователя в Telegram, выбранную услугу, параметры платежа или груза и комментарий. Для обращения не нужны пароли, коды подтверждения и реквизиты банковских карт."),
    ("Для чего и на каком основании", "Используем данные для ответа на обращение, подготовки расчёта и связи с пользователем. При отправке заявки через форму пользователь подтверждает отдельное согласие. Данные из этой формы не используются для рекламной рассылки."),
    ("Как поступает заявка", "При подключённой форме контакт и параметры заявки передаются через сервер сайта в рабочий чат менеджера в Telegram. При самостоятельном переходе в Telegram пользователь решает, какие сведения сообщить в переписке."),
    ("Веб-аналитика", "На сайте используется сервис «Яндекс Метрика». Счётчик получает технические сведения о посещении сайта, действиях на страницах, источнике перехода и характеристиках устройства и браузера. Эти данные используются для анализа работы и улучшения сайта."),
    ("Срок обработки и доступ", "Данные обрабатываются до завершения работы с обращением или отзыва согласия, если у компании нет другого законного основания продолжать обработку. Доступ к обращениям получают сотрудники, которым эти данные нужны для ответа и расчёта."),
    ("Права пользователя", f"Можно запросить сведения об обработке, уточнить данные, потребовать их удаления в предусмотренных законом случаях или отозвать согласие. Направьте обращение в {COMPANY} по юридическому адресу: {LEGAL_ADDRESS}."),
])

CONSENT = legal_page("Согласие на обработку персональных данных", [
    ("Кому я даю согласие", f"Я даю согласие {COMPANY}, ИНН {INN}, ОГРН {OGRN}, юридический адрес — {LEGAL_ADDRESS}."),
    ("На обработку каких данных", "Согласие относится к указанному мной телефону или имени пользователя в Telegram, выбранной услуге, её параметрам и комментарию к заявке."),
    ("Для какой цели", "Разрешаю получить и использовать эти сведения для рассмотрения моего обращения, подготовки расчёта и ответа по указанному контакту. При подключённой форме заявка передаётся через сервер сайта в рабочий чат менеджера в Telegram."),
    ("Срок и отзыв", f"Согласие действует до завершения работы с обращением или до отзыва, если отзыв поступит раньше. Отозвать его можно обращением по юридическому адресу {COMPANY}: {LEGAL_ADDRESS}."),
])

USAGE = legal_page("Условия использования сайта", [
    ("Назначение сайта", f"На сайте «АлгоКитай» можно ознакомиться с услугами {COMPANY} и запросить расчёт. Отправка заявки сама по себе не оформляет заказ и не обязывает пользователя оплачивать услугу."),
    ("Стоимость и сроки", "Расчёты на сайте предварительные. Стоимость, сроки, состав услуг и порядок оплаты согласуются для конкретной заявки до начала работы."),
    ("Как связаться", 'В заявке укажите контакт для ответа и параметры услуги. Если нужно уточнить условия или дополнить заявку, воспользуйтесь разделом <a class="text-link" href="contacts.html">«Контакты»</a>.'),
])

pages = {
    "index": page("", "АлгоКитай — платежи в Китай и карго из Китая", "Переводы и оплата поставщиков в Китае, пополнение Alipay и WeChat Pay, расчёт доставки грузов в Россию.", HOME),
    "contacts": page("contacts", "Контакты и заявка — АлгоКитай", "Отправьте запрос на перевод, пополнение Alipay и WeChat Pay или доставку груза из Китая.", CONTACTS),
    "privacy": page("", "Политика обработки персональных данных — АлгоКитай", "Какие данные обрабатывает ООО «Алгоритм» при приёме заявки.", PRIVACY),
    "consent": page("", "Согласие на обработку персональных данных — АлгоКитай", "Условия согласия для формы заявки на сайте АлгоКитай.", CONSENT),
    "terms": page("", "Условия использования сайта — АлгоКитай", "Условия работы с сайтом и заявками ООО «Алгоритм».", USAGE),
}
for key, service in SERVICES.items():
    pages[key] = page(key, service["title"] + " — АлгоКитай", service["description"], inner_service(key, service))
for name, document in pages.items():
    (DIST / f"{name}.html").write_text(document, encoding="utf-8")
