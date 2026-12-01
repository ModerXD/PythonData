import numpy as np
import pandas as pd

# 1
print('Задание 1')
dataFrame = {
    'id' : [0, 1, 2, 3, 4],
    'name' : ['Bob', 'Tob', 'Hob', 'Mob', 'Lob'],
    'age' : [23, 24, 19, 20, 35],
    'salary' : [1000, 2000, 3000, 4000, 5000],
    'department' : ['IT', 'HR', 'IT', 'Cleaning', 'Managment'],
    'hiredate' : ["2026-01-05", "2026-02-05", "2026-02-07", "2026-03-01", "2027-02-01"],
    'is_active' : [True, False, True, True, False],
}

df = pd.DataFrame(dataFrame)
print(df.to_string())

# 2
print('\nЗадание 2')
df.to_csv('pandas3.csv')
df.to_csv('pandas3withoutIndex.csv', index=False)

readDF = pd.DataFrame(pd.read_csv(
    'pandas3withoutIndex.csv',
    usecols=['id', 'name', 'age', 'salary', 'department', 'hiredate', 'is_active'],
    dtype={
        'id': 'int32',
        'name': 'string',
        'age': 'int32',
        'salary': 'float64',
        'department': 'string',
        'is_active': 'bool',
    },
    parse_dates=['hiredate']
))
print(readDF.dtypes.to_string())

from os import path
print(f'\nРазница между файлами с индексом и без: {path.getsize('pandas3.csv') - path.getsize('pandas3withoutIndex.csv')} байтов')

# 3
print('\nЗадание 3')
import json

nestedDF = pd.DataFrame({
    'id': [0, 1, 2],
    'name': ['Bob', 'Tob', 'Hob'],
    'skills': [['python', 'sql'], ['unity', 'c#', 'git'], ['testing']],
    'contacts': [
        {'email': 'bob@shop.ru', 'phone': '111'},
        {'email': 'tob@shop.ru', 'phone': '222'},
        {'email': 'hob@shop.ru', 'phone': '333'},
    ],
})
print(nestedDF.to_string())

orients = ['records', 'columns', 'index', 'split']
for orient in orients:
    nestedDF.to_json(f'pandas3_{orient}.json', orient=orient, force_ascii=False, indent=2)

print('\nРазмеры JSON-файлов:')
for orient in orients:
    print(f'{orient}: {path.getsize(f"pandas3_{orient}.json")} байтов')

print('\nСтруктура (верхний уровень):')
for orient in orients:
    with open(f'pandas3_{orient}.json', encoding='utf-8') as f:
        data = json.load(f)
    if isinstance(data, list):
        print(f'{orient}: список из {len(data)} объектов, ключи записи: {list(data[0].keys())}')
    else:
        print(f'{orient}: словарь, ключи: {list(data.keys())}')

backDF = pd.read_json('pandas3_records.json', orient='records')
print('\nПрочитано обратно (records):')
print(backDF.to_string())

with open('pandas3_records.json', encoding='utf-8') as f:
    records = json.load(f)

flatDF = pd.json_normalize(records)
print('\njson_normalize (contacts разложились на столбцы):')
print(flatDF.to_string())

skillsDF = pd.json_normalize(records, record_path='skills', meta=['id', 'name'])
skillsDF = skillsDF.rename(columns={0: 'skill'})
print('\njson_normalize (record_path=skills):')
print(skillsDF.to_string())

# 4
print('\nЗадание 4')
import time

bigDF = pd.concat([df] * 20000, ignore_index=True)
bigDF['id'] = np.arange(len(bigDF))
bigDF['hiredate'] = pd.to_datetime(bigDF['hiredate'])
print(f'Строк в большом DataFrame: {len(bigDF)}')

bigDF.to_csv('big.csv', index=False)
compressions = ['snappy', 'gzip', 'brotli']
for comp in compressions:
    bigDF.to_parquet(f'big_{comp}.parquet', compression=comp)

csvSize = path.getsize('big.csv')
print(f'\nCSV: {csvSize} байтов')
for comp in compressions:
    size = path.getsize(f'big_{comp}.parquet')
    print(f'parquet ({comp}): {size} байтов, в {csvSize / size:.1f} раз меньше CSV')

start = time.perf_counter()
pd.read_csv('big.csv')
csvTime = time.perf_counter() - start

