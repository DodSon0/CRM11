import streamlit as st
from datetime import datetime, date, timedelta
from utils import format_date

class CalendarManager:
    def __init__(self, data_manager):
        self.data_manager = data_manager
    
    def show_add_event_form(self, client_id=None):
        """Форма додавання нової події"""
        st.subheader("📅 Додати нову подію")
        
        with st.form("add_event_form"):
            title = st.text_input("Назва події*", placeholder="Зустріч з клієнтом")
            
            col1, col2 = st.columns(2)
            with col1:
                event_date = st.date_input("Дата події*", value=date.today())
            with col2:
                event_time = st.time_input("Час події*", value=datetime.now().time())
            
            # Вибір клієнта
            clients = self.data_manager.get_clients()
            client_options = ["Без прив'язки до клієнта"] + [f"{c['name']} ({c['company']})" for c in clients]
            
            if client_id:
                # Якщо передано client_id, знаходимо індекс
                client = next((c for c in clients if c['id'] == client_id), None)
                if client:
                    default_index = client_options.index(f"{client['name']} ({client['company']})")
                else:
                    default_index = 0
            else:
                default_index = 0
            
            selected_client = st.selectbox("Клієнт", client_options, index=default_index)
            
            description = st.text_area("Опис події", placeholder="Детальний опис заходу...")
            
            col1, col2 = st.columns(2)
            with col1:
                submitted = st.form_submit_button("Додати подію")
            with col2:
                cancelled = st.form_submit_button("Скасувати")
            
            if submitted:
                if title and event_date and event_time:
                    # Визначаємо ID клієнта
                    selected_client_id = None
                    if selected_client != "Без прив'язки до клієнта":
                        for client in clients:
                            if f"{client['name']} ({client['company']})" == selected_client:
                                selected_client_id = client['id']
                                break
                    
                    event_data = {
                        'title': title,
                        'date': str(event_date),
                        'time': str(event_time),
                        'description': description,
                        'client_id': selected_client_id
                    }
                    
                    if self.data_manager.add_event(event_data):
                        st.success("Подію додано!")
                        # Очищаємо стан форми
                        if 'show_add_event' in st.session_state:
                            del st.session_state['show_add_event']
                        if 'add_event_client_id' in st.session_state:
                            del st.session_state['add_event_client_id']
                        st.rerun()
                    else:
                        st.error("Помилка при додаванні події")
                else:
                    st.error("Заповніть обов'язкові поля (позначені *)")
            
            if cancelled:
                st.session_state.add_event_client_id = None
                st.rerun()
    
    def show_edit_event_form(self, event_id):
        """Форма редагування події"""
        events = self.data_manager.get_events()
        event = next((e for e in events if e['id'] == event_id), None)
        
        if not event:
            st.error("Подію не знайдено")
            return
        
        st.subheader(f"✏️ Редагування події: {event['title']}")
        
        with st.form("edit_event_form"):
            title = st.text_input("Назва події*", value=event['title'])
            
            col1, col2 = st.columns(2)
            with col1:
                try:
                    event_date_value = datetime.fromisoformat(event['date']).date()
                except:
                    event_date_value = date.today()
                event_date = st.date_input("Дата події*", value=event_date_value)
            
            with col2:
                try:
                    event_time_value = datetime.strptime(event['time'], '%H:%M:%S').time()
                except:
                    event_time_value = datetime.now().time()
                event_time = st.time_input("Час події*", value=event_time_value)
            
            # Вибір клієнта
            clients = self.data_manager.get_clients()
            client_options = ["Без прив'язки до клієнта"] + [f"{c['name']} ({c['company']})" for c in clients]
            
            # Визначаємо поточний вибір
            default_index = 0
            if event.get('client_id'):
                for i, client in enumerate(clients):
                    if client['id'] == event['client_id']:
                        default_index = i + 1
                        break
            
            selected_client = st.selectbox("Клієнт", client_options, index=default_index)
            description = st.text_area("Опис події", value=event.get('description', ''))
            
            col1, col2 = st.columns(2)
            with col1:
                submitted = st.form_submit_button("Зберегти зміни")
            with col2:
                cancelled = st.form_submit_button("Скасувати")
            
            if submitted:
                if title and event_date and event_time:
                    # Визначаємо ID клієнта
                    selected_client_id = None
                    if selected_client != "Без прив'язки до клієнта":
                        for client in clients:
                            if f"{client['name']} ({client['company']})" == selected_client:
                                selected_client_id = client['id']
                                break
                    
                    updated_data = {
                        'title': title,
                        'date': str(event_date),
                        'time': str(event_time),
                        'description': description,
                        'client_id': selected_client_id
                    }
                    
                    if self.data_manager.update_event(event_id, updated_data):
                        st.success("Подію оновлено!")
                        st.session_state.edit_event_id = None
                        st.rerun()
                    else:
                        st.error("Помилка при оновленні події")
                else:
                    st.error("Заповніть обов'язкові поля (позначені *)")
            
            if cancelled:
                st.session_state.edit_event_id = None
                st.rerun()
    
    def get_events_in_range(self, start_date, end_date):
        """Отримання подій у вказаному діапазоні дат"""
        events = self.data_manager.get_events()
        
        filtered_events = []
        for event in events:
            try:
                event_date = datetime.fromisoformat(event['date']).date()
                if start_date <= event_date <= end_date:
                    filtered_events.append(event)
            except:
                continue
        
        # Сортування по даті та часу
        filtered_events.sort(key=lambda x: (x['date'], x['time']))
        return filtered_events
    
    def get_upcoming_events(self, limit=5):
        """Отримання найближчих подій"""
        events = self.data_manager.get_events()
        today = date.today()
        
        upcoming_events = []
        for event in events:
            try:
                event_date = datetime.fromisoformat(event['date']).date()
                if event_date >= today:
                    upcoming_events.append(event)
            except:
                continue
        
        # Сортування по даті та часу
        upcoming_events.sort(key=lambda x: (x['date'], x['time']))
        return upcoming_events[:limit]
    
    def get_today_events(self):
        """Отримання подій на сьогодні"""
        return self.get_events_in_range(date.today(), date.today())
    
    def delete_event(self, event_id):
        """Видалення події"""
        return self.data_manager.delete_event(event_id)
