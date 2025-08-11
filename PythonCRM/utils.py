from datetime import datetime
import locale

def format_currency(amount):
    """Форматування валюти в гривнях"""
    try:
        return f"{amount:,.2f} ₴".replace(',', ' ')
    except:
        return "0.00 ₴"

def format_date(date_str):
    """Форматування дати у зручному форматі"""
    try:
        if isinstance(date_str, str):
            date_obj = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        else:
            date_obj = date_str
        
        return date_obj.strftime("%d.%m.%Y")
    except:
        return str(date_str)

def format_datetime(datetime_str):
    """Форматування дати та часу"""
    try:
        if isinstance(datetime_str, str):
            datetime_obj = datetime.fromisoformat(datetime_str.replace('Z', '+00:00'))
        else:
            datetime_obj = datetime_str
        
        return datetime_obj.strftime("%d.%m.%Y %H:%M")
    except:
        return str(datetime_str)

def get_status_color(status):
    """Отримання кольору для статусу"""
    status_colors = {
        'Потенційний': '#FFA500',  # Помаранчевий
        'Активний': '#32CD32',     # Зелений
        'Закритий': '#4169E1',     # Синій
        'Втрачений': '#DC143C'     # Червоний
    }
    return status_colors.get(status, '#808080')  # Сірий за замовчуванням

def get_interaction_icon(interaction_type):
    """Отримання іконки для типу взаємодії"""
    icons = {
        'Телефонний дзвінок': '📞',
        'Email': '📧',
        'Зустріч': '🤝',
        'Презентація': '📊',
        'Переговори': '💼',
        'Підписання договору': '📝',
        'Інше': '💬'
    }
    return icons.get(interaction_type, '💬')

def validate_email(email):
    """Простая валідація email"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone):
    """Простая валідація телефону"""
    import re
    # Базова валідація для українських номерів
    pattern = r'^(\+38)?[0-9]{10}$'
    cleaned_phone = re.sub(r'[^\d+]', '', phone)
    return re.match(pattern, cleaned_phone) is not None

def get_month_name(month_number):
    """Отримання назви місяця українською"""
    months = {
        1: 'Січень', 2: 'Лютий', 3: 'Березень', 4: 'Квітень',
        5: 'Травень', 6: 'Червень', 7: 'Липень', 8: 'Серпень',
        9: 'Вересень', 10: 'Жовтень', 11: 'Листопад', 12: 'Грудень'
    }
    return months.get(month_number, f'Місяць {month_number}')

def get_weekday_name(weekday_number):
    """Отримання назви дня тижня українською"""
    weekdays = {
        0: 'Понеділок', 1: 'Вівторок', 2: 'Середа', 3: 'Четвер',
        4: "П'ятниця", 5: 'Субота', 6: 'Неділя'
    }
    return weekdays.get(weekday_number, f'День {weekday_number}')

def calculate_days_since(date_str):
    """Розрахунок кількості днів з певної дати"""
    try:
        if isinstance(date_str, str):
            date_obj = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        else:
            date_obj = date_str
        
        now = datetime.now()
        delta = now - date_obj
        return delta.days
    except:
        return 0

def truncate_text(text, max_length=50):
    """Скорочення тексту до вказаної довжини"""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."

def safe_float(value, default=0.0):
    """Безпечне перетворення в float"""
    try:
        return float(value)
    except (ValueError, TypeError):
        return default

def safe_int(value, default=0):
    """Безпечне перетворення в int"""
    try:
        return int(value)
    except (ValueError, TypeError):
        return default
