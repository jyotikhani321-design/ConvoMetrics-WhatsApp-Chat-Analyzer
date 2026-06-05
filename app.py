import streamlit as st
import preprocessor, helper

# Set page config for a premium wide layout
st.set_page_config(page_title="WhatsApp Chat Analyzer", layout="wide", page_icon="💬")

# Inject premium minimal CSS styles
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .metric-card {
        background-color: #ffffff;
        border-radius: 10px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        border: 1px solid #e9ecef;
        text-align: center;
    }
    .welcome-card {
        background-color: #ffffff;
        border-radius: 12px;
        padding: 30px;
        box-shadow: 0 4px 8px rgba(0,0,0,0.04);
        border: 1px solid #e9ecef;
        margin-bottom: 25px;
    }
    .section-title {
        color: #2b2d42;
        font-weight: 700;
        margin-top: 10px;
    }
    .text-muted {
        color: #6c757d;
    }
    </style>
""", unsafe_allow_html=True)

# Sidebar Setup
st.sidebar.image("https://img.icons8.com/color/144/whatsapp.png", width=70)
st.sidebar.title("WhatsApp Chat Analyzer")
st.sidebar.markdown("Upload your exported WhatsApp chat text file below to begin.")

uploaded_file = st.sidebar.file_uploader("Choose a chat file (.txt)", type=["txt"])

if uploaded_file is not None:
    # Save file and data in Session State
    bytes_data = uploaded_file.getvalue()
    data = bytes_data.decode("utf-8")
    
    # Store raw data and process it only once
    if 'file_name' not in st.session_state or st.session_state['file_name'] != uploaded_file.name:
        st.session_state['df'] = preprocessor.preprocess(data)
        st.session_state['file_name'] = uploaded_file.name
        
        # Fetch unique users
        user_list = st.session_state['df']['user'].unique().tolist()
        if 'group_notification' in user_list:
            user_list.remove('group_notification')
        user_list.sort()
        user_list.insert(0, "Overall")
        st.session_state['user_list'] = user_list

    # Ensure user list is available
    user_list = st.session_state.get('user_list', ["Overall"])

    st.sidebar.markdown("---")
    
    # Setup global selectors in the sidebar
    selected_user = st.sidebar.selectbox(
        "Show analysis with respect to:", 
        user_list,
        index=0
    )
    st.session_state['selected_user'] = selected_user
    
    num_topics = st.sidebar.slider(
        "Number of Conversation Themes", 
        min_value=2, 
        max_value=8, 
        value=4
    )
    st.session_state['num_topics'] = num_topics

# Main Dashboard Content
if 'df' not in st.session_state:
    # Render Welcome Page when no file is uploaded
    st.markdown("<div class='welcome-card'>", unsafe_allow_html=True)
    st.markdown("<h1 style='color: #25d366; margin-top:0px;'>💬 WhatsApp Chat Analyzer</h1>", unsafe_allow_html=True)
    st.markdown("### Welcome to your interactive chat statistics and AI insights dashboard!")
    st.markdown("""
    Visualize conversation activity, timeline patterns, message frequencies, emotional emoji usage, sentiment indicators, and topic categories.
    
    #### 🚀 How to get started:
    1. Open WhatsApp on your mobile device.
    2. Go to the chat or group you wish to analyze.
    3. Tap the settings menu (three dots or chat title) and select **More** > **Export Chat**.
    4. Select **Without Media** to export a clean text file (`_chat.txt` or `WhatsApp Chat with ... .txt`).
    5. Upload that exported `.txt` file using the file uploader in the **left sidebar**.
    6. Navigate using the **sidebar pages** to explore different analysis charts!
    """)
    st.markdown("</div>", unsafe_allow_html=True)
else:
    # Render Overview page when file is uploaded
    df = st.session_state['df']
    selected_user = st.session_state.get('selected_user', 'Overall')
    
    st.markdown("<div class='welcome-card'>", unsafe_allow_html=True)
    st.success(f"Successfully loaded chat file: **{st.session_state['file_name']}**")
    st.markdown(f"### Current Scope: Analysis wrt **{selected_user}**")
    st.markdown("👈 Navigate using the sidebar menu pages to explore detailed charts, timelines, wordclouds, and AI insights!")
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Fetch overview stats
    num_messages, words, num_media_messages, num_links = helper.fetch_stats(selected_user, df)
    
    st.markdown("<h2 class='section-title'>Executive Summary Statistics</h2>", unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class='metric-card'>
            <p class='text-muted' style='margin-bottom: 5px; font-weight: bold;'>Total Messages</p>
            <h1 style='color: #25d366; margin: 0;'>{num_messages:,}</h1>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown(f"""
        <div class='metric-card'>
            <p class='text-muted' style='margin-bottom: 5px; font-weight: bold;'>Total Words</p>
            <h1 style='color: #4e79a7; margin: 0;'>{words:,}</h1>
        </div>
        """, unsafe_allow_html=True)
        
    with col3:
        st.markdown(f"""
        <div class='metric-card'>
            <p class='text-muted' style='margin-bottom: 5px; font-weight: bold;'>Media Shared</p>
            <h1 style='color: #f28e2b; margin: 0;'>{num_media_messages:,}</h1>
        </div>
        """, unsafe_allow_html=True)
        
    with col4:
        st.markdown(f"""
        <div class='metric-card'>
            <p class='text-muted' style='margin-bottom: 5px; font-weight: bold;'>Links Shared</p>
            <h1 style='color: #e15759; margin: 0;'>{num_links:,}</h1>
        </div>
        """, unsafe_allow_html=True)
