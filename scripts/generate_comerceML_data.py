import argparse
from datetime import datetime
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL
import xml.etree.ElementTree as ET

p = argparse.ArgumentParser()
p.add_argument('--output', type=Path, default=Path('data'))
p.add_argument('--update', action='store_true')
a = p.parse_args()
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
groups = {'office':'Канцелярия', 'electronics':'Электроника'}
products = [
    ('P001','office','Блокнот А5',250,30),
    ('P002','office','Ручка шариковая',75,100),
    ('P003','electronics','Кабель USB-C',590,15),
    ('P004','electronics','Мышь беспроводная',1490,8),
    ('P005','electronics','Клавиатура',1990,0),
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
os = add(pkg,'Предложения')
for sku,group,name,price,stock in products:
    o = add(os,'Предложение'); add(o,'Ид',uid(sku)); add(o,'Наименование',name); unit(o)
    pr = add(add(o,'Цены'),'Цена'); add(pr,'Представление',f'{price:.2f} RUB за шт'); add(pr,'ИдТипаЦены',price_id); add(pr,'ЦенаЗаЕдиницу',f'{price:.2f}'); add(pr,'Валюта','RUB'); add(pr,'Единица','шт'); add(pr,'Коэффициент',1)
    add(o,'Количество',stock)
save(r,'offers.xml')
print(f'Создано 2 XML-файла, товаров: {len(products)}, каталог: {a.output}')
