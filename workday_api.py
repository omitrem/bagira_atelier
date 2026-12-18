from datetime import datetime, timedelta, timezone
import requests
from requests.exceptions import HTTPError, RequestException, Timeout

API_URL = 'https://isdayoff.ru/api/getdata'
PERM_TZ = timezone(timedelta(hours=5))


def get_day_status(target_date, label):
    params = {
        'year': target_date.year,
        'month': f'{target_date.month:02d}',
        'day': f'{target_date.day:02d}',
        'cc': 'ru',
        'pre': 1,
        'sd': 1,
    }
    try:
        response = requests.get(API_URL, params=params, timeout=5)
        response.raise_for_status()
        code = response.text.strip()
    except (HTTPError, Timeout, RequestException):
        return f'{label}: график уточняйте по телефону'

    if code == '1':
        return f'{label}: выходной'
    if code == '2':
        return f'{label}: сокращенный рабочий день, 10:00 - 17:00'
    if code == '0':
        hours = '10:00 - 17:00' if target_date.weekday() == 5 else '10:00 - 18:00'
        return f'{label}: работаем, {hours}'
    return f'{label}: график уточняйте по телефону'


def get_work_statuses():
    today = datetime.now(PERM_TZ).date()
    tomorrow = today + timedelta(days=1)
    return {
        'today': get_day_status(today, 'Сегодня'),
        'tomorrow': get_day_status(tomorrow, 'Завтра'),
    }
