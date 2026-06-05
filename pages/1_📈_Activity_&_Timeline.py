import streamlit as st
import helper
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="Activity & Timelines | WhatsApp Chat Analyzer", layout="wide", page_icon="📈")

# Style configuration matching homepage
st.markdown("""
    <style>
    .chart-card {
        background-color: #ffffff;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 8px rgba(0,0,0,0.04);
        border: 1px solid #e9ecef;
        margin-bottom: 25px;
    }
    .section-title {
        color: #2b2d42;
        font-weight: 700;
        margin-top: 10px;
    }
    .chart-description {
        color: #6c757d;
        font-size: 14px;
        margin-bottom: 15px;
    }
    </style>
""", unsafe_allow_html=True)

# Global plot styles
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams['figure.facecolor'] = 'none'
plt.rcParams['axes.facecolor'] = 'none'
plt.rcParams['text.color'] = '#2b2d42'
plt.rcParams['axes.labelcolor'] = '#2b2d42'
plt.rcParams['xtick.color'] = '#6c757d'
plt.rcParams['ytick.color'] = '#6c757d'

if 'df' not in st.session_state:
    st.warning("⚠️ Please upload a WhatsApp chat text file on the homepage first!")
else:
    df = st.session_state['df']
    selected_user = st.session_state.get('selected_user', 'Overall')

    st.title("📈 Exploratory Data Analysis (EDA)")
    st.markdown(f"Showing activity timelines and frequency patterns for: **{selected_user}**")
    st.write("---")

    col_time1, col_time2 = st.columns(2)
    
    with col_time1:
        st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
        st.markdown("<h3 class='section-title'>Monthly Timeline</h3>", unsafe_allow_html=True)
        st.markdown("<p class='chart-description'>Tracks the overall message volume month-by-month to show how the chat's activity has evolved over the years.</p>", unsafe_allow_html=True)
        timeline = helper.monthly_timeline(selected_user, df)
        if not timeline.empty:
            timeline_chart = timeline.copy()
            # Convert to pandas datetime for chronological sorting and clean timeline display in Streamlit
            timeline_chart['date_parsed'] = pd.to_datetime(
                timeline_chart['year'].astype(str) + '-' + timeline_chart['month_num'].astype(str) + '-01'
            )
            st.line_chart(
                data=timeline_chart,
                x='date_parsed',
                y='message',
                color='#4e79a7'
            )
        else:
            st.info("Not enough data to display monthly timeline.")
        st.markdown("</div>", unsafe_allow_html=True)

    with col_time2:
        st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
        st.markdown("<h3 class='section-title'>Daily Timeline</h3>", unsafe_allow_html=True)
        st.markdown("<p class='chart-description'>Displays the day-to-day frequency of messages, helping identify specific days with peak conversation activity.</p>", unsafe_allow_html=True)
        daily_timeline = helper.daily_timeline(selected_user, df)
        if not daily_timeline.empty:
            daily_timeline_chart = daily_timeline.copy()
            daily_timeline_chart['only_date'] = pd.to_datetime(daily_timeline_chart['only_date'])
            st.line_chart(
                data=daily_timeline_chart,
                x='only_date',
                y='message',
                color='#76b7b2'
            )
        else:
            st.info("Not enough data to display daily timeline.")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<h2 class='section-title'>Activity Maps</h2>", unsafe_allow_html=True)
    col_act1, col_act2 = st.columns(2)

    with col_act1:
        st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
        st.markdown("<h3 class='section-title'>Most Active Day</h3>", unsafe_allow_html=True)
        st.markdown("<p class='chart-description'>Highlights which days of the week receive the highest volume of messages.</p>", unsafe_allow_html=True)
        busy_day = helper.week_activity_map(selected_user, df)
        if not busy_day.empty:
            fig, ax = plt.subplots(figsize=(8, 4.5))
            sns.barplot(x=busy_day.index, y=busy_day.values, ax=ax, palette="Blues_r")
            plt.xticks(rotation=45)
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            st.pyplot(fig)
        else:
            st.info("No weekly activity data.")
        st.markdown("</div>", unsafe_allow_html=True)

    with col_act2:
        st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
        st.markdown("<h3 class='section-title'>Most Active Month</h3>", unsafe_allow_html=True)
        st.markdown("<p class='chart-description'>Highlights which months of the year have historically been the busiest.</p>", unsafe_allow_html=True)
        busy_month = helper.month_activity_map(selected_user, df)
        if not busy_month.empty:
            fig, ax = plt.subplots(figsize=(8, 4.5))
            sns.barplot(x=busy_month.index, y=busy_month.values, ax=ax, palette="Oranges_r")
            plt.xticks(rotation=45)
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            st.pyplot(fig)
        else:
            st.info("No monthly activity data.")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
    st.markdown("<h3 class='section-title'>Weekly Activity Heatmap</h3>", unsafe_allow_html=True)
    st.markdown("<p class='chart-description'>A heatmap showing the most active hours of the day across different days of the week. Darker cells represent peak chat times.</p>", unsafe_allow_html=True)
    user_heatmap = helper.activity_heatmap(selected_user, df)
    if not user_heatmap.empty:
        fig, ax = plt.subplots(figsize=(12, 5))
        sns.heatmap(user_heatmap, cmap="YlGnBu", cbar=True, ax=ax)
        st.pyplot(fig)
    else:
        st.info("No heatmap data available.")
    st.markdown("</div>", unsafe_allow_html=True)

    # Busiest Users (Only shown for Overall analysis)
    if selected_user == 'Overall':
        st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
        st.markdown("<h3 class='section-title'>Most Active Group Members</h3>", unsafe_allow_html=True)
        st.markdown("<p class='chart-description'>Identifies the group's most active participants and their percentage contribution to the total chat volume.</p>", unsafe_allow_html=True)
        x, new_df = helper.most_busy_users(df)
        
        col_u1, col_u2 = st.columns([3, 2])
        with col_u1:
            fig, ax = plt.subplots(figsize=(8, 4.5))
            sns.barplot(x=x.index, y=x.values, ax=ax, palette="rocket")
            plt.xticks(rotation=45)
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            st.pyplot(fig)
        with col_u2:
            st.dataframe(new_df, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
