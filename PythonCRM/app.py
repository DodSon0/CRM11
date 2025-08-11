import streamlit as st
import pandas as pd
from datetime import datetime, date
import plotly.express as px
import plotly.graph_objects as go
from data_manager import DataManager
from client_manager import ClientManager
from calendar_manager import CalendarManager
from reports import Reports
from utils import format_currency, format_date

# Конфігурація сторінки
st.set_page_config(
    page_title="CRM Система",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Ініціалізація менеджерів
if 'data_manager' not in st.session_state:
    st.session_state.data_manager = DataManager()
if 'client_manager' not in st.session_state:
    st.session_state.client_manager = ClientManager(st.session_state.data_manager)
if 'calendar_manager' not in st.session_state:
    st.session_state.calendar_manager = CalendarManager(st.session_state.data_manager)
if 'reports' not in st.session_state:
    st.session_state.reports = Reports(st.session_state.data_manager)

def main():
    st.title("📊 CRM Система")
    st.markdown("### Система управління клієнтами")
    
    # Сайдбар з навігацією
    with st.sidebar:
        st.header("Навігація")
        
        # Встановлюємо поточну сторінку якщо її немає
        if 'current_page' not in st.session_state:
            st.session_state.current_page = "🏠 Головна"
        
        page_options = [
            "🏠 Головна",
            "👥 Клієнти", 
            "📅 Календар",
            "📈 Звіти",
            "⚙️ Налаштування"
        ]
        
        # Знаходимо індекс поточної сторінки
        try:
            current_index = page_options.index(st.session_state.current_page)
        except ValueError:
            current_index = 0
            
        page = st.selectbox(
            "Оберіть розділ:",
            page_options,
            index=current_index,
            key="page_selector"
        )
        
        # Оновлюємо поточну сторінку
        st.session_state.current_page = page
        
        st.markdown("---")
        st.markdown("### Швидкий доступ")
        if st.button("➕ Додати клієнта", key="sidebar_add_client"):
            st.session_state.show_add_client = True
            st.session_state.current_page = "👥 Клієнти"
            st.rerun()
        if st.button("📅 Нова подія", key="sidebar_add_event"):
            st.session_state.show_add_event = True
            st.session_state.current_page = "📅 Календар"
            st.rerun()
    
    # Основний контент
    if page == "🏠 Головна":
        show_dashboard()
    elif page == "👥 Клієнти":
        show_clients()
    elif page == "📅 Календар":
        show_calendar()
    elif page == "📈 Звіти":
        show_reports()
    elif page == "⚙️ Налаштування":
        show_settings()

def show_dashboard():
    st.header("Панель управління")
    
    # Статистичні карточки
    col1, col2, col3, col4 = st.columns(4)
    
    clients_data = st.session_state.data_manager.get_clients()
    events_data = st.session_state.data_manager.get_events()
    interactions_data = st.session_state.data_manager.get_interactions()
    
    with col1:
        st.metric("Всього клієнтів", len(clients_data))
    
    with col2:
        active_clients = len([c for c in clients_data if c.get('status') == 'Активний'])
        st.metric("Активних клієнтів", active_clients)
    
    with col3:
        today_events = len([e for e in events_data if e.get('date') == str(date.today())])
        st.metric("Подій сьогодні", today_events)
    
    with col4:
        total_revenue = sum([float(c.get('deal_amount', 0)) for c in clients_data if c.get('status') == 'Закритий'])
        st.metric("Загальний дохід", format_currency(total_revenue))
    
    # Найближчі події
    st.subheader("Найближчі події")
    upcoming_events = st.session_state.calendar_manager.get_upcoming_events(5)
    if upcoming_events:
        for event in upcoming_events:
            with st.expander(f"📅 {event['title']} - {format_date(event['date'])}"):
                st.write(f"**Час:** {event['time']}")
                st.write(f"**Опис:** {event['description']}")
                if event.get('client_id'):
                    client = st.session_state.client_manager.get_client_by_id(event['client_id'])
                    if client:
                        st.write(f"**Клієнт:** {client['name']}")
    else:
        st.info("Немає найближчих подій")
    
    # Останні взаємодії з клієнтами
    st.subheader("Останні взаємодії")
    recent_interactions = sorted(interactions_data, key=lambda x: x['date'], reverse=True)[:5]
    if recent_interactions:
        for interaction in recent_interactions:
            client = st.session_state.client_manager.get_client_by_id(interaction['client_id'])
            client_name = client['name'] if client else "Невідомий клієнт"
            st.write(f"**{format_date(interaction['date'])}** - {client_name}: {interaction['type']}")
            st.write(interaction['description'])
            st.markdown("---")
    else:
        st.info("Немає записів про взаємодії")

def show_clients():
    st.header("Управління клієнтами")
    
    # Пошук клієнтів
    search_term = st.text_input("🔍 Пошук клієнтів:", placeholder="Введіть ім'я, компанію або телефон")
    
    # Фільтри
    col1, col2 = st.columns(2)
    with col1:
        status_filter = st.selectbox("Статус:", ["Всі", "Потенційний", "Активний", "Закритий", "Втрачений"])
    with col2:
        sort_by = st.selectbox("Сортувати за:", ["Дата створення", "Ім'я", "Компанія", "Сума угоди"])
    
    # Кнопка додавання клієнта
    if st.button("➕ Додати нового клієнта", key="add_client_main"):
        print("🎯 Кнопка 'Додати нового клієнта' натиснута!")
        st.session_state.show_add_client = True
        st.rerun()
    
    # Показуємо форму якщо потрібно
    if st.session_state.get('show_add_client', False):
        print("📝 Показуємо форму додавання...")
        st.session_state.client_manager.show_add_client_form()
    
    # Список клієнтів
    clients = st.session_state.data_manager.get_clients()
    print(f"📊 Завантажено клієнтів: {len(clients)}")
    
    # Фільтрування клієнтів
    if search_term:
        clients = [c for c in clients if search_term.lower() in c['name'].lower() or 
                  search_term.lower() in c.get('company', '').lower() or 
                  search_term in c.get('phone', '')]
    
    if status_filter != "Всі":
        clients = [c for c in clients if c.get('status') == status_filter]
    
    if clients:
        for client in clients:
            with st.expander(f"👤 {client['name']} ({client['company']}) - {client['status']}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Телефон:** {client['phone']}")
                    st.write(f"**Email:** {client['email']}")
                    st.write(f"**Компанія:** {client['company']}")
                    st.write(f"**Статус:** {client['status']}")
                
                with col2:
                    st.write(f"**Сума угоди:** {format_currency(client['deal_amount'])}")
                    st.write(f"**Дата створення:** {format_date(client['created_date'])}")
                    st.write(f"**Останній контакт:** {format_date(client['last_contact'])}")
                
                if client.get('notes'):
                    st.write(f"**Нотатки:** {client['notes']}")
                
                # Кнопки дій
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    if st.button(f"✏️ Редагувати", key=f"edit_{client['id']}"):
                        st.session_state.edit_client_id = client['id']
                        st.rerun()
                with col2:
                    if st.button(f"💬 Додати взаємодію", key=f"interact_{client['id']}"):
                        st.session_state.add_interaction_client_id = client['id']
                        st.rerun()
                with col3:
                    if st.button(f"📅 Запланувати подію", key=f"event_{client['id']}"):
                        st.session_state.add_event_client_id = client['id']
                        st.rerun()
                with col4:
                    if st.button(f"🗑️ Видалити", key=f"delete_{client['id']}"):
                        if st.session_state.client_manager.delete_client(client['id']):
                            st.success("Клієнта видалено!")
                            st.rerun()
    else:
        st.info("Клієнтів не знайдено")
    
    # Форми редагування та додавання взаємодій
    if st.session_state.get('edit_client_id'):
        st.session_state.client_manager.show_edit_client_form(st.session_state.edit_client_id)
    
    if st.session_state.get('add_interaction_client_id'):
        st.session_state.client_manager.show_add_interaction_form(st.session_state.add_interaction_client_id)
    
    if st.session_state.get('add_event_client_id'):
        st.session_state.calendar_manager.show_add_event_form(st.session_state.add_event_client_id)

def show_calendar():
    st.header("Календар подій")
    
    # Фільтр по даті
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Від дати:", value=date.today())
    with col2:
        end_date = st.date_input("До дати:", value=date.today())
    
    # Кнопка додавання події
    if st.button("➕ Додати нову подію", key="add_event_main") or st.session_state.get('show_add_event', False):
        if st.session_state.get('show_add_event', False):
            st.session_state.show_add_event = False
        st.session_state.calendar_manager.show_add_event_form()
    
    # Показ подій
    events = st.session_state.calendar_manager.get_events_in_range(start_date, end_date)
    
    if events:
        # Групування по датах
        events_by_date = {}
        for event in events:
            event_date = event['date']
            if event_date not in events_by_date:
                events_by_date[event_date] = []
            events_by_date[event_date].append(event)
        
        for event_date in sorted(events_by_date.keys()):
            st.subheader(f"📅 {format_date(event_date)}")
            
            for event in events_by_date[event_date]:
                with st.expander(f"⏰ {event['time']} - {event['title']}"):
                    st.write(f"**Опис:** {event['description']}")
                    
                    if event.get('client_id'):
                        client = st.session_state.client_manager.get_client_by_id(event['client_id'])
                        if client:
                            st.write(f"**Клієнт:** {client['name']} ({client['company']})")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button(f"✏️ Редагувати", key=f"edit_event_{event['id']}"):
                            st.session_state.edit_event_id = event['id']
                            st.rerun()
                    with col2:
                        if st.button(f"🗑️ Видалити", key=f"delete_event_{event['id']}"):
                            if st.session_state.calendar_manager.delete_event(event['id']):
                                st.success("Подію видалено!")
                                st.rerun()
    else:
        st.info("Подій у вказаному періоді не знайдено")
    
    # Форма редагування події
    if st.session_state.get('edit_event_id'):
        st.session_state.calendar_manager.show_edit_event_form(st.session_state.edit_event_id)

def show_reports():
    st.header("Звіти та аналітика")
    
    # Вибір типу звіту
    report_type = st.selectbox(
        "Тип звіту:",
        ["Загальна статистика", "Клієнти по статусах", "Динаміка продажів", "Активність по місяцях"]
    )
    
    if report_type == "Загальна статистика":
        st.session_state.reports.show_general_stats()
    elif report_type == "Клієнти по статусах":
        st.session_state.reports.show_clients_by_status()
    elif report_type == "Динаміка продажів":
        st.session_state.reports.show_sales_dynamics()
    elif report_type == "Активність по місяцях":
        st.session_state.reports.show_activity_by_months()

def show_settings():
    st.header("Налаштування")
    
    tab1, tab2 = st.tabs(["Експорт/Імпорт", "Резервне копіювання"])
    
    with tab1:
        st.subheader("Експорт даних")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📁 Експорт клієнтів"):
                csv_data = st.session_state.data_manager.export_clients_to_csv()
                st.download_button(
                    label="Завантажити файл",
                    data=csv_data,
                    file_name=f"clients_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
        
        with col2:
            if st.button("📁 Експорт подій"):
                csv_data = st.session_state.data_manager.export_events_to_csv()
                st.download_button(
                    label="Завантажити файл",
                    data=csv_data,
                    file_name=f"events_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
        
        with col3:
            if st.button("📁 Експорт взаємодій"):
                csv_data = st.session_state.data_manager.export_interactions_to_csv()
                st.download_button(
                    label="Завантажити файл",
                    data=csv_data,
                    file_name=f"interactions_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
        
        st.markdown("---")
        st.subheader("Імпорт даних")
        
        uploaded_file = st.file_uploader("Завантажити CSV файл", type=['csv'])
        if uploaded_file is not None:
            import_type = st.selectbox("Тип даних:", ["Клієнти", "Події", "Взаємодії"])
            
            if st.button("Імпортувати дані"):
                try:
                    df = pd.read_csv(uploaded_file)
                    
                    if import_type == "Клієнти":
                        success = st.session_state.data_manager.import_clients_from_df(df)
                    elif import_type == "Події":
                        success = st.session_state.data_manager.import_events_from_df(df)
                    else:
                        success = st.session_state.data_manager.import_interactions_from_df(df)
                    
                    if success:
                        st.success("Дані успішно імпортовано!")
                        st.rerun()
                    else:
                        st.error("Помилка при імпорті даних")
                except Exception as e:
                    st.error(f"Помилка: {str(e)}")
    
    with tab2:
        st.subheader("Резервне копіювання")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("💾 Створити повну резервну копію"):
                backup_data = st.session_state.data_manager.create_full_backup()
                st.download_button(
                    label="Завантажити резервну копію",
                    data=backup_data,
                    file_name=f"crm_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
        
        with col2:
            backup_file = st.file_uploader("Завантажити резервну копію", type=['json'])
            if backup_file is not None:
                if st.button("🔄 Відновити з резервної копії"):
                    try:
                        backup_content = backup_file.read()
                        success = st.session_state.data_manager.restore_from_backup(backup_content)
                        
                        if success:
                            st.success("Дані успішно відновлено!")
                            st.rerun()
                        else:
                            st.error("Помилка при відновленні даних")
                    except Exception as e:
                        st.error(f"Помилка: {str(e)}")

if __name__ == "__main__":
    main()
