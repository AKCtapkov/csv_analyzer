# импорт необходимых библиотек
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
from io import BytesIO
import base64
from datetime import datetime

# конфигурация страницы Streamlit
st.set_page_config(
    page_title="CSV Analyzer Pro",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# заголовок и описание приложения
st.title("📊 Интерактивный анализ CSV данных")
st.markdown("""
Загрузите ваш CSV-файл для анализа. Приложение автоматически определит типы данных
и предоставит инструменты для статистического анализа и визуализации.
""")

# загрузка CSV-файла
uploaded_file = st.file_uploader(
    "Выберите CSV файл",
    type=['csv', 'txt'],
    help="Поддерживаются файлы CSV и TXT с разделителями"
)

# функция определения типа разделителя
def detect_separator(file):
    try:
        sample = file.read(1024).decode('utf-8')
        file.seek(0)
        sniffer = csv.Sniffer()
        dialect = sniffer.sniff(sample)
        return dialect.delimiter
    except:
        file.seek(0)
        return ','

# кэширование загрузки данных
@st.cache_data
def load_data(file, separator):
    try:
        df = pd.read_csv(file, sep=separator, encoding='utf-8')
    except UnicodeDecodeError:
        file.seek(0)
        df = pd.read_csv(file, sep=separator, encoding='latin-1')
    return df

# основной блок обработки данных
if uploaded_file is not None:
    # Определение разделителя
    separator = detect_separator(uploaded_file)
    
    # Загрузка данных
    df = load_data(uploaded_file, separator)
    
    # Конвертация дат
    for col in df.columns:
        if df[col].dtype == 'object':
            try:
                df[col] = pd.to_datetime(df[col], infer_datetime_format=True)
            except:
                pass
    
    # Боковая панель с настройками
    with st.sidebar:
        st.header("⚙️ Настройки анализа")
        
        # Выбор столбцов для анализа
        selected_columns = st.multiselect(
            "Выберите столбцы для отображения",
            df.columns.tolist(),
            default=df.columns.tolist()[:5]
        )
        
        # Выбор типа графика
        chart_type = st.selectbox(
            "Тип графика",
            ["Линейный", "Точечный (диаграмма рассеяния)", 
             "Гистограмма", "Ящик с усами"]
        )
        
        # Выбор столбцов для графика
        x_col = st.selectbox("Столбец для оси X", df.columns)
        y_col = st.selectbox("Столбец для оси Y", df.columns)
        
        # Настройки скачивания
        st.header("📥 Экспорт")
        download_format = st.selectbox(
            "Формат для скачивания графика",
            ["PNG", "SVG", "PDF"]
        )
    
    # Вкладки для организации контента
    tab1, tab2, tab3 = st.tabs(["📋 Данные", "📊 Статистика", "📈 Графики"])
    
    with tab1:
        st.subheader("Содержимое файла")
        st.dataframe(df[selected_columns], use_container_width=True)
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Строк", df.shape[0])
        col2.metric("Столбцов", df.shape[1])
        col3.metric("Пропущенных значений", df.isnull().sum().sum())
    
    with tab2:
        st.subheader("Статистический анализ")
        
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        if numeric_cols:
            stats_col = st.selectbox("Выберите числовой столбец", numeric_cols)
            col1, col2, col3 = st.columns(3)
            col1.metric("Среднее", f"{df[stats_col].mean():.2f}")
            col2.metric("Медиана", f"{df[stats_col].median():.2f}")
            col3.metric("СКО", f"{df[stats_col].std():.2f}")
        else:
            st.info("В данных нет числовых столбцов для статистического анализа")
    
    with tab3:
        st.subheader("Визуализация данных")
        
        fig = None
        if chart_type == "Линейный":
            fig = px.line(df, x=x_col, y=y_col, title=f"{y_col} vs {x_col}")
        elif chart_type == "Точечный (диаграмма рассеяния)":
            fig = px.scatter(df, x=x_col, y=y_col, title=f"{y_col} vs {x_col}")
        elif chart_type == "Гистограмма":
            fig = px.histogram(df, x=x_col, title=f"Распределение {x_col}")
        elif chart_type == "Ящик с усами":
            fig = px.box(df, y=y_col, title=f"Распределение {y_col}")
        
        if fig:
            st.plotly_chart(fig, use_container_width=True)
            
            # Кнопка для скачивания графика
            buf = BytesIO()
            if download_format == "PNG":
                fig.write_image(buf, format='png')
                mime_type = 'image/png'
            elif download_format == "SVG":
                fig.write_image(buf, format='svg')
                mime_type = 'image/svg+xml'
            else:
                fig.write_image(buf, format='pdf')
                mime_type = 'application/pdf'
            
            buf.seek(0)
            st.download_button(
                label=f"Скачать график как {download_format}",
                data=buf,
                file_name=f"chart.{download_format.lower()}",
                mime=mime_type
            )
else:
    st.info("👆 Пожалуйста, загрузите CSV файл для начала анализа")