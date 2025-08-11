# CRM System

## Overview

This is a Ukrainian-language Customer Relationship Management (CRM) system built with Streamlit. The application provides comprehensive client management capabilities including client data management, calendar/event scheduling, reporting, and client interaction tracking. The system uses a modular architecture with separate managers for different functional areas and stores data locally in JSON files.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit web framework with wide layout configuration
- **UI Components**: Multi-page application with sidebar navigation including:
  - Main dashboard (🏠 Головна)
  - Client management (👥 Клієнти)  
  - Calendar management (📅 Календар)
  - Reports (📈 Звіти)
  - Settings (⚙️ Налаштування)
- **Visualization**: Plotly Express and Plotly Graph Objects for charts and data visualization
- **State Management**: Streamlit session state for maintaining manager instances across page reloads

### Backend Architecture
- **Data Layer**: JSON file-based storage system managed by DataManager class
- **Business Logic**: Modular manager pattern with specialized classes:
  - `DataManager`: Handles all data persistence operations
  - `ClientManager`: Manages client-related operations and forms
  - `CalendarManager`: Handles event scheduling and calendar functionality  
  - `Reports`: Generates analytics and reporting functionality
- **Data Storage Structure**:
  - `data/clients.json`: Client information and contact details
  - `data/events.json`: Calendar events and appointments
  - `data/interactions.json`: Client interaction history

### Core Features
- **Client Management**: Add, edit, and track client information with status management (Потенційний, Активний, Закритий, Втрачений)
- **Deal Tracking**: Financial tracking with deal amounts in Ukrainian Hryvnia (₴)
- **Event Scheduling**: Calendar management with client-linked events
- **Contact History**: Interaction tracking with multiple communication types
- **Reporting**: Analytics and visualization capabilities

### Data Model
- **Client Entity**: name, phone, email, company, status, deal_amount, last_contact, notes
- **Event Entity**: title, date, time, client_id, description
- **Interaction Entity**: client_id, type, date, notes

### Utility Functions
- Currency formatting for Ukrainian Hryvnia
- Date/datetime formatting for Ukrainian locale
- Status color coding system
- Interaction type iconography

## External Dependencies

### Python Libraries
- **streamlit**: Web application framework
- **pandas**: Data manipulation and analysis
- **plotly**: Interactive data visualization (plotly.express, plotly.graph_objects)
- **datetime**: Date and time handling
- **json**: Data serialization for local storage
- **uuid**: Unique identifier generation
- **os**: File system operations

### Storage
- **Local JSON Files**: File-based data persistence in `/data` directory
- **No Database**: Uses JSON files instead of traditional database systems

### Localization
- **Ukrainian Language**: All UI text and labels in Ukrainian
- **Ukrainian Currency**: Hryvnia (₴) formatting and display
- **Local Date Formats**: DD.MM.YYYY format for Ukrainian users