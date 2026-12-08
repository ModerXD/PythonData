import os
import time
import sqlite3
import tracemalloc
from datetime import date, datetime

import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text

def timeIt(func):
    start = time.perf_counter()
    result = func()
    return result, time.perf_counter() - start

def peakMemory(func):
    tracemalloc.start()
    start = time.perf_counter()
    result = func()
    elapsed = time.perf_counter() - start
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return result, elapsed, peak / 1024 / 1024

def removeFile(name):
    if os.path.exists(name):
        os.remove(name)

# 1
print('Задание 1')

# 1.1
print('\nЗадание 1.1')
removeFile('test.db')
con = sqlite3.connect('test.db')
cur = con.cursor()

with open('SQL.txt', encoding='utf-8') as f:
    cur.executescript(f.read())
con.commit()

tables = cur.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall()
print(f'Созданные таблицы: {[t[0] for t in tables]}')

# 1.2
print('\nЗадание 1.2')
print(f'Версия SQLite: {sqlite3.sqlite_version}')
print(f'Версия БД (через SQL): {cur.execute("SELECT sqlite_version()").fetchone()[0]}')

# 1.3
print('\nЗадание 1.3')
today = date.today()
teachers = cur.execute('SELECT Teacher_Id, Joining_Date FROM Teacher').fetchall()
experience = []
for teacherId, joiningDate in teachers:
    joined = datetime.strptime(joiningDate, '%Y-%m-%d').date()
    years = (today - joined).days // 365
    experience.append((years, teacherId))

cur.executemany('UPDATE Teacher SET Experience = ? WHERE Teacher_Id = ?', experience)
con.commit()
print(f'Опыт проставлен {cur.rowcount} учителям (на {today})')

# 1.4
print('\nЗадание 1.4А')
for school in cur.execute('SELECT School_Id, School_Name, Place_Count FROM School').fetchall():
    print('Данные по школе:')
    print(f'  • ID школы: {school[0]}')
    print(f'  • Название школы: {school[1]}')
    print(f'  • Количество мест: {school[2]}')
    print()

for teacher in cur.execute('SELECT * FROM Teacher').fetchall():
    print('Данные по учителю:')
    print(f'  • ID Учителя: {teacher[0]}')
    print(f'  • Имя учителя: {teacher[1]}')
    print(f'  • ID школы: {teacher[2]}')
    print(f'  • Дата начала работы: {teacher[3]}')
    print(f'  • Специализация: {teacher[4]}')
    print(f'  • Зарплата: {teacher[5]}')
    print(f'  • Опыт работы: {teacher[6]}')
    print()

print('Задание 1.4Б')
query = '''
    SELECT t.Teacher_Id, t.Teacher_Name, t.School_Id, s.School_Name,
           t.Joining_Date, t.Speciality, t.Salary, t.Experience
    FROM Teacher t
    JOIN School s ON s.School_Id = t.School_Id
'''
for teacher in cur.execute(query).fetchall():
    print(f'  • ID Учителя: {teacher[0]}')
    print(f'  • Имя учителя: {teacher[1]}')
    print(f'  • ID школы: {teacher[2]}')
    print(f'  • Название школы: {teacher[3]}')
    print(f'  • Дата начала работы: {teacher[4]}')
    print(f'  • Специализация: {teacher[5]}')
    print(f'  • Зарплата: {teacher[6]}')
    print(f'  • Опыт работы: {teacher[7]}')
    print()

con.close()

# 2
print('Задание 2')

# 2.2
print('\nЗадание 2.2')
con = sqlite3.connect('Students.db')
cur = con.cursor()

cur.execute('DELETE FROM Students WHERE Student_id > 204')
cur.execute('DROP TABLE IF EXISTS Cars')
con.commit()
print('Подключились к Students.db')

# 2.3
print('\nЗадание 2.3')
students = pd.read_sql('SELECT * FROM Students', con)
print(students.to_string())

# 2.4
print('\nЗадание 2.4')
newStudents = pd.DataFrame({
    'Student_id': [205, 206, 207],
    'Student_name': ['Мария', 'Олег', 'Светлана'],
    'School_id': [1, 2, 3],
})
newStudents.to_sql('Students', con, if_exists='append', index=False)
students = pd.read_sql('SELECT * FROM Students', con)
print(students.to_string())

