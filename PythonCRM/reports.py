import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date, timedelta
from collections import Counter
from utils import format_currency, format_date

class Reports:
    def __init__(self, data_manager):
        self.data_manager = data_manager
    
    def show_general_stats(self):
        """Показ загальної статистики"""
        st.subheader("📊 Загальна статистика")
        
        clients = self.data_manager.get_clients()
        events = self.data_manager.get_events()
        interactions = self.data_manager.get_interactions()
        
        # Основні метрики
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Всього клієнтів", len(clients))
        
        with col2:
            active_clients = len([c for c in clients if c.get('status') == 'Активний'])
            st.metric("Активних клієнтів", active_clients)
        
        with col3:
            total_events = len(events)
            st.metric("Всього подій", total_events)
        
        with col4:
            total_interactions = len(interactions)
            st.metric("Всього взаємодій", total_interactions)
        
        # Додаткові метрики
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_revenue = sum([float(c.get('deal_amount', 0)) for c in clients if c.get('status') == 'Закритий'])
            st.metric("Загальний дохід", format_currency(total_revenue))
        
        with col2:
            potential_revenue = sum([float(c.get('deal_amount', 0)) for c in clients if c.get('status') in ['Потенційний', 'Активний']])
            st.metric("Потенційний дохід", format_currency(potential_revenue))
        
        with col3:
            avg_deal = total_revenue / max(len([c for c in clients if c.get('status') == 'Закритий']), 1)
            st.metric("Середня угода", format_currency(avg_deal))
        
        with col4:
            today_events = len([e for e in events if e.get('date') == str(date.today())])
            st.metric("Подій сьогодні", today_events)
        
        # Активність по дням тижня
        st.subheader("Активність по дням тижня")
        
        weekday_interactions = Counter()
        for interaction in interactions:
            try:
                interaction_date = datetime.fromisoformat(interaction['date'])
                weekday = interaction_date.strftime('%A')
                weekday_interactions[weekday] += 1
            except:
                continue
        
        if weekday_interactions:
            weekdays = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            weekday_names = ['Понеділок', 'Вівторок', 'Середа', 'Четвер', "П'ятниця", 'Субота', 'Неділя']
            
            weekday_data = [weekday_interactions.get(day, 0) for day in weekdays]
            
            fig = px.bar(
                x=weekday_names,
                y=weekday_data,
                title="Кількість взаємодій по днях тижня",
                labels={'x': 'День тижня', 'y': 'Кількість взаємодій'}
            )
            st.plotly_chart(fig, use_container_width=True)
    
    def show_clients_by_status(self):
        """Показ клієнтів по статусах"""
        st.subheader("👥 Розподіл клієнтів по статусах")
        
        clients = self.data_manager.get_clients()
        
        if not clients:
            st.info("Немає даних про клієнтів")
            return
        
        # Підрахунок клієнтів по статусах
        status_counts = Counter([c['status'] for c in clients])
        
        # Кругова діаграма
        fig_pie = px.pie(
            values=list(status_counts.values()),
            names=list(status_counts.keys()),
            title="Розподіл клієнтів по статусах"
        )
        st.plotly_chart(fig_pie, use_container_width=True)
        
        # Таблиця з деталями
        st.subheader("Детальна інформація")
        
        for status, count in status_counts.items():
            clients_with_status = [c for c in clients if c['status'] == status]
            total_amount = sum([float(c.get('deal_amount', 0)) for c in clients_with_status])
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric(f"{status} - кількість", count)
            with col2:
                st.metric(f"{status} - сума", format_currency(total_amount))
            with col3:
                avg_amount = total_amount / max(count, 1)
                st.metric(f"{status} - середня сума", format_currency(avg_amount))
        
        # Стовпчаста діаграма з сумами
        status_amounts = [sum([float(c.get('deal_amount', 0)) for c in clients if c['status'] == status]) 
                         for status in status_counts.keys()]
        
        fig_bar = px.bar(
            x=list(status_counts.keys()),
            y=status_amounts,
            title="Сума угод по статусах",
            labels={'x': 'Статус', 'y': 'Сума (грн)'}
        )
        st.plotly_chart(fig_bar, use_container_width=True)
    
    def show_sales_dynamics(self):
        """Показ динаміки продажів"""
        st.subheader("📈 Динаміка продажів")
        
        clients = self.data_manager.get_clients()
        
        # Фільтр по періоду
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input("Від дати:", value=date.today() - timedelta(days=90))
        with col2:
            end_date = st.date_input("До дати:", value=date.today())
        
        # Закриті угоди за період
        closed_deals = []
        for client in clients:
            if client.get('status') == 'Закритий':
                try:
                    client_date = datetime.fromisoformat(client['created_date']).date()
                    if start_date <= client_date <= end_date:
                        closed_deals.append({
                            'date': client_date,
                            'amount': float(client.get('deal_amount', 0)),
                            'client': client['name']
                        })
                except:
                    continue
        
        if not closed_deals:
            st.info("Немає закритих угод за вказаний період")
            return
        
        # Створення DataFrame для аналізу
        df = pd.DataFrame(closed_deals)
        df['date'] = pd.to_datetime(df['date'])
        
        # Групування по місяцях
        monthly_sales = df.groupby(df['date'].dt.to_period('M'))['amount'].sum().reset_index()
        monthly_sales['date'] = monthly_sales['date'].astype(str)
        
        # Графік динаміки продажів
        fig_line = px.line(
            monthly_sales,
            x='date',
            y='amount',
            title="Динаміка продажів по місяцях",
            labels={'date': 'Місяць', 'amount': 'Сума (грн)'}
        )
        st.plotly_chart(fig_line, use_container_width=True)
        
        # Топ угод
        st.subheader("Топ-5 найбільших угод")
        top_deals = sorted(closed_deals, key=lambda x: x['amount'], reverse=True)[:5]
        
        for i, deal in enumerate(top_deals, 1):
            st.write(f"{i}. **{deal['client']}** - {format_currency(deal['amount'])} ({format_date(str(deal['date']))})")
        
        # Статистика
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Всього угод", len(closed_deals))
        with col2:
            total_amount = sum([deal['amount'] for deal in closed_deals])
            st.metric("Загальна сума", format_currency(total_amount))
        with col3:
            avg_deal = total_amount / max(len(closed_deals), 1)
            st.metric("Середня угода", format_currency(avg_deal))
    
    def show_activity_by_months(self):
        """Показ активності по місяцях"""
        st.subheader("📅 Активність по місяцях")
        
        interactions = self.data_manager.get_interactions()
        events = self.data_manager.get_events()
        
        # Підготовка даних для взаємодій
        interaction_months = Counter()
        for interaction in interactions:
            try:
                interaction_date = datetime.fromisoformat(interaction['date'])
                month_key = interaction_date.strftime('%Y-%m')
                interaction_months[month_key] += 1
            except:
                continue
        
        # Підготовка даних для подій
        event_months = Counter()
        for event in events:
            try:
                event_date = datetime.fromisoformat(event['date'])
                month_key = event_date.strftime('%Y-%m')
                event_months[month_key] += 1
            except:
                continue
        
        # Об'єднання даних
        all_months = set(interaction_months.keys()) | set(event_months.keys())
        
        if not all_months:
            st.info("Немає даних про активність")
            return
        
        # Створення DataFrame
        months_data = []
        for month in sorted(all_months):
            months_data.append({
                'month': month,
                'interactions': interaction_months.get(month, 0),
                'events': event_months.get(month, 0)
            })
        
        df = pd.DataFrame(months_data)
        
        # Стовпчаста діаграма
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            name='Взаємодії',
            x=df['month'],
            y=df['interactions'],
            marker_color='lightblue'
        ))
        
        fig.add_trace(go.Bar(
            name='Події',
            x=df['month'],
            y=df['events'],
            marker_color='lightgreen'
        ))
        
        fig.update_layout(
            title='Активність по місяцях',
            xaxis_title='Місяць',
            yaxis_title='Кількість',
            barmode='group'
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Таблиця з даними
        st.subheader("Детальні дані")
        
        # Додавання загальної активності
        df['total_activity'] = df['interactions'] + df['events']
        
        # Форматування для відображення
        display_df = df.copy()
        display_df.columns = ['Місяць', 'Взаємодії', 'Події', 'Загальна активність']
        
        st.dataframe(display_df, use_container_width=True)
        
        # Загальна статистика
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Всього взаємодій", df['interactions'].sum())
        with col2:
            st.metric("Всього подій", df['events'].sum())
        with col3:
            st.metric("Загальна активність", df['total_activity'].sum())
