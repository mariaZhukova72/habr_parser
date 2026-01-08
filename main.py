# -*- coding: utf-8 -*-
import requests
from bs4 import BeautifulSoup
import csv
from datetime import datetime
import os
import time

def get_pages_count(url, hdrs):
    """Получение количества страниц"""
    try:
        resp = requests.get(url, headers=hdrs, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, 'html.parser')
        
        pag = soup.find('div', class_='tm-pagination')
        if pag:
            pages = pag.find_all('a', class_='tm-pagination__page')
            if pages:
                last = pages[-1].text.strip()
                return int(last)
        return 1
    except Exception as e:
        print(f"Ошибка подсчета страниц: {e}")
        return 1

def parse_page(url, hdrs):
    """Парсинг одной страницы"""
    try:
        resp = requests.get(url, headers=hdrs, timeout=10)
        resp.encoding = 'utf-8'
        resp.raise_for_status()
    except requests.RequestException as e:
        return []
    
    soup = BeautifulSoup(resp.text, 'html.parser')
    arts = soup.find_all('article', class_='tm-articles-list__item')
    
    data = []
    
    for art in arts:
        ttl_tag = art.find('a', class_='tm-title__link')
        ttl = ttl_tag.text.strip() if ttl_tag else 'Нет'
        lnk = 'https://habr.com' + ttl_tag['href'] if ttl_tag else ''
        
        tags = art.find_all('a', class_='tm-publication-hub__link')
        tag_lst = [t.text.strip() for t in tags]
        
        views_tag = art.find('span', class_='tm-icon-counter__value')
        views = views_tag.text.strip() if views_tag else '0'
        
        data.append({
            'title': ttl,
            'link': lnk,
            'tags': ', '.join(tag_lst),
            'views': views,
            'date': datetime.now().strftime('%Y-%m-%d %H:%M')
        })
    
    return data

def parse_habr(max_pages=500):
    """Парсинг нескольких страниц Habr"""
    base = 'https://habr.com/ru/news/'
    
    hdrs = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    print("Определение количества страниц...")
    total = get_pages_count(base, hdrs)
    pages = min(total, max_pages)
    print(f"Найдено страниц: {total}, будет обработано: {pages}")
    
    all_data = []
    
    for pg in range(1, pages + 1):
        url = f"{base}page{pg}/"
        
        data = parse_page(url, hdrs)
        all_data.extend(data)
        
        if pg % 10 == 0:
            print(f"Обработано {pg}/{pages} страниц, собрано {len(all_data)} записей")
        
        time.sleep(0.5)
    
    return all_data

def save_csv(data, fname='data/habr_news.csv'):
    """Сохранение данных в CSV"""
    os.makedirs('data', exist_ok=True)
    
    with open(fname, 'w', encoding='utf-8', newline='') as f:
        flds = ['title', 'link', 'tags', 'views', 'date']
        wr = csv.DictWriter(f, fieldnames=flds)
        wr.writeheader()
        wr.writerows(data)
    
    print(f"\nДанные сохранены в {fname}")
    print(f"Всего записей: {len(data)}")

if __name__ == '__main__':
    print("Запуск парсера Habr...")
    news = parse_habr(max_pages=500)
    
    if news:
        save_csv(news)
        print("Парсинг завершен успешно")
    else:
        print("Ошибка: данные не собраны")