start = time.perf_counter()
pd.read_parquet('big_snappy.parquet')
parquetTime = time.perf_counter() - start

print(f'\nЧтение CSV: {csvTime:.4f} с')
print(f'Чтение Parquet: {parquetTime:.4f} с')

start = time.perf_counter()
prunedDF = pd.read_parquet('big_snappy.parquet', columns=['name', 'salary'])
prunedTime = time.perf_counter() - start
print(f'\nЧтение двух столбцов: {prunedTime:.4f} с')
print(prunedDF.head().to_string())

parquetDF = pd.read_parquet('big_snappy.parquet')
csvDF = pd.read_csv('big.csv')
typesDF = pd.DataFrame({
    'original': bigDF.dtypes.astype(str),
    'csv': csvDF.dtypes.astype(str),
    'parquet': parquetDF.dtypes.astype(str),
})
print('\nТипы данных (hiredate в CSV превращается в строку, в Parquet - нет):')
print(typesDF.to_string())

# 5
print('\nЗадание 5')
aggDF = bigDF.groupby('department', as_index=False).agg(
    mean_salary=('salary', 'mean'),
    employees=('id', 'count'),
)
bigDF.to_hdf('data.h5', key='employees', mode='w', format='fixed')
aggDF.to_hdf('data.h5', key='agg_by_department', mode='a', format='fixed')

with pd.HDFStore('data.h5', mode='r') as store:
    print(f'Ключи в файле: {store.keys()}')

readAgg = pd.read_hdf('data.h5', key='agg_by_department')
print('\nПрочитали только агрегат:')
print(readAgg.to_string())

bigDF.to_hdf('data_fixed.h5', key='employees', mode='w', format='fixed')
bigDF.to_hdf('data_table.h5', key='employees', mode='w', format='table', data_columns=['department', 'salary'])
print(f'\nfixed: {path.getsize("data_fixed.h5")} байтов')
print(f'table: {path.getsize("data_table.h5")} байтов')

try:
    pd.read_hdf('data_fixed.h5', key='employees', where='salary > 3000')
except Exception as e:
    print(f'where на fixed не работает: {type(e).__name__}')

queryDF = pd.read_hdf('data_table.h5', key='employees', where="department == 'IT' & salary >= 3000")
print(f'\nwhere-запрос вернул {len(queryDF)} строк из {len(bigDF)}')
print(queryDF.head().to_string())

print(f'\nCSV: {csvSize} байтов')
print(f'HDF5 (fixed): {path.getsize("data_fixed.h5")} байтов')
print(f'HDF5 (table): {path.getsize("data_table.h5")} байтов')

# 6
print('\nЗадание 6')


def measure(name, write, read, file):
    start = time.perf_counter()
    write(file)
    write_time = time.perf_counter() - start

    start = time.perf_counter()
    read(file)
    read_time = time.perf_counter() - start

    return {
        'format': name,
        'size_bytes': path.getsize(file),
        'write_sec': round(write_time, 4),
        'read_sec': round(read_time, 4),
    }


results = [
    measure('CSV', lambda f: bigDF.to_csv(f, index=False), pd.read_csv, 'm.csv'),
    measure('JSON', lambda f: bigDF.to_json(f, orient='records', date_format='iso'), pd.read_json, 'm.json'),
    measure('Parquet (snappy)', lambda f: bigDF.to_parquet(f, compression='snappy'), pd.read_parquet, 'm.parquet'),
    measure('HDF5 (fixed)', lambda f: bigDF.to_hdf(f, key='df', mode='w', format='fixed'),
            lambda f: pd.read_hdf(f, key='df'), 'm_fixed.h5'),
    measure('HDF5 (table)', lambda f: bigDF.to_hdf(f, key='df', mode='w', format='table'),
            lambda f: pd.read_hdf(f, key='df'), 'm_table.h5'),
]

report = pd.DataFrame(results).set_index('format')
report['size_vs_csv'] = (report['size_bytes'] / report.loc['CSV', 'size_bytes']).round(2)
print(report.to_string())

print('\nВыводы:')
print('Для аналитики: Parquet - компактный, быстрый, хранит типы и умеет column pruning')
print('Для обмена данными: CSV - для небольших таблиц, JSON для API и вложенных структур')
print('Для научных расчётов: HDF5 - несколько объектов в одном файле и запросы через where')