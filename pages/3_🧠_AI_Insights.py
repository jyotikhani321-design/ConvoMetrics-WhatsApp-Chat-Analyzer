import streamlit as st
import helper
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="AI Insights | WhatsApp Chat Analyzer", layout="wide", page_icon="🧠")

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
    num_topics = st.session_state.get('num_topics', 4)

    st.title("🧠 Advanced AI Insights")
    st.markdown(f"Displaying sentiment tone, response timelines, and topic distributions for: **{selected_user}**")
    st.write("---")

    # 1. Sentiment Analysis Section
    st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
    st.markdown("<h3 class='section-title'>Sentiment Analysis (Tone Tracking)</h3>", unsafe_allow_html=True)
    st.markdown("<p class='chart-description'>Analyzes the tone of the messages using VADER sentiment analysis, plotting positivity vs negativity timelines and listing extreme sentiment examples.</p>", unsafe_allow_html=True)
    
    with st.expander("📖 How to interpret the Sentiment Scores?"):
        st.markdown("""
        The sentiment score (Compound Score) ranges from **-1.0** (highly negative) to **+1.0** (highly positive). Here is how to read the graphs:
        
        | Score Range | Sentiment Tone | Conversation Characteristics |
        | :--- | :--- | :--- |
        | **`+0.05` to `+1.0`** | 🟢 **Positive Zone** | Conversations filled with laughter (`😂`, `haha`), compliments, words of support, plans for celebrations (`🎉`, `🥳`), or gratitude. |
        | **`-0.05` to `+0.05`** | 🟡 **Neutral / Logistic Zone** | Transactional conversations (e.g., sharing links, work files, coordination like *"Where are you?"*, *"Call me"* or short answers like *"Ok"*, *"Sure"*). |
        | **`-1.0` to `-0.05`** | 🔴 **Negative Zone** | Conversations expressing frustration, anger, venting, sadness, worry, or arguing. |
        """)

    df_sent, pos_pct, neg_pct, neu_pct = helper.sentiment_analyzer(selected_user, df)
    if not df_sent.empty:
        col_s1, col_s2, col_s3 = st.columns(3)
        with col_s1:
            st.metric("Positivity Index", f"{pos_pct}%", help="Percentage of messages classified as positive.")
        with col_s2:
            st.metric("Neutrality Index", f"{neu_pct}%", help="Percentage of neutral messages.")
        with col_s3:
            st.metric("Negativity Index", f"{neg_pct}%", help="Percentage of messages classified as negative.")
        
        col_st1, col_st2 = st.columns(2)
        with col_st1:
            st.markdown("<h4 class='section-title'>Monthly Average Sentiment</h4>", unsafe_allow_html=True)
            sent_monthly = helper.sentiment_timeline(selected_user, df)
            if not sent_monthly.empty:
                sent_monthly_chart = sent_monthly.copy()
                sent_monthly_chart['date_parsed'] = pd.to_datetime(
                    sent_monthly_chart['year'].astype(str) + '-' + sent_monthly_chart['month_num'].astype(str) + '-01'
                )
                st.line_chart(
                    data=sent_monthly_chart,
                    x='date_parsed',
                    y='compound',
                    color='#59a14f'
                )
        with col_st2:
            st.markdown("<h4 class='section-title'>Daily Average Sentiment</h4>", unsafe_allow_html=True)
            sent_daily = helper.sentiment_daily_timeline(selected_user, df)
            if not sent_daily.empty:
                sent_daily_chart = sent_daily.copy()
                sent_daily_chart['only_date'] = pd.to_datetime(sent_daily_chart['only_date'])
                st.line_chart(
                    data=sent_daily_chart,
                    x='only_date',
                    y='compound',
                    color='#76b7b2'
                )

        # Extreme Sentiment Message Highlights
        st.markdown("<h4 class='section-title'>Extreme Sentiment Highlights</h4>", unsafe_allow_html=True)
        pos_msgs = df_sent.sort_values(by='compound', ascending=False).head(3)
        neg_msgs = df_sent.sort_values(by='compound', ascending=True).head(3)
        
        col_msg1, col_msg2 = st.columns(2)
        with col_msg1:
            st.markdown("##### 🌟 Most Positive Messages")
            for idx, row in pos_msgs.iterrows():
                st.info(f"**{row['user']}**: *\"{row['message'].strip()}\"* (Score: {row['compound']:.2f})")
        with col_msg2:
            st.markdown("##### 🌧️ Most Negative Messages")
            for idx, row in neg_msgs.iterrows():
                st.warning(f"**{row['user']}**: *\"{row['message'].strip()}\"* (Score: {row['compound']:.2f})")
    else:
        st.info("Not enough text data to perform sentiment analysis.")
    st.markdown("</div>", unsafe_allow_html=True)

    # 2. Response Time Analysis Section
    st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
    st.markdown("<h3 class='section-title'>Response Time Analysis</h3>", unsafe_allow_html=True)
    st.markdown("<p class='chart-description'>Calculates average response times (in minutes) between users. Filters out long inactive periods (> 24 hours) to measure direct conversational flow.</p>", unsafe_allow_html=True)
    
    avg_response, matrix = helper.calculate_response_times(df)
    if not avg_response.empty:
        if selected_user == 'Overall':
            if not matrix.empty and matrix.shape[0] > 0:
                fig, ax = plt.subplots(figsize=(10, 5))
                sns.heatmap(matrix, annot=True, fmt=".1f", cmap="YlGnBu", cbar_kws={'label': 'Minutes'})
                st.pyplot(fig)
                st.dataframe(avg_response, use_container_width=True)
            else:
                st.dataframe(avg_response, use_container_width=True)
        else:
            user_replies_to_others = avg_response[avg_response['Replier'] == selected_user]
            others_reply_to_user = avg_response[avg_response['Recipient'] == selected_user]
            
            col_resp1, col_resp2 = st.columns(2)
            with col_resp1:
                st.markdown(f"##### How fast you reply to others")
                if not user_replies_to_others.empty:
                    fig, ax = plt.subplots(figsize=(8, 4.5))
                    sns.barplot(data=user_replies_to_others, x='Recipient', y='Avg Response Time (min)', palette="magma", ax=ax)
                    plt.xticks(rotation=45)
                    ax.set_ylabel("Minutes")
                    ax.spines['top'].set_visible(False)
                    ax.spines['right'].set_visible(False)
                    st.pyplot(fig)
                    st.dataframe(user_replies_to_others[['Recipient', 'Avg Response Time (min)', 'Reply Count']], use_container_width=True)
                else:
                    st.info("No reply data found for this user replying to others.")
                    
            with col_resp2:
                st.markdown(f"##### How fast others reply to you")
                if not others_reply_to_user.empty:
                    fig, ax = plt.subplots(figsize=(8, 4.5))
                    sns.barplot(data=others_reply_to_user, x='Replier', y='Avg Response Time (min)', palette="viridis", ax=ax)
                    plt.xticks(rotation=45)
                    ax.set_ylabel("Minutes")
                    ax.spines['top'].set_visible(False)
                    ax.spines['right'].set_visible(False)
                    st.pyplot(fig)
                    st.dataframe(others_reply_to_user[['Replier', 'Avg Response Time (min)', 'Reply Count']], use_container_width=True)
                else:
                    st.info("No reply data found for others replying to this user.")
    else:
        st.info("Not enough response pairs found to analyze reply speed.")
    st.markdown("</div>", unsafe_allow_html=True)

    # 3. Topic Modeling Section
    st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
    st.markdown("<h3 class='section-title'>Topic Modeling & Conversation Themes</h3>", unsafe_allow_html=True)
    st.markdown("<p class='chart-description'>Applies Latent Dirichlet Allocation (LDA) to automatically categorize chat content into thematic clusters, revealing what subjects are discussed most.</p>", unsafe_allow_html=True)
    
    topics_info = helper.perform_topic_modeling(selected_user, df, num_topics=num_topics)
    if topics_info:
        topic_df = pd.DataFrame(topics_info)
        
        col_t1, col_t2 = st.columns([1, 1.2])
        with col_t1:
            st.markdown("##### Theme Distribution")
            fig, ax = plt.subplots(figsize=(6, 6))
            colors = sns.color_palette("Set2", len(topic_df))
            ax.pie(topic_df['percentage'], labels=topic_df['category'], autopct="%0.1f%%", startangle=90, colors=colors)
            ax.axis('equal')
            st.pyplot(fig)
            
        with col_t2:
            st.markdown("##### Identified Themes & Key Words")
            for topic in topics_info:
                st.markdown(f"🔹 **Theme {topic['topic_num'] + 1}: {topic['category']}** ({topic['percentage']:.1f}%)")
                st.markdown(f"*Keywords:* `{', '.join(topic['words'][:6])}`")
                st.write("---")
        
        st.subheader("Detailed Theme Breakdown Table")
        st.dataframe(topic_df[['topic_num', 'category', 'percentage', 'words']], use_container_width=True)
    else:
        st.info("Not enough message volume to identify conversation topics.")
    st.markdown("</div>", unsafe_allow_html=True)
