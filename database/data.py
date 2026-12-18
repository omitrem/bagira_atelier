import csv
import sys
from pathlib import Path
from sqlalchemy import select

DATA_DIR = Path(__file__).resolve().parent
if str(DATA_DIR.parent) not in sys.path:
    sys.path.insert(0, str(DATA_DIR.parent))

from database.db_sessions import Base, Session, engine
from database.order import Order
from database.service import Service

FROM_PRICE_SERVICES = {
    'Платье',
    'Молния на куртку',
    'Молния на джинсы',
    'Замена молнии на брюках или юбке',
    'Ушивание по фигуре',
}


def init_db():
    Base.metadata.create_all(engine)
    session = Session()
    try:
        existing_services = session.scalars(select(Service)).all()
        if not existing_services:
            with open(DATA_DIR / 'services.csv', encoding='utf-8') as file:
                for row in csv.DictReader(file):
                    service_id = int(row['№'])
                    name = row['Услуга'].strip()
                    service = Service(
                        id=service_id,
                        category=row['Категория'].strip(),
                        name=name,
                        price=int(row['Цена']),
                        is_from_price=name in FROM_PRICE_SERVICES,
                        image=f'service_{service_id}.svg',
                    )
                    session.add(service)
            session.commit()

        existing_orders = session.scalars(select(Order)).all()
        if not existing_orders:
            services_by_name = {
                s.name: s.id
                for s in session.scalars(select(Service)).all()
            }
            with open(DATA_DIR / 'data.csv', encoding='utf-8') as file:
                for row in csv.DictReader(file):
                    order_num = int(row['№'])
                    service_name = row['Услуга'].strip()
                    order = Order(
                        id=order_num,
                        order_date=row['Дата'].strip(),
                        source=row['Откуда узнали об ателье'].strip(),
                        needs_site=row['Нужен ли сайт'].strip(),
                        service_id=services_by_name[service_name],
                        amount=int(row['Сумма заказа']),
                    )
                    session.add(order)
            session.commit()
    finally:
        session.close()


if __name__ == '__main__':
    init_db()
    session = Session()
    services = session.scalars(select(Service)).all()
    orders = session.scalars(select(Order)).all()
    print(f'Услуг в базе: {len(services)}')
    print(f'Заказов в базе: {len(orders)}')
    session.close()
