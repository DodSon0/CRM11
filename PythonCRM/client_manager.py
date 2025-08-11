import streamlit as st
from datetime import datetime, date
from utils import format_currency, format_date

class ClientManager:
    def __init__(self, data_manager):
        self.data_manager = data_manager
    
    def show_add_client_form(self):
        """Форма додавання нового клієнта"""
        st.subheader("➕ Додати нового клієнта")
        
        # Простіша версія без st.form
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Ім'я клієнта*", placeholder="Іван Іванов", key="add_name")
            phone = st.text_input("Телефон*", placeholder="+380501234567", key="add_phone")
            company = st.text_input("Компанія", placeholder="ТОВ 'Приклад'", key="add_company")
            deal_amount = st.number_input("Сума угоди (грн)", min_value=0.0, step=100.0, key="add_deal")
        
        with col2:
            email = st.text_input("Email", placeholder="ivan@example.com", key="add_email")
            status = st.selectbox("Статус*", ["Потенційний", "Активний", "Закритий", "Втрачений"], key="add_status")
            last_contact = st.date_input("Дата останнього контакту", value=date.today(), key="add_contact")
        
        notes = st.text_area("Нотатки", placeholder="Додаткова інформація про клієнта...", key="add_notes")
        
        if st.button("Додати клієнта", key="submit_client", type="primary"):
            print(f"🎯 КНОПКА НАТИСНУТА! name='{name}', phone='{phone}', status='{status}'")
            
            if name and phone and status:
                client_data = {
                    'name': name,
                    'phone': phone,
                    'email': email,
                    'company': company,
                    'status': status,
                    'deal_amount': deal_amount,
                    'last_contact': str(last_contact),
                    'notes': notes
                }
                
                print(f"🚀 Починаємо додавання клієнта: {client_data}")
                result = self.data_manager.add_client(client_data)
                print(f"📋 Результат додавання: {result}")
                
                if result:
                    st.success("Клієнта успішно додано!")
                    # Очищаємо стан форми та перезавантажуємо
                    for key in ['add_name', 'add_phone', 'add_email', 'add_company', 'add_status', 'add_deal', 'add_contact', 'add_notes']:
                        if key in st.session_state:
                            del st.session_state[key]
                    if 'show_add_client' in st.session_state:
                        del st.session_state['show_add_client']
                    st.rerun()
                else:
                    st.error("Помилка при додаванні клієнта")
            else:
                print(f"❌ Пусті поля: name='{name}', phone='{phone}', status='{status}'")
                st.error("Заповніть обов'язкові поля (позначені *)")
        
        # Кнопка скасування
        if st.button("❌ Скасувати", key="cancel_add_client"):
            if 'show_add_client' in st.session_state:
                del st.session_state['show_add_client']
            st.rerun()
    
    def show_edit_client_form(self, client_id):
        """Форма редагування клієнта"""
        clients = self.data_manager.get_clients()
        client = next((c for c in clients if c['id'] == client_id), None)
        
        if not client:
            st.error("Клієнта не знайдено")
            return
        
        st.subheader(f"✏️ Редагування клієнта: {client['name']}")
        
        with st.form("edit_client_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("Ім'я клієнта*", value=client['name'])
                phone = st.text_input("Телефон*", value=client['phone'])
                company = st.text_input("Компанія", value=client.get('company', ''))
                deal_amount = st.number_input("Сума угоди (грн)", 
                                            min_value=0.0, 
                                            step=100.0, 
                                            value=float(client.get('deal_amount', 0)))
            
            with col2:
                email = st.text_input("Email", value=client.get('email', ''))
                status = st.selectbox("Статус*", 
                                    ["Потенційний", "Активний", "Закритий", "Втрачений"],
                                    index=["Потенційний", "Активний", "Закритий", "Втрачений"].index(client['status']))
                
                try:
                    last_contact_date = datetime.fromisoformat(client['last_contact']).date()
                except:
                    last_contact_date = date.today()
                last_contact = st.date_input("Дата останнього контакту", value=last_contact_date)
            
            notes = st.text_area("Нотатки", value=client.get('notes', ''))
            
            col1, col2 = st.columns(2)
            with col1:
                submitted = st.form_submit_button("Зберегти зміни")
            with col2:
                cancelled = st.form_submit_button("Скасувати")
            
            if submitted:
                if name and phone and status:
                    updated_data = {
                        'name': name,
                        'phone': phone,
                        'email': email,
                        'company': company,
                        'status': status,
                        'deal_amount': deal_amount,
                        'last_contact': str(last_contact),
                        'notes': notes
                    }
                    
                    if self.data_manager.update_client(client_id, updated_data):
                        st.success("Дані клієнта оновлено!")
                        st.session_state.edit_client_id = None
                        st.rerun()
                    else:
                        st.error("Помилка при оновленні даних")
                else:
                    st.error("Заповніть обов'язкові поля (позначені *)")
            
            if cancelled:
                st.session_state.edit_client_id = None
                st.rerun()
    
    def show_add_interaction_form(self, client_id):
        """Форма додавання взаємодії з клієнтом"""
        clients = self.data_manager.get_clients()
        client = next((c for c in clients if c['id'] == client_id), None)
        
        if not client:
            st.error("Клієнта не знайдено")
            return
        
        st.subheader(f"💬 Додати взаємодію з {client['name']}")
        
        with st.form("add_interaction_form"):
            interaction_type = st.selectbox("Тип взаємодії", [
                "Телефонний дзвінок",
                "Email",
                "Зустріч",
                "Презентація",
                "Переговори",
                "Підписання договору",
                "Інше"
            ])
            
            interaction_date = st.date_input("Дата взаємодії", value=date.today())
            description = st.text_area("Опис взаємодії", 
                                     placeholder="Детальний опис спілкування з клієнтом...")
            
            col1, col2 = st.columns(2)
            with col1:
                submitted = st.form_submit_button("Додати взаємодію")
            with col2:
                cancelled = st.form_submit_button("Скасувати")
            
            if submitted:
                if description:
                    interaction_data = {
                        'client_id': client_id,
                        'type': interaction_type,
                        'date': str(interaction_date),
                        'description': description
                    }
                    
                    if self.data_manager.add_interaction(interaction_data):
                        # Оновлюємо дату останнього контакту
                        self.data_manager.update_client(client_id, {'last_contact': str(interaction_date)})
                        st.success("Взаємодію додано!")
                        st.session_state.add_interaction_client_id = None
                        st.rerun()
                    else:
                        st.error("Помилка при додаванні взаємодії")
                else:
                    st.error("Заповніть опис взаємодії")
            
            if cancelled:
                st.session_state.add_interaction_client_id = None
                st.rerun()
    
    def get_filtered_clients(self, search_term, status_filter, sort_by):
        """Отримання відфільтрованих клієнтів"""
        clients = self.data_manager.get_clients()
        
        # Фільтрація по пошуковому терміну
        if search_term:
            search_term = search_term.lower()
            clients = [c for c in clients if 
                      search_term in c['name'].lower() or
                      search_term in c.get('company', '').lower() or
                      search_term in c.get('phone', '').lower() or
                      search_term in c.get('email', '').lower()]
        
        # Фільтрація по статусу
        if status_filter != "Всі":
            clients = [c for c in clients if c['status'] == status_filter]
        
        # Сортування
        if sort_by == "Ім'я":
            clients.sort(key=lambda x: x['name'])
        elif sort_by == "Компанія":
            clients.sort(key=lambda x: x.get('company', ''))
        elif sort_by == "Сума угоди":
            clients.sort(key=lambda x: float(x.get('deal_amount', 0)), reverse=True)
        else:  # Дата створення
            clients.sort(key=lambda x: x.get('created_date', ''), reverse=True)
        
        return clients
    
    def get_client_by_id(self, client_id):
        """Отримання клієнта по ID"""
        clients = self.data_manager.get_clients()
        return next((c for c in clients if c['id'] == client_id), None)
    
    def delete_client(self, client_id):
        """Видалення клієнта"""
        return self.data_manager.delete_client(client_id)
