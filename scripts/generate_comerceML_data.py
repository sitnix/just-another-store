import argparse
from datetime import datetime
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL
import xml.etree.ElementTree as ET

p = argparse.ArgumentParser()
p.add_argument('--output', type=Path, default=Path('data'))
p.add_argument('--update', action='store_true')
p.add_argument('--store-id', required=True, help='Внешний код существующего склада Битрикса (XML_ID)')
p.add_argument('--store-name', default='Основной склад', help='Название склада')
a = p.parse_args()
if not a.store_id.strip() or not a.store_name.strip():
    p.error('Код и название склада не должны быть пустыми')
a.store_id = a.store_id.strip()
a.store_name = a.store_name.strip()
a.output.mkdir(parents=True, exist_ok=True)

def uid(key):
    return str(uuid5(NAMESPACE_URL, 'https://demo.invalid/commerceml/' + key))

def add(parent, tag, value=None, **attrs):
    e = ET.SubElement(parent, tag, attrs)
    if value is not None:
        e.text = str(value)
    return e

def root():
    return ET.Element('КоммерческаяИнформация', {'xmlns':'urn:1C.ru:commerceml_2', 'ВерсияСхемы':'2.08', 'ДатаФормирования':datetime.now().isoformat(timespec='seconds')})

def unit(parent):
    add(parent, 'БазоваяЕдиница', 'шт', Код='796', НаименованиеПолное='Штука', МеждународноеСокращение='PCE')

def save(root, name):
    ET.indent(root, space='  ')
    path = a.output / name
    ET.ElementTree(root).write(path, encoding='utf-8', xml_declaration=True)
    ET.parse(path)

catalog_id = uid('catalog')
price_id = uid('retail')
groups = {'office':'Канцелярия', 'electronics':'Электроника', 'home':'Дом и быт', 'tools':'Инструменты', 'accessories':'Аксессуары'}
products = [
    ('P001','office','Блокнот А5',250,30),
    ('P002','office','Ручка шариковая',75,100),
    ('P003','electronics','Кабель USB-C',590,15),
    ('P004','electronics','Мышь беспроводная',1490,8),
    ('P005','electronics','Клавиатура',1990,0),
    ('P006', 'office', 'Карандаш HB', 35, 200),
    ('P007', 'office', 'Бумага А4, 500 листов', 450, 25),
    ('P008', 'office', 'Степлер', 320, 1),
    ('P009', 'office', 'Папка А4', 120, 0),
    ('P010', 'office', 'Маркер текстовый', 95, 40),
    ('P011', 'electronics', 'Зарядное устройство USB-C', 1290, 12),
    ('P012', 'electronics', 'Наушники проводные', 790, 0),
    ('P013', 'electronics', 'USB-накопитель 64 ГБ', 890, 18),
    ('P014', 'electronics', 'Веб-камера', 2490, 4),
    ('P015', 'electronics', 'Коврик для мыши', 350, 50),
    ('P016', 'home', 'Кружка керамическая', 390, 20),
    ('P017', 'home', 'Контейнер пищевой', 290, 15),
    ('P018', 'home', 'Полотенце кухонное', 240, 0),
    ('P019', 'home', 'Бутылка для воды', 650, 1),
    ('P020', 'home', 'Органайзер настольный', 550, 8),
    ('P021', 'tools', 'Отвёртка крестовая', 260, 32),
    ('P022', 'tools', 'Рулетка 5 м', 490, 11),
    ('P023', 'tools', 'Плоскогубцы', 690, 0),
    ('P024', 'tools', 'Набор шестигранников', 540, 7),
    ('P025', 'tools', 'Молоток 500 г', 720, 5),
    ('P026', 'accessories', 'Чехол для ноутбука', 1190, 9),
    ('P027', 'accessories', 'Рюкзак городской', 2490, 0),
    ('P028', 'accessories', 'Держатель телефона', 590, 16),
    ('P029', 'accessories', 'Сумка для кабелей', 450, 3),
    ('P030', 'accessories', 'Брелок', 150, 80),
]
if a.update:
    products[0] = ('P001','office','Блокнот А5',290,12)
    products[4] = ('P005','electronics','Клавиатура',1990,5)

r = root()
c = add(r,'Классификатор')
add(c,'Ид',catalog_id)
add(c,'Наименование','Демо-классификатор')
gs = add(c,'Группы')
for key,name in groups.items():
    g = add(gs,'Группа'); add(g,'Ид',uid(key)); add(g,'Наименование',name)
cat = add(r,'Каталог',СодержитТолькоИзменения='false')
add(cat,'Ид',catalog_id); add(cat,'ИдКлассификатора',catalog_id); add(cat,'Наименование','Демо-каталог')
ts = add(cat,'Товары')
for sku,group,name,price,stock in products:
    t = add(ts,'Товар'); add(t,'Ид',uid(sku)); add(t,'Артикул',sku); add(t,'Наименование',name); unit(t)
    add(add(t,'Группы'),'Ид',uid(group)); add(t,'Описание',f'Демонстрационный товар: {name}')
    req = add(t,'ЗначенияРеквизитов')
    for key,value in [('ВидНоменклатуры','Товар'),('ТипНоменклатуры','Товар')]:
        item = add(req,'ЗначениеРеквизита'); add(item,'Наименование',key); add(item,'Значение',value)
save(r,'import.xml')

r = root()
pkg = add(r,'ПакетПредложений',СодержитТолькоИзменения='true' if a.update else 'false')
add(pkg,'Ид',uid('offers')); add(pkg,'Наименование','Демо-предложения'); add(pkg,'ИдКаталога',catalog_id); add(pkg,'ИдКлассификатора',catalog_id)
pt = add(add(pkg,'ТипыЦен'),'ТипЦены'); add(pt,'Ид',price_id); add(pt,'Наименование','Розничная'); add(pt,'Валюта','RUB')
stores = add(pkg, 'Склады')
store = add(stores, 'Склад')
add(store, 'Ид', a.store_id)
add(store, 'Наименование', a.store_name)
os = add(pkg,'Предложения')
for sku,group,name,price,stock in products:
    o = add(os,'Предложение'); add(o,'Ид',uid(sku)); add(o,'Наименование',name); unit(o)
    pr = add(add(o,'Цены'),'Цена'); add(pr,'Представление',f'{price:.2f} RUB за шт'); add(pr,'ИдТипаЦены',price_id); add(pr,'ЦенаЗаЕдиницу',f'{price:.2f}'); add(pr,'Валюта','RUB'); add(pr,'Единица','шт'); add(pr,'Коэффициент',1)
    add(o,'Количество',stock)
    add(o, 'Склад', ИдСклада=a.store_id, КоличествоНаСкладе=str(stock))
save(r,'offers.xml')
print(f'Склад: {a.store_name} (XML_ID: {a.store_id})')
print(f'В наличии: {sum(x[4] > 0 for x in products)}, без остатков: {sum(x[4] == 0 for x in products)}')
print(f'Создано 2 XML-файла, товаров: {len(products)}, каталог: {a.output}')
