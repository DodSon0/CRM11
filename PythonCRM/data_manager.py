import json
import os
import pandas as pd
from datetime import datetime
import uuid
from database import DatabaseManager

class DataManager:
    def __init__(self):
        # Ініціалізуємо локальні файли за замовчуванням
        self.data_dir = "data"
        self.clients_file = os.path.join(self.data_dir, "clients.json")
        self.events_file = os.path.join(self.data_dir, "events.json")
        self.interactions_file = os.path.join(self.data_dir, "interactions.json")
        self.init_data_dir()
        
        # Спробуємо підключитися до PostgreSQL
        self.use_database = False
        try:
            if os.getenv('DATABASE_URL'):
                self.db_manager = DatabaseManager()
                self.use_database = True
                print("✅ Підключено до PostgreSQL - використовуємо базу даних")
            else:
                print("❌ DATABASE_URL не знайдено")
        except Exception as e:
            print(f"❌ Не вдалося підключитися до бази даних: {e}")
            print("📁 Використовуємо локальні JSON файли")
            self.use_database = False
    
    def init_data_dir(self):
        """Ініціалізація директорії для даних"""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
        
        # Створення файлів якщо їх немає
        for file_path in [self.clients_file, self.events_file, self.interactions_file]:
            if not os.path.exists(file_path):
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump([], f, ensure_ascii=False, indent=2)
    
    def load_data(self, file_path):
        """Завантаження даних з JSON файлу"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def save_data(self, data, file_path):
        """Збереження даних в JSON файл"""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Помилка збереження: {e}")
            return False
    
    def get_clients(self):
        """Отримання всіх клієнтів"""
        if self.use_database:
            return self.db_manager.get_clients()
        return self.load_data(self.clients_file)
    
    def save_clients(self, clients):
        """Збереження клієнтів"""
        if self.use_database:
            return True  # Для бази даних не потрібно
        return self.save_data(clients, self.clients_file)
    
    def add_client(self, client_data):
        """Додавання нового клієнта"""
        print(f"💾 Додаємо клієнта. Використовуємо БД: {self.use_database}")
        
        if self.use_database:
            print("📊 Зберігаємо в PostgreSQL")
            result = self.db_manager.add_client(client_data)
            print(f"🔍 Результат збереження: {result}")
            return result
        
        print("📁 Зберігаємо в JSON файл")
        clients = self.get_clients()
        client_data['id'] = str(uuid.uuid4())
        client_data['created_date'] = datetime.now().isoformat()
        clients.append(client_data)
        return self.save_clients(clients)
    
    def update_client(self, client_id, updated_data):
        """Оновлення клієнта"""
        if self.use_database:
            return self.db_manager.update_client(client_id, updated_data)
        
        clients = self.get_clients()
        for i, client in enumerate(clients):
            if client['id'] == client_id:
                clients[i].update(updated_data)
                return self.save_clients(clients)
        return False
    
    def delete_client(self, client_id):
        """Видалення клієнта"""
        if self.use_database:
            return self.db_manager.delete_client(client_id)
        
        clients = self.get_clients()
        clients = [c for c in clients if c['id'] != client_id]
        return self.save_clients(clients)
    
    def get_events(self):
        """Отримання всіх подій"""
        if self.use_database:
            return self.db_manager.get_events()
        return self.load_data(self.events_file)
    
    def save_events(self, events):
        """Збереження подій"""
        if self.use_database:
            return True  # Для бази даних не потрібно
        return self.save_data(events, self.events_file)
    
    def add_event(self, event_data):
        """Додавання нової події"""
        if self.use_database:
            return self.db_manager.add_event(event_data)
        
        events = self.get_events()
        event_data['id'] = str(uuid.uuid4())
        event_data['created_date'] = datetime.now().isoformat()
        events.append(event_data)
        return self.save_events(events)
    
    def update_event(self, event_id, updated_data):
        """Оновлення події"""
        if self.use_database:
            return self.db_manager.update_event(event_id, updated_data)
        
        events = self.get_events()
        for i, event in enumerate(events):
            if event['id'] == event_id:
                events[i].update(updated_data)
                return self.save_events(events)
        return False
    
    def delete_event(self, event_id):
        """Видалення події"""
        if self.use_database:
            return self.db_manager.delete_event(event_id)
        
        events = self.get_events()
        events = [e for e in events if e['id'] != event_id]
        return self.save_events(events)
    
    def get_interactions(self):
        """Отримання всіх взаємодій"""
        if self.use_database:
            return self.db_manager.get_interactions()
        return self.load_data(self.interactions_file)
    
    def save_interactions(self, interactions):
        """Збереження взаємодій"""
        if self.use_database:
            return True  # Для бази даних не потрібно
        return self.save_data(interactions, self.interactions_file)
    
    def add_interaction(self, interaction_data):
        """Додавання нової взаємодії"""
        if self.use_database:
            return self.db_manager.add_interaction(interaction_data)
        
        interactions = self.get_interactions()
        interaction_data['id'] = str(uuid.uuid4())
        interaction_data['created_date'] = datetime.now().isoformat()
        interactions.append(interaction_data)
        return self.save_interactions(interactions)
    
    def export_clients_to_csv(self):
        """Експорт клієнтів в CSV"""
        clients = self.get_clients()
        if not clients:
            return ""
        
        df = pd.DataFrame(clients)
        return df.to_csv(index=False, encoding='utf-8')
    
    def export_events_to_csv(self):
        """Експорт подій в CSV"""
        events = self.get_events()
        if not events:
            return ""
        
        df = pd.DataFrame(events)
        return df.to_csv(index=False, encoding='utf-8')
    
    def export_interactions_to_csv(self):
        """Експорт взаємодій в CSV"""
        interactions = self.get_interactions()
        if not interactions:
            return ""
        
        df = pd.DataFrame(interactions)
        return df.to_csv(index=False, encoding='utf-8')
    
    def import_clients_from_df(self, df):
        """Імпорт клієнтів з DataFrame"""
        try:
            clients = self.get_clients()
            for _, row in df.iterrows():
                client_data = row.to_dict()
                if 'id' not in client_data:
                    client_data['id'] = str(uuid.uuid4())
                if 'created_date' not in client_data:
                    client_data['created_date'] = datetime.now().isoformat()
                clients.append(client_data)
            return self.save_clients(clients)
        except Exception as e:
            print(f"Помилка імпорту клієнтів: {e}")
            return False
    
    def import_events_from_df(self, df):
        """Імпорт подій з DataFrame"""
        try:
            events = self.get_events()
            for _, row in df.iterrows():
                event_data = row.to_dict()
                if 'id' not in event_data:
                    event_data['id'] = str(uuid.uuid4())
                if 'created_date' not in event_data:
                    event_data['created_date'] = datetime.now().isoformat()
                events.append(event_data)
            return self.save_events(events)
        except Exception as e:
            print(f"Помилка імпорту подій: {e}")
            return False
    
    def import_interactions_from_df(self, df):
        """Імпорт взаємодій з DataFrame"""
        try:
            interactions = self.get_interactions()
            for _, row in df.iterrows():
                interaction_data = row.to_dict()
                if 'id' not in interaction_data:
                    interaction_data['id'] = str(uuid.uuid4())
                if 'created_date' not in interaction_data:
                    interaction_data['created_date'] = datetime.now().isoformat()
                interactions.append(interaction_data)
            return self.save_interactions(interactions)
        except Exception as e:
            print(f"Помилка імпорту взаємодій: {e}")
            return False
    
    def create_full_backup(self):
        """Створення повної резервної копії"""
        backup_data = {
            'clients': self.get_clients(),
            'events': self.get_events(),
            'interactions': self.get_interactions(),
            'backup_date': datetime.now().isoformat()
        }
        return json.dumps(backup_data, ensure_ascii=False, indent=2)
    
    def restore_from_backup(self, backup_content):
        """Відновлення з резервної копії"""
        try:
            backup_data = json.loads(backup_content)
            
            if 'clients' in backup_data:
                self.save_clients(backup_data['clients'])
            if 'events' in backup_data:
                self.save_events(backup_data['events'])
            if 'interactions' in backup_data:
                self.save_interactions(backup_data['interactions'])
            
            return True
        except Exception as e:
            print(f"Помилка відновлення: {e}")
            return False