# 2.5
print('\nЗадание 2.5')
cur.execute('CREATE TABLE Cars (Car TEXT NOT NULL, Student_Id INTEGER NOT NULL)')
cars = pd.DataFrame({
    'Car': ['Lada Vesta', 'Toyota Camry', 'Kia Rio'],
    'Student_Id': [205, 206, 207],
})
cars.to_sql('Cars', con, if_exists='append', index=False)
print(pd.read_sql('SELECT * FROM Cars', con).to_string())

# 2.6
print('\nЗадание 2.6')
studentCars = pd.read_sql('''
    SELECT s.Student_name, c.Car
    FROM Students s
    JOIN Cars c ON c.Student_Id = s.Student_id
''', con)
print(studentCars.to_string())
studentCars.to_excel('task2.xlsx', index=False)

con.close()

# 3
print('\nЗадание 3')

# 3.1
print('\nЗадание 3.1')
removeFile('lab.db')
engine = create_engine('sqlite:///lab.db')
engine.connect().close()
print(f'Создали lab.db: {os.path.exists("lab.db")}')

# 3.2
print('\nЗадание 3.2')
employees = pd.DataFrame({
    'id': range(1, 11),
    'name': ['Bob', 'Tob', 'Hob', 'Mob', 'Lob', 'Rob', 'Sob', 'Dob', 'Gob', 'Fob'],
    'department': ['IT', 'HR', 'IT', 'Cleaning', 'Managment', 'IT', 'HR', 'IT', 'Cleaning', 'HR'],
    'salary': [1000, 2000, 3000, 4000, 5000, 6000, 7000, 8000, 9000, 10000],
    'hire_date': pd.to_datetime([
        '2026-01-05', '2025-02-05', '2024-02-07', '2023-03-01', '2022-02-01',
        '2021-06-15', '2020-09-09', '2019-11-30', '2018-04-12', '2017-07-07',
    ]),
})
print(employees.to_string())

# 3.3
print('\nЗадание 3.3')
rows = employees.to_sql('employees', engine, if_exists='replace', index=False)
print(f'Записано строк: {rows}')

# 3.4
print('\nЗадание 3.4')
tableDF = pd.read_sql_table('employees', engine)
print('read_sql_table:')
print(tableDF.to_string())

queryDF = pd.read_sql_query('SELECT name, salary FROM employees WHERE department = \'IT\'', engine)
print('\nread_sql_query:')
print(queryDF.to_string())

# 4
print('\nЗадание 4')

rng = np.random.default_rng(42)
nBig = 1_000_000
bigEmployees = pd.DataFrame({
    'id': np.arange(nBig),
    'name': 'user_' + pd.Series(np.arange(nBig)).astype(str),
    'department': rng.choice(['IT', 'HR', 'Cleaning', 'Managment', 'Sales'], nBig),
    'salary': rng.integers(1000, 100_000, nBig),
})
bigEmployees.to_sql('employees_big', engine, if_exists='replace', index=False)
print(f'Строк в employees_big: {nBig}')

# 4.1
print('\nЗадание 4.1')
safeQuery = text('SELECT id, name, salary FROM employees_big WHERE department = :dept AND salary >= :minSalary')
safeQuery = safeQuery.bindparams(dept='IT', minSalary=90_000)
safeDF = pd.read_sql_query(safeQuery, engine)
print(safeDF.head().to_string())
print(f'Строк: {len(safeDF)}')


# 4.2
print('\nЗадание 4.2')


def filterInPandas():
    df = pd.read_sql_table('employees_big', engine)
    return df[(df['department'] == 'IT') & (df['salary'] >= 90_000)][['id', 'name', 'salary']]


def filterInSql():
    return pd.read_sql_query(safeQuery, engine)


# 4.3
print('\nЗадание 4.3')
pandasResult, pandasTime, pandasMem = peakMemory(filterInPandas)
sqlResult, sqlTime, sqlMem = peakMemory(filterInSql)

print(f'Фильтрация в pandas: {pandasTime:.3f} с, пик памяти {pandasMem:.1f} МБ, строк {len(pandasResult)}')
print(f'Фильтрация в SQL:    {sqlTime:.3f} с, пик памяти {sqlMem:.1f} МБ, строк {len(sqlResult)}')
print(f'SQL быстрее в {pandasTime / sqlTime:.1f} раз, экономит памяти в {pandasMem / sqlMem:.1f} раз')
print(f'Результаты совпадают: {len(pandasResult) == len(sqlResult)}')

# 5
print('\nЗадание 5')

