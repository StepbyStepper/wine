import argparse
from collections import defaultdict
from datetime import datetime
from http.server import HTTPServer, SimpleHTTPRequestHandler

import pandas
from jinja2 import Environment, FileSystemLoader, select_autoescape

WINERY_FOUNDATION_YEAR = 1920


def get_year_word(age):
    if 11 <= age % 100 <= 14:
        return 'лет'

    if age % 10 == 1:
        return 'год'

    if age % 10 in [2, 3, 4]:
        return 'года'

    return 'лет'


def group_wines_by_category(wines):
    grouped_wines = defaultdict(list)

    for wine in wines:
        category = wine['Категория']
        grouped_wines[category].append(wine)

    return grouped_wines


def main():
    parser = argparse.ArgumentParser(description='Запуск сайта магазина вин')
    parser.add_argument(
        '--file',
        default='wine_catalog.xlsx',
        help='Путь к Excel-файлу с каталогом продукции'
    )
    args = parser.parse_args()

    wines_df = pandas.read_excel(args.file, keep_default_na=False)
    wines = wines_df.to_dict(orient='records')

    grouped_wines = group_wines_by_category(wines)

    env = Environment(
        loader=FileSystemLoader('.'),
        autoescape=select_autoescape(['html', 'xml'])
    )

    template = env.get_template('template.html')

    winery_age = datetime.now().year - WINERY_FOUNDATION_YEAR
    year_word = get_year_word(winery_age)

    rendered_page = template.render(
        winery_age=winery_age,
        year_word=year_word,
        grouped_wines=grouped_wines
    )

    with open('index.html', 'w', encoding='utf8') as file:
        file.write(rendered_page)

    server = HTTPServer(('127.0.0.1', 8000), SimpleHTTPRequestHandler)
    print('Сервер запущен: http://127.0.0.1:8000')

    server.serve_forever()


if __name__ == '__main__':
    main()
