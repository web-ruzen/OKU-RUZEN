
import json
import os
import re
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
)

# ==========================================
# OKU-RUZEN 2.0
# MULTILINGUAL REPORT ENGINE
# ==========================================

DARK = colors.HexColor("#0B0D10")
PANEL = colors.HexColor("#15191F")
PANEL_ALT = colors.HexColor("#1C222B")
RED = colors.HexColor("#E53935")
WHITE = colors.HexColor("#F5F5F5")
GRAY = colors.HexColor("#A1A1AA")
GREEN = colors.HexColor("#22C55E")
YELLOW = colors.HexColor("#FACC15")


TRANSLATIONS = {
    "uz": {
        "language_name": "O'ZBEKCHA",
        "report_title": "TIZIM TAHLILI",
        "subtitle": "Tizim ma'lumotlari, xavfsizlik kuzatuvlari va diagnostika natijalari bo'yicha tuzilgan hisobot.",
        "professional": "PROFESSIONAL IT AUDIT",
        "eyebrow": "TIZIM AUDITI / TEXNIK HISOBOT",

        "device": "01 / QURILMA MA'LUMOTLARI",
        "device_name": "QURILMA NOMI",
        "operating_system": "OPERATSION TIZIM",
        "property": "PARAMETR",
        "value": "QIYMAT",

        "session": "02 / AUDIT SESSIYASI",
        "results": "03 / DIAGNOSTIKA NATIJALARI",
        "findings": "04 / ANIQLANGAN HOLATLAR",
        "notes": "05 / HISOBOT IZOHLARI",

        "no_results": "Diagnostika natijalari mavjud emas.",
        "no_findings": "Alohida holatlar qayd etilmadi.",
        "no_notes": "Qo'shimcha diagnostika izohlari mavjud emas.",

        "potential": "EHTIMOLIY HOLAT",
        "disclaimer": (
            "Ushbu hisobot diagnostika kuzatuvlarini o'z ichiga oladi. "
            "Ehtimoliy holatlar zararli faoliyatning isboti hisoblanmaydi. "
            "Natijalar vakolatli mutaxassis tomonidan ko'rib chiqilishi kerak."
        ),

        "unknown": "Noma'lum",
        "page": "SAHIFA",
        "created": "OZODBEK KOMILOV TOMONIDAN YARATILGAN / 2026",

        "select": "PDF HISOBOT TILINI TANLANG",
        "choice": "Tanlovingiz",
        "invalid": "Noto'g'ri tanlov. O'zbek tili tanlandi.",

        "report": "TIZIM AUDITI / TEXNIK HISOBOT",

        "status": {
            "PASS": "MUVAFFAQIYATLI",
            "READY": "TAYYOR",
            "OK": "YAXSHI",
            "WARNING": "OGOHLANTIRISH",
            "UNKNOWN": "NOMA'LUM",
            "ERROR": "XATO",
        },

        "modules": {
            "System Intelligence": "Tizim haqida ma'lumot",
            "Event Log Analysis": "Hodisalar jurnali tahlili",
            "Scheduled Tasks Audit": "Rejalashtirilgan vazifalar auditi",
            "Services Analysis": "Xizmatlar tahlili",
            "Startup Audit": "Avtomatik ishga tushish auditi",
            "Game Remnants Forensics": "O'yin qoldiqlari tahlili",
            "Cross-Event Correlation": "Hodisalararo bog'liqlik tahlili",
            "System Integrity": "Tizim yaxlitligi",
            "Digital Signature Audit": "Raqamli imzo auditi",
            "Timeline Analysis": "Vaqt jadvali tahlili",
        },

        "messages": {
            "Diagnostic completed": "Diagnostika muvaffaqiyatli yakunlandi.",
            "Diagnostic module failed": "Diagnostika modulida xatolik yuz berdi.",
            "Not automatically executed. Available in Deep Forensic Diagnostics.":
                "Avtomatik ishga tushirilmadi. Deep Forensic Diagnostics bo'limida mavjud.",
            "Requires a selected file path.":
                "Tanlangan fayl manzili talab qilinadi.",
            "Requires selected files or folders.":
                "Tanlangan fayl yoki papkalar talab qilinadi.",
            "Cross-event correlation completed":
                "Hodisalararo bog'liqlik tahlili yakunlandi.",
        },

        "note_labels": {
            "UNKNOWN": "Bajarilmagan yoki noma'lum tekshiruv",
            "WARNING": "Ogohlantirish",
            "ERROR": "Diagnostika xatosi",
        },
    },

    "ru": {
        "language_name": "РУССКИЙ",
        "report_title": "АНАЛИЗ СИСТЕМЫ",
        "subtitle": "Отчёт о системе, наблюдениях безопасности и результатах диагностики.",
        "professional": "ПРОФЕССИОНАЛЬНЫЙ IT-АУДИТ",
        "eyebrow": "СИСТЕМНЫЙ АУДИТ / ТЕХНИЧЕСКИЙ ОТЧЁТ",

        "device": "01 / ИНФОРМАЦИЯ ОБ УСТРОЙСТВЕ",
        "device_name": "ИМЯ УСТРОЙСТВА",
        "operating_system": "ОПЕРАЦИОННАЯ СИСТЕМА",
        "property": "ПАРАМЕТР",
        "value": "ЗНАЧЕНИЕ",

        "session": "02 / СЕССИЯ АУДИТА",
        "results": "03 / РЕЗУЛЬТАТЫ ДИАГНОСТИКИ",
        "findings": "04 / ОБНАРУЖЕННЫЕ СЛУЧАИ",
        "notes": "05 / ПРИМЕЧАНИЯ К ОТЧЁТУ",

        "no_results": "Результаты диагностики отсутствуют.",
        "no_findings": "Отдельные случаи не зарегистрированы.",
        "no_notes": "Дополнительные примечания отсутствуют.",

        "potential": "ВОЗМОЖНОЕ ЗАМЕЧАНИЕ",
        "disclaimer": (
            "Данный отчёт содержит результаты диагностических наблюдений. "
            "Возможные замечания не являются доказательством вредоносной "
            "активности. Результаты должны быть проверены уполномоченным специалистом."
        ),

        "unknown": "Неизвестно",
        "page": "СТРАНИЦА",
        "created": "СОЗДАНО OZODBEK KOMILOV / 2026",

        "select": "ВЫБЕРИТЕ ЯЗЫК PDF-ОТЧЁТА",
        "choice": "Ваш выбор",
        "invalid": "Неверный выбор. Выбран русский язык.",

        "report": "СИСТЕМНЫЙ АУДИТ / ТЕХНИЧЕСКИЙ ОТЧЁТ",

        "status": {
            "PASS": "УСПЕШНО",
            "READY": "ГОТОВО",
            "OK": "НОРМА",
            "WARNING": "ПРЕДУПРЕЖДЕНИЕ",
            "UNKNOWN": "НЕИЗВЕСТНО",
            "ERROR": "ОШИБКА",
        },

        "modules": {
            "System Intelligence": "Сведения о системе",
            "Event Log Analysis": "Анализ журнала событий",
            "Scheduled Tasks Audit": "Аудит запланированных задач",
            "Services Analysis": "Анализ служб",
            "Startup Audit": "Аудит автозагрузки",
            "Game Remnants Forensics": "Анализ остатков игр",
            "Cross-Event Correlation": "Корреляция событий",
            "System Integrity": "Целостность системы",
            "Digital Signature Audit": "Аудит цифровых подписей",
            "Timeline Analysis": "Анализ временной шкалы",
        },

        "messages": {
            "Diagnostic completed": "Диагностика успешно завершена.",
            "Diagnostic module failed": "Ошибка диагностического модуля.",
            "Not automatically executed. Available in Deep Forensic Diagnostics.":
                "Автоматически не запускалось. Доступно в разделе Deep Forensic Diagnostics.",
            "Requires a selected file path.":
                "Необходимо выбрать путь к файлу.",
            "Requires selected files or folders.":
                "Необходимо выбрать файлы или папки.",
            "Cross-event correlation completed":
                "Корреляция событий завершена.",
        },

        "note_labels": {
            "UNKNOWN": "Проверка не выполнена или неизвестна",
            "WARNING": "Предупреждение",
            "ERROR": "Ошибка диагностики",
        },
    },

    "en": {
        "language_name": "ENGLISH",
        "report_title": "SYSTEM ANALYSIS",
        "subtitle": "A structured report of system information, security observations and diagnostic results.",
        "professional": "PROFESSIONAL IT AUDIT",
        "eyebrow": "SYSTEM AUDIT / TECHNICAL REPORT",

        "device": "01 / DEVICE PROFILE",
        "device_name": "DEVICE NAME",
        "operating_system": "OPERATING SYSTEM",
        "property": "PROPERTY",
        "value": "VALUE",

        "session": "02 / AUDIT SESSION",
        "results": "03 / DIAGNOSTIC RESULTS",
        "findings": "04 / AUDIT FINDINGS",
        "notes": "05 / REPORT NOTES",

        "no_results": "No diagnostic results provided.",
        "no_findings": "No separate findings were recorded.",
        "no_notes": "No additional diagnostic notes are available.",

        "potential": "POTENTIAL FINDING",
        "disclaimer": (
            "This report contains diagnostic observations. Potential findings "
            "are not proof of malicious activity. Results should be reviewed "
            "by an authorized specialist."
        ),

        "unknown": "Unknown",
        "page": "PAGE",
        "created": "CREATED BY OZODBEK KOMILOV / 2026",

        "select": "SELECT PDF REPORT LANGUAGE",
        "choice": "Your choice",
        "invalid": "Invalid choice. English has been selected.",

        "report": "SYSTEM AUDIT / TECHNICAL REPORT",

        "status": {
            "PASS": "PASS",
            "READY": "READY",
            "OK": "OK",
            "WARNING": "WARNING",
            "UNKNOWN": "UNKNOWN",
            "ERROR": "ERROR",
        },

        "modules": {
            "System Intelligence": "System Intelligence",
            "Event Log Analysis": "Event Log Analysis",
            "Scheduled Tasks Audit": "Scheduled Tasks Audit",
            "Services Analysis": "Services Analysis",
            "Startup Audit": "Startup Audit",
            "Game Remnants Forensics": "Game Remnants Forensics",
            "Cross-Event Correlation": "Cross-Event Correlation",
            "System Integrity": "System Integrity",
            "Digital Signature Audit": "Digital Signature Audit",
            "Timeline Analysis": "Timeline Analysis",
        },

        "messages": {
            "Diagnostic completed": "Diagnostic completed.",
            "Diagnostic module failed": "Diagnostic module failed.",
            "Not automatically executed. Available in Deep Forensic Diagnostics.":
                "Not automatically executed. Available in Deep Forensic Diagnostics.",
            "Requires a selected file path.":
                "A selected file path is required.",
            "Requires selected files or folders.":
                "Selected files or folders are required.",
            "Cross-event correlation completed":
                "Cross-event correlation completed.",
        },

        "note_labels": {
            "UNKNOWN": "Check not performed or status unknown",
            "WARNING": "Warning",
            "ERROR": "Diagnostic error",
        },
    },
}


