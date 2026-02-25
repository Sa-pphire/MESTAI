"""
Chidinma AI Assistant - Main Entry Point
"""

import streamlit as st
from src.ui.layout import render_app

st.set_page_config(
    page_title="Chidinma AI",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

if __name__ == "__main__":
    render_app()
else:
    render_app()
