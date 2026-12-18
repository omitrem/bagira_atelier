from pathlib import Path
from sqlalchemy import create_engine, event
from sqlalchemy.orm import declarative_base, sessionmaker

DB_PATH = Path(__file__).resolve().parent / 'bagira.db'
Base = declarative_base()
engine = create_engine(
    f'sqlite:///{DB_PATH}',
    connect_args={'check_same_thread': False},
)


@event.listens_for(engine, 'connect')
def enable_foreign_keys(connection, record):
    connection.execute('PRAGMA foreign_keys = ON')


Session = sessionmaker(bind=engine)
