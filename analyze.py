import pandas as pd
df = pd.read_csv('students.csv')
df = df.sort_values(['ProcessInstanceId', 'EventIndex']).reset_index(drop=True)

#Все варики
routes = df.groupby('ProcessInstanceId')['ActivityName'].apply(lambda x: ' > '.join(x)).reset_index()
routes.columns = ['ProcessInstanceId', 'Route']

variants = routes['Route'].value_counts().reset_index()
variants.columns = ['Route', 'NumberOfCases']
variants['Variant'] = [f'V{i+1}' for i in range(len(variants))]
variants['Share'] = (variants['NumberOfCases'] / len(routes)).round(4)
variants = variants[['Variant', 'Route', 'NumberOfCases', 'Share']]

variants.to_csv('variants.csv', index=False, encoding='utf-8-sig')
print("\n ВСЕ ВАРИАНТЫ МАРШРУТОВ ")
print(variants.to_string(index=False))

#Создание файла переходов
transitions = []
for pid, group in df.groupby('ProcessInstanceId'):
    group = group.sort_values('EventIndex').reset_index(drop=True) 
    acts = group['ActivityName'].tolist()
    for i in range(len(acts) - 1):
        transitions.append({'SourceActivity': acts[i], 'TargetActivity': acts[i+1]})

pd.DataFrame(transitions).drop_duplicates().to_csv('student_transitions.csv', index=False, encoding='utf-8-sig')
print("\n Файлы variants.csv и student_transitions.csv созданы.")

# для суммы мин макса для перехода к доп согл.
threshold_data = []
for pid, group in df.groupby('ProcessInstanceId'):
    group = group.sort_values('EventIndex').reset_index(drop=True)
    amount = group['Amount'].iloc[0]
    
    for i in range(len(group) - 1):
        if group.loc[i, 'ActivityName'] == 'Проверка бюджета':
            next_act = group.loc[i + 1, 'ActivityName']
            threshold_data.append({'Amount': amount, 'NextActivity': next_act})

thresh_df = pd.DataFrame(threshold_data)
add_approve = thresh_df[thresh_df['NextActivity'] == 'Дополнительное согласование']

print("\nПЕРЕХОД К 'ДОПОЛНИТЕЛЬНОЕ СОГЛАСОВАНИЕ'")
if len(add_approve) > 0:
    print(f"Количество переходов: {len(add_approve)}")
    print(f"Мин. сумма: {add_approve['Amount'].min():.2f} руб.")
    print(f"Макс. сумма: {add_approve['Amount'].max():.2f} руб.")
else:
    print("Переходов не найдено.")

print("\n АНАЛИЗ РЕЗУЛЬТАТОВ ПО АКТИВНОСТЯМ ")
res_stats = df.groupby(['ActivityName', 'Result']).size().reset_index(name='Count')
res_stats = res_stats[res_stats['Result'].notna()]
print(res_stats.to_string(index=False))
