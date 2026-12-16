import pandas as pd

ds = pd.read_csv('/Users/daviddavid/Downloads/dirty_customers.csv')

# print(ds.columns.tolist())
# print(ds.head(3))

# исправление ошибок связанных с именами
ds['full_name'] = ds['full_name'].str.strip() #убирает лишние пробелы в начале и в конце
ds['full_name'] = ds['full_name'].str.title() #приводит к общему правилу регистра : первая буква заглавная а остальные строчные

unique_names = ds["full_name"].dropna().drop_duplicates()

for name in unique_names:
    same_start = unique_names.str.startswith(name, na = False)
    longer = unique_names.str.len() > len(name)
    candidates = unique_names[same_start & longer]
    # print(name, candidates.tolist())

corrections = {
    'Frank Mille': 'Frank Miller',
    'Eve Davi': 'Eve Davis',
    'Bob Smit': 'Bob Smith',
    'Ivy Taylo': 'Ivy Taylor',
    'Jack Anderso': 'Jack Anderson',
    'Grace Wilso': 'Grace Wilson',
    'Alice Johnso': 'Alice Johnson',
    'David Brow': 'David Brown',
    'Carol Whit': 'Carol White',
    'Hank Moor': 'Hank Moore',
}

ds['full_name'] = ds['full_name'].replace(corrections)
# unique_names = ds["full_name"].dropna().drop_duplicates()
# print(unique_names.tolist())

# исправление ошибок связанных с email
missing = ds["email"].isna() # проверяет ячейку и если там пропуск пишет true
ds['email'] = ds['email'].fillna("unknown")
# print(ds['email'].isna().sum()) # получилось 0
ds["email"] = ds["email"].str.strip().str.lower()
markers = ["", "n/a", "-", "none", "null", "?"]
ds["email"] = ds["email"].mask(ds["email"].isin(markers), "unknown")

valid_emails = ds["email"].str.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", na=False)
not_valid = ds["email"].ne("unknown") & ~valid_emails
ds["email"] = ds["email"].mask(not_valid, "unknown") #заменяет все где not_valid == 1 на unknown

#исправление в account_status (привести все к нижнему регистру )
ds["account_status"] = ds["account_status"].str.strip().str.lower()
# print(ds["account_status"].value_counts())

#исправление столбца country (общий регистр и названия )
ds["country"] = ds["country"].str.strip().str.lower()
unique_countries = ds["country"].dropna().drop_duplicates()
# print(unique_countries.tolist())
country_corrections = {"usa": "united states","u.s.a.": "united states","uk": "united kingdom",}
ds["country"] = ds["country"].replace(country_corrections)
ds["country"] = ds["country"].str.title()
# print(ds["country"].value_counts())

#исправление возраста (пустые ячейки + некорректные значения )
# очистка возраста
age = ds["age"].astype("string").str.strip()
age = pd.to_numeric(age, errors="coerce")  # последняя фраза чтоб превратить текст который не превращается в число в пропуски
bad_age = (age < 0) | (age > 120)
age = age.mask(bad_age)
ds["age"] = age.astype("string").fillna("unknown")
# print("Неизвестный возраст:", ds["age"].eq("unknown").sum())

#заменяем пропуски + пересчитываем суммы
raw_amount = ds["order_amount"].astype("string").str.strip() #очистка суммы заказа
markers = ["", "n/a", "-", "none", "null", "?", "unknown"]
missing = raw_amount.isna() | raw_amount.str.lower().isin(markers)
amount = pd.to_numeric(raw_amount.mask(missing), errors="coerce") #пробуем прочитать суммы как числа
failed = ~missing & amount.isna() #ищем записи которые не являются пропусками но не читаются как числа
# print("записи, которые не удалось прочитать как числа:")
# print(raw_amount[failed].value_counts().head(10))
# print("статистика по суммам:") #смотрим какие суммы есть среди чисел
# print(amount.describe())
# print("пять самых маленьких сумм:", amount.nsmallest(5).tolist())
# print("пять самых больших сумм:", amount.nlargest(5).tolist())
negative = amount.lt(0).fillna(False) #отмечаем суммы меньше нуля
ds["order_amount"] = raw_amount.mask(missing | negative, "unknown") #заменяем пропуски и отрицательные суммы
# print("Неизвестных сумм:", ds["order_amount"].eq("unknown").sum())print("неизвестных сумм:", ds["order_amount"].eq("unknown").sum())

#работаем с датами (приводим все все к одному виду)
raw_date = ds["signup_date"].astype("string").str.strip()
parsed_date = pd.to_datetime(raw_date, format="%Y-%m-%d", errors="coerce") #сначала пробуем формат год месяц день
date_formats = [
    "%m/%d/%Y", #месяц день год через косую черту
    "%d-%m-%Y", #день месяц год через дефис
    "%B %d, %Y", #месяц написан словами
]
for date_format in date_formats:
    other_dates = pd.to_datetime(raw_date, format=date_format, errors="coerce") #пробуем разобрать даты в очередном формате
    parsed_date = parsed_date.fillna(other_dates) #заполняем только даты которые ещё не разобрали
# print("Не удалось разобрать дат:", parsed_date.isna().sum())
ds["signup_date"] = parsed_date.dt.strftime("%Y-%m-%d").fillna("unknown") #записываем даты в одном формате а пропуски заменяем на unknown

#заменяем пустыне значения на unknown как и везде
notes = ds["notes"].astype("string").str.strip()
ds["notes"] = notes.replace("", "unknown").fillna("unknown")