# 5.1
print('\nЗадание 5.1')
removeFile('events.db')
eventsEngine = create_engine('sqlite:///events.db')
nEvents = 2_000_000
writeChunk = 200_000
eventTypes = ['view', 'click', 'purchase', 'refund', 'login']

start = time.perf_counter()
for i in range(0, nEvents, writeChunk):
    part = pd.DataFrame({
        'event_id': np.arange(i, i + writeChunk),
        'user_id': rng.integers(0, 10_000, writeChunk),
        'event_type': rng.choice(eventTypes, writeChunk),
        'amount': rng.random(writeChunk).round(2) * 100,
    })
    part.to_sql('events', eventsEngine, if_exists='append', index=False)
print(f'Таблица events: {nEvents} строк, создана за {time.perf_counter() - start:.1f} с')
print(f'Размер events.db: {os.path.getsize("events.db") / 1024 / 1024:.1f} МБ')

# 5.2
print('\nЗадание 5.2')
fullDF, fullTime, fullMem = peakMemory(lambda: pd.read_sql('SELECT * FROM events', eventsEngine))
print(f'Целиком: {fullTime:.2f} с, пик памяти {fullMem:.1f} МБ, строк {len(fullDF)}')
del fullDF

# 5.3
print('\nЗадание 5.3')


def aggregateByChunks():
    total = None
    for chunk in pd.read_sql('SELECT * FROM events', eventsEngine, chunksize=100_000):
        part = chunk.groupby('event_type')['amount'].agg(['sum', 'count'])
        total = part if total is None else total.add(part, fill_value=0)
    total['mean'] = total['sum'] / total['count']
    return total.sort_index()


chunkAgg, chunkTime, chunkMem = peakMemory(aggregateByChunks)
print(f'По частям: {chunkTime:.2f} с, пик памяти {chunkMem:.1f} МБ')
print(chunkAgg.to_string())

# 5.4
print('\nЗадание 5.4')
sqlAgg, sqlAggTime, sqlAggMem = peakMemory(lambda: pd.read_sql('''
    SELECT event_type, SUM(amount) AS sum, COUNT(*) AS count, AVG(amount) AS mean
    FROM events
    GROUP BY event_type
    ORDER BY event_type
''', eventsEngine, index_col='event_type'))
print(f'Агрегация в SQL: {sqlAggTime:.2f} с, пик памяти {sqlAggMem:.2f} МБ')
print(sqlAgg.to_string())

print(f'\nSUM совпадает:   {np.allclose(chunkAgg["sum"], sqlAgg["sum"])}')
print(f'COUNT совпадает: {(chunkAgg["count"].astype(int) == sqlAgg["count"]).all()}')
print(f'MEAN совпадает:  {np.allclose(chunkAgg["mean"], sqlAgg["mean"])}')
print(f'\nИтого: целиком {fullMem:.0f} МБ, чанками {chunkMem:.0f} МБ, SQL {sqlAggMem:.2f} МБ')

# 6
print('\nЗадание 6')

# 6.1
print('\nЗадание 6.1')
nWrite = 200_000
writeDF = pd.DataFrame({
    'id': np.arange(nWrite),
    'category': rng.choice(['A', 'B', 'C', 'D'], nWrite),
    'value': rng.random(nWrite) * 1000,
    'qty': rng.integers(1, 100, nWrite),
})
removeFile('write.db')
writeEngine = create_engine('sqlite:///write.db')


def writeDefault():
    writeDF.to_sql('t_default', writeEngine, if_exists='replace', index=False)

def writeMulti():
    writeDF.to_sql('t_multi', writeEngine, if_exists='replace', index=False, method='multi', chunksize=2000)

def writeNative():
    nativeCon = sqlite3.connect('write.db')
    nativeCon.execute('DROP TABLE IF EXISTS t_native')
    nativeCon.execute('CREATE TABLE t_native (id INTEGER, category TEXT, value REAL, qty INTEGER)')
    nativeCon.executemany('INSERT INTO t_native VALUES (?, ?, ?, ?)', writeDF.itertuples(index=False, name=None))
    nativeCon.commit()
    nativeCon.close()


# 6.2
print('\nЗадание 6.2')
_, defaultTime = timeIt(writeDefault)
_, multiTime = timeIt(writeMulti)
_, nativeTime = timeIt(writeNative)
print(f'По умолчанию:          {defaultTime:.3f} с')
print(f'method="multi":        {multiTime:.3f} с')
print(f'sqlite3 executemany:   {nativeTime:.3f} с')

