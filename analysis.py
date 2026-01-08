# -*- coding: utf-8 -*-
import csv
from collections import Counter
import re
import os
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def load_data(fname='data/habr_news.csv'):
    """Загрузка данных из CSV"""
    data = []
    with open(fname, 'r', encoding='utf-8') as f:
        rd = csv.DictReader(f)
        data = list(rd)
    return data

def word_freq(data, top=30):
    """Анализ частоты слов"""
    words = []
    
    stop = {
        'для', 'из', 'на', 'по', 'это', 'как', 'что', 'все',
        'его', 'или', 'был', 'быть', 'том', 'год', 'еще', 'при',
        'есть', 'раз', 'где', 'под', 'так', 'уже', 'без', 'чем'
    }
    
    for row in data:
        txt = row['title'].lower()
        txt = re.sub(r'[^\w\s]', '', txt)
        wrds = txt.split()
        wrds = [w for w in wrds if len(w) >= 3 and w not in stop]
        words.extend(wrds)
    
    cnt = Counter(words)
    top_w = cnt.most_common(top)
    
    print(f"\nТоп-{top} частых слов в заголовках:")
    for i, (w, c) in enumerate(top_w[:15], 1):
        print(f"{i}. {w} - {c}")
    
    os.makedirs('charts', exist_ok=True)
    
    ws = [w[0] for w in top_w[:20]]
    cs = [w[1] for w in top_w[:20]]
    
    plt.figure(figsize=(12, 6))
    plt.barh(ws, cs, color='steelblue')
    plt.xlabel('Частота упоминаний')
    plt.title(f'Топ-20 слов в заголовках (всего {len(data)} новостей)')
    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.savefig('charts/word_freq.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("График сохранен: charts/word_freq.png")
    
    return top_w

def tag_stat(data, top=20):
    """Статистика по тегам"""
    tags = []
    
    for row in data:
        tag_lst = row['tags'].split(',')
        tag_lst = [t.strip() for t in tag_lst if t.strip()]
        tags.extend(tag_lst)
    
    cnt = Counter(tags)
    top_t = cnt.most_common(top)
    
    print(f"\nТоп-{top} популярных тем:")
    for i, (t, c) in enumerate(top_t[:15], 1):
        print(f"{i}. {t} - {c}")
    
    ts = [t[0][:30] for t in top_t[:15]]
    cs = [t[1] for t in top_t[:15]]
    
    plt.figure(figsize=(10, 6))
    plt.bar(range(len(ts)), cs, color='coral')
    plt.xticks(range(len(ts)), ts, rotation=45, ha='right')
    plt.ylabel('Количество упоминаний')
    plt.title(f'Топ-15 тем на Habr')
    plt.tight_layout()
    plt.savefig('charts/tag_stat.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("График сохранен: charts/tag_stat.png")
    
    return top_t

def title_analysis(data):
    """Анализ длины заголовков"""
    lens = [len(r['title']) for r in data]
    avg = sum(lens) / len(lens)
    mx = max(lens)
    mn = min(lens)
    
    print(f"\nАнализ длины заголовков:")
    print(f"Средняя длина: {avg:.1f} символов")
    print(f"Минимальная: {mn} символов")
    print(f"Максимальная: {mx} символов")
    
    os.makedirs('charts', exist_ok=True)
    
    plt.figure(figsize=(10, 6))
    plt.hist(lens, bins=50, color='green', alpha=0.7, edgecolor='black')
    plt.axvline(avg, color='red', linestyle='--', linewidth=2, label=f'Среднее: {avg:.1f}')
    plt.xlabel('Длина заголовка (символы)')
    plt.ylabel('Количество новостей')
    plt.title('Распределение длины заголовков')
    plt.legend()
    plt.tight_layout()
    plt.savefig('charts/title_length.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("График сохранен: charts/title_length.png")

def word_length_analysis(data):
    """Анализ длины слов в заголовках"""
    word_lens = []
    
    for row in data:
        txt = row['title'].lower()
        txt = re.sub(r'[^\w\s]', '', txt)
        wrds = txt.split()
        word_lens.extend([len(w) for w in wrds if len(w) > 0])
    
    avg = sum(word_lens) / len(word_lens) if word_lens else 0
    
    print(f"\nАнализ слов в заголовках:")
    print(f"Всего слов: {len(word_lens)}")
    print(f"Средняя длина слова: {avg:.1f} символов")
    
    cnt = Counter(word_lens)
    sorted_lens = sorted(cnt.items())
    
    print("\nРаспределение слов по длине:")
    for ln, c in sorted_lens[:10]:
        print(f"{ln} букв: {c} слов")

def summary(data):
    """Общая сводка"""
    print(f"\nОбщая статистика:")
    print(f"Всего новостей: {len(data)}")
    
    all_tags = []
    for row in data:
        tgs = row['tags'].split(',')
        all_tags.extend([t.strip() for t in tgs if t.strip()])
    
    print(f"Всего тегов: {len(all_tags)}")
    print(f"Уникальных тем: {len(set(all_tags))}")

if __name__ == '__main__':
    print("Запуск анализа данных...")
    
    d = load_data()
    
    summary(d)
    title_analysis(d)
    word_length_analysis(d)
    word_freq(d, top=30)
    tag_stat(d, top=20)
    
    print("\nАнализ завершен. Графики сохранены в папке charts/")
