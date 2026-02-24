'''

import requests
from bs4 import BeautifulSoup
import csv
import time
import os
import streamlit as st
from collections import Counter
import matplotlib.pyplot as plt
import mysql.connector

# ---------------- MYSQL CONNECTION ----------------
def get_mysql_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Root@123",
        database="disaster_db"
    )

def save_to_mysql(news_list):
    conn = get_mysql_connection()
    cursor = conn.cursor()

    sql = """
    INSERT INTO disaster_news (title, link, disaster_type)
    VALUES (%s, %s, %s)
    """

    for news in news_list:
        title_lower = news["title"].lower()
        disaster_type = "Other"

        for d in ["earthquake","flood","cyclone","storm","wildfire",
                  "drought","landslide","tsunami","volcano","heatwave"]:
            if d in title_lower:
                disaster_type = d.capitalize()
                break

        cursor.execute(sql, (news["title"], news["link"], disaster_type))

    conn.commit()
    cursor.close()
    conn.close()

# ---------------- SCRAPER ----------------
def get_disaster_updates(required_count):
    base_url = "https://reliefweb.int/updates"
    headers = {"User-Agent": "Mozilla/5.0"}

    disaster_keywords = [
        "earthquake", "flood", "cyclone", "storm",
        "wildfire", "drought", "landslide",
        "tsunami", "volcano", "heatwave"
    ]

    news_list = []
    seen_titles = set()
    page = 0

    while len(news_list) < required_count:
        url = f"{base_url}?page={page}"
        response = requests.get(url, headers=headers)

        if response.status_code != 200:
            break

        soup = BeautifulSoup(response.text, "html.parser")
        articles = soup.find_all("h3", class_="rw-river-article__title")

        if not articles:
            break

        for item in articles:
            if len(news_list) >= required_count:
                break

            link_tag = item.find("a")
            if not link_tag:
                continue

            title = link_tag.get_text(strip=True)
            link = link_tag.get("href")

            if any(k in title.lower() for k in disaster_keywords):
                if title not in seen_titles:
                    news_list.append({"title": title, "link": link})
                    seen_titles.add(title)

        page += 1
        time.sleep(1)

    return news_list

# ---------------- STREAMLIT UI ----------------
st.set_page_config(page_title="Disaster News Tracker", page_icon="🌍")
st.title("🌍 Disaster News Tracker")
st.subheader("Latest Disaster Updates from ReliefWeb")

selected_disaster = st.selectbox(
    "🌪 Filter by Disaster Type",
    ["All", "Earthquake", "Flood", "Cyclone", "Storm",
     "Wildfire", "Drought", "Landslide", "Tsunami", "Volcano", "Heatwave"]
)

search_text = st.text_input("🔍 Search news by keyword")
n = st.number_input("How many news?", 1, 50, 10)

disaster_icons = {
    "earthquake": "🟤", "flood": "🔵", "cyclone": "🟠", "storm": "🟣",
    "wildfire": "🔴", "drought": "🟡", "landslide": "🟢",
    "tsunami": "🌊", "volcano": "🌋", "heatwave": "🔥"
}

filtered_updates = []

if st.button("Fetch Disaster News", key="fetch_news"):
    with st.spinner("Fetching news..."):
        updates = get_disaster_updates(n)

    for news in updates:
        title_lower = news["title"].lower()
        if selected_disaster != "All" and selected_disaster.lower() not in title_lower:
            continue
        if search_text and search_text.lower() not in title_lower:
            continue
        filtered_updates.append(news)

    if not filtered_updates:
        st.warning("No news found.")
    else:
        # Save CSV
        with open("disaster_news.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["No", "Title", "Link"])
            for i, news in enumerate(filtered_updates, 1):
                writer.writerow([i, news["title"], news["link"]])

        # Save to MySQL
        save_to_mysql(filtered_updates)
        st.success("Saved to CSV and MySQL")

        # -------- DISPLAY DISASTER CARDS --------
        st.subheader("🚨 Disaster Cards")
        for i in range(0, len(filtered_updates), 3):
            cols = st.columns(3)
            for j, news in enumerate(filtered_updates[i:i+3]):
                title_lower = news["title"].lower()
                icon = "⚠️"
                for d, e in disaster_icons.items():
                    if d in title_lower:
                        icon = e
                        break
                with cols[j]:
                    st.markdown(f"### {icon} {news['title'][:50]}...")
                    st.markdown(f"[Read More]({news['link']})")

        # -------- ANALYTICS --------
        disaster_count = Counter()
        for news in filtered_updates:
            for d in disaster_icons:
                if d in news["title"].lower():
                    disaster_count[d.capitalize()] += 1

        if disaster_count:
            labels = list(disaster_count.keys())
            values = list(disaster_count.values())

            colors = ["#8B4513","#1E90FF","#FF8C00","#800080",
                      "#FF4500","#FFD700","#228B22",
                      "#00CED1","#DC143C","#FF1493"]

            fig, ax = plt.subplots()
            ax.bar(labels, values, color=colors[:len(labels)])
            ax.set_title("Disaster Distribution")
            st.pyplot(fig)

st.markdown("**Created By:** Priyanka Sharma and Mausumi Haldar")
st.markdown("**Copyright:** AIPA (2025), NSTI(W) Kolkata")


'''






