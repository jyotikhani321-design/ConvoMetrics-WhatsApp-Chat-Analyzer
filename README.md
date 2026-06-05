# 💬 WhatsApp Chat Analyzer

A modern, interactive dashboard built with **Streamlit** to visualize and analyze your WhatsApp chat exports. From message frequencies to advanced AI-powered sentiment analysis and theme modeling, this tool provides deep insights into your messaging habits.

---

## ✨ Features
* **📊 Executive Dashboard:** Total messages, word counts, media shares, and URL links.
* **📈 Exploratory Data Analysis (EDA):** Active hours heatmap, weekly and monthly timelines, and participant activity rankings.
* **💬 Word & Emoji Insights:** Word clouds, top terms finder, and emotion categorizer based on emojis.
* **🧠 Advanced AI Insights:** 
  * **Sentiment Tracking:** Average positivity/negativity compound metrics over monthly and daily timelines.
  * **Response Speed Analysis:** Measures reply speed (in minutes) between chat participants.
  * **Thematic Topic Modeling (LDA):** Automatically groups messages into conversation categories (e.g., Food, Study, Travel).

---

## 🚀 Getting Started

### 1. Installation
Clone the repository and install the dependencies:
```bash
pip install -r requirements.txt
```

### 2. Running the Application
You can start the app in any of the following ways:

#### A. Direct Run (PyCharm / IDE)
Run the script directly in your Python environment:
```bash
python run.py
```
*(In PyCharm, open `run.py` and click the green **Play** button).*

#### B. Direct Run (Terminal / Command Prompt)
Run using the python module command:
```bash
python -m streamlit run app.py
```

#### C. Shortcut (Windows Only)
Double-click the **`run_app.bat`** script in the project folder.

---

## 📂 Testing with Demo Data
For quick testing and demonstrations without exporting your personal data, you can upload the included mock chat log:
👉 **`sample_chat.txt`** (located in the root folder of this project).

This file contains 60 mock messages spanning several months, featuring conversation themes like food, outings, studies, and emotional sentiments to test all features of the application.
