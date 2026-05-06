import re

def extract_number(value: str) -> float:
    if not value:
        return 0.0
    cleaned = re.sub(r'[^\d.,]', '', str(value).replace(',', '.'))
    try:
        return float(cleaned)
    except ValueError:
        return 0.0

def extract_int(value: str) -> int:
    return int(extract_number(value))

def parse_quantity(value: str) -> float:
    match = re.search(r'[\d.,]+', str(value))
    if match:
        return float(match.group().replace(',', '.'))
    return 0.0

def parse_date(value: str) -> str:
    value = value.strip()
    if re.match(r'\d{2}\.\d{2}\.\d{4}', value):
        return value
    if re.match(r'\d{4}-\d{2}-\d{2}', value):
        return value
    months = {'января':'01','февраля':'02','марта':'03','апреля':'04','мая':'05','июня':'06',
              'июля':'07','августа':'08','сентября':'09','октября':'10','ноября':'11','декабря':'12'}
    match = re.search(r'(\d{1,2})\s+(\w+)\s+(\d{4})', value)
    if match:
        day, month, year = match.groups()
        month_num = months.get(month.lower())
        if month_num:
            return f'{day.zfill(2)}.{month_num}.{year}'
    return value

def parse_rating(value: str) -> int:
    match = re.search(r'(\d+)', str(value))
    if match:
        return int(match.group(1))
    return 0
    