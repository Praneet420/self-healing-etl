#!/usr/bin/env python3
"""
Advanced AI-Powered ETL Dashboard Application
Entry point for the next-generation self-healing ETL dashboard

Replaces the legacy Dash-based dashboard with modern Streamlit implementation
featuring comprehensive benchmarking, AI model monitoring, and advanced analytics.

Author: Praneet Patnaik
Student ID: 11038011
SRH Hochschule Heidelberg
"""

import streamlit as st
import sys
import os
from pathlib import Path

# Add parent directory to path for imports
current_dir = Path(__file__).parent
parent_dir = current_dir.parent
sys.path.insert(0, str(parent_dir))

# Set page configuration first
st.set_page_config(
    page_title="🧠 AI Self-Healing ETL Dashboard",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    """Main application entry point"""
    try:
        # Import the advanced dashboard
        from dashboard.advanced_dashboard import main as dashboard_main
        dashboard_main()
    except ImportError as e:
        st.error(f"""
        **Import Error**: {e}
        
        **Troubleshooting Steps:**
        
        1. **Install Dependencies:**
        ```bash
        pip install streamlit plotly pandas numpy scikit-learn
        pip install streamlit-option-menu streamlit-ace
        ```
        
        2. **Check Python Path:**
        - Current directory: `{current_dir}`
        - Parent directory: `{parent_dir}`
        - Python path: `{sys.path[:3]}...`
        
        3. **Run Setup:**
        ```bash
        cd {parent_dir}
        python scripts/initialize_project.py
        ```
        
        4. **Alternative Execution:**
        ```bash
        streamlit run dashboard/advanced_dashboard.py
        ```
        """)
        
        # Show system information for debugging
        with st.expander("System Information"):
            st.write("**Python Version:**", sys.version)
            st.write("**Working Directory:**", os.getcwd())
            st.write("**File Location:**", __file__)
            st.write("**Available Files:**", list(current_dir.iterdir())[:10])
            
    except Exception as e:
        st.error(f"""
        **Application Error**: {e}
        
        **Error Details:**
        - Error Type: {type(e).__name__}
        - Error Message: {str(e)}
        
        **Fallback Options:**
        1. Try running directly: `python -m dashboard.advanced_dashboard`
        2. Check the legacy Dash dashboard if needed
        3. Review system logs for additional details
        """)
        
        # Offer to show legacy dashboard option
        if st.button("Show Legacy Dashboard Info"):
            st.info("""
            **Legacy Dash Dashboard:**
            
            The previous Dash-based dashboard is available but deprecated.
            To run the legacy version:
            
            ```python
            # Uncomment the legacy code below if needed
            # import dash
            # from dash import dcc, html
            # app = dash.Dash(__name__)
            # app.run_server(debug=True, port=8051)
            ```
            
            **Recommended:** Use the new Streamlit-based dashboard for enhanced features.
            """)

if __name__ == "__main__":
    main()