import requests
from bs4 import BeautifulSoup
import csv
import time
import os
import streamlit as st
from collections import Counter
import matplotlib.pyplot as plt
import mysql.connector
from textblob import TextBlob   # 🔹 SENTIMENT ANALYSIS

# ---------------- MYSQL CONNECTION ----------------
def get_mysql_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Root@123",
        database="disaster_db"
    )

def save_to_mysql(news_list):
    conn = get_mysql_connection()
    cursor = conn.cursor()

    sql = """
    INSERT INTO disaster_news (title, link, disaster_type, sentiment)
    VALUES (%s, %s, %s, %s)
    """

    for news in news_list:
        title_lower = news["title"].lower()
        disaster_type = "Other"

        for d in ["earthquake","flood","cyclone","storm","wildfire",
                  "drought","landslide","tsunami","volcano","heatwave"]:
            if d in title_lower:
                disaster_type = d.capitalize()
                break

        sentiment = news.get("sentiment", "Neutral")

        cursor.execute(sql, (news["title"], news["link"], disaster_type, sentiment))

    conn.commit()
    cursor.close()
    conn.close()

# ---------------- SCRAPER ----------------
def get_disaster_updates(required_count):
    base_url = "https://reliefweb.int/updates"
    headers = {"User-Agent": "Mozilla/5.0"}

    disaster_keywords = [
        "earthquake", "flood", "cyclone", "storm",
        "wildfire", "drought", "landslide",
        "tsunami", "volcano", "heatwave"
    ]

    news_list = []
    seen_titles = set()
    page = 0

    while len(news_list) < required_count:
        url = f"{base_url}?page={page}"
        response = requests.get(url, headers=headers)

        if response.status_code != 200:
            break

        soup = BeautifulSoup(response.text, "html.parser")
        articles = soup.find_all("h3", class_="rw-river-article__title")

        if not articles:
            break

        for item in articles:
            if len(news_list) >= required_count:
                break

            link_tag = item.find("a")
            if not link_tag:
                continue

            title = link_tag.get_text(strip=True)
            link = link_tag.get("href")

            if any(k in title.lower() for k in disaster_keywords):
                if title not in seen_titles:
                    news_list.append({"title": title, "link": link})
                    seen_titles.add(title)

        page += 1
        time.sleep(1)

    return news_list

# ---------------- STREAMLIT UI ----------------
st.set_page_config(page_title="Disaster News Tracker", page_icon="🌍")
st.title("🌍 Disaster News Tracker")
st.subheader("Latest Disaster Updates from ReliefWeb")

selected_disaster = st.selectbox(
    "🌪 Filter by Disaster Type",
    ["All", "Earthquake", "Flood", "Cyclone", "Storm",
     "Wildfire", "Drought", "Landslide", "Tsunami", "Volcano", "Heatwave"]
)

search_text = st.text_input("🔍 Search news by keyword")
n = st.number_input("How many news?", 1, 50, 10)

