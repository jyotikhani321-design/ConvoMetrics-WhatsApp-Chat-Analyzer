from urlextract import URLExtract
from wordcloud import WordCloud
import pandas as pd
from collections import Counter
import emoji

extract = URLExtract()

def fetch_stats(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    # fetch the number of messages
    num_messages = df.shape[0]

    # fetch the total number of words
    words = []
    for message in df['message']:
        words.extend(message.split())

    # fetch number of media messages
    num_media_messages = df[df['message'] == '<Media omitted>\n'].shape[0]

    # fetch number of links shared
    links = []
    for message in df['message']:
        links.extend(extract.find_urls(message))

    return num_messages,len(words),num_media_messages,len(links)

def most_busy_users(df):
    x = df['user'].value_counts().head()
    df = round((df['user'].value_counts() / df.shape[0]) * 100, 2).reset_index().rename(
        columns={'index': 'name', 'user': 'percent'})
    return x,df

def create_wordcloud(selected_user,df):

    f = open('stop_hinglish.txt', 'r')
    stop_words = f.read()

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    temp = df[df['user'] != 'group_notification']
    temp = temp[temp['message'] != '<Media omitted>\n']

    def remove_stop_words(message):
        y = []
        for word in message.lower().split():
            if word not in stop_words:
                y.append(word)
        return " ".join(y)

    wc = WordCloud(width=500,height=500,min_font_size=10,background_color='white')
    temp['message'] = temp['message'].apply(remove_stop_words)
    df_wc = wc.generate(temp['message'].str.cat(sep=" "))
    return df_wc

def most_common_words(selected_user,df):

    f = open('stop_hinglish.txt','r')
    stop_words = f.read()

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    temp = df[df['user'] != 'group_notification']
    temp = temp[temp['message'] != '<Media omitted>\n']

    words = []

    for message in temp['message']:
        for word in message.lower().split():
            if word not in stop_words:
                words.append(word)

    most_common_df = pd.DataFrame(Counter(words).most_common(20))
    return most_common_df

def emoji_helper(selected_user,df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    emojis = []
    for message in df['message']:
        for c in message:
            is_emoji = False
            if hasattr(emoji, 'is_emoji'):
                is_emoji = emoji.is_emoji(c)
            elif hasattr(emoji, 'UNICODE_EMOJI'):
                is_emoji = c in emoji.UNICODE_EMOJI.get('en', {})
            if is_emoji:
                emojis.append(c)

    emoji_df = pd.DataFrame(Counter(emojis).most_common(len(Counter(emojis))))

    return emoji_df

def monthly_timeline(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    timeline = df.groupby(['year', 'month_num', 'month']).count()['message'].reset_index()

    time = []
    for i in range(timeline.shape[0]):
        time.append(timeline['month'][i] + "-" + str(timeline['year'][i]))

    timeline['time'] = time

    return timeline

def daily_timeline(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    daily_timeline = df.groupby('only_date').count()['message'].reset_index()

    return daily_timeline

def week_activity_map(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    return df['day_name'].value_counts()

def month_activity_map(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    return df['month'].value_counts()

def activity_heatmap(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    user_heatmap = df.pivot_table(index='day_name', columns='period', values='message', aggfunc='count').fillna(0)

    return user_heatmap

def sentiment_analyzer(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
    
    # Filter out group notifications and empty/omitted messages
    df_filtered = df[(df['user'] != 'group_notification') & (df['message'] != '<Media omitted>\n')].copy()
    
    if df_filtered.empty:
        return pd.DataFrame(), 0, 0, 0
        
    import nltk
    try:
        from nltk.sentiment.vader import SentimentIntensityAnalyzer
    except ImportError:
        return pd.DataFrame(), 0, 0, 0
        
    try:
        nltk.data.find('sentiment/vader_lexicon')
    except LookupError:
        nltk.download('vader_lexicon', quiet=True)
        
    sia = SentimentIntensityAnalyzer()
    
    # Calculate scores
    df_filtered['pos'] = df_filtered['message'].apply(lambda x: sia.polarity_scores(x)['pos'])
    df_filtered['neg'] = df_filtered['message'].apply(lambda x: sia.polarity_scores(x)['neg'])
    df_filtered['neu'] = df_filtered['message'].apply(lambda x: sia.polarity_scores(x)['neu'])
    df_filtered['compound'] = df_filtered['message'].apply(lambda x: sia.polarity_scores(x)['compound'])
    
    # Classify sentiment
    def classify_sentiment(score):
        if score >= 0.05:
            return 'Positive'
        elif score <= -0.05:
            return 'Negative'
        else:
            return 'Neutral'
            
    df_filtered['sentiment_type'] = df_filtered['compound'].apply(classify_sentiment)
    
    sentiment_counts = df_filtered['sentiment_type'].value_counts()
    total = len(df_filtered)
    
    pos_pct = round((sentiment_counts.get('Positive', 0) / total) * 100, 2)
    neg_pct = round((sentiment_counts.get('Negative', 0) / total) * 100, 2)
    neu_pct = round((sentiment_counts.get('Neutral', 0) / total) * 100, 2)
    
    return df_filtered, pos_pct, neg_pct, neu_pct

def sentiment_timeline(selected_user, df):
    df_sent, _, _, _ = sentiment_analyzer(selected_user, df)
    if df_sent.empty:
        return pd.DataFrame()
        
    timeline = df_sent.groupby(['year', 'month_num', 'month'])['compound'].mean().reset_index()
    
    time = []
    for i in range(timeline.shape[0]):
        time.append(timeline['month'][i] + "-" + str(timeline['year'][i]))
        
    timeline['time'] = time
    return timeline

def sentiment_daily_timeline(selected_user, df):
    df_sent, _, _, _ = sentiment_analyzer(selected_user, df)
    if df_sent.empty:
        return pd.DataFrame()
        
    daily_timeline = df_sent.groupby('only_date')['compound'].mean().reset_index()
    return daily_timeline

def calculate_response_times(df):
    df_filtered = df[df['user'] != 'group_notification'].sort_values('date').copy()
    if df_filtered.shape[0] < 2:
        return pd.DataFrame(), pd.DataFrame()
        
    # Shift to find reply pairs
    df_filtered['prev_user'] = df_filtered['user'].shift(1)
    df_filtered['prev_date'] = df_filtered['date'].shift(1)
    
    df_reply = df_filtered[
        (df_filtered['prev_user'].notna()) & 
        (df_filtered['prev_user'] != df_filtered['user'])
    ].copy()
    
    if df_reply.empty:
        return pd.DataFrame(), pd.DataFrame()
        
    df_reply['response_time_min'] = (df_reply['date'] - df_reply['prev_date']).dt.total_seconds() / 60.0
    
    # Filter out response times > 24 hours (1440 minutes)
    df_reply = df_reply[df_reply['response_time_min'] <= 1440.0]
    
    if df_reply.empty:
        return pd.DataFrame(), pd.DataFrame()
        
    avg_response = df_reply.groupby(['user', 'prev_user'])['response_time_min'].agg(['mean', 'count']).reset_index()
    avg_response.rename(columns={'user': 'Replier', 'prev_user': 'Recipient', 'mean': 'Avg Response Time (min)', 'count': 'Reply Count'}, inplace=True)
    
    # Create pivot matrix
    try:
        matrix = avg_response.pivot(index='Replier', columns='Recipient', values='Avg Response Time (min)').fillna(0)
    except Exception:
        matrix = pd.DataFrame()
        
    return avg_response, matrix

def perform_topic_modeling(selected_user, df, num_topics=4):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
        
    temp = df[df['user'] != 'group_notification']
    temp = temp[temp['message'] != '<Media omitted>\n']
    
    # Read stopwords from stop_hinglish.txt
    try:
        with open('stop_hinglish.txt', 'r') as f:
            stop_words = set(f.read().split())
    except Exception:
        stop_words = set()
        
    english_stops = {"i", "me", "my", "myself", "we", "our", "ours", "ourselves", "you", "your", "yours", 
                     "yourself", "yourselves", "he", "him", "his", "himself", "she", "her", "hers", "herself", 
                     "it", "its", "itself", "they", "them", "their", "theirs", "themselves", "what", "which", 
                     "who", "whom", "this", "that", "these", "those", "am", "is", "are", "was", "were", "be", 
                     "been", "being", "have", "has", "had", "having", "do", "does", "did", "doing", "a", "an", 
                     "the", "and", "but", "if", "or", "because", "as", "until", "while", "of", "at", "by", 
                     "for", "with", "about", "against", "between", "into", "through", "during", "before", 
                     "after", "above", "below", "to", "from", "up", "down", "in", "out", "on", "off", "over", 
                     "under", "again", "further", "then", "once", "here", "there", "when", "where", "why", 
                     "how", "all", "any", "both", "each", "few", "more", "most", "other", "some", "such", 
                     "no", "nor", "not", "only", "own", "same", "so", "than", "too", "very", "s", "t", "can", 
                     "will", "just", "don", "should", "now"}
    stop_words = stop_words.union(english_stops)
    
    def clean_message(msg):
        import re
        words = re.findall(r'\b[a-zA-Z]{3,}\b', msg.lower())
        return [w for w in words if w not in stop_words]
        
    cleaned_messages = temp['message'].apply(clean_message).tolist()
    cleaned_messages = [m for m in cleaned_messages if len(m) > 0]
    
    if len(cleaned_messages) < 5:
        return None
        
    categories = {
        'Food / Dining 🍕': {'food', 'pizza', 'eat', 'dinner', 'lunch', 'restaurant', 'cafe', 'biryani', 'chicken', 'cook', 'cooking', 'burger', 'maggi', 'tea', 'coffee', 'chai', 'roti', 'hotel', 'kitchen'},
        'Movies / Media / Songs 🍿': {'movie', 'movies', 'film', 'song', 'songs', 'video', 'videos', 'watch', 'watching', 'netflix', 'youtube', 'series', 'show', 'music', 'theater', 'cinema', 'spotify'},
        'Study / Exams / College 📚': {'study', 'studying', 'exam', 'exams', 'class', 'classes', 'lecture', 'notes', 'college', 'school', 'assignment', 'test', 'tests', 'book', 'books', 'read', 'learn', 'syllabus', 'subject'},
        'Work / Office / Career 💼': {'work', 'office', 'job', 'meeting', 'project', 'boss', 'client', 'resume', 'salary', 'interview', 'mail', 'company', 'tasks', 'task', 'urgent', 'manager', 'code', 'coding', 'internship', 'placement'},
        'Sports / Gaming 🎮': {'game', 'games', 'play', 'cricket', 'football', 'match', 'win', 'score', 'run', 'gaming', 'pubg', 'freefire', 'chess', 'sports', 'team', 'player', 'tournament'},
        'Travel / Outing 🚗': {'travel', 'trip', 'plan', 'go', 'out', 'weekend', 'ride', 'bike', 'car', 'station', 'flight', 'hotel', 'ticket', 'explore', 'vacation', 'journey'}
    }
    
    try:
        import gensim
        from gensim import corpora
        
        dictionary = corpora.Dictionary(cleaned_messages)
        corpus = [dictionary.doc2bow(text) for text in cleaned_messages]
        
        lda_model = gensim.models.LdaModel(
            corpus=corpus, 
            id2word=dictionary, 
            num_topics=num_topics, 
            random_state=42, 
            passes=5
        )
        
        topics_info = []
        for idx, topic in lda_model.print_topics(-1, num_words=10):
            import re
            words = re.findall(r'"([^"]*)"', topic)
            
            best_cat = 'General / Casual Chat 💬'
            max_overlap = 0
            for cat, keywords in categories.items():
                overlap = len(set(words).intersection(keywords))
                if overlap > max_overlap:
                    max_overlap = overlap
                    best_cat = cat
                    
            topics_info.append({
                'topic_num': idx,
                'words': words,
                'category': best_cat
            })
            
        doc_topics = []
        for bow in corpus:
            topic_probs = lda_model.get_document_topics(bow)
            dominant_topic = max(topic_probs, key=lambda x: x[1])[0]
            doc_topics.append(dominant_topic)
            
    except Exception as e:
        # Fallback to scikit-learn
        from sklearn.feature_extraction.text import CountVectorizer
        from sklearn.decomposition import LatentDirichletAllocation
        import numpy as np
        
        docs = [" ".join(m) for m in cleaned_messages]
        
        vectorizer = CountVectorizer(max_df=0.95, min_df=2)
        try:
            dtm = vectorizer.fit_transform(docs)
        except Exception:
            vectorizer = CountVectorizer(max_df=0.95, min_df=1)
            dtm = vectorizer.fit_transform(docs)
            
        lda = LatentDirichletAllocation(n_components=num_topics, random_state=42)
        lda.fit(dtm)
        
        feature_names = vectorizer.get_feature_names_out()
        topics_info = []
        for topic_idx, topic in enumerate(lda.components_):
            top_words_idx = topic.argsort()[:-10 - 1:-1]
            words = [feature_names[i] for i in top_words_idx]
            
            best_cat = 'General / Casual Chat 💬'
            max_overlap = 0
            for cat, keywords in categories.items():
                overlap = len(set(words).intersection(keywords))
                if overlap > max_overlap:
                    max_overlap = overlap
                    best_cat = cat
                    
            topics_info.append({
                'topic_num': topic_idx,
                'words': words,
                'category': best_cat
            })
            
        doc_topic_probs = lda.transform(dtm)
        doc_topics = np.argmax(doc_topic_probs, axis=1).tolist()
        
    from collections import Counter
    topic_distribution = Counter(doc_topics)
    total_docs = len(doc_topics)
    
    for topic in topics_info:
        t_num = topic['topic_num']
        topic['count'] = topic_distribution.get(t_num, 0)
        topic['percentage'] = round((topic['count'] / total_docs) * 100, 2)
        
    return topics_info

def emoji_emotion_analysis(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
        
    emotion_mapping = {
        'Happy / Joy 😃': ['😀', '😃', '😄', '😁', '😆', '😅', '😂', '🤣', '😊', '😇', '🙂', '🙃', '😉', '😌', '😋', '😎', '😸', '😹', '😺', '😸', '🤗'],
        'Sad / Depressed 😢': ['😢', '😭', '😞', '😔', '😟', '😕', '🙁', '☹️', '🥺', '😭', '😥', '😰', '😿'],
        'Angry / Frustrated 😠': ['😠', '😡', '🤬', '😤', '😒', '😑', '😐', '🙄', '😣', '😫', '😩', '😾', '👿', '👿'],
        'Love / Affection ❤️': ['❤️', '💖', '💝', '💕', '💞', '💓', '💗', '💘', '😘', '😍', '🥰', '😽', '😻', '💋', '😗', '😙', '😚', '🧡', '💛', '💚', '💙', '💜', '🖤', '🤍', '🤎'],
        'Surprised / Shocked 😲': ['😮', '😲', '😳', '😱', '😰', '😨', '🙀', '🤯', '😮‍💨', 'ℹ️', '❔', '❓', '❗', '💥'],
        'Excited / Celebrating 🎉': ['🎉', '🎊', '🥳', '🤩', '🙌', '👏', '💪', '🚀', '🔥', '✨', '🎈', '🍾', '🍻', '🍺'],
        'Funny / Playful 😜': ['😜', '🤪', '😝', '😛', '🤡', '👻', '👽', '💀', '💩', '🐒']
    }
    
    emoji_to_emotion = {}
    for emotion, emojis in emotion_mapping.items():
        for e in emojis:
            emoji_to_emotion[e] = emotion
            
    emojis_list = []
    for message in df['message']:
        for c in message:
            is_emoji = False
            if hasattr(emoji, 'is_emoji'):
                is_emoji = emoji.is_emoji(c)
            elif hasattr(emoji, 'UNICODE_EMOJI'):
                is_emoji = c in emoji.UNICODE_EMOJI.get('en', {})
            
            if is_emoji:
                emojis_list.append(c)
                
    if not emojis_list:
        return pd.DataFrame(), pd.DataFrame()
        
    emoji_counts = Counter(emojis_list)
    
    category_counts = Counter()
    category_emojis = {cat: Counter() for cat in emotion_mapping.keys()}
    category_emojis['Other / Neutral 💬'] = Counter()
    
    for em, count in emoji_counts.items():
        cat = emoji_to_emotion.get(em, 'Other / Neutral 💬')
        category_counts[cat] += count
        category_emojis[cat][em] += count
        
    category_df = pd.DataFrame(category_counts.most_common(), columns=['Category', 'Count'])
    category_df['Percentage'] = round((category_df['Count'] / sum(category_counts.values())) * 100, 2)
    
    top_emojis_data = []
    for cat, em_counts in category_emojis.items():
        if em_counts:
            top_three = ", ".join([f"{em} ({count})" for em, count in em_counts.most_common(3)])
            top_emojis_data.append({'Category': cat, 'Top Emojis': top_three})
            
    top_emojis_df = pd.DataFrame(top_emojis_data)
    final_df = pd.merge(category_df, top_emojis_df, on='Category', how='left')
    
    detailed_counts = pd.DataFrame(emoji_counts.most_common(), columns=['Emoji', 'Count'])
    detailed_counts['Category'] = detailed_counts['Emoji'].apply(lambda x: emoji_to_emotion.get(x, 'Other / Neutral 💬'))
    
    return final_df, detailed_counts


