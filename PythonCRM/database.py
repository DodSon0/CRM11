import os
from sqlalchemy import create_engine, Column, String, Text, DateTime, Float, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import uuid
from dotenv import load_dotenv

load_dotenv()

Base = declarative_base()

class Client(Base):
    __tablename__ = 'clients'
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    email = Column(String, default='')
    company = Column(String, default='')
    status = Column(String, nullable=False)
    deal_amount = Column(Float, default=0.0)
    last_contact = Column(String, default='')
    notes = Column(Text, default='')
    created_date = Column(DateTime, default=datetime.now)

class Event(Base):
    __tablename__ = 'events'
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String, nullable=False)
    date = Column(String, nullable=False)
    time = Column(String, nullable=False)
    description = Column(Text)
    client_id = Column(String)
    created_date = Column(DateTime, default=datetime.now)

class Interaction(Base):
    __tablename__ = 'interactions'
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    client_id = Column(String, nullable=False)
    type = Column(String, nullable=False)
    date = Column(String, nullable=False)
    description = Column(Text)
    created_date = Column(DateTime, default=datetime.now)

class DatabaseManager:
    def __init__(self):
        self.database_url = os.getenv('DATABASE_URL')
        if not self.database_url:
            raise ValueError("DATABASE_URL не знайдено в змінних середовища")
        
        # Додаємо параметри для стабільного з'єднання
        connect_args = {
            "sslmode": "require",
            "connect_timeout": 10,
            "application_name": "crm_system"
        }
        
        self.engine = create_engine(
            self.database_url, 
            echo=False,
            connect_args=connect_args,
            pool_pre_ping=True,
            pool_recycle=300
        )
        
        # Безпечне створення таблиць
        try:
            Base.metadata.create_all(self.engine, checkfirst=True)
        except Exception as e:
            print(f"Таблиці вже існують або помилка створення: {e}")
        
        self.Session = sessionmaker(bind=self.engine)
    
    def close(self):
        """Закрити з'єднання з базою даних"""
        pass  # Сесії закриваються індивідуально в кожному методі
    
    # Методи для клієнтів
    def get_clients(self):
        """Отримання всіх клієнтів"""
        session = self.Session()
        try:
            clients = session.query(Client).all()
            return [self._client_to_dict(client) for client in clients]
        except Exception as e:
            print(f"❌ Помилка отримання клієнтів: {e}")
            session.rollback()
            # Спробуємо ще раз з новою сесією
            try:
                session.close()
                session = self.Session()
                clients = session.query(Client).all()
                return [self._client_to_dict(client) for client in clients]
            except Exception as e2:
                print(f"❌ Повторна помилка: {e2}")
                return []
        finally:
            session.close()
    
    def add_client(self, client_data):
        """Додавання нового клієнта"""
        session = self.Session()
        try:
            print(f"🔧 Створюємо клієнта з даними: {client_data}")
            client = Client(
                name=client_data['name'],
                phone=client_data['phone'],
                email=client_data.get('email', ''),
                company=client_data.get('company', ''),
                status=client_data['status'],
                deal_amount=client_data.get('deal_amount', 0.0),
                last_contact=client_data.get('last_contact', ''),
                notes=client_data.get('notes', '')
            )
            print(f"➕ Додаємо клієнта в сесію: {client.name}")
            session.add(client)
            print("💾 Commit змін...")
            session.commit()
            print(f"✅ Клієнта успішно додано в базу з ID: {client.id}")
            return True
        except Exception as e:
            session.rollback()
            print(f"❌ Помилка додавання клієнта: {e}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            session.close()
    
    def update_client(self, client_id, updated_data):
        """Оновлення клієнта"""
        session = self.Session()
        try:
            client = session.query(Client).filter(Client.id == client_id).first()
            if client:
                for key, value in updated_data.items():
                    setattr(client, key, value)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            print(f"Помилка оновлення клієнта: {e}")
            return False
        finally:
            session.close()
    
    def delete_client(self, client_id):
        """Видалення клієнта"""
        session = self.Session()
        try:
            client = session.query(Client).filter(Client.id == client_id).first()
            if client:
                session.delete(client)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            print(f"Помилка видалення клієнта: {e}")
            return False
        finally:
            session.close()
    
    # Методи для подій
    def get_events(self):
        """Отримання всіх подій"""
        session = self.Session()
        try:
            events = session.query(Event).all()
            return [self._event_to_dict(event) for event in events]
        finally:
            session.close()
    
    def add_event(self, event_data):
        """Додавання нової події"""
        session = self.Session()
        try:
            event = Event(
                title=event_data['title'],
                date=event_data['date'],
                time=event_data['time'],
                description=event_data.get('description', ''),
                client_id=event_data.get('client_id')
            )
            session.add(event)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            print(f"Помилка додавання події: {e}")
            return False
        finally:
            session.close()
    
    def update_event(self, event_id, updated_data):
        """Оновлення події"""
        session = self.Session()
        try:
            event = session.query(Event).filter(Event.id == event_id).first()
            if event:
                for key, value in updated_data.items():
                    setattr(event, key, value)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            print(f"Помилка оновлення події: {e}")
            return False
        finally:
            session.close()
    
    def delete_event(self, event_id):
        """Видалення події"""
        session = self.Session()
        try:
            event = session.query(Event).filter(Event.id == event_id).first()
            if event:
                session.delete(event)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            print(f"Помилка видалення події: {e}")
            return False
        finally:
            session.close()
    
    # Методи для взаємодій
    def get_interactions(self):
        """Отримання всіх взаємодій"""
        session = self.Session()
        try:
            interactions = session.query(Interaction).all()
            return [self._interaction_to_dict(interaction) for interaction in interactions]
        finally:
            session.close()
    
    def add_interaction(self, interaction_data):
        """Додавання нової взаємодії"""
        session = self.Session()
        try:
            interaction = Interaction(
                client_id=interaction_data['client_id'],
                type=interaction_data['type'],
                date=interaction_data['date'],
                description=interaction_data.get('description', '')
            )
            session.add(interaction)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            print(f"Помилка додавання взаємодії: {e}")
            return False
        finally:
            session.close()
    
    # Допоміжні методи
    def _client_to_dict(self, client):
        """Перетворення об'єкта клієнта в словник"""
        return {
            'id': client.id,
            'name': client.name,
            'phone': client.phone,
            'email': client.email,
            'company': client.company,
            'status': client.status,
            'deal_amount': client.deal_amount,
            'last_contact': client.last_contact,
            'notes': client.notes,
            'created_date': client.created_date.isoformat() if client.created_date else ''
        }
    
    def _event_to_dict(self, event):
        """Перетворення об'єкта події в словник"""
        return {
            'id': event.id,
            'title': event.title,
            'date': event.date,
            'time': event.time,
            'description': event.description,
            'client_id': event.client_id,
            'created_date': event.created_date.isoformat() if event.created_date else ''
        }
    
    def _interaction_to_dict(self, interaction):
        """Перетворення об'єкта взаємодії в словник"""
        return {
            'id': interaction.id,
            'client_id': interaction.client_id,
            'type': interaction.type,
            'date': interaction.date,
            'description': interaction.description,
            'created_date': interaction.created_date.isoformat() if interaction.created_date else ''
        }