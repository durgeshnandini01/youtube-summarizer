import streamlit as st
from youtube_transcript_api import YouTubeTranscriptApi
from transformers import pipeline
import re

# ---------- FUNCTIONS ----------

def get_video_id(url):
    """Extract video ID from YouTube URL"""
    match = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11}).*", url)
    return match.group(1) if match else None

def get_transcript(video_id):
    transcript = YouTubeTranscriptApi.get_transcript(video_id)
    text = " ".join([i["text"] for i in transcript])
    return text

def summarize_text(text):
    summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
    
    max_chunk = 1000
    chunks = [text[i:i+max_chunk] for i in range(0, len(text), max_chunk)]
    
    summary = ""
    for chunk in chunks:
        result = summarizer(chunk, max_length=150, min_length=50, do_sample=False)
        summary += result[0]['summary_text'] + " "
        
    return summary

# ---------- STREAMLIT UI ----------

st.set_page_config(page_title="YouTube Summarizer", layout="centered")
st.title("📺 YouTube Video Summarizer")
st.write("Paste a YouTube video link to get a quick summary.")

youtube_url = st.text_input("Enter YouTube Video URL")

if st.button("Summarize"):
    if youtube_url:
        video_id = get_video_id(youtube_url)
        
        if video_id:
            try:
                with st.spinner("Fetching transcript..."):
                    transcript_text = get_transcript(video_id)
                
                with st.spinner("Summarizing..."):
                    summary = summarize_text(transcript_text)
                
                st.subheader("📝 Summary")
                st.success(summary)
            
            except Exception as e:
                st.error("Transcript not available for this video.")
        else:
            st.error("Invalid YouTube URL")
    else:
        st.warning("Please enter a YouTube URL")