# ==========================================
# FILE AND FONT HELPERS
# ==========================================

def create_report_folder():
    os.makedirs("reports", exist_ok=True)


def safe_filename(value):
    value = re.sub(r"[^a-zA-Z0-9_-]", "_", str(value))
    return value[:40] or "computer"


def choose_report_language():
    print("\n" + "=" * 45)
    print("       OKU-RUZEN - PDF LANGUAGE")
    print("=" * 45)
    print("[01] O'zbekcha")
    print("[02] Русский")
    print("[03] English")

    choice = input("\nTanlovingiz / Ваш выбор / Your choice: ").strip()

    languages = {
        "1": "uz",
        "01": "uz",
        "2": "ru",
        "02": "ru",
        "3": "en",
        "03": "en",
    }

    if choice not in languages:
        print("Noto'g'ri tanlov. O'zbek tili tanlandi.")
        return "uz"

    return languages[choice]


def register_report_font():
    """Register Unicode fonts for Uzbek and Cyrillic PDF text."""

    candidates = [
        os.path.join("assets", "fonts", "DejaVuSans.ttf"),
        os.path.join("assets", "fonts", "Arial.ttf"),
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]

    bold_candidates = [
        os.path.join("assets", "fonts", "DejaVuSans-Bold.ttf"),
        os.path.join("assets", "fonts", "Arial-Bold.ttf"),
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\Arialbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    ]

    regular_path = next(
        (path for path in candidates if os.path.isfile(path)),
        None
    )

    bold_path = next(
        (path for path in bold_candidates if os.path.isfile(path)),
        None
    )

    if not regular_path:
        raise RuntimeError(
            "Unicode font not found. Add DejaVuSans.ttf to assets/fonts/."
        )

    if "OKUUnicode" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont("OKUUnicode", regular_path))

    if "OKUUnicode-Bold" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(
            TTFont("OKUUnicode-Bold", bold_path or regular_path)
        )

    return "OKUUnicode", "OKUUnicode-Bold"


