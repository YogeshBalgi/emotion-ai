import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import time
import random
from PIL import Image, ImageDraw, ImageFont
import io
from collections import Counter
import re

# ------------------------------
# Page config
# ------------------------------
st.set_page_config(
    page_title="Emotion AI",
    page_icon="🎭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------
# Emotion mappings
# ------------------------------
emotion_emojis = {
    "joy": "😊",
    "sadness": "😔",
    "anger": "😠",
    "fear": "😨",
    "love": "❤️",
    "surprise": "😲",
}
emotion_colors = {
    "joy": "#F7DC6F",
    "sadness": "#5DADE2",
    "anger": "#EC7063",
    "fear": "#A569BD",
    "love": "#F5B7B1",
    "surprise": "#F8C471",
}

# ------------------------------
# Custom CSS – with emotion animations
# ------------------------------
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(145deg, #f6f9fc 0%, #edf2f9 100%);
    }
    .main-title {
        font-size: 3.8rem;
        font-weight: 800;
        background: linear-gradient(135deg, #1e2b4f, #3a4f7a);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.2rem;
        font-family: 'Inter', sans-serif;
        animation: slideDown 0.6s ease;
    }
    .sub-title {
        text-align: center;
        color: #5b6f8c;
        font-size: 1.2rem;
        font-weight: 300;
        margin-bottom: 2rem;
        animation: fadeIn 0.8s ease;
    }
    @keyframes slideDown {
        from { opacity: 0; transform: translateY(-30px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    .stButton button {
        background: linear-gradient(145deg, #1e2b4f, #2f4172);
        color: white;
        border: none;
        border-radius: 40px;
        padding: 0.6rem 2rem;
        font-weight: 500;
        font-size: 1.1rem;
        transition: 0.2s;
        box-shadow: 0 10px 20px -5px rgba(30,43,79,0.3);
    }
    .stButton button:hover {
        transform: scale(1.02);
        box-shadow: 0 15px 25px -5px rgba(30,43,79,0.4);
    }
    .stTextArea textarea {
        background: white;
        border-radius: 25px;
        border: 2px solid #d9e0eb;
        padding: 1rem;
        font-size: 1rem;
        transition: 0.2s;
    }
    .stTextArea textarea:focus {
        border-color: #1e2b4f;
        box-shadow: 0 0 0 3px rgba(30,43,79,0.1);
    }
    .footer {
        text-align: center;
        color: #8a9bb5;
        font-size: 0.9rem;
        margin-top: 3rem;
        padding: 1rem;
    }
    /* Card styling */
    div[data-testid="stVerticalBlock"] > div[data-testid="element-container"] {
        width: 100%;
    }
    /* Emotion-based animations for dominant card */
    @keyframes float {
        0% { transform: translateY(0px); }
        50% { transform: translateY(-8px); }
        100% { transform: translateY(0px); }
    }
    @keyframes shake {
        0% { transform: translate(1px, 1px) rotate(0deg); }
        10% { transform: translate(-1px, -2px) rotate(-1deg); }
        20% { transform: translate(-3px, 0px) rotate(1deg); }
        30% { transform: translate(3px, 2px) rotate(0deg); }
        40% { transform: translate(1px, -1px) rotate(1deg); }
        50% { transform: translate(-1px, 2px) rotate(-1deg); }
        60% { transform: translate(-3px, 1px) rotate(0deg); }
        70% { transform: translate(3px, 1px) rotate(-1deg); }
        80% { transform: translate(-1px, -1px) rotate(1deg); }
        90% { transform: translate(1px, 2px) rotate(0deg); }
        100% { transform: translate(1px, -2px) rotate(-1deg); }
    }
    @keyframes heartbeat {
        0% { transform: scale(1); }
        25% { transform: scale(1.1); }
        35% { transform: scale(1.2); }
        45% { transform: scale(1.1); }
        55% { transform: scale(1); }
        100% { transform: scale(1); }
    }
    @keyframes fadePulse {
        0% { opacity: 1; }
        50% { opacity: 0.6; }
        100% { opacity: 1; }
    }
    .emotion-joy .dominant-emoji {
        animation: float 2s infinite ease-in-out;
    }
    .emotion-sadness .dominant-emoji {
        animation: fadePulse 3s infinite;
    }
    .emotion-anger .dominant-emoji {
        animation: shake 0.5s infinite;
    }
    .emotion-fear .dominant-emoji {
        animation: shake 0.2s infinite;
    }
    .emotion-love .dominant-emoji {
        animation: heartbeat 1.5s infinite;
    }
    .emotion-surprise .dominant-emoji {
        animation: float 0.5s 3;
    }
</style>
""", unsafe_allow_html=True)

# ------------------------------
# Title
# ------------------------------
st.markdown('<div class="main-title">🎭 Emotion AI</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Decode the emotional fingerprint of your words</div>', unsafe_allow_html=True)

# ------------------------------
# Load model (cached) – fallback included
# ------------------------------
class SimpleEmotionClassifier:
    def __call__(self, text):
        text_lower = text.lower()
        scores = {e: 0.1 for e in emotion_emojis}
        # Keyword matching (simplified)
        joy_words = ['happy','joy','great','excellent','amazing','wonderful','fantastic','thrilled','best','awesome','good','glad']
        sadness_words = ['sad','empty','alone','cry','tears','depressed','unhappy','miserable','grief','sorrow','pain','sorry']
        anger_words = ['angry','hate','furious','mad','rage','annoyed','irritated','boil','blood','injustice','wrong']
        fear_words = ['afraid','scared','terrified','fear','worried','anxious','panic','terror','dark','strange']
        love_words = ['love','heart','adore','cherish','affection','romance','beloved','darling']
        surprise_words = ['surprise','wow','shock','unexpected','whoa','unbelievable','sudden','never','saw']
        for word in joy_words:
            if word in text_lower: scores['joy'] += 0.3
        for word in sadness_words:
            if word in text_lower: scores['sadness'] += 0.3
        for word in anger_words:
            if word in text_lower: scores['anger'] += 0.3
        for word in fear_words:
            if word in text_lower: scores['fear'] += 0.3
        for word in love_words:
            if word in text_lower: scores['love'] += 0.3
        for word in surprise_words:
            if word in text_lower: scores['surprise'] += 0.3
        total = sum(scores.values())
        if total > 0:
            scores = {k: v/total for k, v in scores.items()}
        return [[{'label': k, 'score': v} for k, v in scores.items()]]

@st.cache_resource(show_spinner="🧠 Loading emotion AI...")
def load_emotion_pipeline():
    try:
        from transformers import pipeline
        return pipeline("text-classification", model="bhadresh-savani/distilbert-base-uncased-emotion", return_all_scores=True)
    except:
        st.warning("⚠️ Using fallback emotion classifier. For better accuracy, install: `pip install transformers torch`")
        return SimpleEmotionClassifier()

classifier = load_emotion_pipeline()

# ------------------------------
# Sidebar: History & Quotes
# ------------------------------
with st.sidebar:
    st.markdown("## 📈 Emotion History")
    if "history" not in st.session_state:
        st.session_state.history = []
    if st.button("🧹 Clear history"):
        st.session_state.history = []
        st.rerun()

    if st.session_state.history:
        hist_df = pd.DataFrame(st.session_state.history)
        fig_hist = px.line(
            hist_df, x="time", y="score", color="emotion",
            color_discrete_map=emotion_colors,
            title="Your emotional journey",
            markers=True
        )
        fig_hist.update_layout(height=250, margin=dict(l=0,r=0,t=30,b=0), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_hist, use_container_width=True)
    else:
        st.info("No analyses yet. Go to the main panel and try some text!")

    st.markdown("---")
    st.markdown("## 💡 Inspirational Quote")
    if "quote" in st.session_state:
        st.info(f"✨ {st.session_state.quote}")
    else:
        st.info("✨ Analyze some text to see a personalized quote.")

# ------------------------------
# Sample texts
# ------------------------------
sample_texts = [
    "Absolutely thrilled with the news! Best day ever!",
    "This injustice makes my blood boil.",
    "I feel so empty and alone right now.",
    "A strange noise in the dark... I'm terrified.",
    "My heart is overflowing with love for you.",
    "Whoa! I never saw that coming!",
]

# ------------------------------
# Session state
# ------------------------------
if "analyzed_text" not in st.session_state:
    st.session_state.analyzed_text = ""
if "input_text" not in st.session_state:
    st.session_state.input_text = ""

def set_sample_text():
    st.session_state.input_text = st.session_state.sample_selector

st.selectbox(
    "📋 Try a sample:",
    [""] + sample_texts,
    index=0,
    format_func=lambda x: "Choose a sample..." if x == "" else x[:40] + "...",
    key="sample_selector",
    on_change=set_sample_text,
)

col1, col2 = st.columns([3, 1])
with col1:
    st.text_area(
        "✏️ Enter your text:",
        height=120,
        placeholder="Type or paste anything...",
        key="input_text",
    )
with col2:
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🔮 Analyze", use_container_width=True):
        st.session_state.analyzed_text = st.session_state.input_text

# ------------------------------
# Quotes
# ------------------------------
quotes = {
    "joy": [
        "Happiness is not something ready-made. It comes from your own actions.",
        "The sun himself is weak when he first rises, and gathers strength and courage as the day gets on.",
        "Joy is the simplest form of gratitude."
    ],
    "sadness": [
        "Tears are words that need to be written.",
        "The pain you feel today is the strength you feel tomorrow.",
        "Every storm runs out of rain."
    ],
    "anger": [
        "For every minute you remain angry, you give up sixty seconds of peace of mind.",
        "Anger is an acid that can do more harm to the vessel in which it is stored than to anything on which it is poured.",
        "Speak when you are angry and you will make the best speech you will ever regret."
    ],
    "fear": [
        "Fear is the path to the dark side. Fear leads to anger, anger leads to hate, hate leads to suffering.",
        "Courage is not the absence of fear, but rather the judgment that something else is more important than fear.",
        "Do the thing you fear most and the death of fear is certain."
    ],
    "love": [
        "The best thing to hold onto in life is each other.",
        "Love is not about how much you say 'I love you', but how much you prove that it's true.",
        "Where there is love there is life."
    ],
    "surprise": [
        "Life is full of surprises and serendipity. Being open to unexpected turns in the road is important.",
        "The only thing that makes life possible is permanent, intolerable uncertainty: not knowing what comes next.",
        "Surprise is the greatest gift which life can grant us."
    ]
}

# ------------------------------
# Analysis and results
# ------------------------------
if st.session_state.analyzed_text:
    text = st.session_state.analyzed_text

    with st.spinner("🧪 Analyzing emotional spectrum..."):
        time.sleep(0.5)
        predictions = classifier(text)

    df = pd.DataFrame(predictions[0] if isinstance(predictions, list) and len(predictions) > 0 and isinstance(predictions[0], list) else predictions)
    df["label"] = df["label"].str.capitalize()
    df["emotion"] = df["label"].str.lower()
    df["emoji"] = df["emotion"].map(emotion_emojis)
    df["color"] = df["emotion"].map(emotion_colors)

    df_sorted = df.sort_values("score", ascending=False).reset_index(drop=True)
    dominant = df_sorted.iloc[0]

    # Add to history
    st.session_state.history.append({
        "time": time.strftime("%H:%M:%S"),
        "emotion": dominant["emotion"],
        "score": dominant["score"],
    })
    if len(st.session_state.history) > 10:
        st.session_state.history.pop(0)

    st.session_state.quote = random.choice(quotes[dominant["emotion"]])

    st.markdown("---")

    # ----- Section 1: Dominant Emotion -----
    st.markdown("## 🎯 Dominant Emotion")
    col_dom, col_gauge = st.columns([1, 1])

    with col_dom:
        st.markdown(f"""
        <div class="emotion-{dominant['emotion']}" style="
            background: white;
            border-radius: 30px;
            padding: 1.5rem;
            box-shadow: 0 15px 30px -10px rgba(0,20,40,0.15);
            border: 1px solid rgba(200,210,230,0.3);
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            min-height: 350px;
            height: 100%;
        ">
            <div class="dominant-emoji" style="font-size:6rem; text-align:center;">{emotion_emojis[dominant['emotion']]}</div>
            <h2 style="text-align:center; margin:0.5rem 0; color: #1e2b4f; font-size: 2rem;">{dominant['label']}</h2>
            <p style="text-align:center; font-size:3rem; color:{dominant['color']}; margin:0; font-weight: 700;">{dominant['score']:.0%}</p>
        </div>
        """, unsafe_allow_html=True)

    with col_gauge:
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=dominant["score"] * 100,
            number={'suffix': "%", 'font': {'size': 40, 'color': '#1e2b4f'}},
            title={'text': f"{dominant['label']} Confidence", 'font': {'size': 18, 'color': '#1e2b4f'}},
            gauge={
                'axis': {'range': [0, 100], 'tickcolor': '#1e2b4f', 'tickwidth': 1},
                'bar': {'color': dominant["color"], 'thickness': 0.75},
                'bgcolor': 'white',
                'borderwidth': 2,
                'bordercolor': '#e0e0e0',
                'steps': [
                    {'range': [0, 33], 'color': "#f8f9fa"},
                    {'range': [33, 66], 'color': "#f1f3f4"},
                    {'range': [66, 100], 'color': "#e8eaed"}
                ],
                'threshold': {
                    'line': {'color': dominant["color"], 'width': 4},
                    'thickness': 0.75,
                    'value': dominant["score"] * 100
                }
            }
        ))
        fig_gauge.update_layout(
            height=350,
            margin=dict(l=30,r=30,t=50,b=30),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#1e2b4f"),
            autosize=True
        )
        pad_left, content, pad_right = st.columns([0.05, 0.9, 0.05])
        with content:
            card_container = st.container(border=True)
            with card_container:
                st.markdown("""
                <style>
                div[data-testid="stVerticalBlockBorderWrapper"] {
                    background-color: white !important;
                    border-radius: 30px !important;
                    padding: 20px !important;
                }
                </style>
                """, unsafe_allow_html=True)
                st.plotly_chart(fig_gauge, use_container_width=True, config={'displayModeBar': False}, key="gauge_chart")

    # ----- Section 2: All Emotions -----
    st.markdown("## 📊 All Detected Emotions")
    emotion_cols = st.columns(len(df))
    for idx, row in df.iterrows():
        with emotion_cols[idx]:
            st.markdown(f"""
            <div style="
                background: white;
                border-radius: 20px;
                padding: 1rem;
                text-align: center;
                border: 2px solid {row['color']};
                margin-bottom: 1rem;
                box-shadow: 0 5px 15px -5px rgba(0,20,40,0.1);
            ">
                <div style="font-size: 2rem; margin-bottom: 0.5rem;">{row['emoji']}</div>
                <div style="font-weight: 600; color: #1e2b4f; font-size: 0.9rem;">{row['label']}</div>
                <div style="color: {row['color']}; font-weight: 700; font-size: 1.2rem;">{row['score']:.0%}</div>
            </div>
            """, unsafe_allow_html=True)

    # ----- Section 3: Keyword Insights -----
    st.markdown("## 🔑 Emotional Keywords")
    words = re.findall(r'\b\w+\b', text.lower())
    stop_words = {'the','and','or','but','in','on','at','to','for','of','with','by','is','are','was','were','be','been','have','has','had','do','does','did','will','would','could','should','may','might','must','shall','can','need','dare','ought','used','to','i','you','he','she','it','we','they','me','him','her','us','them','my','your','his','her','its','our','their','mine','yours','hers','ours','theirs','a','an','this','that','these','those','am','so','very','just','now','then','than','only','also','as','if','because','until','while','where','when','how','what','who','which','why','all','any','both','each','few','more','most','other','some','such','no','nor','not','same','than','too','right','now'}
    filtered_words = [w for w in words if w not in stop_words and len(w) > 2]
    common = Counter(filtered_words).most_common(8)

    if common:
        keyword_cols = st.columns(min(len(common), 4))
        max_count = max([c for _, c in common]) if common else 1
        for idx, (word, count) in enumerate(common):
            col_idx = idx % 4
            with keyword_cols[col_idx]:
                opacity = int(255 * (count / max_count))
                hex_opacity = format(opacity, '02x')
                st.markdown(f"""
                <div style="
                    background: white;
                    border-radius: 20px;
                    padding: 1rem;
                    text-align: center;
                    box-shadow: 0 5px 15px -5px rgba(0,20,40,0.1);
                    border: 1px solid rgba(200,210,230,0.3);
                    margin-bottom: 1rem;
                ">
                    <div style="font-size: 1.5rem; font-weight: 700; color: #1e2b4f; margin-bottom: 0.5rem;">{word}</div>
                    <div style="color: #5b6f8c; font-size: 0.9rem;">{count} occurrence{'s' if count > 1 else ''}</div>
                    <div style="
                        margin-top: 0.5rem;
                        height: 4px;
                        background: linear-gradient(90deg, {dominant['color']} 0%, {dominant['color']}{hex_opacity} 100%);
                        border-radius: 2px;
                    "></div>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("No significant words to analyze.")

    # ----- Section 4: Detailed Scores & Export -----
    with st.expander("📊 Detailed scores & export"):
        st.dataframe(df[["label", "score"]].style.format({"score": "{:.2%}"}), use_container_width=True, hide_index=True)

        # Enhanced shareable card
        if st.button("✨ Generate beautiful shareable card", help="Create an attractive image with your results"):
            # Create a more attractive card using PIL
            img_width, img_height = 800, 400
            img = Image.new('RGB', (img_width, img_height), color=(255,255,255))
            draw = ImageDraw.Draw(img)

            # Draw gradient background (simulated with rectangle overlay)
            for i in range(img_height):
                color = (245 + int(10 * i / img_height), 247 + int(8 * i / img_height), 250)
                draw.rectangle([(0, i), (img_width, i+1)], fill=color)

            # Rounded white card overlay
            card_x0, card_y0, card_x1, card_y1 = 30, 30, img_width-30, img_height-30
            draw.rounded_rectangle([card_x0, card_y0, card_x1, card_y1], radius=30, fill='white', outline=dominant['color'], width=4)

            # Draw dominant emoji (as text – system font may support emoji)
            try:
                font_emoji = ImageFont.truetype("seguiemj.ttf", 80)  # Windows emoji font
            except:
                font_emoji = ImageFont.load_default()
            try:
                font_title = ImageFont.truetype("arial.ttf", 40)
                font_text = ImageFont.truetype("arial.ttf", 24)
            except:
                font_title = ImageFont.load_default()
                font_text = ImageFont.load_default()

            # Emoji (may not display correctly if font missing)
            draw.text((card_x0+50, card_y0+50), emotion_emojis[dominant['emotion']], fill=dominant['color'], font=font_emoji)

            # Title
            draw.text((card_x0+180, card_y0+60), "Emotion AI Report", fill='#1e2b4f', font=font_title)

            # Dominant emotion
            draw.text((card_x0+50, card_y0+150), f"Dominant: {dominant['label']}", fill='#1e2b4f', font=font_text)
            draw.text((card_x0+50, card_y0+190), f"Confidence: {dominant['score']:.0%}", fill=dominant['color'], font=font_text)

            # Mini bar chart of top 3 emotions
            top3 = df_sorted.head(3)
            bar_x = card_x0 + 50
            bar_y = card_y0 + 250
            bar_width = 150
            bar_height = 20
            for i, (_, row) in enumerate(top3.iterrows()):
                draw.rectangle([bar_x, bar_y + i*30, bar_x + int(bar_width * row['score']), bar_y + i*30 + bar_height], fill=row['color'])
                draw.text((bar_x + bar_width + 10, bar_y + i*30), f"{row['label']} {row['score']:.0%}", fill='#1e2b4f', font=font_text)

            # Original text snippet
            draw.text((card_x0+50, card_y0+350), f"Text: {text[:50]}...", fill='#5b6f8c', font=font_text)

            buf = io.BytesIO()
            img.save(buf, format="PNG")
            byte_im = buf.getvalue()
            st.download_button("📥 Download card", data=byte_im, file_name="emotion_card.png", mime="image/png")

    # Celebration (balloons for joy/surprise, confetti for others?)
    if dominant["emotion"] in ["joy", "surprise"] and dominant["score"] > 0.8:
        st.balloons()
        st.success("🎉 Wow! Intense positive emotion detected!")
    elif dominant["emotion"] == "love" and dominant["score"] > 0.8:
        st.snow()  # snow as a gentle love effect
        st.success("❤️ So much love in your words!")
    elif dominant["emotion"] == "anger" and dominant["score"] > 0.8:
        st.error("🔥 Strong anger detected. Take a deep breath.")
    elif dominant["emotion"] == "fear" and dominant["score"] > 0.8:
        st.warning("😨 High fear detected. You're safe here.")
    elif dominant["emotion"] == "sadness" and dominant["score"] > 0.8:
        st.info("😔 Deep sadness. Sometimes it's okay to feel this way.")

    st.info("💡 Check the sidebar for your emotional journey history and personalized quote.")

else:
    st.markdown(
        "<div style='text-align: center; padding: 120px; color: #a0b0c0; font-size: 1.5rem;'>"
        "✨ Enter text above to reveal the emotion fingerprint</div>",
        unsafe_allow_html=True,
    )

st.markdown('<div class="footer">Powered by DistilBERT • Crafted with Streamlit • Emotion AI</div>', unsafe_allow_html=True)