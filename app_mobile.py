import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Mobile-First Configuration
st.set_page_config(
    page_title="My Electricity Bill",
    page_icon="⚡",
    layout="centered",  # Better for mobile
    initial_sidebar_state="collapsed"
)

# Mobile-First Styling - Thumb-friendly, large touch targets
st.markdown("""
<style>
    /* Mobile-first design */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
        -webkit-tap-highlight-color: transparent;
    }
    
    /* Hide streamlit elements for mobile */
    .stSelectbox > div > div > select,
    .stSlider > div > div > div,
    .stButton > button {
        font-size: 16px !important; /* Prevents zoom on iOS */
        min-height: 44px !important; /* Apple's minimum touch target */
    }
    
    /* Mobile header */
    .mobile-header {
        background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
        padding: 1.5rem 1rem;
        border-radius: 0 0 2rem 2rem;
        color: white;
        text-align: center;
        margin-bottom: 1rem;
        box-shadow: 0 4px 20px rgba(79, 70, 229, 0.3);
    }
    
    .mobile-header h1 {
        font-size: 2rem;
        font-weight: 700;
        margin: 0;
        line-height: 1.2;
    }
    
    .mobile-header p {
        font-size: 1rem;
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
    }
    
    /* Large touch-friendly cards */
    .mobile-card {
        background: white;
        border-radius: 1.5rem;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 2px 15px rgba(0,0,0,0.08);
        border: 1px solid #f0f0f0;
        transition: all 0.2s ease;
        min-height: 80px; /* Minimum touch target */
    }
    
    .mobile-card:active {
        transform: scale(0.98);
        box-shadow: 0 1px 10px rgba(0,0,0,0.12);
    }
    
    /* Status colors for mobile */
    .mobile-card.high-bill {
        border-left: 6px solid #EF4444;
        background: linear-gradient(135deg, #ffffff 0%, #FEF2F2 100%);
    }
    
    .mobile-card.medium-bill {
        border-left: 6px solid #F59E0B;
        background: linear-gradient(135deg, #ffffff 0%, #FFFBEB 100%);
    }
    
    .mobile-card.low-bill {
        border-left: 6px solid #10B981;
        background: linear-gradient(135deg, #ffffff 0%, #F0FDF4 100%);
    }
    
    /* Big, readable metrics */
    .big-metric {
        font-size: 2.5rem;
        font-weight: 700;
        line-height: 1;
        margin: 0;
    }
    
    .big-metric.bill {
        color: #1F2937;
    }
    
    .big-metric.units {
        color: #4F46E5;
    }
    
    .big-metric.savings {
        color: #10B981;
    }
    
    .metric-label {
        font-size: 1rem;
        color: #6B7280;
        margin: 0.5rem 0 0 0;
        font-weight: 500;
    }
    
    .metric-subtitle {
        font-size: 0.875rem;
        color: #9CA3AF;
        margin: 0.25rem 0 0 0;
    }
    
    /* Quick action buttons */
    .quick-action {
        background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
        color: white;
        border: none;
        padding: 1.25rem;
        border-radius: 1rem;
        font-size: 1.1rem;
        font-weight: 600;
        text-align: center;
        margin: 0.5rem 0;
        cursor: pointer;
        transition: all 0.2s ease;
        min-height: 60px;
        display: flex;
        align-items: center;
        justify-content: center;
        text-decoration: none;
    }
    
    .quick-action:active {
        transform: scale(0.98);
        box-shadow: 0 2px 10px rgba(79, 70, 229, 0.4);
    }
    
    .quick-action.secondary {
        background: white;
        color: #4F46E5;
        border: 2px solid #4F46E5;
    }
    
    /* Status indicator */
    .status-badge {
        display: inline-block;
        padding: 0.5rem 1rem;
        border-radius: 2rem;
        font-size: 0.875rem;
        font-weight: 600;
        margin: 0.5rem 0;
    }
    
    .status-badge.peak {
        background: #FEE2E2;
        color: #DC2626;
    }
    
    .status-badge.offpeak {
        background: #D1FAE5;
        color: #059669;
    }
    
    /* Progress bars */
    .progress-bar {
        background: #E5E7EB;
        border-radius: 1rem;
        height: 0.75rem;
        overflow: hidden;
        margin: 1rem 0;
    }
    
    .progress-fill {
        height: 100%;
        border-radius: 1rem;
        transition: width 0.5s ease;
    }
    
    .progress-fill.low {
        background: linear-gradient(90deg, #10B981, #34D399);
    }
    
    .progress-fill.medium {
        background: linear-gradient(90deg, #F59E0B, #FCD34D);
    }
    
    .progress-fill.high {
        background: linear-gradient(90deg, #EF4444, #F87171);
    }
    
    /* Alert boxes */
    .mobile-alert {
        padding: 1.25rem;
        border-radius: 1rem;
        margin: 1rem 0;
        font-weight: 500;
        border-left: 4px solid;
    }
    
    .mobile-alert.danger {
        background: #FEF2F2;
        color: #991B1B;
        border-left-color: #EF4444;
    }
    
    .mobile-alert.success {
        background: #F0FDF4;
        color: #065F46;
        border-left-color: #10B981;
    }
    
    .mobile-alert.warning {
        background: #FFFBEB;
        color: #92400E;
        border-left-color: #F59E0B;
    }
    
    /* Bottom navigation */
    .bottom-nav {
        position: fixed;
        bottom: 0;
        left: 0;
        right: 0;
        background: white;
        border-top: 1px solid #E5E7EB;
        padding: 1rem 0;
        display: flex;
        justify-content: space-around;
        box-shadow: 0 -2px 10px rgba(0,0,0,0.1);
        z-index: 1000;
    }
    
    .nav-item {
        display: flex;
        flex-direction: column;
        align-items: center;
        padding: 0.5rem;
        cursor: pointer;
        transition: all 0.2s ease;
        min-width: 60px;
    }
    
    .nav-item:active {
        transform: scale(0.95);
    }
    
    .nav-item.active {
        color: #4F46E5;
    }
    
    .nav-icon {
        font-size: 1.5rem;
        margin-bottom: 0.25rem;
    }
    
    .nav-label {
        font-size: 0.75rem;
        font-weight: 500;
    }
    
    /* Appliance cards */
    .appliance-card {
        background: white;
        border-radius: 1rem;
        padding: 1.25rem;
        margin: 0.75rem 0;
        border: 1px solid #F3F4F6;
        transition: all 0.2s ease;
    }
    
    .appliance-card:active {
        transform: scale(0.98);
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }
    
    .appliance-header {
        display: flex;
        align-items: center;
        margin-bottom: 1rem;
    }
    
    .appliance-icon {
        font-size: 2rem;
        margin-right: 1rem;
    }
    
    .appliance-name {
        font-weight: 600;
        color: #1F2937;
        font-size: 1.1rem;
    }
    
    .appliance-cost {
        font-size: 1.25rem;
        font-weight: 700;
        color: #4F46E5;
        margin: 0.5rem 0;
    }
    
    .appliance-usage {
        font-size: 0.875rem;
        color: #6B7280;
    }
    
    /* Quick stats */
    .quick-stats {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 1rem;
        margin: 1rem 0;
    }
    
    .stat-card {
        background: #F9FAFB;
        padding: 1rem;
        border-radius: 1rem;
        text-align: center;
    }
    
    .stat-value {
        font-size: 1.5rem;
        font-weight: 700;
        color: #1F2937;
    }
    
    .stat-label {
        font-size: 0.75rem;
        color: #6B7280;
        margin-top: 0.25rem;
    }
    
    /* Mobile charts */
    .mobile-chart {
        background: white;
        border-radius: 1rem;
        padding: 1rem;
        margin: 1rem 0;
        border: 1px solid #F3F4F6;
    }
    
    /* Responsive adjustments */
    @media (max-width: 640px) {
        .mobile-header h1 {
            font-size: 1.75rem;
        }
        
        .big-metric {
            font-size: 2rem;
        }
        
        .quick-stats {
            grid-template-columns: 1fr;
        }
    }
    
    /* Add padding for bottom nav */
    .content-wrapper {
        padding-bottom: 100px;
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

# Mobile-First Header
st.markdown("""
<div class="mobile-header">
    <h1>⚡ My Electricity Bill</h1>
    <p>Track, analyze, and save on your electricity</p>
</div>
""", unsafe_allow_html=True)

# Session state for navigation
if 'mobile_view' not in st.session_state:
    st.session_state.mobile_view = 'overview'

# Simple mobile navigation
col1, col2, col3, col4 = st.columns(4)

with col1:
    if st.button("📊", use_container_width=True, help="Overview"):
        st.session_state.mobile_view = 'overview'

with col2:
    if st.button("📈", use_container_width=True, help="Analysis"):
        st.session_state.mobile_view = 'analysis'

with col3:
    if st.button("🔌", use_container_width=True, help="Appliances"):
        st.session_state.mobile_view = 'appliances'

with col4:
    if st.button("💡", use_container_width=True, help="Save Money"):
        st.session_state.mobile_view = 'savings'

# Content wrapper for bottom nav padding
st.markdown('<div class="content-wrapper">', unsafe_allow_html=True)

# Main content based on view
if st.session_state.mobile_view == 'overview':
    # Select home type
    home_type = st.selectbox(
        "Select your home type:",
        ["📈 High Bill Home", "⏰ Wrong Time Home", "💡 Smart Saver"],
        help="Choose the option that best describes your electricity usage"
    )
    
    # Get data based on selection
    if "High Bill" in home_type:
        df_current = df_a
        current_bill = df_current['Total_cost'].sum()
        current_units = df_current['Total_consumption'].sum()
        card_class = "high-bill"
        bill_status = "High Bill"
        savings_potential = "£50-£85/month"
    elif "Wrong Time" in home_type:
        df_current = df_b
        current_bill = df_current['Total_cost'].sum()
        current_units = df_current['Total_consumption'].sum()
        card_class = "medium-bill"
        bill_status = "Wrong Timing"
        savings_potential = "£25-£40/month"
    else:
        df_current = df_b
        current_bill = df_current['Total_cost'].sum()
        current_units = df_current['Total_consumption'].sum()
        card_class = "low-bill"
        bill_status = "Good Control"
        savings_potential = "£10-£25/month"
    
    # Current status
    current_time = datetime.now()
    current_hour = current_time.hour
    current_day = current_time.strftime('%A')
    
    # Determine current tariff
    if current_day in ['Saturday', 'Sunday']:
        if 10 <= current_hour < 18:
            current_rate = 0.452
            is_peak = True
            status_text = "⚠️ Expensive Time"
            status_class = "peak"
        else:
            current_rate = 0.221
            is_peak = False
            status_text = "✅ Cheap Time"
            status_class = "offpeak"
    else:
        if 12 <= current_hour < 20:
            current_rate = 0.498
            is_peak = True
            status_text = "⚠️ Expensive Time"
            status_class = "peak"
        else:
            current_rate = 0.243
            is_peak = False
            status_text = "✅ Cheap Time"
            status_class = "offpeak"
    
    # Main metrics - Large and readable
    st.markdown(f"""
    <div class="mobile-card {card_class}">
        <div class="big-metric bill">£{current_bill:.2f}</div>
        <div class="metric-label">This Month's Bill</div>
        <div class="metric-subtitle">{bill_status}</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Quick stats
    st.markdown("### 📊 Quick Stats")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"""
        <div class="mobile-card">
            <div class="big-metric units">{current_units:.0f}</div>
            <div class="metric-label">Units Used</div>
            <div class="metric-subtitle">This month</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        avg_rate = current_bill / current_units if current_units > 0 else 0
        st.markdown(f"""
        <div class="mobile-card">
            <div class="big-metric">£{avg_rate:.3f}</div>
            <div class="metric-label">Per Unit</div>
            <div class="metric-subtitle">Average rate</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Current status
    st.markdown(f"""
    <div class="mobile-alert {'danger' if is_peak else 'success'}">
        <strong>{status_text}</strong><br>
        Electricity costs £{current_rate:.3f}/unit right now.
        {"Wait to use heavy appliances!" if is_peak else "Great time for laundry and dishes!"}
    </div>
    """, unsafe_allow_html=True)
    
    # Savings potential
    st.markdown(f"""
    <div class="mobile-card">
        <div class="big-metric savings">{savings_potential}</div>
        <div class="metric-label">You Could Save</div>
        <div class="metric-subtitle">Every month with simple changes</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Quick actions
    st.markdown("### 🚀 Quick Actions")
    
    if st.button("📱 See How to Save Money", use_container_width=True):
        st.session_state.mobile_view = 'savings'
        st.rerun()
    
    if st.button("📈 View Detailed Analysis", use_container_width=True):
        st.session_state.mobile_view = 'analysis'
        st.rerun()
    
    if st.button("🔌 Check Appliance Usage", use_container_width=True):
        st.session_state.mobile_view = 'appliances'
        st.rerun()

elif st.session_state.mobile_view == 'analysis':
    st.markdown("### 📈 Bill Analysis")
    
    # Get data
    if 'home_type' not in st.session_state:
        st.session_state.home_type = "📈 High Bill Home"
    
    if "High Bill" in st.session_state.home_type:
        df_current = df_a
    else:
        df_current = df_b
    
    # Time period selector
    period = st.selectbox(
        "Time Period:",
        ["This Month", "Last 7 Days", "Yesterday", "Today"],
        help="Choose period to analyze"
    )
    
    # Filter data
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
    else:  # This Month
        start_date = current_time.date().replace(day=1)
        end_date = current_time.date()
    
    df_current['date'] = df_current['timestamp_min_artificial'].dt.date
    filtered_df = df_current[(df_current['date'] >= start_date) & (df_current['date'] <= end_date)]
    
    if len(filtered_df) > 0:
        # Period summary
        period_bill = filtered_df['Total_cost'].sum()
        period_units = filtered_df['Total_consumption'].sum()
        
        st.markdown(f"""
        <div class="mobile-card">
            <div class="big-metric bill">£{period_bill:.2f}</div>
            <div class="metric-label">Bill for {period}</div>
            <div class="metric-subtitle">{period_units:.0f} units used</div>
        </div>
        """, unsafe_allow_html=True)
        
        # Peak vs off-peak
        peak_data = filtered_df[filtered_df['is_peak']]
        offpeak_data = filtered_df[~filtered_df['is_peak']]
        
        if len(peak_data) > 0 and len(offpeak_data) > 0:
            peak_cost = peak_data['Total_cost'].sum()
            offpeak_cost = offpeak_data['Total_cost'].sum()
            peak_pct = (peak_cost / (peak_cost + offpeak_cost)) * 100
            
            st.markdown("### ⚡ Peak vs Off-Peak")
            
            # Visual breakdown
            fig = go.Figure(data=[
                go.Pie(
                    labels=['Peak Time', 'Off-Peak Time'],
                    values=[peak_cost, offpeak_cost],
                    hole=0.6,
                    marker_colors=['#EF4444', '#10B981'],
                    textinfo='label+percent',
                    textfont_size=14
                )
            ])
            fig.update_layout(
                title=f"Peak Usage: {peak_pct:.0f}%",
                height=300,
                font=dict(size=14)
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Recommendations
            if peak_pct > 50:
                st.markdown(f"""
                <div class="mobile-alert danger">
                    <strong>⚠️ Too Much Peak Usage</strong><br>
                    {peak_pct:.0f}% of your bill comes from expensive peak times.<br>
                    <strong>Savings potential: £{(peak_cost * 0.5):.2f}/month</strong>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="mobile-alert success">
                    <strong>✅ Good Timing Control</strong><br>
                    Only {peak_pct:.0f}% of your bill comes from peak times.<br>
                    You're already saving money!
                </div>
                """, unsafe_allow_html=True)
        
        # Daily trend
        daily_cost = filtered_df.groupby('date')['Total_cost'].sum().reset_index()
        
        if len(daily_cost) > 1:
            fig_trend = px.line(
                daily_cost,
                x='date',
                y='Total_cost',
                title='Daily Cost Trend',
                labels={'date': 'Date', 'Total_cost': 'Cost (£)'},
                color_discrete_sequence=['#4F46E5']
            )
            fig_trend.update_layout(height=300, font=dict(size=14))
            st.plotly_chart(fig_trend, use_container_width=True)
    
    # Back button
    if st.button("🔙 Back to Overview", use_container_width=True):
        st.session_state.mobile_view = 'overview'
        st.rerun()

elif st.session_state.mobile_view == 'appliances':
    st.markdown("### 🔌 Appliance Usage")
    
    # Get data
    if 'home_type' not in st.session_state:
        st.session_state.home_type = "📈 High Bill Home"
    
    if "High Bill" in st.session_state.home_type:
        df_current = df_a
        appliances = [
            {'name': 'Boiler', 'icon': '🔥', 'cost': df_current['Boiler_cost'].sum(), 'usage': df_current['Boiler_consumption'].sum()},
            {'name': 'Fridge', 'icon': '❄️', 'cost': df_current['Fridge_cost'].sum(), 'usage': df_current['Fridge_consumption'].sum()},
            {'name': 'Lights & Entertainment', 'icon': '💡', 'cost': df_current['LightsEntertainment_cost'].sum(), 'usage': df_current['LightsEntertainment_consumption'].sum()},
            {'name': 'Washing Machine', 'icon': '🧺', 'cost': df_current['WashingMachine_cost'].sum(), 'usage': df_current['WashingMachine_consumption'].sum()},
            {'name': 'Dishwasher', 'icon': '🍽️', 'cost': df_current['Dishwasher_cost'].sum(), 'usage': df_current['Dishwasher_consumption'].sum()},
            {'name': 'Standby', 'icon': '🔌', 'cost': df_current['Standby_cost'].sum(), 'usage': df_current['Standby_consumption'].sum()}
        ]
    else:
        df_current = df_b
        appliances = [
            {'name': 'Cooking', 'icon': '👨‍🍳', 'cost': df_current['Cooking_cost'].sum(), 'usage': df_current['Cooking_consumption'].sum()},
            {'name': 'Dishwasher', 'icon': '🍽️', 'cost': df_current['Dishwasher_cost'].sum(), 'usage': df_current['Dishwasher_consumption'].sum()},
            {'name': 'Washing Machine', 'icon': '🧺', 'cost': df_current['WashingMachine_cost'].sum(), 'usage': df_current['WashingMachine_consumption'].sum()},
            {'name': 'Fridge', 'icon': '❄️', 'cost': df_current['Fridge_cost'].sum(), 'usage': df_current['Fridge_consumption'].sum()},
            {'name': 'Standby', 'icon': '🔌', 'cost': df_current['Standby_cost'].sum(), 'usage': df_current['Standby_consumption'].sum()}
        ]
    
    # Sort by cost
    appliances.sort(key=lambda x: x['cost'], reverse=True)
    
    # Show appliance cards
    for appliance in appliances:
        # Determine efficiency
        if appliance['cost'] > 30:
            efficiency = "Very Expensive"
            color = "#EF4444"
        elif appliance['cost'] > 15:
            efficiency = "Expensive"
            color = "#F59E0B"
        elif appliance['cost'] > 8:
            efficiency = "Moderate"
            color = "#6B7280"
        else:
            efficiency = "Efficient"
            color = "#10B981"
        
        st.markdown(f"""
        <div class="appliance-card">
            <div class="appliance-header">
                <div class="appliance-icon">{appliance['icon']}</div>
                <div class="appliance-name">{appliance['name']}</div>
            </div>
            <div class="appliance-cost">£{appliance['cost']:.2f}</div>
            <div class="appliance-usage">{appliance['usage']:.1f} units • {efficiency}</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Total breakdown chart
    appliance_names = [app['name'] for app in appliances]
    appliance_costs = [app['cost'] for app in appliances]
    
    fig = px.pie(
        values=appliance_costs,
        names=appliance_names,
        title='Cost by Appliance',
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    fig.update_traces(textposition='inside', textinfo='percent+label')
    fig.update_layout(height=400, font=dict(size=14))
    st.plotly_chart(fig, use_container_width=True)
    
    # Back button
    if st.button("🔙 Back to Overview", use_container_width=True):
        st.session_state.mobile_view = 'overview'
        st.rerun()

elif st.session_state.mobile_view == 'savings':
    st.markdown("### 💡 How to Save Money")
    
    # Get data
    if 'home_type' not in st.session_state:
        st.session_state.home_type = "📈 High Bill Home"
    
    if "High Bill" in st.session_state.home_type:
        st.markdown("""
        <div class="mobile-alert warning">
            <h4>🏠 For High Bill Homes</h4>
            <p>Your biggest savings come from using less electricity and upgrading appliances.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("#### 🎯 Top Priority Actions")
        
        savings_tips = [
            {'action': 'Replace old fridge', 'saving': '£30-£40/month', 'icon': '❄️'},
            {'action': 'Service or upgrade boiler', 'saving': '£10-£20/month', 'icon': '🔥'},
            {'action': 'Use appliances after 8pm', 'saving': '£5-£15/month', 'icon': '🕐'},
            {'action': 'Switch to LED bulbs', 'saving': '£3-£8/month', 'icon': '💡'}
        ]
        
    elif "Wrong Time" in st.session_state.home_type:
        st.markdown("""
        <div class="mobile-alert warning">
            <h4>⏰ For Wrong Time Homes</h4>
            <p>Your biggest savings come from using electricity at cheaper times.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("#### 🎯 Top Priority Actions")
        
        savings_tips = [
            {'action': 'Set dishwasher after 8pm', 'saving': '£8-£12/month', 'icon': '🍽️'},
            {'action': 'Cook earlier or use microwave', 'saving': '£10-£15/month', 'icon': '👨‍🍳'},
            {'action': 'Do laundry on weekends', 'saving': '£5-£8/month', 'icon': '🧺'},
            {'action': 'Check time before using oven', 'saving': '£3-£5/month', 'icon': '⏰'}
        ]
        
    else:
        st.markdown("""
        <div class="mobile-alert success">
            <h4>💡 For Smart Savers</h4>
            <p>You're already doing well! Here's how to save even more.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("#### 🎯 Additional Savings")
        
        savings_tips = [
            {'action': 'Consider smart plugs', 'saving': '£2-£5/month', 'icon': '🔌'},
            {'action': 'Upgrade when replacing appliances', 'saving': '£5-£15/month', 'icon': '🔄'},
            {'action': 'Monitor usage patterns', 'saving': '£2-£4/month', 'icon': '📊'},
            {'action': 'Get family involved', 'saving': '£3-£6/month', 'icon': '👨‍👩‍👧‍👦'}
        ]
    
    # Show savings tips
    for tip in savings_tips:
        st.markdown(f"""
        <div class="mobile-card">
            <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
                <span style="font-size: 1.5rem; margin-right: 1rem;">{tip['icon']}</span>
                <span style="font-weight: 600; font-size: 1.1rem;">{tip['action']}</span>
            </div>
            <div style="color: #10B981; font-weight: 600; font-size: 1.1rem;">{tip['saving']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Total savings
    total_min = 0
    total_max = 0
    
    # Make sure savings_tips exists
    if 'savings_tips' not in locals():
        savings_tips = []
    
    for tip in savings_tips:
        saving_str = tip['saving']
        if '£' in saving_str and '-' in saving_str:
            try:
                # Extract the range (e.g., "£30-£40/month")
                range_part = saving_str.split('£')[1]  # Get "30-£40/month"
                min_part = range_part.split('-')[0]   # Get "30"
                max_part = range_part.split('-')[1]   # Get "£40/month"
                
                # Clean up and convert
                min_val = int(min_part.strip())
                max_val = int(max_part.replace('£', '').replace('/month', '').strip())
                
                total_min += min_val
                total_max += max_val
            except (ValueError, IndexError):
                # Skip if parsing fails
                continue
    
    st.markdown(f"""
    <div class="mobile-card">
        <div class="big-metric savings">£{total_min}-{total_max}/month</div>
        <div class="metric-label">Total Potential Savings</div>
        <div class="metric-subtitle">£{total_min*12}-{total_max*12} per year!</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Quick calculator
    st.markdown("#### 🧮 Quick Savings Calculator")
    
    appliance = st.selectbox(
        "What do you want to run?",
        ["Washing Machine", "Dishwasher", "Oven", "Tumble Dryer"],
        help="Choose an appliance to see costs"
    )
    
    hours = st.slider(
        "How many hours?",
        min_value=0.5, max_value=3.0, value=1.0, step=0.5
    )
    
    # Calculate costs
    current_time = datetime.now()
    current_hour = current_time.hour
    current_day = current_time.strftime('%A')
    
    if current_day in ['Saturday', 'Sunday']:
        if 10 <= current_hour < 18:
            current_rate = 0.452
        else:
            current_rate = 0.221
    else:
        if 12 <= current_hour < 20:
            current_rate = 0.498
        else:
            current_rate = 0.243
    
    cheap_rate = 0.221 if current_day in ['Saturday', 'Sunday'] else 0.243
    
    power = {'Washing Machine': 2.0, 'Dishwasher': 1.8, 'Oven': 2.5, 'Tumble Dryer': 2.5}.get(appliance, 2.0)
    energy = power * hours
    
    cost_now = energy * current_rate
    cost_cheap = energy * cheap_rate
    savings = cost_now - cost_cheap
    
    st.markdown(f"""
    <div class="quick-stats">
        <div class="stat-card">
            <div class="stat-value">£{cost_now:.2f}</div>
            <div class="stat-label">If run now</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">£{cost_cheap:.2f}</div>
            <div class="stat-label">If wait for cheap time</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    if savings > 0:
        st.markdown(f"""
        <div class="mobile-alert success">
            <strong>💰 You could save £{savings:.2f} by waiting!</strong><br>
            Run {appliance} during cheap hours for maximum savings.
        </div>
        """, unsafe_allow_html=True)
    
    # Back button
    if st.button("🔙 Back to Overview", use_container_width=True):
        st.session_state.mobile_view = 'overview'
        st.rerun()

# Close content wrapper
st.markdown('</div>', unsafe_allow_html=True)

# Bottom navigation (visual only, since we can't actually fix position)
st.markdown("""
<div style="position: fixed; bottom: 0; left: 0; right: 0; background: white; border-top: 1px solid #E5E7EB; padding: 1rem 0; display: flex; justify-content: space-around; box-shadow: 0 -2px 10px rgba(0,0,0,0.1); z-index: 1000;">
    <div class="nav-item active">
        <div class="nav-icon">📊</div>
        <div class="nav-label">Overview</div>
    </div>
    <div class="nav-item">
        <div class="nav-icon">📈</div>
        <div class="nav-label">Analysis</div>
    </div>
    <div class="nav-item">
        <div class="nav-icon">🔌</div>
        <div class="nav-label">Appliances</div>
    </div>
    <div class="nav-item">
        <div class="nav-icon">💡</div>
        <div class="nav-label">Save</div>
    </div>
</div>
""", unsafe_allow_html=True)

# Run the app
if __name__ == "__main__":
    st.write("")