# ==========================================
# JSON REPORT
# ==========================================

def generate_json_report(report_data):
    create_report_folder()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    computer = safe_filename(
        report_data.get("computer", {}).get("name", "computer")
    )

    filepath = os.path.join(
        "reports",
        f"OKU-RUZEN_{computer}_{timestamp}.json"
    )

    with open(filepath, "w", encoding="utf-8") as file:
        json.dump(
            report_data,
            file,
            indent=4,
            ensure_ascii=False,
            default=str
        )

    return filepath


# ==========================================
# REPORT DATA HELPERS
# ==========================================

def collect_findings(report_data):
    """
    Collect actual findings from report_data and collected module data.
    No findings are invented.
    """

    findings = []
    seen = set()

    def add_finding(item):
        if not isinstance(item, dict):
            return

        key = json.dumps(
            item,
            ensure_ascii=False,
            sort_keys=True,
            default=str
        )

        if key not in seen:
            seen.add(key)
            findings.append(item)

    # Findings already prepared by runner.py
    existing = report_data.get("findings", [])

    if isinstance(existing, list):
        for item in existing:
            add_finding(item)

    # Findings stored inside individual diagnostic modules
    collected = report_data.get("collected_data", {})

    if isinstance(collected, dict):
        for module_name, module_data in collected.items():

            if not isinstance(module_data, dict):
                continue

            module_findings = module_data.get("findings", [])

            if not isinstance(module_findings, list):
                continue

            for item in module_findings:
                if not isinstance(item, dict):
                    continue

                finding = dict(item)

                finding.setdefault(
                    "type",
                    module_name.replace("_", " ").title()
                )

                add_finding(finding)

    return findings


