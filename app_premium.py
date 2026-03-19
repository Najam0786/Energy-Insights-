import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Premium UI Configuration
st.set_page_config(
    page_title="My Smart Home",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium Styling - Modern, Clean, Beautiful
st.markdown("""
<style>
    /* Premium color scheme and typography */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    /* Main header */
    .premium-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.1);
    }
    
    .premium-header h1 {
        font-size: 3rem;
        font-weight: 700;
        margin: 0;
        text-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    .premium-header p {
        font-size: 1.2rem;
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
    }
    
    /* Navigation tabs */
    .nav-tabs {
        display: flex;
        background: #f8f9fa;
        border-radius: 15px;
        padding: 0.5rem;
        margin-bottom: 2rem;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
    }
    
    .nav-tab {
        flex: 1;
        padding: 1rem;
        text-align: center;
        border-radius: 10px;
        cursor: pointer;
        transition: all 0.3s ease;
        font-weight: 500;
    }
    
    .nav-tab.active {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    }
    
    .nav-tab:hover:not(.active) {
        background: #e9ecef;
    }
    
    /* Status cards */
    .status-card {
        background: white;
        border-radius: 20px;
        padding: 2rem;
        box-shadow: 0 5px 20px rgba(0,0,0,0.08);
        margin: 1rem 0;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        border: 1px solid #f0f0f0;
    }
    
    .status-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 30px rgba(0,0,0,0.15);
    }
    
    .status-card.excellent {
        border-left: 5px solid #27ae60;
        background: linear-gradient(135deg, #ffffff 0%, #f8fff9 100%);
    }
    
    .status-card.good {
        border-left: 5px solid #3498db;
        background: linear-gradient(135deg, #ffffff 0%, #f8fbff 100%);
    }
    
    .status-card.warning {
        border-left: 5px solid #f39c12;
        background: linear-gradient(135deg, #ffffff 0%, #fffdf7 100%);
    }
    
    .status-card.danger {
        border-left: 5px solid #e74c3c;
        background: linear-gradient(135deg, #ffffff 0%, #fff5f5 100%);
    }
    
    /* Metric displays */
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: #2c3e50;
        margin: 0;
    }
    
    .metric-label {
        font-size: 1rem;
        color: #7f8c8d;
        margin: 0.5rem 0 0 0;
        font-weight: 500;
    }
    
    .metric-change {
        font-size: 0.9rem;
        font-weight: 600;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        display: inline-block;
        margin-top: 0.5rem;
    }
    
    .metric-change.positive {
        background: #d4edda;
        color: #155724;
    }
    
    .metric-change.negative {
        background: #f8d7da;
        color: #721c24;
    }
    
    /* Progress bars */
    .progress-container {
        background: #f0f0f0;
        border-radius: 10px;
        height: 8px;
        overflow: hidden;
        margin: 1rem 0;
    }
    
    .progress-bar {
        height: 100%;
        border-radius: 10px;
        transition: width 0.5s ease;
    }
    
    .progress-bar.low {
        background: linear-gradient(90deg, #27ae60, #2ecc71);
    }
    
    .progress-bar.medium {
        background: linear-gradient(90deg, #f39c12, #f1c40f);
    }
    
    .progress-bar.high {
        background: linear-gradient(90deg, #e74c3c, #c0392b);
    }
    
    /* Appliance cards */
    .appliance-card {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        box-shadow: 0 3px 15px rgba(0,0,0,0.08);
        margin: 1rem 0;
        border: 1px solid #f0f0f0;
        transition: all 0.3s ease;
    }
    
    .appliance-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 5px 20px rgba(0,0,0,0.12);
    }
    
    .appliance-icon {
        font-size: 2rem;
        margin-bottom: 0.5rem;
    }
    
    .appliance-name {
        font-weight: 600;
        color: #2c3e50;
        margin-bottom: 0.5rem;
    }
    
    .appliance-usage {
        font-size: 0.9rem;
        color: #7f8c8d;
        margin-bottom: 1rem;
    }
    
    /* Simulation controls */
    .simulation-panel {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        border-radius: 20px;
        padding: 2rem;
        margin: 2rem 0;
        border: 1px solid #dee2e6;
    }
    
    .control-group {
        margin: 1.5rem 0;
    }
    
    .control-label {
        font-weight: 600;
        color: #2c3e50;
        margin-bottom: 0.5rem;
        display: block;
    }
    
    /* Button styling */
    .btn-primary {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 1rem 2rem;
        border-radius: 10px;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s ease;
        text-align: center;
        display: inline-block;
        text-decoration: none;
    }
    
    .btn-primary:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 20px rgba(102, 126, 234, 0.3);
    }
    
    .btn-secondary {
        background: white;
        color: #667eea;
        border: 2px solid #667eea;
        padding: 1rem 2rem;
        border-radius: 10px;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s ease;
        text-align: center;
        display: inline-block;
        text-decoration: none;
    }
    
    .btn-secondary:hover {
        background: #667eea;
        color: white;
    }
    
    /* Alert boxes */
    .alert {
        padding: 1rem 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        font-weight: 500;
    }
    
    .alert-success {
        background: #d4edda;
        color: #155724;
        border-left: 5px solid #27ae60;
    }
    
    .alert-warning {
        background: #fff3cd;
        color: #856404;
        border-left: 5px solid #f39c12;
    }
    
    .alert-info {
        background: #d1ecf1;
        color: #0c5460;
        border-left: 5px solid #3498db;
    }
    
    /* Responsive design */
    @media (max-width: 768px) {
        .premium-header h1 {
            font-size: 2rem;
        }
        
        .nav-tabs {
            flex-direction: column;
        }
        
        .metric-value {
            font-size: 2rem;
        }
    }
    
    /* Hide streamlit elements */
    .stSelectbox > div > div > select,
    .stSlider > div > div > div {
        font-size: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Load data
@st.cache_data
def load_data():
    df_a = pd.read_csv('data/household_a_consumption.csv', parse_dates=['timestamp_min_artificial'])
    df_b = pd.read_csv('data/household_b_consumption.csv', parse_dates=['timestamp_min_artificial'])
    df_tariff = pd.read_csv('data/tariff_table.csv', parse_dates=['day', 'start_time', 'end_time'])
    
    # Process data
    df_tariff_sorted = df_tariff.sort_values('start_time')
    
    df_a_sorted = df_a.sort_values('timestamp_min_artificial')
    df_b_sorted = df_b.sort_values('timestamp_min_artificial')
    
    df_a_merged = pd.merge_asof(
        df_a_sorted,
        df_tariff_sorted[['start_time', 'rate', 'is_weekend']],
        left_on='timestamp_min_artificial',
        right_on='start_time',
        direction='backward'
    )
    
    df_b_merged = pd.merge_asof(
        df_b_sorted,
        df_tariff_sorted[['start_time', 'rate', 'is_weekend']],
        left_on='timestamp_min_artificial',
        right_on='start_time',
        direction='backward'
    )
    
    # Calculate costs
    appliances_a = ['Boiler_consumption', 'WashingMachine_consumption', 'Dishwasher_consumption',
                    'Fridge_consumption', 'LightsEntertainment_consumption', 'Standby_consumption']
    appliances_b = ['WashingMachine_consumption', 'Dishwasher_consumption', 'Cooking_consumption',
                    'Fridge_consumption', 'Standby_consumption']
    
    for appliance in appliances_a:
        cost_col = appliance.replace('_consumption', '_cost')
        df_a_merged[cost_col] = df_a_merged[appliance] * df_a_merged['rate']
    
    for appliance in appliances_b:
        cost_col = appliance.replace('_consumption', '_cost')
        df_b_merged[cost_col] = df_b_merged[appliance] * df_b_merged['rate']
    
    df_a_merged['Total_cost'] = df_a_merged[[col for col in df_a_merged.columns if col.endswith('_cost')]].sum(axis=1)
    df_b_merged['Total_cost'] = df_b_merged[[col for col in df_b_merged.columns if col.endswith('_cost')]].sum(axis=1)
    
    # Add time components
    peak_rates = [0.498, 0.452]
    df_a_merged['is_peak'] = df_a_merged['rate'].isin(peak_rates)
    df_b_merged['is_peak'] = df_b_merged['rate'].isin(peak_rates)
    
    df_a_merged['hour'] = df_a_merged['timestamp_min_artificial'].dt.hour
    df_b_merged['hour'] = df_b_merged['timestamp_min_artificial'].dt.hour
    
    return df_a_merged, df_b_merged

df_a, df_b = load_data()

# Premium Header
st.markdown("""
<div class="premium-header">
    <h1>🏠 My Smart Home</h1>
    <p>Your Personal Energy Assistant</p>
</div>
""", unsafe_allow_html=True)

# Navigation
st.markdown("""
<div class="nav-tabs">
    <div class="nav-tab active">🏠 Tell Me About Your Home</div>
    <div class="nav-tab">⏰ Time & Duration</div>
    <div class="nav-tab">🔌 Appliances & Services</div>
    <div class="nav-tab">🎮 Simulations</div>
</div>
""", unsafe_allow_html=True)

# Session state for navigation
if 'current_tab' not in st.session_state:
    st.session_state.current_tab = 'home'

# Tab navigation
col1, col2, col3, col4 = st.columns(4)

with col1:
    if st.button("🏠 Home", key="nav_home"):
        st.session_state.current_tab = 'home'

with col2:
    if st.button("⏰ Time", key="nav_time"):
        st.session_state.current_tab = 'time'

with col3:
    if st.button("🔌 Appliances", key="nav_appliances"):
        st.session_state.current_tab = 'appliances'

with col4:
    if st.button("🎮 Simulate", key="nav_simulate"):
        st.session_state.current_tab = 'simulate'

# Content based on selected tab
if st.session_state.current_tab == 'home':
    st.markdown("## 🏠 Tell Me About Your Home")
    
    # Beautiful home profile selector
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📈 High Bill Home", use_container_width=True):
            st.session_state.home_type = 'high_bill'
            st.session_state.current_data = df_a
    
    with col2:
        if st.button("⏰ Wrong Time Home", use_container_width=True):
            st.session_state.home_type = 'wrong_time'
            st.session_state.current_data = df_b
    
    with col3:
        if st.button("💡 Smart Saver", use_container_width=True):
            st.session_state.home_type = 'smart_saver'
            st.session_state.current_data = df_b
    
    # Get current data
    if 'current_data' not in st.session_state:
        st.session_state.current_data = df_a
        st.session_state.home_type = 'high_bill'
    
    df_current = st.session_state.current_data
    home_type = st.session_state.home_type
    
    # Current status
    current_time = datetime.now()
    current_hour = current_time.hour
    current_day = current_time.strftime('%A')
    
    # Determine current tariff
    if current_day in ['Saturday', 'Sunday']:
        if 10 <= current_hour < 18:
            current_rate = 0.452
            is_peak = True
            tariff_status = "Peak Time"
            status_class = "danger"
        else:
            current_rate = 0.221
            is_peak = False
            tariff_status = "Off-Peak Time"
            status_class = "excellent"
    else:
        if 12 <= current_hour < 20:
            current_rate = 0.498
            is_peak = True
            tariff_status = "Peak Time"
            status_class = "danger"
        else:
            current_rate = 0.243
            is_peak = False
            tariff_status = "Off-Peak Time"
            status_class = "excellent"
    
    # Key Metrics Dashboard
    st.markdown("### 📊 Your Home Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        current_bill = df_current['Total_cost'].sum()
        if current_bill > 150:
            card_class = "danger"
            status_text = "High Bill"
        elif current_bill > 100:
            card_class = "warning"
            status_text = "Moderate Bill"
        else:
            card_class = "excellent"
            status_text = "Good Bill"
        
        st.markdown(f"""
        <div class="status-card {card_class}">
            <div class="metric-value">£{current_bill:.2f}</div>
            <div class="metric-label">Monthly Bill</div>
            <div class="metric-change negative">{status_text}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        current_energy = df_current['Total_consumption'].sum()
        if current_energy > 500:
            card_class = "warning"
            status_text = "High Usage"
        elif current_energy > 300:
            card_class = "good"
            status_text = "Moderate Usage"
        else:
            card_class = "excellent"
            status_text = "Low Usage"
        
        st.markdown(f"""
        <div class="status-card {card_class}">
            <div class="metric-value">{current_energy:.0f}</div>
            <div class="metric-label">Units (kWh)</div>
            <div class="metric-change {'negative' if 'High' in status_text else 'positive'}">{status_text}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        avg_rate = current_bill / current_energy if current_energy > 0 else 0
        if avg_rate > 0.35:
            card_class = "danger"
            status_text = "Expensive"
        elif avg_rate > 0.30:
            card_class = "warning"
            status_text = "Moderate"
        else:
            card_class = "excellent"
            status_text = "Good Rate"
        
        st.markdown(f"""
        <div class="status-card {card_class}">
            <div class="metric-value">£{avg_rate:.3f}</div>
            <div class="metric-label">Avg Rate per Unit</div>
            <div class="metric-change {'negative' if 'Expensive' in status_text else 'positive'}">{status_text}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        peak_cost_pct = df_current[df_current['is_peak']]['Total_cost'].sum() / current_bill * 100
        if peak_cost_pct > 60:
            card_class = "danger"
            status_text = "Too Much Peak"
        elif peak_cost_pct > 40:
            card_class = "warning"
            status_text = "Some Peak"
        else:
            card_class = "excellent"
            status_text = "Good Timing"
        
        st.markdown(f"""
        <div class="status-card {card_class}">
            <div class="metric-value">{peak_cost_pct:.0f}%</div>
            <div class="metric-label">Peak Usage</div>
            <div class="metric-change {'negative' if 'Too Much' in status_text else 'positive'}">{status_text}</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Current Status
    st.markdown("### ⚡ Current Status")
    
    if is_peak:
        st.markdown(f"""
        <div class="alert alert-warning">
            <strong>⚠️ {tariff_status}</strong> - Electricity costs £{current_rate:.3f}/unit right now.
            <br>This is expensive time! Wait to use heavy appliances if possible.
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="alert alert-success">
            <strong>✅ {tariff_status}</strong> - Electricity costs £{current_rate:.3f}/unit right now.
            <br>Great time to use washing machine, dishwasher, and other heavy appliances!
        </div>
        """, unsafe_allow_html=True)
    
    # Peak vs Off-Peak Breakdown
    st.markdown("### 📈 Peak vs Off-Peak Analysis")
    
    if len(df_current) > 0:
        peak_data = df_current[df_current['is_peak']]
        offpeak_data = df_current[~df_current['is_peak']]
        
        col1, col2 = st.columns(2)
        
        with col1:
            peak_cost = peak_data['Total_cost'].sum()
            offpeak_cost = offpeak_data['Total_cost'].sum()
            
            fig_pie = go.Figure(data=[
                go.Pie(
                    labels=['Peak Time Cost', 'Off-Peak Time Cost'],
                    values=[peak_cost, offpeak_cost],
                    hole=0.6,
                    marker_colors=['#e74c3c', '#27ae60'],
                    textinfo='label+percent',
                    textfont_size=12
                )
            ])
            fig_pie.update_layout(
                title="Cost Distribution",
                height=300,
                font=dict(size=14)
            )
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with col2:
            peak_energy = peak_data['Total_consumption'].sum()
            offpeak_energy = offpeak_data['Total_consumption'].sum()
            
            fig_bar = go.Figure(data=[
                go.Bar(
                    x=['Peak Time', 'Off-Peak Time'],
                    y=[peak_energy, offpeak_energy],
                    marker_color=['#e74c3c', '#27ae60'],
                    text=[f'{peak_energy:.0f} kWh', f'{offpeak_energy:.0f} kWh'],
                    textposition='auto',
                )
            ])
            fig_bar.update_layout(
                title="Energy Usage",
                yaxis_title="Units (kWh)",
                height=300,
                font=dict(size=14)
            )
            st.plotly_chart(fig_bar, use_container_width=True)
    
    # Personalized Recommendations
    st.markdown("### 🎯 Personalized Recommendations")
    
    if home_type == 'high_bill':
        st.markdown("""
        <div class="alert alert-info">
            <h4>🏠 For High Bill Homes</h4>
            <p>Your biggest opportunity is reducing overall consumption and upgrading appliances.</p>
            <ul>
                <li><strong>Replace old fridge</strong> - Save £30-£40/month</li>
                <li><strong>Service boiler</strong> - Save £10-£20/month</li>
                <li><strong>Use appliances after 8pm</strong> - Save £5-£15/month</li>
                <li><strong>Switch to LED bulbs</strong> - Save £3-£8/month</li>
            </ul>
            <p><strong>Total potential savings: £48-£83/month (£576-£996/year!)</strong></p>
        </div>
        """, unsafe_allow_html=True)
    
    elif home_type == 'wrong_time':
        st.markdown("""
        <div class="alert alert-info">
            <h4>⏰ For Wrong-Time Homes</h4>
            <p>Your biggest opportunity is using electricity at cheaper times.</p>
            <ul>
                <li><strong>Set dishwasher timer for after 8pm</strong> - Save £8-£12/month</li>
                <li><strong>Cook earlier or use microwave</strong> - Save £10-£15/month</li>
                <li><strong>Do laundry on weekends</strong> - Save £5-£8/month</li>
                <li><strong>Check time before using oven</strong> - Save £3-£5/month</li>
            </ul>
            <p><strong>Total potential savings: £26-£40/month (£312-£480/year!)</strong></p>
        </div>
        """, unsafe_allow_html=True)
    
    else:
        st.markdown("""
        <div class="alert alert-info">
            <h4>💡 For Smart Savers</h4>
            <p>You're already doing well! Here's how to save even more:</p>
            <ul>
                <li><strong>Consider smart plugs</strong> - Automate off-peak usage</li>
                <li><strong>Upgrade to energy-efficient appliances</strong> - Long-term savings</li>
                <li><strong>Monitor usage patterns</strong> - Find optimization opportunities</li>
                <li><strong>Share with family</strong> - Get everyone involved in saving</li>
            </ul>
            <p><strong>Every small change adds up to significant savings!</strong></p>
        </div>
        """, unsafe_allow_html=True)

elif st.session_state.current_tab == 'time':
    st.markdown("## ⏰ Time & Duration Analysis")
    
    # Time period selector
    st.markdown("### 📅 Select Time Period")
    
    col1, col2 = st.columns(2)
    
    with col1:
        period = st.selectbox(
            "Choose Period:",
            ["Today", "Yesterday", "Last 7 Days", "Last 30 Days", "This Month"],
            help="Select the time period you want to analyze"
        )
    
    with col2:
        view_type = st.selectbox(
            "View Type:",
            ["Hourly Breakdown", "Peak vs Off-Peak", "Cost Analysis", "Usage Patterns"],
            help="Choose how you want to view the data"
        )
    
    # Filter data based on period
    current_time = datetime.now()
    
    if period == "Today":
        start_date = current_time.date()
        end_date = current_time.date()
    elif period == "Yesterday":
        start_date = (current_time - timedelta(days=1)).date()
        end_date = start_date
    elif period == "Last 7 Days":
        start_date = (current_time - timedelta(days=7)).date()
        end_date = current_time.date()
    elif period == "Last 30 Days":
        start_date = (current_time - timedelta(days=30)).date()
        end_date = current_time.date()
    else:  # This Month
        start_date = current_time.date().replace(day=1)
        end_date = current_time.date()
    
    # Get current data
    if 'current_data' not in st.session_state:
        df_current = df_a
    else:
        df_current = st.session_state.current_data
    
    # Add date column if not exists
    df_current['date'] = df_current['timestamp_min_artificial'].dt.date
    
    # Filter data
    filtered_df = df_current[(df_current['date'] >= start_date) & (df_current['date'] <= end_date)]
    
    if len(filtered_df) == 0:
        st.warning("No data available for selected period")
    else:
        if view_type == "Hourly Breakdown":
            st.markdown("### 📊 Hourly Consumption Pattern")
            
            hourly_data = filtered_df.groupby('hour')['Total_consumption'].mean().reset_index()
            
            fig_hourly = px.line(
                hourly_data,
                x='hour',
                y='Total_consumption',
                title='Average Hourly Consumption',
                labels={'hour': 'Hour of Day', 'Total_consumption': 'Average kWh per 5-min'},
                color_discrete_sequence=['#667eea']
            )
            
            # Add peak hour shading
            fig_hourly.add_vrect(
                x0=12, x1=20,
                fillcolor="red", opacity=0.1,
                annotation_text="Peak Hours (12-20)",
                annotation_position="top left"
            )
            
            fig_hourly.update_layout(height=400, font=dict(size=14))
            st.plotly_chart(fig_hourly, use_container_width=True)
            
            # Peak hours analysis
            peak_hours = hourly_data[(hourly_data['hour'] >= 12) & (hourly_data['hour'] <= 20)]
            offpeak_hours = hourly_data[(hourly_data['hour'] < 12) | (hourly_data['hour'] > 20)]
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"""
                <div class="status-card warning">
                    <div class="metric-value">{peak_hours['Total_consumption'].mean():.3f}</div>
                    <div class="metric-label">Peak Hour Average</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="status-card excellent">
                    <div class="metric-value">{offpeak_hours['Total_consumption'].mean():.3f}</div>
                    <div class="metric-label">Off-Peak Hour Average</div>
                </div>
                """, unsafe_allow_html=True)
        
        elif view_type == "Peak vs Off-Peak":
            st.markdown("### ⚡ Peak vs Off-Peak Comparison")
            
            peak_data = filtered_df[filtered_df['is_peak']]
            offpeak_data = filtered_df[~filtered_df['is_peak']]
            
            col1, col2 = st.columns(2)
            
            with col1:
                peak_cost = peak_data['Total_cost'].sum()
                offpeak_cost = offpeak_data['Total_cost'].sum()
                
                fig_cost = go.Figure(data=[
                    go.Pie(
                        labels=['Peak Cost', 'Off-Peak Cost'],
                        values=[peak_cost, offpeak_cost],
                        hole=0.6,
                        marker_colors=['#e74c3c', '#27ae60'],
                        textinfo='label+percent+value',
                        textfont_size=12
                    )
                ])
                fig_cost.update_layout(
                    title=f"Cost Breakdown (£{peak_cost + offpeak_cost:.2f})",
                    height=350,
                    font=dict(size=14)
                )
                st.plotly_chart(fig_cost, use_container_width=True)
            
            with col2:
                peak_energy = peak_data['Total_consumption'].sum()
                offpeak_energy = offpeak_data['Total_consumption'].sum()
                
                fig_energy = go.Figure(data=[
                    go.Bar(
                        x=['Peak Energy', 'Off-Peak Energy'],
                        y=[peak_energy, offpeak_energy],
                        marker_color=['#e74c3c', '#27ae60'],
                        text=[f'{peak_energy:.1f} kWh', f'{offpeak_energy:.1f} kWh'],
                        textposition='auto',
                    )
                ])
                fig_energy.update_layout(
                    title=f"Energy Usage ({peak_energy + offpeak_energy:.1f} kWh)",
                    yaxis_title="Energy (kWh)",
                    height=350,
                    font=dict(size=14)
                )
                st.plotly_chart(fig_energy, use_container_width=True)
            
            # Summary statistics
            st.markdown("### 📈 Key Insights")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                peak_pct = (peak_cost / (peak_cost + offpeak_cost)) * 100
                st.markdown(f"""
                <div class="status-card {'danger' if peak_pct > 60 else 'warning' if peak_pct > 40 else 'excellent'}">
                    <div class="metric-value">{peak_pct:.1f}%</div>
                    <div class="metric-label">Peak Cost Share</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                peak_rate = peak_cost / peak_energy if peak_energy > 0 else 0
                offpeak_rate = offpeak_cost / offpeak_energy if offpeak_energy > 0 else 0
                rate_premium = ((peak_rate - offpeak_rate) / offpeak_rate) * 100
                
                st.markdown(f"""
                <div class="status-card {'danger' if rate_premium > 100 else 'warning' if rate_premium > 50 else 'excellent'}">
                    <div class="metric-value">{rate_premium:.0f}%</div>
                    <div class="metric-label">Peak Rate Premium</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown(f"""
                <div class="status-card good">
                    <div class="metric-value">£{peak_rate:.3f}</div>
                    <div class="metric-label">Peak Rate</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col4:
                st.markdown(f"""
                <div class="status-card excellent">
                    <div class="metric-value">£{offpeak_rate:.3f}</div>
                    <div class="metric-label">Off-Peak Rate</div>
                </div>
                """, unsafe_allow_html=True)
        
        elif view_type == "Cost Analysis":
            st.markdown("### 💰 Cost Analysis")
            
            # Daily cost trend
            daily_cost = filtered_df.groupby('date')['Total_cost'].sum().reset_index()
            
            fig_trend = px.line(
                daily_cost,
                x='date',
                y='Total_cost',
                title='Daily Cost Trend',
                labels={'date': 'Date', 'Total_cost': 'Daily Cost (£)'},
                color_discrete_sequence=['#667eea']
            )
            
            fig_trend.update_layout(height=400, font=dict(size=14))
            st.plotly_chart(fig_trend, use_container_width=True)
            
            # Cost statistics
            total_cost = filtered_df['Total_cost'].sum()
            avg_daily_cost = total_cost / len(daily_cost)
            max_daily_cost = daily_cost['Total_cost'].max()
            min_daily_cost = daily_cost['Total_cost'].min()
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown(f"""
                <div class="status-card good">
                    <div class="metric-value">£{total_cost:.2f}</div>
                    <div class="metric-label">Total Cost</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="status-card good">
                    <div class="metric-value">£{avg_daily_cost:.2f}</div>
                    <div class="metric-label">Daily Average</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown(f"""
                <div class="status-card warning">
                    <div class="metric-value">£{max_daily_cost:.2f}</div>
                    <div class="metric-label">Highest Day</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col4:
                st.markdown(f"""
                <div class="status-card excellent">
                    <div class="metric-value">£{min_daily_cost:.2f}</div>
                    <div class="metric-label">Lowest Day</div>
                </div>
                """, unsafe_allow_html=True)
        
        else:  # Usage Patterns
            st.markdown("### 📊 Usage Patterns")
            
            # Day of week analysis
            filtered_df['day_of_week'] = filtered_df['timestamp_min_artificial'].dt.day_name()
            
            weekday_cost = filtered_df[filtered_df['day_of_week'].isin(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'])]['Total_cost'].sum()
            weekend_cost = filtered_df[filtered_df['day_of_week'].isin(['Saturday', 'Sunday'])]['Total_cost'].sum()
            
            col1, col2 = st.columns(2)
            
            with col1:
                fig_weekday = go.Figure(data=[
                    go.Pie(
                        labels=['Weekday Cost', 'Weekend Cost'],
                        values=[weekday_cost, weekend_cost],
                        hole=0.6,
                        marker_colors=['#667eea', '#764ba2'],
                        textinfo='label+percent+value',
                        textfont_size=12
                    )
                ])
                fig_weekday.update_layout(
                    title=f"Weekday vs Weekend Cost (£{weekday_cost + weekend_cost:.2f})",
                    height=350,
                    font=dict(size=14)
                )
                st.plotly_chart(fig_weekday, use_container_width=True)
            
            with col2:
                # Hourly pattern heatmap
                hourly_pattern = filtered_df.groupby(['day_of_week', 'hour'])['Total_consumption'].mean().reset_index()
                
                fig_heatmap = px.density_heatmap(
                    hourly_pattern,
                    x='hour',
                    y='day_of_week',
                    z='Total_consumption',
                    title='Usage Heatmap',
                    color_continuous_scale='Viridis',
                    labels={'Total_consumption': 'Average kWh'}
                )
                
                fig_heatmap.update_layout(height=350, font=dict(size=14))
                st.plotly_chart(fig_heatmap, use_container_width=True)

elif st.session_state.current_tab == 'appliances':
    st.markdown("## 🔌 Appliances & Services")
    
    # Get current data
    if 'current_data' not in st.session_state:
        df_current = df_a
    else:
        df_current = st.session_state.current_data
    
    # Appliance overview
    st.markdown("### 📊 Appliance Overview")
    
    if 'current_data' in st.session_state and st.session_state.home_type == 'high_bill':
        appliances_data = [
            {'name': 'Boiler', 'icon': '🔥', 'consumption': df_current['Boiler_consumption'].sum(), 'cost': df_current['Boiler_cost'].sum(), 'units': 'kWh'},
            {'name': 'Fridge', 'icon': '❄️', 'consumption': df_current['Fridge_consumption'].sum(), 'cost': df_current['Fridge_cost'].sum(), 'units': 'kWh'},
            {'name': 'Lights & Entertainment', 'icon': '💡', 'consumption': df_current['LightsEntertainment_consumption'].sum(), 'cost': df_current['LightsEntertainment_cost'].sum(), 'units': 'kWh'},
            {'name': 'Washing Machine', 'icon': '🧺', 'consumption': df_current['WashingMachine_consumption'].sum(), 'cost': df_current['WashingMachine_cost'].sum(), 'units': 'kWh'},
            {'name': 'Dishwasher', 'icon': '🍽️', 'consumption': df_current['Dishwasher_consumption'].sum(), 'cost': df_current['Dishwasher_cost'].sum(), 'units': 'kWh'},
            {'name': 'Standby', 'icon': '🔌', 'consumption': df_current['Standby_consumption'].sum(), 'cost': df_current['Standby_cost'].sum(), 'units': 'kWh'}
        ]
    else:
        appliances_data = [
            {'name': 'Cooking', 'icon': '👨‍🍳', 'consumption': df_current['Cooking_consumption'].sum(), 'cost': df_current['Cooking_cost'].sum(), 'units': 'kWh'},
            {'name': 'Dishwasher', 'icon': '🍽️', 'consumption': df_current['Dishwasher_consumption'].sum(), 'cost': df_current['Dishwasher_cost'].sum(), 'units': 'kWh'},
            {'name': 'Washing Machine', 'icon': '🧺', 'consumption': df_current['WashingMachine_consumption'].sum(), 'cost': df_current['WashingMachine_cost'].sum(), 'units': 'kWh'},
            {'name': 'Fridge', 'icon': '❄️', 'consumption': df_current['Fridge_consumption'].sum(), 'cost': df_current['Fridge_cost'].sum(), 'units': 'kWh'},
            {'name': 'Standby', 'icon': '🔌', 'consumption': df_current['Standby_consumption'].sum(), 'cost': df_current['Standby_cost'].sum(), 'units': 'kWh'}
        ]
    
    # Sort by cost
    appliances_data.sort(key=lambda x: x['cost'], reverse=True)
    
    # Display appliance cards
    cols = st.columns(3)
    for i, appliance in enumerate(appliances_data):
        with cols[i % 3]:
            # Determine status based on cost
            if appliance['cost'] > 40:
                status_class = "danger"
                efficiency = "Very Expensive"
            elif appliance['cost'] > 20:
                status_class = "warning"
                efficiency = "Expensive"
            elif appliance['cost'] > 10:
                status_class = "good"
                efficiency = "Moderate"
            else:
                status_class = "excellent"
                efficiency = "Efficient"
            
            st.markdown(f"""
            <div class="appliance-card">
                <div class="appliance-icon">{appliance['icon']}</div>
                <div class="appliance-name">{appliance['name']}</div>
                <div class="appliance-usage">{appliance['consumption']:.1f} {appliance['units']} • £{appliance['cost']:.2f}</div>
                <div class="metric-change {'negative' if 'Expensive' in efficiency else 'positive'}">{efficiency}</div>
            </div>
            """, unsafe_allow_html=True)
    
    # Appliance cost breakdown
    st.markdown("### 💰 Cost Breakdown by Appliance")
    
    appliance_names = [app['name'] for app in appliances_data]
    appliance_costs = [app['cost'] for app in appliances_data]
    
    fig_pie = px.pie(
        values=appliance_costs,
        names=appliance_names,
        title='Cost Distribution by Appliance',
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    
    fig_pie.update_traces(textposition='inside', textinfo='percent+label')
    fig_pie.update_layout(height=500, font=dict(size=14))
    st.plotly_chart(fig_pie, use_container_width=True)
    
    # Detailed appliance analysis
    st.markdown("### 📈 Detailed Analysis")
    
    selected_appliance = st.selectbox(
        "Select Appliance for Detailed Analysis:",
        [app['name'] for app in appliances_data],
        help="Choose an appliance to see detailed usage patterns"
    )
    
    # Get appliance data
    appliance_col_map = {
        'Boiler': 'Boiler_consumption',
        'Fridge': 'Fridge_consumption',
        'Lights & Entertainment': 'LightsEntertainment_consumption',
        'Washing Machine': 'WashingMachine_consumption',
        'Dishwasher': 'Dishwasher_consumption',
        'Cooking': 'Cooking_consumption',
        'Standby': 'Standby_consumption'
    }
    
    if selected_appliance in appliance_col_map:
        col_name = appliance_col_map[selected_appliance]
        
        # Hourly pattern
        hourly_usage = df_current.groupby('hour')[col_name].mean().reset_index()
        
        fig_hourly = px.line(
            hourly_usage,
            x='hour',
            y=col_name,
            title=f'{selected_appliance} - Hourly Usage Pattern',
            labels={'hour': 'Hour of Day', col_name: 'Average Consumption (kWh)'},
            color_discrete_sequence=['#667eea']
        )
        
        fig_hourly.update_layout(height=400, font=dict(size=14))
        st.plotly_chart(fig_hourly, use_container_width=True)
        
        # Peak vs off-peak comparison
        peak_usage = df_current[df_current['is_peak']][col_name].sum()
        offpeak_usage = df_current[~df_current['is_peak']][col_name].sum()
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"""
            <div class="status-card good">
                <div class="metric-value">{peak_usage:.1f}</div>
                <div class="metric-label">Peak Usage (kWh)</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="status-card excellent">
                <div class="metric-value">{offpeak_usage:.1f}</div>
                <div class="metric-label">Off-Peak Usage (kWh)</div>
            </div>
            """, unsafe_allow_html=True)

elif st.session_state.current_tab == 'simulate':
    st.markdown("## 🎮 Simulations & Scenarios")
    
    st.markdown("### 💡 Try Different Scenarios")
    
    # Get current data
    if 'current_data' not in st.session_state:
        df_current = df_a
    else:
        df_current = st.session_state.current_data
    
    # Simulation panel
    st.markdown("""
    <div class="simulation-panel">
        <h3>🎮 Configure Your Scenario</h3>
        <p>See how different changes affect your electricity bill</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Scenario type
    scenario_type = st.selectbox(
        "What do you want to simulate?",
        ["Change Usage Timing", "Upgrade Appliances", "Reduce Consumption", "Compare Scenarios"],
        help="Choose the type of simulation you want to run"
    )
    
    if scenario_type == "Change Usage Timing":
        st.markdown("#### ⏰ Change Usage Timing")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Current Peak Usage**")
            if len(df_current) > 0:
                peak_cost = df_current[df_current['is_peak']]['Total_cost'].sum()
                peak_energy = df_current[df_current['is_peak']]['Total_consumption'].sum()
                
                st.markdown(f"""
                <div class="status-card warning">
                    <div class="metric-value">£{peak_cost:.2f}</div>
                    <div class="metric-label">Peak Time Cost</div>
                </div>
                """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("**Shift to Off-Peak**")
            shift_percentage = st.slider(
                "Percentage to shift to off-peak:",
                min_value=0, max_value=100, value=50, step=5,
                help="What percentage of peak usage should be moved to off-peak?"
            )
            
            # Calculate savings
            rate_savings_factor = 0.5  # Assume 50% rate difference
            potential_savings = peak_cost * (shift_percentage / 100) * rate_savings_factor
            
            st.markdown(f"""
            <div class="status-card excellent">
                <div class="metric-value">£{potential_savings:.2f}</div>
                <div class="metric-label">Potential Monthly Savings</div>
            </div>
            """, unsafe_allow_html=True)
        
        # Results
        if shift_percentage > 0:
            new_peak_cost = peak_cost * (1 - shift_percentage / 100)
            new_total_cost = df_current['Total_cost'].sum() - potential_savings
            
            st.markdown("#### 📊 Scenario Results")
            
            col1, col2 = st.columns(2)
            
            with col1:
                fig_before = go.Figure(data=[
                    go.Pie(
                        labels=['Peak Cost', 'Off-Peak Cost'],
                        values=[peak_cost, df_current[~df_current['is_peak']]['Total_cost'].sum()],
                        hole=0.6,
                        marker_colors=['#e74c3c', '#27ae60'],
                        textinfo='label+percent',
                        textfont_size=12
                    )
                ])
                fig_before.update_layout(
                    title="Before: Current Usage",
                    height=300,
                    font=dict(size=14)
                )
                st.plotly_chart(fig_before, use_container_width=True)
            
            with col2:
                fig_after = go.Figure(data=[
                    go.Pie(
                        labels=['Peak Cost', 'Off-Peak Cost'],
                        values=[new_peak_cost, df_current[~df_current['is_peak']]['Total_cost'].sum() + (peak_cost - new_peak_cost)],
                        hole=0.6,
                        marker_colors=['#e74c3c', '#27ae60'],
                        textinfo='label+percent',
                        textfont_size=12
                    )
                ])
                fig_after.update_layout(
                    title=f"After: {shift_percentage}% Shifted",
                    height=300,
                    font=dict(size=14)
                )
                st.plotly_chart(fig_after, use_container_width=True)
            
            st.markdown(f"""
            <div class="alert alert-success">
                <h4>💰 Your Results:</h4>
                <p><strong>Monthly Savings:</strong> £{potential_savings:.2f}</p>
                <p><strong>Annual Savings:</strong> £{potential_savings * 12:.2f}</p>
                <p><strong>New Monthly Bill:</strong> £{new_total_cost:.2f}</p>
                <p><strong>Bill Reduction:</strong> {(potential_savings / df_current['Total_cost'].sum() * 100):.1f}%</p>
            </div>
            """, unsafe_allow_html=True)
    
    elif scenario_type == "Upgrade Appliances":
        st.markdown("#### 🔧 Upgrade Appliances")
        
        if 'current_data' in st.session_state and st.session_state.home_type == 'high_bill':
            col1, col2 = st.columns(2)
            
            with col1:
                fridge_upgrade = st.slider(
                    "Fridge Efficiency Improvement (%):",
                    min_value=0, max_value=75, value=50, step=5,
                    help="How much more efficient should your new fridge be?"
                )
                
                current_fridge_cost = df_current['Fridge_cost'].sum()
                fridge_savings = current_fridge_cost * (fridge_upgrade / 100)
                
                st.markdown(f"""
                <div class="status-card excellent">
                    <div class="metric-value">£{fridge_savings:.2f}</div>
                    <div class="metric-label">Fridge Monthly Savings</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                boiler_upgrade = st.slider(
                    "Boiler Efficiency Improvement (%):",
                    min_value=0, max_value=30, value=15, step=5,
                    help="How much more efficient should your boiler be?"
                )
                
                current_boiler_cost = df_current['Boiler_cost'].sum()
                boiler_savings = current_boiler_cost * (boiler_upgrade / 100)
                
                st.markdown(f"""
                <div class="status-card excellent">
                    <div class="metric-value">£{boiler_savings:.2f}</div>
                    <div class="metric-label">Boiler Monthly Savings</div>
                </div>
                """, unsafe_allow_html=True)
            
            total_upgrade_savings = fridge_savings + boiler_savings
            
            st.markdown(f"""
            <div class="alert alert-success">
                <h4>💰 Upgrade Results:</h4>
                <p><strong>Total Monthly Savings:</strong> £{total_upgrade_savings:.2f}</p>
                <p><strong>Annual Savings:</strong> £{total_upgrade_savings * 12:.2f}</p>
                <p><strong>New Monthly Bill:</strong> £{df_current['Total_cost'].sum() - total_upgrade_savings:.2f}</p>
                <p><strong>Investment Payback:</strong> ~{1000 / total_upgrade_savings:.0f} months (assuming £1000 investment)</p>
            </div>
            """, unsafe_allow_html=True)
        
        else:
            st.markdown("""
            <div class="alert alert-info">
                <h4>💡 For Your Home Type:</h4>
                <p>Appliance upgrades can still help, but your biggest savings come from changing when you use electricity.</p>
                <p>Consider upgrading to energy-efficient models when it's time to replace appliances.</p>
            </div>
            """, unsafe_allow_html=True)
    
    elif scenario_type == "Reduce Consumption":
        st.markdown("#### 📉 Reduce Overall Consumption")
        
        reduction_percentage = st.slider(
            "Target Consumption Reduction (%):",
            min_value=0, max_value=50, value=20, step=5,
            help="By what percentage do you want to reduce your electricity consumption?"
        )
        
        current_bill = df_current['Total_cost'].sum()
        current_energy = df_current['Total_consumption'].sum()
        
        reduction_savings = current_bill * (reduction_percentage / 100)
        new_energy = current_energy * (1 - reduction_percentage / 100)
        
        st.markdown(f"""
        <div class="alert alert-success">
            <h4>💰 Reduction Results:</h4>
            <p><strong>Monthly Savings:</strong> £{reduction_savings:.2f}</p>
            <p><strong>Annual Savings:</strong> £{reduction_savings * 12:.2f}</p>
            <p><strong>New Monthly Bill:</strong> £{current_bill - reduction_savings:.2f}</p>
            <p><strong>New Energy Usage:</strong> {new_energy:.0f} kWh (reduced by {reduction_percentage}%)</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("#### 🎯 How to Achieve This Reduction:")
        
        if reduction_percentage <= 10:
            st.markdown("""
            <div class="alert alert-info">
                <h4>Easy Changes (10% reduction):</h4>
                <ul>
                    <li>Turn off lights when leaving rooms</li>
                    <li>Unplug chargers when not in use</li>
                    <li>Use energy-saving modes on devices</li>
                    <li>Wash clothes in cold water</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
        elif reduction_percentage <= 25:
            st.markdown("""
            <div class="alert alert-info">
                <h4>Moderate Changes (25% reduction):</h4>
                <ul>
                    <li>All easy changes above</li>
                    <li>Reduce standby power with smart plugs</li>
                    <li>Use shorter shower times</li>
                    <li>Cook with microwave instead of oven</li>
                    <li>Air dry clothes instead of tumble dryer</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="alert alert-info">
                <h4>Significant Changes (50% reduction):</h4>
                <ul>
                    <li>All moderate changes above</li>
                    <li>Upgrade to energy-efficient appliances</li>
                    <li>Improve home insulation</li>
                    <li>Install solar panels or renewable energy</li>
                    <li>Consider lifestyle changes in energy usage</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
    
    else:  # Compare Scenarios
        st.markdown("#### 📊 Compare Different Scenarios")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Scenario 1: Timing Changes**")
            timing_shift = st.slider("Peak to off-peak shift:", 0, 100, 50, 5, key="timing1")
            
            peak_cost = df_current[df_current['is_peak']]['Total_cost'].sum()
            timing_savings = peak_cost * (timing_shift / 100) * 0.5
        
        with col2:
            st.markdown("**Scenario 2: Consumption Reduction**")
            consumption_reduction = st.slider("Usage reduction:", 0, 50, 20, 5, key="consumption1")
            
            consumption_savings = df_current['Total_cost'].sum() * (consumption_reduction / 100)
        
        # Results comparison
        current_bill = df_current['Total_cost'].sum()
        scenario1_bill = current_bill - timing_savings
        scenario2_bill = current_bill - consumption_savings
        
        # Comparison chart
        fig_compare = go.Figure(data=[
            go.Bar(
                name='Current',
                x=['Current Bill', 'Scenario 1', 'Scenario 2'],
                y=[current_bill, scenario1_bill, scenario2_bill],
                marker_color=['#7f8c8d', '#3498db', '#27ae60']
            )
        ])
        
        fig_compare.update_layout(
            title='Scenario Comparison',
            yaxis_title='Monthly Bill (£)',
            height=400,
            font=dict(size=14)
        )
        
        st.plotly_chart(fig_compare, use_container_width=True)
        
        # Best scenario recommendation
        best_scenario = "Scenario 1" if timing_savings > consumption_savings else "Scenario 2"
        best_savings = max(timing_savings, consumption_savings)
        
        st.markdown(f"""
        <div class="alert alert-success">
            <h4>🏆 Best Scenario: {best_scenario}</h4>
            <p><strong>Recommended Monthly Savings:</strong> £{best_savings:.2f}</p>
            <p><strong>Annual Savings:</strong> £{best_savings * 12:.2f}</p>
            <p><strong>Bill Reduction:</strong> {(best_savings / current_bill * 100):.1f}%</p>
        </div>
        """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #7f8c8d; margin: 2rem 0;">
    <h3>🏠 Your Smart Home Energy Assistant</h3>
    <p>Making energy saving simple, visual, and actionable for everyone.</p>
    <p><strong>Check back daily for the best times to use electricity!</strong></p>
</div>
""", unsafe_allow_html=True)

# Run the app
if __name__ == "__main__":
    st.write("")
