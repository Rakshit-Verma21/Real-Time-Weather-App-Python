# Elevate Labs
# Real time Weather App
import requests
from datetime import datetime
import plotly.graph_objects as go
import streamlit as st

# Streamlit UI setup
st.set_page_config(page_title="Weather Forecast", page_icon="🌦️", layout="wide")
st.title("🌍 Real-Time Weather App")
city_name = st.text_input("Enter Location")
st.header("Future Weather Forecast")
bcol1, bcol2, bcol3 = st.columns([1, 1, 1], gap='small')
with bcol1:
    future_forecast_5_days = st.button("Next 5 Days")
with bcol2:
    future_forecast_10_days = st.button("Next 10 Days")
with bcol3:
    future_forecast_15_days = st.button("Next 15 Days")

# Default forecast range
no_of_days = 6
chart_days = 5
if future_forecast_10_days:
    no_of_days = 16
    chart_days = 10
elif future_forecast_15_days:
    no_of_days = 16
    chart_days = 15

# Weather emoji mapping
weather_emojis = {
    "Clear": "☀️",
    "Clouds": "☁️",
    "Rain": "🌧️",
    "Drizzle": "🌦️",
    "Thunderstorm": "⛈️",
    "Snow": "❄️",
    "Mist": "🌫️",
    "Fog": "🌁",
    "Haze": "🌤️"
}