disaster_icons = {
    "earthquake": "🟤", "flood": "🔵", "cyclone": "🟠", "storm": "🟣",
    "wildfire": "🔴", "drought": "🟡", "landslide": "🟢",
    "tsunami": "🌊", "volcano": "🌋", "heatwave": "🔥"
}

filtered_updates = []

if st.button("Fetch Disaster News", key="fetch_news"):
    with st.spinner("Fetching news..."):
        updates = get_disaster_updates(n)

    # 🔹 FILTER + SENTIMENT ANALYSIS
    for news in updates:
        title_lower = news["title"].lower()

        if selected_disaster != "All" and selected_disaster.lower() not in title_lower:
            continue
        if search_text and search_text.lower() not in title_lower:
            continue

        # 🔹 SENTIMENT LOGIC
        analysis = TextBlob(news["title"])
        polarity = analysis.sentiment.polarity

        if polarity > 0:
            news["sentiment"] = "Positive 😊"
        elif polarity < 0:
            news["sentiment"] = "Negative 😟"
        else:
            news["sentiment"] = "Neutral 😐"

        filtered_updates.append(news)

    if not filtered_updates:
        st.warning("No news found.")
    else:
        # Save CSV
        with open("disaster_news.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["No", "Title", "Link", "Sentiment"])
            for i, news in enumerate(filtered_updates, 1):
                writer.writerow([i, news["title"], news["link"], news["sentiment"]])

        # Save to MySQL
        save_to_mysql(filtered_updates)
        st.success("Saved to CSV and MySQL")

        # -------- DISPLAY DISASTER CARDS --------
        st.subheader("🚨 Disaster Cards")
        for i in range(0, len(filtered_updates), 3):
            cols = st.columns(3)
            for j, news in enumerate(filtered_updates[i:i+3]):
                title_lower = news["title"].lower()
                icon = "⚠️"

                for d, e in disaster_icons.items():
                    if d in title_lower:
                        icon = e
                        break

                with cols[j]:
                    st.markdown(f"### {icon} {news['title'][:50]}...")
                    st.markdown(f"[Read More]({news['link']})")
                    st.markdown(f"**Sentiment:** {news['sentiment']}")

        # -------- ANALYTICS --------
        disaster_count = Counter()
        sentiment_count = Counter()

        for news in filtered_updates:
            for d in disaster_icons:
                if d in news["title"].lower():
                    disaster_count[d.capitalize()] += 1

            sentiment_count[news["sentiment"].split()[0]] += 1

        # 🔹 DISASTER CHART
        if disaster_count:
            labels = list(disaster_count.keys())
            values = list(disaster_count.values())

            colors = ["#8B4513","#1E90FF","#FF8C00","#800080",
                      "#FF4500","#FFD700","#228B22",
                      "#00CED1","#DC143C","#FF1493"]

            fig, ax = plt.subplots()
            ax.bar(labels, values, color=colors[:len(labels)])
            ax.set_title("Disaster Distribution")
            ax.set_ylabel("Number of News")
            plt.xticks(rotation=45)
            st.pyplot(fig)

        # 🔹 COLORFUL SENTIMENT CHART
        if sentiment_count:
            s_labels = list(sentiment_count.keys())
            s_values = list(sentiment_count.values())

            sentiment_colors = {
                "Positive": "#2ECC71",   # Green
                "Negative": "#E74C3C",   # Red
                "Neutral": "#F1C40F"     # Yellow
            }

            bar_colors = [sentiment_colors.get(label, "#3498DB") for label in s_labels]

            fig2, ax2 = plt.subplots()
            ax2.bar(s_labels, s_values, color=bar_colors)
            ax2.set_title("News Sentiment Distribution")
            ax2.set_ylabel("Number of News")
            ax2.set_xlabel("Sentiment")

            for i, v in enumerate(s_values):
                ax2.text(i, v + 0.1, str(v), ha='center', fontsize=10)

            st.pyplot(fig2)

st.markdown("**Created By:** Priyanka Sharma and Mausumi Haldar")
st.markdown("**Copyright:** AIPA (2025), NSTI(W) Kolkata")

