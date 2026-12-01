import pandas as pd

# 7
print('Задание 7')
df = pd.read_csv('orders.csv')

df1 = pd.DataFrame()
df1['client_clean'] = df['client'].str.strip().str.title()
df1['city_clean'] = df['city'].str.strip().str.title()
df1['category_clean'] = df['category'].str.strip().str.lower()
df1['product_clean'] = df['product'].str.strip().str.upper()
df1['revenue'] = (df['qty'] * df['price'] * (1 - df['discount'])).round(2)

print(df1.to_string())

# 8
print('\nЗадание 8')
df2 = df1.copy()
df2['order_date'] = df['order_date']

df2['revenue_rank'] = df2['revenue'].rank(method='dense', ascending=False).astype(int)
df2 = df2.sort_values(by=['revenue', 'order_date'], ascending=[False, True])

print(df2.to_string())

# 9
print('\nЗадание 9')
df3 = df2.copy()
df3['order_date'] = pd.to_datetime(df3['order_date'])
df3['order_year'] = df3['order_date'].dt.year
df3['order_month'] = df3['order_date'].dt.month
df3['order_quarter'] = df3['order_date'].dt.quarter
df3['order_weekday'] = df3['order_date'].dt.day_name()
df3['is_weekend'] = df3['order_date'].dt.day_of_week >= 5

df3['delivery_date'] = df3['order_date'] + pd.to_timedelta(df['delivery_days'], unit='D')
df3['days_to_month_end'] = df3['order_date'].dt.days_in_month - df3['order_date'].dt.day

print(df3.to_string())

# 10
print('\nЗадание 10')
df4 = df3.copy()
df4['order_id'] = df['order_id']

dup_keys = ['client_clean', 'order_date', 'product_clean']
df4['duplicate_group_flag'] = df4.groupby(dup_keys)['revenue'].transform('size') > 1

df4 = df4.sort_values(by=['revenue', 'order_id'], ascending=[False, True])
df4 = df4.drop_duplicates(subset=dup_keys, keep='first')
df4 = df4.sort_values(by='order_id')

print(df4.to_string())

# 11
print('\nЗадание 11')
df5 = df4.copy()
df5['status'] = df['status']
df5['promo_code'] = df['promo_code']
df5['delivery_days'] = df['delivery_days']
df5['manager'] = df['manager']

df5['revenue_segment'] = pd.cut(df5['revenue'],
                                bins=[0, 1000, 5000, 20000, float('inf')],
                                labels=['low', 'medium', 'high', 'vip'],
                                right=False)

df5['status_ru'] = df5['status'].str.strip().str.lower().map({
    'new': 'новый',
    'paid': 'оплачен',
    'shipped': 'отправлен',
    'cancelled': 'отменён',
    'returned': 'возврат'
})
df5['promo_used'] = df5['promo_code'] != 'NO_PROMO'

print(df5.to_string())

# 12
print('\nЗадание 12')
df6 = df5.copy()


def get_priority(row):
    if row['status'] in ('cancelled', 'returned'):
        return 'archive'
    elif row['revenue'] >= 20000 and row['delivery_days'] <= 3:
        return 'A'
    elif row['revenue'] >= 5000:
        return 'B'
    else:
        return 'C'


df6['priority'] = df6.apply(get_priority, axis=1)
df6['manager_email'] = df6['manager'].str.strip().str.lower().str.replace(' ', '.', regex=False) + '@shop.ru'
df6['final_comment'] = df6['client_clean'] + ': ' + df6['priority'] + ', ' + df6['revenue_segment'].astype(str)

print(df6.to_string())

df6.to_csv('orders_final.csv', index=False, encoding='utf-8-sig')