checkCon = sqlite3.connect('write.db')
for tableName in ['t_default', 't_multi', 't_native']:
    print(f'{tableName}: {checkCon.execute(f"SELECT COUNT(*) FROM {tableName}").fetchone()[0]} строк')
checkCon.close()

# 6.3
print('\nЗадание 6.3')
_, appendTime = timeIt(lambda: writeDF.to_sql('t_default', writeEngine, if_exists='append', index=False))
_, replaceTime = timeIt(lambda: writeDF.to_sql('t_default', writeEngine, if_exists='replace', index=False))
print(f'if_exists="append":  {appendTime:.3f} с')
print(f'if_exists="replace": {replaceTime:.3f} с')

# 7
print('\nЗадание 7')

# 7.1
print('\nЗадание 7.1')
removeFile('schema.db')
schemaCon = sqlite3.connect('schema.db')
schemaCon.execute('''
    CREATE TABLE orders (
        order_id    INTEGER PRIMARY KEY,
        customer_id INTEGER NOT NULL,
        status      TEXT    NOT NULL,
        amount      REAL    NOT NULL,
        created_at  TEXT    NOT NULL
    )
''')

nOrders = 1_000_000
ordersDF = pd.DataFrame({
    'order_id': np.arange(nOrders),
    'customer_id': rng.integers(0, 50_000, nOrders),
    'status': rng.choice(['new', 'paid', 'shipped', 'cancelled'], nOrders),
    'amount': (rng.random(nOrders) * 10_000).round(2),
    'created_at': pd.Timestamp('2026-01-01') + pd.to_timedelta(rng.integers(0, 365 * 24 * 3600, nOrders), unit='s'),
})
ordersDF['created_at'] = ordersDF['created_at'].dt.strftime('%Y-%m-%d %H:%M:%S')
ordersDF.to_sql('orders', schemaCon, if_exists='append', index=False)
schemaCon.commit()

for column in schemaCon.execute('PRAGMA table_info(orders)').fetchall():
    print(f'  {column[1]:<12} {column[2]:<8} notnull={column[3]} pk={column[5]}')

# 7.2 и 7.3
print('\nЗадание 7.2 и 7.3')
selectQuery = 'SELECT * FROM orders WHERE customer_id = ?'
repeats = 50


def runSelects():
    for customerId in range(repeats):
        schemaCon.execute(selectQuery, (customerId,)).fetchall()


print('План без индекса:', schemaCon.execute('EXPLAIN QUERY PLAN ' + selectQuery, (1,)).fetchall()[0][-1])
_, noIndexTime = timeIt(runSelects)

schemaCon.execute('CREATE INDEX idx_orders_customer ON orders (customer_id)')
schemaCon.commit()
print('План с индексом: ', schemaCon.execute('EXPLAIN QUERY PLAN ' + selectQuery, (1,)).fetchall()[0][-1])
_, indexTime = timeIt(runSelects)

print(f'\n{repeats} SELECT без индекса: {noIndexTime:.3f} с')
print(f'{repeats} SELECT с индексом:  {indexTime:.3f} с')
print(f'Ускорение: {noIndexTime / indexTime:.0f}x')
schemaCon.close()

# 7.4
print('\nЗадание 7.4')
typesDF = pd.DataFrame({
    'int_col': np.array([1, 2, 3], dtype='int64'),
    'nullable_int': pd.array([1, None, 3], dtype='Int64'),
    'float_col': [1.5, 2.5, 3.5],
    'bool_col': [True, False, True],
    'str_col': pd.array(['a', 'b', 'c'], dtype='string'),
    'datetime_col': pd.to_datetime(['2026-01-01', '2026-02-01', '2026-03-01']),
    'category_col': pd.Categorical(['x', 'y', 'x']),
})
typesCon = sqlite3.connect(':memory:')
typesDF.to_sql('types_demo', typesCon, index=False)

print('Типы pandas -> типы SQLite, которые создал to_sql:')
sqlTypes = {row[1]: row[2] for row in typesCon.execute('PRAGMA table_info(types_demo)')}
realTypes = typesCon.execute(
    'SELECT ' + ', '.join(f'typeof({c})' for c in typesDF.columns) + ' FROM types_demo LIMIT 1'
).fetchone()
mapping = pd.DataFrame({
    'pandas': typesDF.dtypes.astype(str),
    'SQLite (объявленный)': pd.Series(sqlTypes),
    'SQLite (typeof)': pd.Series(dict(zip(typesDF.columns, realTypes))),
})
print(mapping.to_string())

