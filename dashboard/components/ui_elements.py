"""
Advanced UI Elements and Components
Custom UI components for superior user experience
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Callable
import json
from pathlib import Path
import base64

class AdvancedUI:
    """Advanced UI components and utilities"""
    
    @staticmethod
    def create_metric_card(title: str, value: Any, delta: Optional[str] = None, 
                          color: str = "primary", icon: str = "📊") -> None:
        """Create an advanced metric card with custom styling"""
        delta_html = f"<small style='color: #28a745;'>{delta}</small>" if delta else ""
        
        card_html = f"""
        <div style='
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 1.5rem;
            border-radius: 15px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            color: white;
            text-align: center;
            margin: 0.5rem;
            transition: transform 0.3s ease;
        ' onmouseover="this.style.transform='translateY(-2px)'" 
           onmouseout="this.style.transform='translateY(0)'">
            <div style='font-size: 2rem; margin-bottom: 0.5rem;'>{icon}</div>
            <div style='font-size: 0.9rem; margin-bottom: 0.5rem; opacity: 0.9;'>{title}</div>
            <div style='font-size: 2rem; font-weight: bold; margin-bottom: 0.5rem;'>{value}</div>
            {delta_html}
        </div>
        """
        
        st.markdown(card_html, unsafe_allow_html=True)
    
    @staticmethod
    def create_status_badge(status: str, message: str = "") -> None:
        """Create a status badge with appropriate styling"""
        colors = {
            "healthy": {"bg": "#28a745", "text": "✅ Healthy"},
            "warning": {"bg": "#ffc107", "text": "⚠️ Warning"},
            "error": {"bg": "#dc3545", "text": "❌ Error"},
            "info": {"bg": "#17a2b8", "text": "ℹ️ Info"}
        }
        
        color_config = colors.get(status.lower(), colors["info"])
        
        badge_html = f"""
        <div style='
            background-color: {color_config["bg"]};
            color: white;
            padding: 0.5rem 1rem;
            border-radius: 20px;
            font-weight: bold;
            text-align: center;
            margin: 0.5rem 0;
            display: inline-block;
            animation: pulse 2s infinite;
        '>
            {color_config["text"]} {message}
        </div>
        """
        
        st.markdown(badge_html, unsafe_allow_html=True)
    
    @staticmethod
    def create_progress_ring(percentage: float, size: int = 120, 
                           color: str = "#667eea") -> None:
        """Create an animated progress ring"""
        circumference = 2 * 3.14159 * 40  # radius = 40
        stroke_dasharray = circumference
        stroke_dashoffset = circumference * (1 - percentage / 100)
        
        ring_html = f"""
        <div style='text-align: center; margin: 1rem 0;'>
            <svg width='{size}' height='{size}' style='transform: rotate(-90deg);'>
                <circle cx='{size//2}' cy='{size//2}' r='40' 
                        fill='none' stroke='#e6e6e6' stroke-width='8'/>
                <circle cx='{size//2}' cy='{size//2}' r='40' 
                        fill='none' stroke='{color}' stroke-width='8'
                        stroke-dasharray='{stroke_dasharray}'
                        stroke-dashoffset='{stroke_dashoffset}'
                        stroke-linecap='round'
                        style='transition: stroke-dashoffset 0.5s ease;'/>
            </svg>
            <div style='
                margin-top: -80px; 
                font-size: 1.5rem; 
                font-weight: bold; 
                color: {color};
            '>
                {percentage:.1f}%
            </div>
        </div>
        """
        
        st.markdown(ring_html, unsafe_allow_html=True)
    
    @staticmethod
    def create_timeline(events: List[Dict]) -> None:
        """Create an interactive timeline component"""
        timeline_html = """
        <div style='position: relative; margin: 2rem 0;'>
            <div style='
                position: absolute; 
                left: 50%; 
                height: 100%; 
                width: 2px; 
                background: #667eea;
                transform: translateX(-50%);
            '></div>
        """
        
        for i, event in enumerate(events):
            side = "left" if i % 2 == 0 else "right"
            margin_left = "0" if side == "left" else "50%"
            text_align = "right" if side == "left" else "left"
            
            timeline_html += f"""
            <div style='
                position: relative;
                width: 45%;
                margin-left: {margin_left};
                margin-bottom: 2rem;
            '>
                <div style='
                    background: white;
                    padding: 1rem;
                    border-radius: 10px;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                    border-left: 4px solid #667eea;
                    text-align: {text_align};
                '>
                    <h4 style='margin: 0 0 0.5rem 0; color: #333;'>{event["title"]}</h4>
                    <p style='margin: 0 0 0.5rem 0; color: #666;'>{event["description"]}</p>
                    <small style='color: #999;'>{event["timestamp"]}</small>
                </div>
            </div>
            """
        
        timeline_html += "</div>"
        st.markdown(timeline_html, unsafe_allow_html=True)
    
    @staticmethod
    def create_code_editor(code: str = "", language: str = "python", 
                          theme: str = "monokai", height: int = 300) -> str:
        """Create an advanced code editor"""
        from streamlit_ace import st_ace
        
        edited_code = st_ace(
            value=code,
            language=language,
            theme=theme,
            height=height,
            auto_update=True,
            font_size=14,
            tab_size=4,
            wrap=False,
            annotations=None,
            markers=None,
            key=f"code_editor_{hash(code)}"
        )
        
        return edited_code
    
    @staticmethod
    def create_data_table(df: pd.DataFrame, title: str = "Data Table",
                         enable_search: bool = True, enable_export: bool = True) -> None:
        """Create an advanced data table with search and export functionality"""
        st.markdown(f"### {title}")
        
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            if enable_search:
                search_term = st.text_input("🔍 Search", key=f"search_{hash(title)}")
                if search_term:
                    df = df[df.astype(str).apply(lambda x: x.str.contains(search_term, case=False, na=False)).any(axis=1)]
        
        with col2:
            if enable_export:
                if st.button("📥 Export CSV", key=f"export_csv_{hash(title)}"):
                    csv = df.to_csv(index=False)
                    b64 = base64.b64encode(csv.encode()).decode()
                    href = f'<a href="data:file/csv;base64,{b64}" download="{title.lower().replace(" ", "_")}.csv">Download CSV</a>'
                    st.markdown(href, unsafe_allow_html=True)
        
        with col3:
            page_size = st.selectbox("Rows per page", [10, 25, 50, 100], key=f"pagesize_{hash(title)}")
        
        # Pagination
        total_rows = len(df)
        total_pages = (total_rows - 1) // page_size + 1
        
        if total_pages > 1:
            page = st.slider("Page", 1, total_pages, 1, key=f"page_{hash(title)}")
            start_idx = (page - 1) * page_size
            end_idx = min(start_idx + page_size, total_rows)
            df_page = df.iloc[start_idx:end_idx]
        else:
            df_page = df
        
        st.dataframe(df_page, use_container_width=True, height=400)
        
        if total_pages > 1:
            st.caption(f"Showing {len(df_page)} of {total_rows} rows")
    
    @staticmethod
    def create_alert_banner(message: str, alert_type: str = "info", 
                           dismissible: bool = True) -> None:
        """Create an alert banner"""
        colors = {
            "info": {"bg": "#d1ecf1", "border": "#bee5eb", "text": "#0c5460"},
            "success": {"bg": "#d4edda", "border": "#c3e6cb", "text": "#155724"},
            "warning": {"bg": "#fff3cd", "border": "#ffeaa7", "text": "#856404"},
            "danger": {"bg": "#f8d7da", "border": "#f1aeb5", "text": "#721c24"}
        }
        
        color_config = colors.get(alert_type, colors["info"])
        
        dismiss_btn = """
        <button onclick="this.parentElement.style.display='none'" 
                style='float: right; background: none; border: none; font-size: 1.2rem;'>×</button>
        """ if dismissible else ""
        
        alert_html = f"""
        <div style='
            background-color: {color_config["bg"]};
            border: 1px solid {color_config["border"]};
            color: {color_config["text"]};
            padding: 1rem;
            border-radius: 8px;
            margin: 1rem 0;
            position: relative;
        '>
            {dismiss_btn}
            {message}
        </div>
        """
        
        st.markdown(alert_html, unsafe_allow_html=True)
    
    @staticmethod
    def create_tabs_with_badges(tabs: List[Dict[str, Any]]) -> str:
        """Create tabs with notification badges"""
        tab_names = []
        for tab in tabs:
            badge = f" ({tab.get('badge', '')})" if tab.get('badge') else ""
            tab_names.append(f"{tab['icon']} {tab['name']}{badge}")
        
        selected_tab = st.tabs(tab_names)
        return selected_tab
    
    @staticmethod
    def create_loading_spinner(message: str = "Loading...") -> None:
        """Create an animated loading spinner"""
        spinner_html = f"""
        <div style='text-align: center; margin: 2rem 0;'>
            <div style='
                border: 4px solid #f3f3f3;
                border-top: 4px solid #667eea;
                border-radius: 50%;
                width: 40px;
                height: 40px;
                animation: spin 1s linear infinite;
                margin: 0 auto 1rem auto;
            '></div>
            <p>{message}</p>
        </div>
        <style>
        @keyframes spin {{
            0% {{ transform: rotate(0deg); }}
            100% {{ transform: rotate(360deg); }}
        }}
        </style>
        """
        
        st.markdown(spinner_html, unsafe_allow_html=True)
    
    @staticmethod
    def create_comparison_card(title: str, current: float, baseline: float, 
                             unit: str = "", format_func: Callable = None) -> None:
        """Create a comparison card showing improvement"""
        if format_func:
            current_str = format_func(current)
            baseline_str = format_func(baseline)
        else:
            current_str = f"{current:.1f}{unit}"
            baseline_str = f"{baseline:.1f}{unit}"
        
        improvement = ((current - baseline) / baseline * 100) if baseline != 0 else 0
        arrow = "↗️" if improvement > 0 else "↘️" if improvement < 0 else "➡️"
        color = "#28a745" if improvement > 0 else "#dc3545" if improvement < 0 else "#6c757d"
        
        card_html = f"""
        <div style='
            border: 1px solid #e9ecef;
            border-radius: 10px;
            padding: 1rem;
            margin: 0.5rem 0;
            background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);
        '>
            <h4 style='margin: 0 0 1rem 0; color: #333;'>{title}</h4>
            <div style='display: flex; justify-content: space-between; align-items: center;'>
                <div>
                    <div style='font-size: 1.5rem; font-weight: bold; color: {color};'>
                        {current_str}
                    </div>
                    <small style='color: #6c757d;'>Current</small>
                </div>
                <div style='text-align: center; color: {color};'>
                    <div style='font-size: 1.5rem;'>{arrow}</div>
                    <div style='font-weight: bold;'>{improvement:+.1f}%</div>
                </div>
                <div style='text-align: right;'>
                    <div style='font-size: 1.2rem; color: #6c757d;'>
                        {baseline_str}
                    </div>
                    <small style='color: #6c757d;'>Baseline</small>
                </div>
            </div>
        </div>
        """
        
        st.markdown(card_html, unsafe_allow_html=True)

class DashboardLayoutManager:
    """Manages dashboard layouts and responsive design"""
    
    @staticmethod
    def create_responsive_grid(items: List[Dict], columns: int = 3) -> None:
        """Create a responsive grid layout"""
        cols = st.columns(columns)
        
        for i, item in enumerate(items):
            with cols[i % columns]:
                if item['type'] == 'metric':
                    AdvancedUI.create_metric_card(
                        item['title'], 
                        item['value'], 
                        item.get('delta'),
                        item.get('color', 'primary'),
                        item.get('icon', '📊')
                    )
                elif item['type'] == 'chart':
                    st.plotly_chart(item['chart'], use_container_width=True)
                elif item['type'] == 'text':
                    st.markdown(item['content'])
    
    @staticmethod
    def create_dashboard_header(title: str, subtitle: str = "", 
                              actions: List[Dict] = None) -> None:
        """Create a dashboard header with title and actions"""
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.markdown(f"# {title}")
            if subtitle:
                st.markdown(f"*{subtitle}*")
        
        with col2:
            if actions:
                for action in actions:
                    if st.button(action['label'], key=action.get('key'), 
                               type=action.get('type', 'secondary')):
                        action['callback']()
    
    @staticmethod
    def create_sidebar_navigation(nav_items: List[Dict]) -> str:
        """Create advanced sidebar navigation"""
        from streamlit_option_menu import option_menu
        
        selected = option_menu(
            menu_title="Navigation",
            options=[item['label'] for item in nav_items],
            icons=[item.get('icon', 'circle') for item in nav_items],
            menu_icon="cast",
            default_index=0,
            styles={
                "container": {"padding": "0!important", "background-color": "transparent"},
                "icon": {"color": "white", "font-size": "18px"},
                "nav-link": {"font-size": "16px", "text-align": "left", "margin": "0px"},
                "nav-link-selected": {"background-color": "#667eea"},
            }
        )
        
        return selected

class ThemeManager:
    """Manages dashboard themes and styling"""
    
    @staticmethod
    def load_custom_css(theme: str = "default") -> None:
        """Load custom CSS for dashboard theming"""
        if theme == "dark":
            css = """
            <style>
                .stApp {
                    background: linear-gradient(135deg, #1e1e1e 0%, #2d2d2d 100%);
                    color: white;
                }
                .metric-card {
                    background: linear-gradient(135deg, #333333 0%, #444444 100%);
                }
            </style>
            """
        elif theme == "blue":
            css = """
            <style>
                .stApp {
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                }
            </style>
            """
        else:  # default
            css = """
            <style>
                .stApp {
                    background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
                }
            </style>
            """
        
        st.markdown(css, unsafe_allow_html=True)
    
    @staticmethod
    def get_color_palette(palette: str = "default") -> Dict[str, str]:
        """Get color palette for charts and components"""
        palettes = {
            "default": {
                "primary": "#667eea",
                "secondary": "#764ba2",
                "success": "#28a745",
                "warning": "#ffc107",
                "danger": "#dc3545",
                "info": "#17a2b8"
            },
            "dark": {
                "primary": "#bb86fc",
                "secondary": "#03dac6",
                "success": "#4caf50",
                "warning": "#ff9800",
                "danger": "#f44336",
                "info": "#2196f3"
            }
        }
        
        return palettes.get(palette, palettes["default"])

def create_demo_components():
    """Create demo components for testing"""
    st.markdown("## 🎨 Advanced UI Components Demo")
    
    # Metric cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        AdvancedUI.create_metric_card("Trust Score", "94.7%", "+2.1%", icon="🎯")
    
    with col2:
        AdvancedUI.create_metric_card("Throughput", "12.5K", "+15%", icon="⚡")
    
    with col3:
        AdvancedUI.create_metric_card("Uptime", "99.9%", "+0.1%", icon="🚀")
    
    with col4:
        AdvancedUI.create_metric_card("Savings", "$125K", "+23%", icon="💰")
    
    # Status badges
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        AdvancedUI.create_status_badge("healthy", "All Systems")
    
    with col2:
        AdvancedUI.create_status_badge("warning", "High CPU")
    
    with col3:
        AdvancedUI.create_status_badge("error", "Pipeline Failed")
    
    with col4:
        AdvancedUI.create_status_badge("info", "Maintenance")
    
    # Progress rings
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("**CPU Usage**")
        AdvancedUI.create_progress_ring(73.2, color="#ff6b6b")
    
    with col2:
        st.markdown("**Memory Usage**")
        AdvancedUI.create_progress_ring(45.8, color="#4ecdc4")
    
    with col3:
        st.markdown("**Disk Usage**")
        AdvancedUI.create_progress_ring(62.1, color="#45b7d1")
    
    with col4:
        st.markdown("**Network I/O**")
        AdvancedUI.create_progress_ring(28.7, color="#f9ca24")
    
    # Timeline
    timeline_events = [
        {"title": "Pipeline Started", "description": "ETL process initiated", "timestamp": "10:30 AM"},
        {"title": "Data Ingested", "description": "1M records processed", "timestamp": "10:35 AM"},
        {"title": "Anomaly Detected", "description": "Auto-healing triggered", "timestamp": "10:40 AM"},
        {"title": "Process Complete", "description": "All data processed successfully", "timestamp": "10:45 AM"}
    ]
    
    AdvancedUI.create_timeline(timeline_events)
    
    # Comparison cards
    col1, col2 = st.columns(2)
    
    with col1:
        AdvancedUI.create_comparison_card("Processing Speed", 15432, 8765, " rec/s")
    
    with col2:
        AdvancedUI.create_comparison_card("Cost Efficiency", 0.23, 0.45, " $/GB", 
                                        lambda x: f"${x:.2f}")

if __name__ == "__main__":
    create_demo_components()