if city_name:
    wind_speed_list = []
    humidity_list = []
    temp_list = []
    date_list = []
    pressure_list=[]

    # Get coordinates
    response_Cordinates = requests.get(
        f"https://api.geoapify.com/v1/geocode/search?text={city_name}&apiKey=89e85a0341314b82b56d07543c1d1137")
    data = response_Cordinates.json()
    longitude = data["features"][0]["properties"]["lon"]
    latitude = data["features"][0]["properties"]["lat"]

    # Current weather
    response_weather_forecast_current = requests.get(
        f"https://api.openweathermap.org/data/2.5/weather?lat={latitude}&lon={longitude}&appid=4c7ad4df7e82942f38355023349aaa6c&units=metric")
    data2 = response_weather_forecast_current.json()
    main_condition = data2["weather"][0]["main"]
    emoji = weather_emojis.get(main_condition, "🌈")
    icon_code = data2["weather"][0]["icon"]
    icon_url = f"http://openweathermap.org/img/wn/{icon_code}@2x.png"

    # Today's weather
    st.subheader("Today's Weather")
    with st.container():
        col1, col2, col3 = st.columns([1, 2, 3], gap='small')
        with col1:
            st.image(icon_url)
        with col2:
            st.title(f"{main_condition} {emoji}")
            st.write(f"**Location:** {city_name}")
            st.write(f"**Latitude:** {latitude}°")
            st.write(f"**Longitude:** {longitude}°")
        with col3:
            st.write(f"**Description:** {data2['weather'][0]['description']}")
            st.write(f"**Temperature:** {data2['main']['temp']}°C")
            st.write(f"**Min:** {data2['main']['temp_min']}°C")
            st.write(f"**Max:** {data2['main']['temp_max']}°C")
            st.write(f"**Humidity:** {data2['main']['humidity']}%")
            st.write(f"**Wind Speed:** {data2['wind']['speed']} m/s")
            st.write(f"**Visibility:** {data2['visibility']} Km")
            st.write(f"Clouds: {data2['clouds']['all']}")
            st.write(f"**Sun Rise:** {datetime.utcfromtimestamp(data2['sys']['sunrise']).strftime('%H:%M:%S')} UTC")
            st.write(f"**Sun Set:** {datetime.utcfromtimestamp(data2['sys']['sunset']).strftime('%H:%M:%S')} UTC")

    # Future forecast
    response_forecast = requests.get(
        f"https://api.openweathermap.org/data/2.5/forecast/daily?lat={latitude}&lon={longitude}&cnt={no_of_days}&appid=4c7ad4df7e82942f38355023349aaa6c&units=metric")
    data3 = response_forecast.json()
    available_days = len(data3["list"]) - 1
    if chart_days > available_days:
        st.warning(f"Only {available_days} days of forecast data available.")
        chart_days = available_days

    # Forecast header
    if future_forecast_10_days:
        st.subheader("Next 10 Days Forecast")
    elif future_forecast_15_days:
        st.subheader("Next 15 Days Forecast")
    else:
        st.subheader("Next 5 Days Forecast")

    # Forecast loop
    for i, day in enumerate(data3["list"][1:1 + chart_days], start=1):
        date = datetime.utcfromtimestamp(day["dt"]).strftime('%Y-%m-%d')
        condition = day["weather"][0]["main"]
        emoji = weather_emojis.get(condition, "🌈")
        icon_code = day["weather"][0]["icon"]
        icon_url = f"http://openweathermap.org/img/wn/{icon_code}@2x.png"

        with st.expander(f"📅 {date} {emoji}"):
            st.image(icon_url, width=120)
            st.header(f"{day['weather'][0]['description'].title()} {emoji}")
            st.write(f"**Temperature:** {day['temp']['day']}°C")
            st.write(f"**Minimum:** {day['temp']['min']}°C")
            st.write(f"**Maximum:** {day['temp']['max']}°C")
            st.write(f"**Humidity:** {day['humidity']}%")
            st.write(f"**Pressure:** {day['pressure']} hPa")
            st.write(f"**Wind Speed:** {day['speed']} m/s")
            st.write(f"Cloud : {day['clouds']}")
            st.write(f"**Sunrise:** {datetime.utcfromtimestamp(day['sunrise']).strftime('%H:%M:%S')} UTC")
            st.write(f"**Sunset:** {datetime.utcfromtimestamp(day['sunset']).strftime('%H:%M:%S')} UTC")

        date_list.append(date)
        wind_speed_list.append(day["speed"])
        humidity_list.append(day["humidity"])
        temp_list.append(day["temp"]["day"])
        pressure_list.append(day["pressure"])

    # Charts
    fig_temp = go.Figure()
    fig_temp.add_trace(go.Scatter(x=date_list, y=temp_list, name="Temperature (°C)", mode='lines+markers', line=dict(color='orange')))
    fig_temp.update_layout(title='Temperature Forecast', xaxis_title='Date', yaxis_title='°C', template='plotly_white')

    fig_humidity = go.Figure()
    fig_humidity.add_trace(go.Bar(x=date_list, y=humidity_list, name='Humidity (%)', marker_color='skyblue'))
    fig_humidity.update_layout(title='Humidity Forecast', xaxis_title='Date', yaxis_title='%', template='plotly_white')

    fig_wind = go.Figure()
    fig_wind.add_trace(go.Scatter(x=date_list, y=wind_speed_list, mode='lines+markers', name='Wind Speed (m/s)', line=dict(color='green')))
    fig_wind.update_layout(title='Wind Speed Forecast', xaxis_title='Date', yaxis_title='m/s', template='plotly_white')

    fig_pressure = go.Figure()
    fig_pressure.add_trace(go.Scatter(x=date_list, y=pressure_list, mode='lines+markers', name='Pressure (hPa)', line=dict(color='yellow')))
    fig_pressure.update_layout(title='Pressure Forecast', xaxis_title='Date', yaxis_title='hPa', template='plotly_white')

    #Charts UI
    st.subheader("📊 Forecast Charts")
    tab1, tab2, tab3, tab4 = st.tabs(["🌡️ Temperature", "💧 Humidity", "🌬️ Wind","📉 Pressure"])
    with tab1:
        st.plotly_chart(fig_temp, use_container_width=True)
    with tab2:
        st.plotly_chart(fig_humidity, use_container_width=True)
    with tab3:
        st.plotly_chart(fig_wind, use_container_width=True)
    with tab4:
        st.plotly_chart(fig_pressure,use_container_width=True)