import pandas as pd
ds = pd.read_csv('/Users/daviddavid/Desktop/Учеба/питон/archive (1)/student_dropout.csv')
columns = ["final_gpa", "attendance_pct", "study_hours_week"]
numbers = ds[columns]
print("описательные статистики")
print(numbers.describe()) #выводим среднее медиану квартили и разброс
print("дисперсия")
print(numbers.var()) #считаем выборочную дисперсию для каждого показателя
print("размах")
print((numbers.max() - numbers.min())) #вычитаем минимум из максимума
print("межквартильный размах")
print((numbers.quantile(0.75) - numbers.quantile(0.25))) #вычитаем первый квартиль из третьего
scholarship = ds["scholarship"].map({0: "без стипендии", 1: "со стиендией"}) #заменяем коды понятными подписями
dropout = ds["dropout"].map({0: "остался", 1: "ушёл"}) #подписываем группы по уходу
table = pd.crosstab(scholarship, dropout, margins=True, margins_name="всего") #считаем студентов в каждой паре категорий
print("таблица сопряжённости по количеству студентов")
print(table)
table_percent = pd.crosstab(scholarship, dropout, normalize="index") * 100 #считаем проценты внутри каждой группы по стипендии
print("таблица сопряжённости в процентах")
print(table_percent)
print("корреляция числовых показателей")
print(numbers.corr(method="pearson")) #считаем линейную связь между парами показателей