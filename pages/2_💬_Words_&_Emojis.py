import streamlit as st
import helper
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="Words & Emojis | WhatsApp Chat Analyzer", layout="wide", page_icon="💬")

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

    st.title("💬 Words & Emoji Profiling")
    st.markdown(f"Displaying text characteristics and emotional emoji analysis for: **{selected_user}**")
    st.write("---")

    col_wc, col_words = st.columns(2)
    
    with col_wc:
        st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
        st.markdown("<h3 class='section-title'>Wordcloud</h3>", unsafe_allow_html=True)
        st.markdown("<p class='chart-description'>A visual representation of the most frequently used words in the conversation. Larger words indicate higher frequencies.</p>", unsafe_allow_html=True)
        try:
            df_wc = helper.create_wordcloud(selected_user, df)
            fig, ax = plt.subplots(figsize=(7, 7))
            ax.imshow(df_wc, interpolation='bilinear')
            ax.axis("off")
            st.pyplot(fig)
        except Exception:
            st.info("Not enough text data to generate wordcloud.")
        st.markdown("</div>", unsafe_allow_html=True)

    with col_words:
        st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
        st.markdown("<h3 class='section-title'>Most Common Words</h3>", unsafe_allow_html=True)
        st.markdown("<p class='chart-description'>A horizontal bar chart listing the top 20 most frequently occurring words in the chat, excluding common stop words.</p>", unsafe_allow_html=True)
        most_common_df = helper.most_common_words(selected_user, df)
        if not most_common_df.empty:
            fig, ax = plt.subplots(figsize=(7, 7))
            sns.barplot(x=most_common_df[1], y=most_common_df[0], ax=ax, palette="viridis")
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            st.pyplot(fig)
        else:
            st.info("No common words analysis possible.")
        st.markdown("</div>", unsafe_allow_html=True)

    st.write("---")

    col_em1, col_em2 = st.columns(2)

    with col_em1:
        st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
        st.markdown("<h3 class='section-title'>Raw Emoji Distribution</h3>", unsafe_allow_html=True)
        st.markdown("<p class='chart-description'>A breakdown of the most popular emojis shared in the conversation.</p>", unsafe_allow_html=True)
        emoji_df = helper.emoji_helper(selected_user, df)
        if not emoji_df.empty:
            col_sub1, col_sub2 = st.columns([1, 1])
            with col_sub1:
                st.dataframe(emoji_df.rename(columns={0: 'Emoji', 1: 'Count'}), use_container_width=True)
            with col_sub2:
                fig, ax = plt.subplots(figsize=(6, 6))
                ax.pie(emoji_df[1].head(), labels=emoji_df[0].head(), autopct="%0.1f%%", colors=sns.color_palette("pastel"))
                st.pyplot(fig)
        else:
            st.info("No emojis found.")
        st.markdown("</div>", unsafe_allow_html=True)

    with col_em2:
        st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
        st.markdown("<h3 class='section-title'>Emoji Emotional Profile</h3>", unsafe_allow_html=True)
        st.markdown("<p class='chart-description'>Aggregates emojis into emotional categories (e.g. Joy, Sadness, Anger, Love) to construct an emotional fingerprint.</p>", unsafe_allow_html=True)
        emotion_df, detailed_emojis = helper.emoji_emotion_analysis(selected_user, df)
        if not emotion_df.empty:
            col_sub1, col_sub2 = st.columns([1, 1])
            with col_sub1:
                st.dataframe(emotion_df, use_container_width=True)
            with col_sub2:
                fig, ax = plt.subplots(figsize=(6, 6))
                colors = sns.color_palette("pastel")[:len(emotion_df)]
                ax.pie(emotion_df['Count'], labels=emotion_df['Category'], autopct="%0.1f%%", colors=colors, startangle=140)
                ax.axis('equal')
                st.pyplot(fig)
        else:
            st.info("No emoji emotional profile available.")
        st.markdown("</div>", unsafe_allow_html=True)