def collect_report_notes(report_data):
    """
    Collect UNKNOWN, WARNING and ERROR explanations.
    """

    notes = []
    seen = set()

    def add_note(text):
        if not text:
            return

        text = str(text).strip()

        if text and text not in seen:
            seen.add(text)
            notes.append(text)

    # Notes explicitly supplied by runner.py
    supplied_notes = report_data.get("report_notes", [])

    if isinstance(supplied_notes, list):
        for note in supplied_notes:
            add_note(note)

    # Derive notes from diagnostic sections
    sections = report_data.get("sections", [])

    if isinstance(sections, list):
        for item in sections:

            if not isinstance(item, dict):
                continue

            status = str(item.get("status", "UNKNOWN")).upper()

            if status not in ("UNKNOWN", "WARNING", "ERROR"):
                continue

            name = item.get("name", "Diagnostic module")
            message = item.get("details", "")

            if isinstance(message, (dict, list)):
                message = json.dumps(
                    message,
                    ensure_ascii=False,
                    default=str
                )

            add_note(f"{name}: {message}")

    return notes


# ==========================================
# PDF REPORT
# ==========================================

def generate_pdf_report(report_data, language=None):

    create_report_folder()

    language = language or choose_report_language()

    if language not in TRANSLATIONS:
        language = "uz"

    t = TRANSLATIONS[language]

    regular_font, bold_font = register_report_font()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    computer_data = report_data.get("computer", {})
    audit_data = report_data.get("audit", {})

    if not isinstance(computer_data, dict):
        computer_data = {}

    if not isinstance(audit_data, dict):
        audit_data = {}

    computer = safe_filename(computer_data.get("name", "computer"))

    filename = f"OKU-RUZEN_{computer}_{language}_{timestamp}.pdf"
    filepath = os.path.join("reports", filename)

    doc = SimpleDocTemplate(
        filepath,
        pagesize=A4,
        rightMargin=17 * mm,
        leftMargin=17 * mm,
        topMargin=25 * mm,
        bottomMargin=20 * mm,
        title=f"OKU-RUZEN {t['report_title']}",
        author="Ozodbek Komilov",
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "MainTitle",
        parent=styles["Title"],
        fontName=bold_font,
        fontSize=27,
        leading=31,
        textColor=RED,
        alignment=TA_LEFT,
        spaceAfter=3 * mm,
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontName=regular_font,
        fontSize=8,
        leading=12,
        textColor=GRAY,
    )

    section_style = ParagraphStyle(
        "Section",
        parent=styles["Heading2"],
        fontName=bold_font,
        fontSize=10,
        leading=14,
        textColor=RED,
        spaceBefore=5 * mm,
        spaceAfter=3 * mm,
    )

    body_style = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontName=regular_font,
        fontSize=8,
        leading=12,
        textColor=WHITE,
        wordWrap="CJK",
    )

    small_style = ParagraphStyle(
        "Small",
        parent=styles["Normal"],
        fontName=regular_font,
        fontSize=7,
        leading=10,
        textColor=GRAY,
        wordWrap="CJK",
    )

    label_style = ParagraphStyle(
        "Label",
        parent=styles["Normal"],
        fontName=bold_font,
        fontSize=7,
        leading=9,
        textColor=GRAY,
    )

    value_style = ParagraphStyle(
        "Value",
        parent=styles["Normal"],
        fontName=bold_font,
        fontSize=9,
        leading=12,
        textColor=WHITE,
        wordWrap="CJK",
    )

    def p(value, style=body_style):
        if isinstance(value, (dict, list, tuple)):
            value = json.dumps(
                value,
                ensure_ascii=False,
                indent=2,
                default=str
            )

        text = escape(str(value))
        text = text.replace("\n", "<br/>")

        return Paragraph(text, style)

    def section(title):
        table = Table(
            [[Paragraph(escape(title), section_style)]],
            colWidths=[176 * mm]
        )

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), PANEL),
            ("LINEBEFORE", (0, 0), (0, -1), 2.5, RED),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 1),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
        ]))

        return table

    def data_table(rows):
        table = Table(
            rows,
            colWidths=[48 * mm, 128 * mm],
            repeatRows=1,
            hAlign="LEFT"
        )

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), RED),
            ("BACKGROUND", (0, 1), (-1, -1), PANEL),
            ("GRID", (0, 0), (-1, -1), 0.35, PANEL_ALT),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))

        return table

    story = [Spacer(1, 5 * mm)]

    # ======================================
    # HEADER
    # ======================================

    brand = Table([[
        Paragraph("OKU-RUZEN", title_style),
        Paragraph(
            f"VERSION 2.0<br/>{escape(t['professional'])}",
            small_style
        )
    ]], colWidths=[110 * mm, 66 * mm])

    brand.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PANEL),
        ("LINEBEFORE", (0, 0), (0, -1), 4, RED),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
    ]))

    story += [
        brand,
        Spacer(1, 4 * mm),
        p(t["eyebrow"], ParagraphStyle(
            "Eyebrow",
            parent=small_style,
            textColor=RED,
            fontName=bold_font,
        )),
        Spacer(1, 3 * mm),
        p(t["report_title"], title_style),
        Spacer(1, 2 * mm),
        p(t["subtitle"], body_style),
        Spacer(1, 6 * mm),
    ]

    # ======================================
    # 01. DEVICE INFORMATION
    # ======================================

    story += [
        section(t["device"]),
        Spacer(1, 3 * mm)
    ]

    device_name = computer_data.get("name", t["unknown"])

    os_name = computer_data.get(
        "operating_system",
        computer_data.get("os", t["unknown"])
    )

    cards = Table([[
        [
            p(t["device_name"], label_style),
            Spacer(1, 2 * mm),
            p(device_name, value_style),
        ],
        [
            p(t["operating_system"], label_style),
            Spacer(1, 2 * mm),
            p(os_name, value_style),
        ],
    ]], colWidths=[88 * mm, 88 * mm])

    cards.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PANEL),
        ("BOX", (0, 0), (-1, -1), 0.5, PANEL_ALT),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, PANEL_ALT),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))

    story += [cards, Spacer(1, 3 * mm)]

    info_rows = [[
        p(t["property"], label_style),
        p(t["value"], label_style)
    ]]

    for key, value in computer_data.items():

        if key in ("name", "operating_system", "os"):
            continue

        info_rows.append([
            p(key.replace("_", " ").upper()),
            p(value)
        ])

    if len(info_rows) > 1:
        story.append(data_table(info_rows))

    # ======================================
    # 02. AUDIT SESSION
    # ======================================

    story += [
        section(t["session"]),
        Spacer(1, 3 * mm)
    ]

    audit_rows = [[
        p(t["property"], label_style),
        p(t["value"], label_style)
    ]]

    audit_defaults = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "time": datetime.now().strftime("%H:%M:%S"),
        "version": "2.0.0",
        "language": t["language_name"],
    }

    for key, value in {**audit_defaults, **audit_data}.items():

        audit_rows.append([
            p(key.replace("_", " ").upper()),
            p(value)
        ])

    story.append(data_table(audit_rows))

    # ======================================
    # 03. DIAGNOSTIC RESULTS
    # ======================================

    story += [
        section(t["results"]),
        Spacer(1, 3 * mm)
    ]

    sections = report_data.get("sections", [])

    if isinstance(sections, list) and sections:

        for item in sections:

            if not isinstance(item, dict):
                continue

            original_name = item.get("name", "Unnamed module")

            name = t["modules"].get(
                original_name,
                original_name
            )

            raw_status = str(
                item.get("status", "UNKNOWN")
            ).upper()

            status_text = t["status"].get(
                raw_status,
                raw_status
            )

            original_details = str(
                item.get("details", "No details provided")
            )

            details = t["messages"].get(
                original_details,
                original_details
            )

            if raw_status in ("READY", "PASS", "OK"):
                status_color = GREEN
            elif raw_status in ("WARNING", "UNKNOWN"):
                status_color = YELLOW
            else:
                status_color = RED

            result_card = Table([[
                p(name, value_style),
                Paragraph(
                    f'<font color="{status_color.hexval()}">'
                    f'<b>{escape(status_text)}</b></font>',
                    body_style
                ),
            ], [
                p(details, small_style),
                "",
            ]], colWidths=[130 * mm, 46 * mm])

            result_card.setStyle(TableStyle([
                ("SPAN", (0, 1), (1, 1)),
                ("BACKGROUND", (0, 0), (-1, -1), PANEL),
                ("LINEBEFORE", (0, 0), (0, -1), 2, RED),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]))

            story.append(
                KeepTogether([
                    result_card,
                    Spacer(1, 2 * mm)
                ])
            )

    else:
        story.append(p(t["no_results"], small_style))

    # ======================================
    # 04. FINDINGS
    # ======================================

    story += [
        section(t["findings"]),
        Spacer(1, 3 * mm)
    ]

    findings = collect_findings(report_data)

    if findings:

        for index, finding in enumerate(findings, start=1):

            finding_type = (
                finding.get("type")
                or finding.get("module")
                or finding.get("risk")
                or t["potential"]
            )

            description = (
                finding.get("description")
                or finding.get("message")
                or finding.get("details")
            )

            if description is None:
                description = json.dumps(
                    finding,
                    ensure_ascii=False,
                    default=str
                )

            finding_card = Table([[
                p(f"#{index:02d}", value_style),
                [
                    p(finding_type, value_style),
                    Spacer(1, 1 * mm),
                    p(description, small_style),
                ],
            ]], colWidths=[17 * mm, 159 * mm])

            finding_card.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), PANEL),
                ("LINEBEFORE", (0, 0), (0, -1), 2, RED),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]))

            story.append(
                KeepTogether([
                    finding_card,
                    Spacer(1, 2 * mm)
                ])
            )

    else:
        story.append(p(t["no_findings"], small_style))

    # ======================================
    # 05. REPORT NOTES
    # ======================================

    story += [
        section(t["notes"]),
        Spacer(1, 3 * mm)
    ]

    note = Table(
        [[p(t["disclaimer"], small_style)]],
        colWidths=[176 * mm]
    )

    note.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PANEL),
        ("LINEBEFORE", (0, 0), (0, -1), 2, RED),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
    ]))

    story.append(note)

    report_notes = collect_report_notes(report_data)

    if report_notes:

        for report_note in report_notes:

            story.append(Spacer(1, 2 * mm))

            note_card = Table(
                [[p(report_note, small_style)]],
                colWidths=[176 * mm]
            )

            note_card.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), PANEL),
                ("LINEBEFORE", (0, 0), (0, -1), 1.5, YELLOW),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]))

            story.append(note_card)

    else:
        story.append(Spacer(1, 2 * mm))
        story.append(p(t["no_notes"], small_style))

    # ======================================
    # PAGE DESIGN
    # ======================================

    def draw_page(canvas, document):

        canvas.saveState()

        page_width, page_height = A4

        # Background
        canvas.setFillColor(DARK)
        canvas.rect(
            0,
            0,
            page_width,
            page_height,
            fill=1,
            stroke=0
        )

        # Header bar
        canvas.setFillColor(PANEL)
        canvas.rect(
            0,
            page_height - 15 * mm,
            page_width,
            15 * mm,
            fill=1,
            stroke=0
        )

        # Red accent
        canvas.setFillColor(RED)
        canvas.rect(
            0,
            page_height - 15 * mm,
            3 * mm,
            15 * mm,
            fill=1,
            stroke=0
        )

        canvas.setFillColor(WHITE)
        canvas.setFont(bold_font, 9)
        canvas.drawString(
            17 * mm,
            page_height - 9 * mm,
            "OKU-RUZEN"
        )

        canvas.setFillColor(GRAY)
        canvas.setFont(regular_font, 7)
        canvas.drawRightString(
            page_width - 17 * mm,
            page_height - 9 * mm,
            "2026"
        )

        # Footer line
        canvas.setFillColor(RED)
        canvas.rect(
            17 * mm,
            14 * mm,
            page_width - 34 * mm,
            0.5 * mm,
            fill=1,
            stroke=0
        )

        canvas.setFillColor(GRAY)
        canvas.setFont(regular_font, 6.5)

        canvas.drawString(
            17 * mm,
            9 * mm,
            t["created"]
        )

        canvas.drawRightString(
            page_width - 17 * mm,
            9 * mm,
            f"{t['page']} {document.page}"
        )

        canvas.restoreState()

    doc.build(
        story,
        onFirstPage=draw_page,
        onLaterPages=draw_page
    )

    return filepath
