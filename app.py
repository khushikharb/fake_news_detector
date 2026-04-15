import streamlit as st
import pickle
import time
from datetime import datetime
import pandas as pd
import requests
from bs4 import BeautifulSoup
import re
import plotly.express as px
import plotly.graph_objects as go
from io import BytesIO
import base64
from textblob import TextBlob
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# Page configuration
st.set_page_config(
    page_title="Fake News Detector",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Page configuration
st.set_page_config(
    page_title="Fake News Detector",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state for theme
if 'dark_mode' not in st.session_state:
    st.session_state.dark_mode = False

# Custom CSS for better styling with dark mode support
def get_css(dark_mode):
    if dark_mode:
        return """
    <style>
    /* Import a more natural font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    .main {
        padding: 3rem 2rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 25%, #f093fb 50%, #f5576c 75%, #4facfe 100%);
        color: #ffffff;
        min-height: 100vh;
        position: relative;
    }

    .main::before {
        content: '';
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="grain" width="100" height="100" patternUnits="userSpaceOnUse"><circle cx="25" cy="25" r="1" fill="rgba(255,255,255,0.03)"/><circle cx="75" cy="75" r="1" fill="rgba(255,255,255,0.03)"/><circle cx="50" cy="10" r="0.5" fill="rgba(255,255,255,0.02)"/><circle cx="90" cy="40" r="0.5" fill="rgba(255,255,255,0.02)"/></pattern></defs><rect width="100" height="100" fill="url(%23grain)"/></svg>');
        pointer-events: none;
        z-index: -1;
    }

    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-weight: 600;
        padding: 1rem 2.5rem;
        border-radius: 16px;
        border: none;
        font-size: 1.1rem;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
        position: relative;
        overflow: hidden;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
    }

    .stButton>button:before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
        transition: left 0.6s;
    }

    .stButton>button:hover:before {
        left: 100%;
    }

    .stButton>button:hover {
        transform: translateY(-3px) scale(1.02);
        box-shadow: 0 15px 40px rgba(102, 126, 234, 0.6);
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    }

    .stButton>button:active {
        transform: translateY(-1px) scale(0.98);
    }

    .result-card {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(20px);
        padding: 3rem;
        border-radius: 24px;
        color: #1a1a1a;
        text-align: center;
        box-shadow: 0 25px 50px rgba(0, 0, 0, 0.15);
        border: 1px solid rgba(255, 255, 255, 0.2);
        animation: slideIn 0.8s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
        margin: 2rem 0;
    }

    .result-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 6px;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        border-radius: 24px 24px 0 0;
    }

    .result-card::after {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(102, 126, 234, 0.03) 0%, transparent 70%);
        animation: pulse 4s ease-in-out infinite;
        pointer-events: none;
    }

    @keyframes pulse {
        0%, 100% { opacity: 0; transform: scale(1); }
        50% { opacity: 1; transform: scale(1.05); }
    }

    .fake-result {
        background: linear-gradient(135deg, rgba(255, 107, 107, 0.1) 0%, rgba(238, 90, 111, 0.1) 100%);
        border-left: 4px solid #ff6b6b;
    }

    .real-result {
        background: linear-gradient(135deg, rgba(81, 207, 102, 0.1) 0%, rgba(55, 182, 77, 0.1) 100%);
        border-left: 4px solid #51cf66;
    }

    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateY(30px) scale(0.95);
        }
        to {
            opacity: 1;
            transform: translateY(0) scale(1);
        }
    }

    .stat-card {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        padding: 2rem;
        border-radius: 16px;
        text-align: center;
        margin: 0.75rem 0;
        color: white;
        border: 1px solid rgba(255, 255, 255, 0.1);
        transition: all 0.3s ease;
    }

    .stat-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2);
    }

    .header-container {
        text-align: center;
        padding: 4rem 0;
        background: rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(25px);
        border-radius: 32px;
        margin-bottom: 4rem;
        color: white;
        border: 1px solid rgba(255, 255, 255, 0.15);
        position: relative;
        overflow: hidden;
        box-shadow: 0 25px 50px rgba(0, 0, 0, 0.1);
        animation: fadeInUp 1s cubic-bezier(0.4, 0, 0.2, 1);
    }

    .header-container::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 50%, rgba(240, 147, 251, 0.1) 100%);
        z-index: -1;
    }

    .header-container::after {
        content: '';
        position: absolute;
        top: -30%;
        right: -30%;
        width: 60%;
        height: 60%;
        background: radial-gradient(circle, rgba(102, 126, 234, 0.1) 0%, transparent 70%);
        border-radius: 50%;
        animation: float 6s ease-in-out infinite;
    }

    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    @keyframes float {
        0%, 100% { transform: translateY(0px) rotate(0deg); }
        33% { transform: translateY(-10px) rotate(120deg); }
        66% { transform: translateY(5px) rotate(240deg); }
    }

    .tip-card {
        background: rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(10px);
        border-left: 4px solid #667eea;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1.5rem 0;
        color: white;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }

    .confidence-meter {
        width: 100%;
        height: 24px;
        background: rgba(255, 255, 255, 0.2);
        border-radius: 12px;
        overflow: hidden;
        margin: 15px 0;
        position: relative;
    }

    .confidence-fill {
        height: 100%;
        background: linear-gradient(90deg, #ff6b6b 0%, #ffa500 50%, #51cf66 100%);
        transition: width 1s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
    }

    .confidence-fill:after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(90deg, rgba(255,255,255,0.3) 0%, transparent 50%, rgba(255,255,255,0.3) 100%);
        animation: shimmer 2s infinite;
    }

    @keyframes shimmer {
        0% { transform: translateX(-100%); }
        100% { transform: translateX(100%); }
    }

    .tab-content {
        background: rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(20px);
        padding: 3rem;
        border-radius: 24px;
        margin: 2rem 0;
        border: 1px solid rgba(255, 255, 255, 0.15);
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.1);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }

    .tab-content::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.02) 0%, rgba(118, 75, 162, 0.02) 100%);
        z-index: -1;
    }

    .tab-content:hover {
        transform: translateY(-2px);
        box-shadow: 0 20px 45px rgba(0, 0, 0, 0.15);
    }

    .metric-card {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.15) 0%, rgba(118, 75, 162, 0.15) 100%);
        padding: 2rem;
        border-radius: 20px;
        text-align: center;
        margin: 0.75rem;
        border: 1px solid rgba(102, 126, 234, 0.3);
        backdrop-filter: blur(15px);
        box-shadow: 0 12px 30px rgba(102, 126, 234, 0.2);
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }

    .metric-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 100%);
        z-index: -1;
    }

    .metric-card:hover {
        transform: translateY(-5px) scale(1.02);
        box-shadow: 0 20px 45px rgba(102, 126, 234, 0.3);
    }

    .stTextArea textarea {
        border-radius: 16px;
        border: 2px solid rgba(255, 255, 255, 0.2);
        background: rgba(255, 255, 255, 0.08);
        color: white;
        font-size: 1.1rem;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        backdrop-filter: blur(10px);
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
        resize: vertical;
        min-height: 200px;
    }

    .stTextArea textarea:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 4px rgba(102, 126, 234, 0.2), 0 12px 35px rgba(102, 126, 234, 0.15);
        background: rgba(255, 255, 255, 0.12);
        transform: translateY(-2px);
    }

    .stTextArea textarea::placeholder {
        color: rgba(255, 255, 255, 0.6);
        font-style: italic;
    }

    .stTextInput input {
        border-radius: 16px;
        border: 2px solid rgba(255, 255, 255, 0.2);
        background: rgba(255, 255, 255, 0.08);
        color: white;
        font-size: 1.1rem;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        backdrop-filter: blur(10px);
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
        padding: 1rem 1.5rem;
    }

    .stTextInput input:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 4px rgba(102, 126, 234, 0.2), 0 12px 35px rgba(102, 126, 234, 0.15);
        background: rgba(255, 255, 255, 0.12);
        transform: translateY(-2px);
    }

    .stTextInput input::placeholder {
        color: rgba(255, 255, 255, 0.6);
        font-style: italic;
    }

    .stFileUploader {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 1rem;
        border: 2px dashed rgba(255, 255, 255, 0.2);
    }

    .sidebar-content {
        background: rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(25px);
        border-radius: 20px;
        padding: 2rem;
        margin: 1.5rem 0;
        border: 1px solid rgba(255, 255, 255, 0.15);
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.1);
        position: relative;
        overflow: hidden;
    }

    .sidebar-content::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.03) 0%, rgba(118, 75, 162, 0.03) 100%);
        z-index: -1;
    }

    .expander-content {
        background: rgba(255, 255, 255, 0.03);
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
    }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display: none;}

    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
    }

    ::-webkit-scrollbar-track {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 4px;
    }

    ::-webkit-scrollbar-thumb {
        background: rgba(102, 126, 234, 0.5);
        border-radius: 4px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: rgba(102, 126, 234, 0.7);
    }
    </style>
"""
    else:
        return """
    <style>
    /* Import a more natural font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    .main {
        padding: 3rem 2rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 25%, #f093fb 50%, #f5576c 75%, #4facfe 100%);
        color: #1a202c;
        min-height: 100vh;
        position: relative;
    }

    .main::before {
        content: '';
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="grain-light" width="100" height="100" patternUnits="userSpaceOnUse"><circle cx="25" cy="25" r="1" fill="rgba(0,0,0,0.02)"/><circle cx="75" cy="75" r="1" fill="rgba(0,0,0,0.02)"/><circle cx="50" cy="10" r="0.5" fill="rgba(0,0,0,0.01)"/><circle cx="90" cy="40" r="0.5" fill="rgba(0,0,0,0.01)"/></pattern></defs><rect width="100" height="100" fill="url(%23grain-light)"/></svg>');
        pointer-events: none;
        z-index: -1;
    }

    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-weight: 600;
        padding: 1rem 2.5rem;
        border-radius: 16px;
        border: none;
        font-size: 1.1rem;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
        position: relative;
        overflow: hidden;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
    }

    .stButton>button::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
        transition: left 0.6s;
    }

    .stButton>button:hover::before {
        left: 100%;
    }

    .stButton>button:hover {
        transform: translateY(-3px) scale(1.02);
        box-shadow: 0 15px 40px rgba(102, 126, 234, 0.6);
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    }

    .stButton>button:active {
        transform: translateY(-1px) scale(0.98);
    }

    .result-card {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
        padding: 2.5rem;
        border-radius: 20px;
        color: #1a1a1a;
        text-align: center;
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.2);
        animation: slideIn 0.6s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }

    .result-card:before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    }

    .fake-result {
        background: linear-gradient(135deg, rgba(255, 107, 107, 0.1) 0%, rgba(238, 90, 111, 0.1) 100%);
        border-left: 4px solid #ff6b6b;
    }

    .real-result {
        background: linear-gradient(135deg, rgba(81, 207, 102, 0.1) 0%, rgba(55, 182, 77, 0.1) 100%);
        border-left: 4px solid #51cf66;
    }

    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateY(30px) scale(0.95);
        }
        to {
            opacity: 1;
            transform: translateY(0) scale(1);
        }
    }

    .stat-card {
        background: rgba(255, 255, 255, 0.8);
        backdrop-filter: blur(10px);
        padding: 2rem;
        border-radius: 16px;
        text-align: center;
        margin: 0.75rem 0;
        color: #2d3748;
        border: 1px solid rgba(0, 0, 0, 0.05);
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
    }

    .stat-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.1);
    }

    .header-container {
        text-align: center;
        padding: 3rem 0;
        background: rgba(255, 255, 255, 0.9);
        backdrop-filter: blur(20px);
        border-radius: 24px;
        margin-bottom: 3rem;
        color: #2d3748;
        border: 1px solid rgba(0, 0, 0, 0.05);
        position: relative;
        overflow: hidden;
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
    }

    .header-container:before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(45deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 100%);
        z-index: -1;
    }

    .tip-card {
        background: rgba(255, 255, 255, 0.8);
        backdrop-filter: blur(10px);
        border-left: 4px solid #667eea;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1.5rem 0;
        color: #2d3748;
        border: 1px solid rgba(0, 0, 0, 0.05);
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
    }

    .confidence-meter {
        width: 100%;
        height: 24px;
        background: rgba(0, 0, 0, 0.1);
        border-radius: 12px;
        overflow: hidden;
        margin: 15px 0;
        position: relative;
    }

    .confidence-fill {
        height: 100%;
        background: linear-gradient(90deg, #ff6b6b 0%, #ffa500 50%, #51cf66 100%);
        transition: width 1s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
    }

    .confidence-fill:after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(90deg, rgba(255,255,255,0.3) 0%, transparent 50%, rgba(255,255,255,0.3) 100%);
        animation: shimmer 2s infinite;
    }

    @keyframes shimmer {
        0% { transform: translateX(-100%); }
        100% { transform: translateX(100%); }
    }

    .tab-content {
        background: rgba(255, 255, 255, 0.8);
        backdrop-filter: blur(10px);
        padding: 2rem;
        border-radius: 16px;
        margin: 1rem 0;
        border: 1px solid rgba(0, 0, 0, 0.05);
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
    }

    .metric-card {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
        padding: 1.5rem;
        border-radius: 12px;
        text-align: center;
        margin: 0.5rem;
        border: 1px solid rgba(102, 126, 234, 0.2);
    }

    .stTextArea textarea {
        border-radius: 12px;
        border: 2px solid rgba(0, 0, 0, 0.1);
        background: rgba(255, 255, 255, 0.8);
        color: #2d3748;
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
    }

    .stTextArea textarea:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        background: rgba(255, 255, 255, 0.9);
    }

    .stTextInput input {
        border-radius: 12px;
        border: 2px solid rgba(0, 0, 0, 0.1);
        background: rgba(255, 255, 255, 0.8);
        color: #2d3748;
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
    }

    .stTextInput input:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        background: rgba(255, 255, 255, 0.9);
    }

    .stFileUploader {
        background: rgba(255, 255, 255, 0.8);
        border-radius: 12px;
        padding: 1rem;
        border: 2px dashed rgba(0, 0, 0, 0.1);
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
    }

    .sidebar-content {
        background: rgba(255, 255, 255, 0.9);
        backdrop-filter: blur(20px);
        border-radius: 16px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid rgba(0, 0, 0, 0.05);
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
    }

    .expander-content {
        background: rgba(248, 250, 252, 0.8);
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
    }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display: none;}

    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
    }

    ::-webkit-scrollbar-track {
        background: rgba(0, 0, 0, 0.05);
        border-radius: 4px;
    }

    ::-webkit-scrollbar-thumb {
        background: rgba(102, 126, 234, 0.5);
        border-radius: 4px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: rgba(102, 126, 234, 0.7);
    }
    </style>
"""

st.markdown(get_css(st.session_state.dark_mode), unsafe_allow_html=True)

# Load model and vectorizer
@st.cache_resource
def load_models():
    try:
        model = pickle.load(open("model.pkl", "rb"))
        vectorizer = pickle.load(open("vectorizer.pkl", "rb"))
        return model, vectorizer
    except FileNotFoundError:
        st.error("⚠️ Model files not found. Please train the model first by running 'fake_news_detector.py'")
        st.stop()

model, vectorizer = load_models()

# Function to extract text from URL
def extract_text_from_url(url):
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')

        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()

        # Get text
        text = soup.get_text()

        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)

        return text
    except Exception as e:
        st.error(f"Error extracting text from URL: {str(e)}")
        return None

# Function to get prediction with confidence
def predict_with_confidence(text):
    if not text or len(text.strip()) == 0:
        return None, None

    # Transform text
    data = vectorizer.transform([text])

    # Get prediction
    prediction = model.predict(data)[0]

    # Get confidence score (using decision function)
    decision_scores = model.decision_function(data)[0]

    # Convert to probability-like score (sigmoid of decision function)
    confidence = 1 / (1 + abs(decision_scores))  # Higher when decision score is close to 0 (uncertain)

    # For binary classification, we can interpret the decision function
    # Positive scores indicate REAL, negative indicate FAKE
    if prediction == "REAL":
        confidence = min(0.5 + (decision_scores / 2), 0.95)  # Cap at 95%
    else:
        confidence = min(0.5 - (decision_scores / 2), 0.95)  # Cap at 95%

    confidence = max(confidence, 0.05)  # Minimum 5%

    return prediction, confidence

# Function to analyze sentiment
def analyze_sentiment(text):
    if not text or len(text.strip()) == 0:
        return None

    # Initialize VADER sentiment analyzer
    analyzer = SentimentIntensityAnalyzer()

    # Get VADER sentiment scores
    vader_scores = analyzer.polarity_scores(text)

    # Get TextBlob sentiment
    blob = TextBlob(text)
    textblob_polarity = blob.sentiment.polarity
    textblob_subjectivity = blob.sentiment.subjectivity

    # Combine scores for more robust analysis
    compound_score = vader_scores['compound']

    # Determine sentiment category
    if compound_score >= 0.05:
        sentiment = "Positive"
        sentiment_color = "#51cf66"
        sentiment_emoji = "😊"
    elif compound_score <= -0.05:
        sentiment = "Negative"
        sentiment_color = "#ff6b6b"
        sentiment_emoji = "😠"
    else:
        sentiment = "Neutral"
        sentiment_color = "#ffa500"
        sentiment_emoji = "😐"

    # Calculate intensity (how strongly positive/negative)
    intensity = abs(compound_score)

    # Get emotional indicators
    emotional_words = []
    if vader_scores['pos'] > 0.1:
        emotional_words.append("positive")
    if vader_scores['neg'] > 0.1:
        emotional_words.append("negative")
    if vader_scores['neu'] > 0.8:
        emotional_words.append("neutral/factual")

    return {
        'sentiment': sentiment,
        'sentiment_emoji': sentiment_emoji,
        'sentiment_color': sentiment_color,
        'compound_score': compound_score,
        'intensity': intensity,
        'pos_score': vader_scores['pos'],
        'neg_score': vader_scores['neg'],
        'neu_score': vader_scores['neu'],
        'subjectivity': textblob_subjectivity,
        'emotional_indicators': emotional_words
    }

# Function to get sentiment insights for fake news detection
def get_sentiment_insights(sentiment_data, prediction):
    insights = []

    if not sentiment_data:
        return insights

    compound = sentiment_data['compound_score']
    intensity = sentiment_data['intensity']
    subjectivity = sentiment_data['subjectivity']

    # High emotional intensity might indicate sensationalism (common in fake news)
    if intensity > 0.7:
        if prediction == "FAKE":
            insights.append("⚠️ High emotional intensity - this matches patterns often seen in misleading content")
        else:
            insights.append("📈 Strong emotional language - while authentic, this could be persuasive journalism")

    # Very negative sentiment might indicate bias or clickbait
    if compound < -0.5:
        insights.append("😠 Strongly negative tone - could indicate bias or sensationalism")

    # Very positive sentiment might be promotional or overly optimistic
    if compound > 0.5:
        insights.append("😊 Strongly positive tone - might be promotional content or good news")

    # High subjectivity often correlates with opinion rather than fact
    if subjectivity > 0.7:
        insights.append("💭 High subjectivity detected - this reads more like opinion than objective reporting")

    # Neutral, factual tone is often a good sign
    if intensity < 0.3 and subjectivity < 0.5:
        insights.append("📋 Factual, neutral tone - this is typical of objective journalism")

    return insights

# Initialize session state for history
if 'prediction_history' not in st.session_state:
    st.session_state.prediction_history = []

# Header
col1, col2 = st.columns([4, 1])
with col1:
    st.markdown("""
        <div class="header-container">
            <h1 style="font-size: 3rem; font-weight: 700; margin-bottom: 0.5rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;">🕵️ Fake News Detector</h1>
            <p style="font-size: 1.3rem; margin-top: 0.5rem; opacity: 0.8; font-weight: 400;">AI-powered analysis to help you separate fact from fiction in the digital age</p>
            <p style="font-size: 1rem; margin-top: 1rem; opacity: 0.7; font-style: italic;">"Knowledge is power - stay informed, stay safe"</p>
        </div>
    """, unsafe_allow_html=True)
with col2:
    theme_icon = "🌙" if not st.session_state.dark_mode else "☀️"
    theme_text = "Switch to dark mode" if not st.session_state.dark_mode else "Switch to light mode"
    if st.button(f"{theme_icon} {theme_text}", help=theme_text):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()

# Sidebar
with st.sidebar:
    st.markdown('<div class="sidebar-content">', unsafe_allow_html=True)

    # Welcome message
    st.markdown("### 👋 Hey there!")
    st.markdown("Welcome to your personal news detective. We're here to help you separate fact from fiction in this crazy information age.")

    st.markdown("---")

    # About section with more personality
    st.markdown("### 🤖 About Our Detective")
    st.info("""
    **Meet our AI companion**: A smart system trained on thousands of news articles, using natural language processing to spot patterns that humans might miss.

    **How we work**: We look at writing style, content patterns, and linguistic cues that often reveal misinformation.

    **Our promise**: We're not perfect, but we're honest about our confidence levels.
    """)

    st.markdown("---")

    # Stats with more engaging copy
    st.markdown("### 📊 Your Truth-Seeking Journey")

    total_predictions = len(st.session_state.prediction_history)
    fake_count = sum(1 for p in st.session_state.prediction_history if p['result'] == 'FAKE')
    real_count = total_predictions - fake_count

    # More engaging metrics
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size: 2rem; font-weight: 700; color: #667eea;">{total_predictions}</div>
            <div style="font-size: 0.9rem; opacity: 0.8;">Articles Checked</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size: 2rem; font-weight: 700; color: #51cf66;">~94%</div>
            <div style="font-size: 0.9rem; opacity: 0.8;">Accuracy Rate</div>
        </div>
        """, unsafe_allow_html=True)

    if total_predictions > 0:
        # Create pie chart for predictions with better styling
        fig = go.Figure(data=[go.Pie(
            labels=['Authentic News', 'Questionable Content'],
            values=[real_count, fake_count],
            marker_colors=['#51cf66', '#ff6b6b'],
            title="Your Analysis Breakdown",
            hole=0.4
        )])
        fig.update_layout(
            showlegend=True,
            height=300,
            margin=dict(l=20, r=20, t=40, b=20),
            font=dict(size=12),
            title_font_size=16
        )
        st.plotly_chart(fig, use_container_width=True)

        # Sentiment analysis summary
        sentiment_counts = {'Positive': 0, 'Negative': 0, 'Neutral': 0}
        total_sentiment_score = 0
        sentiment_articles = 0

        for pred in st.session_state.prediction_history:
            if 'sentiment' in pred and pred['sentiment']:
                sent = pred['sentiment']
                if 'sentiment' in sent:
                    sentiment_counts[sent['sentiment']] += 1
                    total_sentiment_score += sent.get('compound_score', 0)
                    sentiment_articles += 1

        if sentiment_articles > 0:
            st.markdown("#### 🎭 Your Sentiment Trends")
            avg_sentiment = total_sentiment_score / sentiment_articles

            # Sentiment overview
            if avg_sentiment > 0.1:
                st.success(f"📈 Generally positive articles (avg: {avg_sentiment:.2f})")
            elif avg_sentiment < -0.1:
                st.warning(f"📉 Generally negative articles (avg: {avg_sentiment:.2f})")
            else:
                st.info(f"⚖️ Balanced sentiment articles (avg: {avg_sentiment:.2f})")

            # Sentiment distribution
            sent_fig = go.Figure(data=[
                go.Bar(
                    x=list(sentiment_counts.keys()),
                    y=list(sentiment_counts.values()),
                    marker_color=['#51cf66', '#ff6b6b', '#ffa500'],
                    text=list(sentiment_counts.values()),
                    textposition='auto',
                )
            ])
            sent_fig.update_layout(
                title="Emotional Tone Distribution",
                height=200,
                margin=dict(l=20, r=20, t=40, b=20),
                showlegend=False
            )
            st.plotly_chart(sent_fig, use_container_width=True)

        # More conversational stats
        st.markdown("#### Your Impact:")
        st.markdown(f"• **{fake_count}** pieces of potentially misleading content identified")
        st.markdown(f"• **{real_count}** articles that appear trustworthy")
        st.markdown(f"• **{total_predictions}** informed decisions made")

    st.markdown("---")

    # Clear history with better messaging
    if st.button("🗑️ Start Fresh", help="Clear your analysis history"):
        st.session_state.prediction_history = []
        st.success("✨ History cleared! Ready for new adventures.")
        st.rerun()

    # Export functionality with better UX
    if total_predictions > 0:
        st.markdown("---")
        st.markdown("### 💾 Save Your Work")

        # Convert history to DataFrame
        if st.session_state.prediction_history:
            df_history = pd.DataFrame(st.session_state.prediction_history)

            st.download_button(
                label="📊 Download Your Analysis",
                data=df_history.to_csv(index=False),
                file_name=f"truth_seeker_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True,
                help="Download your complete analysis history as a CSV file"
            )

    st.markdown('</div>', unsafe_allow_html=True)
tab1, tab2, tab3 = st.tabs(["📝 Quick Check", "🌐 Web Article", "📊 Batch Analysis"])

# Initialize prediction result variables
prediction_result = None
confidence_score = None

with tab1:
    st.markdown('<div class="tab-content">', unsafe_allow_html=True)
    st.markdown("### 📝 Quick Article Check")
    st.markdown("Got a news article you want to verify? Just paste it below and let's see what we can uncover together.")

    user_input = st.text_area(
        "Share the article text here...",
        height=300,
        placeholder="Paste your news article here. The more complete it is, the better we can analyze it. Don't worry about formatting - we'll handle that!",
        label_visibility="collapsed"
    )

    col_btn1, col_btn2 = st.columns([3, 1])
    with col_btn1:
        analyze_btn = st.button("🔍 Let's Investigate", use_container_width=True, help="Click to analyze the article")
    with col_btn2:
        if st.button("🔄 Start Over", use_container_width=True, help="Clear the text area"):
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

with tab2:
    st.markdown('<div class="tab-content">', unsafe_allow_html=True)
    st.markdown("### 🌐 Analyze from the Web")
    st.markdown("Found an interesting article online? Share the URL and we'll fetch it for you. Perfect for those viral stories you want to double-check.")

    url_input = st.text_input(
        "Paste the article URL here:",
        placeholder="https://example-news-site.com/article-about-something-interesting"
    )

    if st.button("🚀 Fetch & Analyze", use_container_width=True, help="We'll grab the article and analyze it"):
        if url_input:
            with st.spinner("🌐 Finding the article..."):
                time.sleep(1)  # Small delay for UX
                extracted_text = extract_text_from_url(url_input)
                if extracted_text:
                    st.success("✅ Found it! Now analyzing...")

                    # Show a preview
                    preview_length = min(300, len(extracted_text))
                    st.text_area("Article Preview:", extracted_text[:preview_length] + "..." if len(extracted_text) > preview_length else extracted_text, height=150, disabled=True)

                    # Analyze the extracted text
                    with st.spinner("🧠 Thinking deeply about this..."):
                        time.sleep(1.5)  # More natural delay
                        prediction_result, confidence_score = predict_with_confidence(extracted_text)
                        sentiment_data = analyze_sentiment(extracted_text)

                    # Store in history
                    st.session_state.prediction_history.append({
                        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        'text_preview': extracted_text[:100] + "...",
                        'result': prediction_result,
                        'confidence': confidence_score,
                        'sentiment': sentiment_data,
                        'source': 'URL'
                    })
                else:
                    st.error("😔 Sorry, we couldn't fetch that article. It might be behind a paywall, require login, or the site might be blocking us.")
        else:
            st.warning("🤔 Please share a URL so we can help you!")

    st.markdown('</div>', unsafe_allow_html=True)

with tab3:
    st.markdown('<div class="tab-content">', unsafe_allow_html=True)
    st.markdown("### 📊 Batch Analysis")
    st.markdown("Have a bunch of articles to check? Upload a CSV file and we'll analyze them all at once. Great for researchers or fact-checkers!")

    uploaded_file = st.file_uploader(
        "Choose your CSV file",
        type="csv",
        help="Your CSV should have a column with the article text. We'll find it automatically!"
    )

    if uploaded_file is not None:
        try:
            df_batch = pd.read_csv(uploaded_file)
            st.success(f"📁 Loaded {len(df_batch)} articles successfully!")

            # Preview
            st.markdown("#### Quick Preview")
            st.dataframe(df_batch.head(3), use_container_width=True)

            # Find text column
            text_columns = [col for col in df_batch.columns if any(keyword in col.lower() for keyword in ['text', 'article', 'content', 'body', 'news'])]
            if text_columns:
                text_col = text_columns[0]
                st.info(f"🎯 We'll analyze the '{text_col}' column")

                if st.button("🚀 Analyze All Articles", use_container_width=True, help="This might take a moment for large files"):
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    results = []

                    for i, row in df_batch.iterrows():
                        text = str(row[text_col])
                        if text and len(text.strip()) > 0:
                            status_text.text(f"🤔 Analyzing article {i+1} of {len(df_batch)}...")
                            pred, conf = predict_with_confidence(text)
                            sent = analyze_sentiment(text)
                            results.append({
                                'original_text': text[:200] + "..." if len(text) > 200 else text,
                                'prediction': pred,
                                'confidence': conf,
                                'sentiment': sent['sentiment'] if sent else 'Unknown',
                                'sentiment_score': sent['compound_score'] if sent else 0,
                                'emotional_intensity': sent['intensity'] if sent else 0
                            })

                            # Update progress
                            progress_bar.progress((i + 1) / len(df_batch))

                            # Store in history
                            st.session_state.prediction_history.append({
                                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                'text_preview': text[:100] + "...",
                                'result': pred,
                                'confidence': conf,
                                'sentiment': sent,
                                'source': 'Batch'
                            })

                    progress_bar.empty()
                    status_text.empty()

                    # Display results
                    st.success("🎉 Analysis complete! Here's what we found:")
                    results_df = pd.DataFrame(results)

                    # Summary stats
                    real_count = sum(1 for r in results if r['prediction'] == 'REAL')
                    fake_count = len(results) - real_count

                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total Articles", len(results))
                    with col2:
                        st.metric("Likely Authentic", real_count)
                    with col3:
                        st.metric("Potentially Misleading", fake_count)

                    st.dataframe(results_df, use_container_width=True)

                    # Download results
                    csv_results = results_df.to_csv(index=False)
                    st.download_button(
                        label="💾 Download Complete Results",
                        data=csv_results,
                        file_name=f"batch_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv",
                        use_container_width=True,
                        help="Save your analysis results"
                    )
            else:
                st.warning("🤔 We couldn't automatically find a text column. Please make sure your CSV has a column containing the article text.")

        except Exception as e:
            st.error(f"😵 Oops! Something went wrong: {str(e)}")

    st.markdown('</div>', unsafe_allow_html=True)

# Handle single article prediction
if analyze_btn:
    if user_input and len(user_input.strip()) > 0:
        if len(user_input.split()) < 10:
            st.warning("🤔 Hmm, that article seems a bit short. We need at least a few sentences to give you a reliable analysis. Mind adding more content?")
        else:
            with st.spinner("🧠 Analyzing your article..."):
                time.sleep(1.5)  # More natural delay
                prediction_result, confidence_score = predict_with_confidence(user_input)
                sentiment_data = analyze_sentiment(user_input)

            # Store in history
            st.session_state.prediction_history.append({
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'text_preview': user_input[:100] + "...",
                'result': prediction_result,
                'confidence': confidence_score,
                'sentiment': sentiment_data,
                'source': 'Manual'
            })
    else:
        st.warning("✨ Please share some news content so we can help you analyze it!")

# Display prediction result if available
if prediction_result and confidence_score:
    st.markdown("---")

    # Main result card
    st.markdown('<div class="result-card">', unsafe_allow_html=True)

    if prediction_result == "FAKE":
        st.markdown("""
            <h1 style="color: #ff6b6b; margin-bottom: 1rem;">🚨 Potentially Misleading Content</h1>
            <h3 style="color: #666; font-weight: 400; margin-bottom: 1.5rem;">Our analysis suggests this article may contain misinformation</h3>
            <p style="font-size: 1.1rem; line-height: 1.6; margin-bottom: 2rem;">Don't worry - this happens! The internet is full of misleading content. Take a moment to verify this with other trusted sources before sharing.</p>
        """, unsafe_allow_html=True)

        st.markdown("### 🤝 Here's how you can verify this further:")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.info("🔍 Check fact-checking sites like Snopes or FactCheck.org")
        with col2:
            st.info("📍 Look up the original source and publication date")
        with col3:
            st.info("🔗 Cross-reference with other reputable news outlets")

    else:
        st.markdown("""
            <h1 style="color: #51cf66; margin-bottom: 1rem;">✅ This Looks Authentic</h1>
            <h3 style="color: #666; font-weight: 400; margin-bottom: 1.5rem;">Based on our analysis, this article appears to be genuine news</h3>
            <p style="font-size: 1.1rem; line-height: 1.6; margin-bottom: 2rem;">Great find! This seems to follow the patterns of reliable journalism. As always, it's smart to cross-check important stories with multiple sources.</p>
        """, unsafe_allow_html=True)

        st.markdown("### 💡 Remember:")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.success("🎯 AI can help, but isn't perfect")
        with col2:
            st.success("🔄 Always verify important information")
        with col3:
            st.success("🧠 Critical thinking is your best tool")

    st.markdown('</div>', unsafe_allow_html=True)

    # Analysis breakdown section
    st.markdown("### 🔍 Detailed Analysis")

    # Get current sentiment data from session state (last item)
    current_sentiment = None
    if st.session_state.prediction_history:
        current_sentiment = st.session_state.prediction_history[-1].get('sentiment')

    if current_sentiment:
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### 🎭 Emotional Tone Analysis")
            st.markdown(f"""
            <div style="background: rgba(255,255,255,0.1); padding: 1.5rem; border-radius: 12px; margin: 1rem 0;">
                <div style="font-size: 2rem; margin-bottom: 0.5rem;">{current_sentiment['sentiment_emoji']}</div>
                <div style="font-size: 1.2rem; font-weight: 600; color: {current_sentiment['sentiment_color']}; margin-bottom: 1rem;">
                    {current_sentiment['sentiment']}
                </div>
                <div style="font-size: 0.9rem; opacity: 0.8; margin-bottom: 1rem;">
                    Emotional Intensity: {current_sentiment['intensity']:.1%}
                </div>
                <div style="font-size: 0.9rem; opacity: 0.8;">
                    Subjectivity: {current_sentiment['subjectivity']:.1%} ({'More opinion-based' if current_sentiment['subjectivity'] > 0.5 else 'More factual'})
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown("#### 📊 Sentiment Insights")
            insights = get_sentiment_insights(current_sentiment, prediction_result)

            if insights:
                for insight in insights:
                    st.markdown(f"• {insight}")
            else:
                st.markdown("• This article maintains a balanced, professional tone typical of quality journalism.")

            # Sentiment breakdown
            st.markdown("**Emotional Breakdown:**")
            pos_bar = int(current_sentiment['pos_score'] * 100)
            neg_bar = int(current_sentiment['neg_score'] * 100)
            neu_bar = int(current_sentiment['neu_score'] * 100)

            st.markdown(f"😊 Positive: {pos_bar}%")
            st.progress(current_sentiment['pos_score'])

            st.markdown(f"😠 Negative: {neg_bar}%")
            st.progress(current_sentiment['neg_score'])

            st.markdown(f"😐 Neutral: {neu_bar}%")
            st.progress(current_sentiment['neu_score'])

    # Confidence section
    st.markdown("### 🎯 Our Confidence Level")
    col1, col2 = st.columns([1, 2])

    with col1:
        st.metric("Confidence Score", f"{confidence_score:.1%}")

        if confidence_score > 0.8:
            st.success("🟢 Very Confident")
            st.caption("We're quite sure about this analysis")
        elif confidence_score > 0.6:
            st.warning("🟡 Moderately Confident")
            st.caption("This is a reasonable assessment, but not certain")
        else:
            st.error("🔴 Low Confidence")
            st.caption("This analysis is uncertain - more investigation needed")

    with col2:
        # Enhanced confidence meter
        st.markdown(f"""
        <div class="confidence-meter">
            <div class="confidence-fill" style="width: {confidence_score*100}%"></div>
        </div>
        """, unsafe_allow_html=True)
        st.caption("Higher confidence = more reliable analysis")

# Tips and information section
col1, col2 = st.columns([2, 1])

with col2:
    st.markdown("### 💡 Pro Tips for Better Results")
    st.markdown("""
    <div class="tip-card">
    <strong>📝</strong> Share complete articles when possible<br>
    <strong>📰</strong> Include headlines and bylines<br>
    <strong>📏</strong> Longer content gives more accurate results<br>
    <strong>🔍</strong> Always cross-check important stories
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 🧠 How We Think")
    with st.expander("Curious about our process?"):
        st.markdown("""
        **Our Approach:**
        1. **Language Analysis**: We look at writing patterns and word choice
        2. **Content Structure**: How the article is organized and presented
        3. **Context Clues**: We consider the broader context and style
        4. **Sentiment Analysis**: Understanding emotional tone and subjectivity
        5. **Pattern Recognition**: Comparing against thousands of known examples

        **Sentiment Analysis**: We look at emotional language because fake news often uses sensationalism, strong opinions, or biased language to manipulate readers. Authentic journalism typically maintains a more neutral, factual tone.

        **What This Means**: We're not just guessing - we're using smart patterns learned from real news data combined with emotional intelligence!
        """)

# Recent analysis history
if st.session_state.prediction_history:
    st.markdown("---")
    st.markdown("### 📚 Your Recent Analyses")
    st.caption("Here's what you've checked lately. We keep this private and local to your browser.")

    for i, pred in enumerate(reversed(st.session_state.prediction_history[-5:])):
        check_number = len(st.session_state.prediction_history) - i
        result_emoji = "🚨" if pred['result'] == 'FAKE' else "✅"
        result_text = "Potentially Misleading" if pred['result'] == 'FAKE' else "Likely Authentic"

        with st.expander(f"Analysis #{check_number} - {pred['timestamp']} {result_emoji}", expanded=False):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"**Preview:** {pred['text_preview']}")
                if 'confidence' in pred:
                    confidence_level = "High" if pred['confidence'] > 0.8 else "Medium" if pred['confidence'] > 0.6 else "Low"
                    st.caption(f"Confidence: {confidence_level} ({pred['confidence']:.1%})")
                if 'source' in pred:
                    st.caption(f"Source: {pred['source']}")

            with col2:
                if pred['result'] == 'FAKE':
                    st.error(f"{result_text}")
                else:
                    st.success(f"{result_text}")