backTypes = pd.read_sql('SELECT * FROM types_demo', typesCon)
print('\nЧто вернулось обратно из БД (bool -> int, datetime -> строка, category -> строка):')
print(backTypes.dtypes.astype(str).to_string())

restored = pd.read_sql('SELECT * FROM types_demo', typesCon, parse_dates=['datetime_col'])
restored['bool_col'] = restored['bool_col'].astype(bool)
restored['category_col'] = restored['category_col'].astype('category')
restored['nullable_int'] = restored['nullable_int'].astype('Int64')
print('\nПосле ручного восстановления:')
print(restored.dtypes.astype(str).to_string())
typesCon.close()

# 8
print('\nЗадание 8')
import duckdb

# 8.1
print('\nЗадание 8.1')
duck = duckdb.connect()
print(f'Версия DuckDB: {duckdb.__version__}')

# 8.2
print('\nЗадание 8.2')
writeDF.to_parquet('write.parquet')
print(f'Parquet: {os.path.getsize("write.parquet") / 1024 / 1024:.2f} МБ')

duckQuery = '''
    SELECT category, COUNT(*) AS cnt, AVG(value) AS avg_value, SUM(qty) AS total_qty
    FROM 'write.parquet'
    GROUP BY category
    ORDER BY category
'''

# 8.3
print('\nЗадание 8.3')
duckResult, duckTime = timeIt(lambda: duck.execute(duckQuery).df())
print(duckResult.to_string())
print(f'DuckDB по Parquet: {duckTime:.4f} с')

duckFromDF = duck.sql('SELECT category, MAX(value) AS max_value FROM writeDF GROUP BY category ORDER BY category').df()
print('\nDuckDB прямо по pandas DataFrame:')
print(duckFromDF.to_string())

# 8.4
print('\nЗадание 8.4')

def pandasSqlitePandas():
    chainCon = sqlite3.connect('chain.db')
    writeDF.to_sql('chain', chainCon, if_exists='replace', index=False)
    result = pd.read_sql('''
        SELECT category, COUNT(*) AS cnt, AVG(value) AS avg_value, SUM(qty) AS total_qty
        FROM chain
        GROUP BY category
        ORDER BY category
    ''', chainCon)
    chainCon.close()
    return result


removeFile('chain.db')
chainResult, chainTime = timeIt(pandasSqlitePandas)
print(chainResult.to_string())
print(f'pandas -> SQLite -> pandas: {chainTime:.4f} с')
print(f'DuckDB по Parquet:          {duckTime:.4f} с')
print(f'DuckDB быстрее в {chainTime / duckTime:.0f} раз')
print(f'Результаты совпадают: {np.allclose(chainResult[["avg_value", "total_qty"]], duckResult[["avg_value", "total_qty"]])}')
duck.close()

# 9
print('\nЗадание 9')

# 9.1
print('\nЗадание 9.1')
extractQuery = text('''
    SELECT id, name, department, salary, hire_date
    FROM employees
    WHERE salary >= :minSalary
''').bindparams(minSalary=3000)
extracted = pd.read_sql_query(extractQuery, engine, parse_dates=['hire_date'])
print(extracted.to_string())

# 9.2
print('\nЗадание 9.2')
transformed = extracted.copy()
transformed['salary_category'] = pd.cut(
    transformed['salary'],
    bins=[0, 4000, 7000, float('inf')],
    labels=['low', 'medium', 'high'],
    right=False,
).astype(str)
transformed['tenure_years'] = ((pd.Timestamp.today() - transformed['hire_date']).dt.days / 365.25).round(1)
print(transformed.to_string())

# 9.3
print('\nЗадание 9.3')
transformed.to_sql('employees_enriched', engine, if_exists='replace', index=False)

summary = pd.read_sql_query('''
    SELECT department,
           COUNT(*)                     AS employees,
           ROUND(AVG(salary), 1)        AS avg_salary,
           ROUND(AVG(tenure_years), 1)  AS avg_tenure
    FROM employees_enriched
    GROUP BY department
    ORDER BY avg_salary DESC
''', engine)
print('Итоговая агрегация по отделам:')
print(summary.to_string())

categories = pd.read_sql_query(
    'SELECT salary_category, COUNT(*) AS employees FROM employees_enriched GROUP BY salary_category', engine)
print('\nПо категориям зарплаты:')
print(categories.to_string())

engine.dispose()
eventsEngine.dispose()
writeEngine.dispose()
