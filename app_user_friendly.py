import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Set page configuration for better user experience
st.set_page_config(
    page_title="My Energy Savings",
    page_icon="💡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# User-friendly CSS with accessibility in mind
st.markdown("""
<style>
    /* Main styling */
    .big-header {
        font-size: 3rem;
        font-weight: bold;
        color: #2c3e50;
        text-align: center;
        margin-bottom: 1rem;
        font-family: 'Arial', sans-serif;
    }
    
    /* Simple, clear cards */
    .simple-card {
        background: white;
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin: 1rem 0;
        border-left: 5px solid #3498db;
    }
    
    /* Status indicators */
    .good-status {
        background: linear-gradient(135deg, #27ae60, #2ecc71);
        color: white;
        padding: 1.5rem;
        border-radius: 15px;
        text-align: center;
        font-size: 1.2rem;
        font-weight: bold;
        margin: 1rem 0;
    }
    
    .warning-status {
        background: linear-gradient(135deg, #f39c12, #e67e22);
        color: white;
        padding: 1.5rem;
        border-radius: 15px;
        text-align: center;
        font-size: 1.2rem;
        font-weight: bold;
        margin: 1rem 0;
    }
    
    .bad-status {
        background: linear-gradient(135deg, #e74c3c, #c0392b);
        color: white;
        padding: 1.5rem;
        border-radius: 15px;
        text-align: center;
        font-size: 1.2rem;
        font-weight: bold;
        margin: 1rem 0;
    }
    
    /* Action buttons */
    .action-button {
        background: linear-gradient(135deg, #3498db, #2980b9);
        color: white;
        padding: 1rem 2rem;
        border-radius: 10px;
        text-align: center;
        font-size: 1.1rem;
        font-weight: bold;
        margin: 0.5rem 0;
        cursor: pointer;
        text-decoration: none;
        display: block;
    }
    
    .action-button:hover {
        background: linear-gradient(135deg, #2980b9, #1f618d);
    }
    
    /* Money display */
    .money-display {
        font-size: 2.5rem;
        font-weight: bold;
        color: #27ae60;
        text-align: center;
    }
    
    .money-loss {
        color: #e74c3c;
    }
    
    /* Simple metric */
    .simple-metric {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        text-align: center;
        margin: 0.5rem 0;
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #2c3e50;
    }
    
    .metric-label {
        font-size: 1rem;
        color: #7f8c8d;
        margin-top: 0.5rem;
    }
    
    /* Recommendation box */
    .recommendation {
        background: linear-gradient(135deg, #f8f9fa, #e9ecef);
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1rem 0;
        border-left: 5px solid #3498db;
    }
    
    .recommendation h3 {
        color: #2c3e50;
        margin-bottom: 1rem;
    }
    
    /* Time display */
    .time-display {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2c3e50;
        text-align: center;
        margin: 1rem 0;
    }
    
    /* Hide streamlit defaults */
    .stSelectbox > div > div > select {
        font-size: 1.1rem;
    }
    
    .stSlider > div > div > div {
        font-size: 1.1rem;
    }
    
    /* Mobile responsiveness */
    @media (max-width: 768px) {
        .big-header {
            font-size: 2rem;
        }
        
        .simple-card {
            padding: 1rem;
        }
        
        .money-display {
            font-size: 2rem;
        }
    }
</style>
""", unsafe_allow_html=True)

# Load data
@st.cache_data
def load_data():
    df_a = pd.read_csv('data/household_a_consumption.csv', parse_dates=['timestamp_min_artificial'])
    df_b = pd.read_csv('data/household_b_consumption.csv', parse_dates=['timestamp_min_artificial'])
    df_tariff = pd.read_csv('data/tariff_table.csv', parse_dates=['day', 'start_time', 'end_time'])
    
    # Process data (simplified for user-friendliness)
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
    
    # Add peak/off-peak classification
    peak_rates = [0.498, 0.452]
    df_a_merged['is_peak'] = df_a_merged['rate'].isin(peak_rates)
    df_b_merged['is_peak'] = df_b_merged['rate'].isin(peak_rates)
    
    # Add time components
    df_a_merged['hour'] = df_a_merged['timestamp_min_artificial'].dt.hour
    df_b_merged['hour'] = df_b_merged['timestamp_min_artificial'].dt.hour
    
    return df_a_merged, df_b_merged

df_a, df_b = load_data()

# Simple, friendly header
st.markdown('<h1 class="big-header">💡 My Energy Savings</h1>', unsafe_allow_html=True)
st.markdown('<p style="text-align: center; font-size: 1.2rem; color: #7f8c8d;">Save money on your electricity bill with simple, smart choices</p>', unsafe_allow_html=True)

# Get current time and tariff
current_time = datetime.now()
current_hour = current_time.hour
current_day = current_time.strftime('%A')

# Simple user selection
st.markdown("### 🏠 Tell me about your home")
user_type = st.selectbox(
    "Which describes you best?",
    [
        "I use a lot of electricity (high bills)",
        "I use electricity at the wrong times (expensive bills)",
        "I want to save money on electricity"
    ],
    index=0,
    help="This helps me give you the best advice"
)

# Map user selection to household
if user_type == "I use a lot of electricity (high bills)":
    df_current = df_a
    current_name = "High Usage Home"
    user_tips = "Your biggest savings come from using less electricity and upgrading appliances"
elif user_type == "I use electricity at the wrong times (expensive bills)":
    df_current = df_b
    current_name = "Wrong Time Home"
    user_tips = "Your biggest savings come from using electricity at cheaper times"
else:
    df_current = df_b  # Default to B for general advice
    current_name = "Smart Saver"
    user_tips = "Small changes in when you use electricity can save you money"

# Current tariff status
if current_day in ['Saturday', 'Sunday']:
    if 10 <= current_hour < 18:
        current_rate = 0.452
        is_peak = True
        status_message = "⚠️ EXPENSIVE TIME - Wait to use heavy appliances"
        status_class = "warning-status"
    else:
        current_rate = 0.221
        is_peak = False
        status_message = "✅ CHEAP TIME - Great for laundry and dishes!"
        status_class = "good-status"
else:
    if 12 <= current_hour < 20:
        current_rate = 0.498
        is_peak = True
        status_message = "⚠️ EXPENSIVE TIME - Wait to use heavy appliances"
        status_class = "warning-status"
    else:
        current_rate = 0.243
        is_peak = False
        status_message = "✅ CHEAP TIME - Great for laundry and dishes!"
        status_class = "good-status"

# Show current status prominently
st.markdown(f'<div class="{status_class}">{status_message}</div>', unsafe_allow_html=True)

# Main dashboard - Simple Metrics
st.markdown("## 💰 Your Electricity Bill This Month")

col1, col2, col3 = st.columns(3)

with col1:
    current_bill = df_current['Total_cost'].sum()
    st.markdown(f"""
    <div class="simple-card">
        <div class="metric-value">£{current_bill:.2f}</div>
        <div class="metric-label">This Month's Bill</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    current_energy = df_current['Total_consumption'].sum()
    st.markdown(f"""
    <div class="simple-card">
        <div class="metric-value">{current_energy:.0f}</div>
        <div class="metric-label">Units Used (kWh)</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    avg_rate = current_bill / current_energy if current_energy > 0 else 0
    st.markdown(f"""
    <div class="simple-card">
        <div class="metric-value">£{avg_rate:.3f}</div>
        <div class="metric-label">Average Price per Unit</div>
    </div>
    """, unsafe_allow_html=True)

# Simple, actionable advice
st.markdown("## 🎯 How to Save Money Right Now")

# What you can do RIGHT NOW
st.markdown("### 🕐 What to Do Today")

current_hour_display = current_time.strftime("%I:%M %p")

if is_peak:
    st.markdown(f"""
    <div class="recommendation">
        <h3>⏰ It's {current_hour_display} - This is expensive time!</h3>
        <p><strong>WAIT before using:</strong></p>
        <ul>
            <li>🧺 Washing machine - Save 50% by waiting until after 8pm</li>
            <li>🍽️ Dishwasher - Save 50% by waiting until after 8pm</li>
            <li>👨‍🍳 Cooking (oven/stove) - Use microwave or wait until later</li>
        </ul>
        <p><strong>GOOD to use now:</strong></p>
        <ul>
            <li>💡 Lights (they use very little power)</li>
            <li>📱 Phone charging</li>
            <li>🖥️ Computer/TV</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
else:
    st.markdown(f"""
    <div class="recommendation">
        <h3>✅ It's {current_hour_display} - This is cheap time!</h3>
        <p><strong>PERFECT time to use:</strong></p>
        <ul>
            <li>🧺 Washing machine - Save 50% compared to peak time</li>
            <li>🍽️ Dishwasher - Save 50% compared to peak time</li>
            <li>👨‍🍳 Cooking with oven/stove - Lowest prices today</li>
            <li>🔌 Vacuum cleaner, iron, other heavy appliances</li>
        </ul>
        <p><strong>You're saving money with every use!</strong></p>
    </div>
    """, unsafe_allow_html=True)

# Today's schedule - SIMPLE
st.markdown("### 📅 Today's Electricity Prices")

# Create simple hourly schedule
hours_today = []
for hour in range(6, 24):  # Show from 6am to 11pm
    if current_day in ['Saturday', 'Sunday']:
        if 10 <= hour < 18:
            price_status = "💰 Expensive"
            color = "#e74c3c"
        else:
            price_status = "💚 Cheap"
            color = "#27ae60"
    else:
        if 12 <= hour < 20:
            price_status = "💰 Expensive"
            color = "#e74c3c"
        else:
            price_status = "💚 Cheap"
            color = "#27ae60"
    
    is_current = hour == current_hour
    if is_current:
        price_status += " ← NOW"
    
    hours_today.append({
        'time': f"{hour:02d}:00",
        'status': price_status,
        'color': color,
        'current': is_current
    })

# Display as simple cards
cols = st.columns(4)
for i, hour_info in enumerate(hours_today):
    with cols[i % 4]:
        bg_color = hour_info['color'] if hour_info['current'] else '#f8f9fa'
        text_color = 'white' if hour_info['current'] else '#2c3e50'
        
        st.markdown(f"""
        <div style="background: {bg_color}; color: {text_color}; padding: 1rem; border-radius: 10px; text-align: center; margin: 0.25rem 0; font-weight: bold;">
            {hour_info['time']}<br>
            {hour_info['status']}
        </div>
        """, unsafe_allow_html=True)

# Simple savings calculator
st.markdown("## 💡 See How Much You Can Save")

st.markdown("### 🧺 Try Different Times to Save Money")

col1, col2 = st.columns(2)

with col1:
    appliance = st.selectbox(
        "What do you want to use?",
        ["Washing Machine", "Dishwasher", "Oven Cooking", "Tumble Dryer"],
        help="Choose what you want to run"
    )

with col2:
    hours = st.slider(
        "How many hours?",
        min_value=0.5, max_value=3.0, value=1.0, step=0.5,
        help="How long will it run?"
    )

# Simple cost calculation
appliance_power = {
    "Washing Machine": 2.0,
    "Dishwasher": 1.8,
    "Oven Cooking": 2.5,
    "Tumble Dryer": 2.5
}

power = appliance_power.get(appliance, 2.0)
energy = power * hours

# Calculate costs for different times
cost_now = energy * current_rate
cost_cheap = energy * (0.221 if current_day in ['Saturday', 'Sunday'] else 0.243)
savings = cost_now - cost_cheap

st.markdown("### 💰 Your Costs:")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
    <div class="simple-card">
        <div class="metric-value">£{cost_now:.2f}</div>
        <div class="metric-label">If you run it now</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="simple-card">
        <div class="metric-value {'money-loss' if savings > 0 else ''}">£{cost_cheap:.2f}</div>
        <div class="metric-label">If you wait for cheap time</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    if savings > 0:
        st.markdown(f"""
        <div class="simple-card">
            <div class="metric-value money-display">£{savings:.2f}</div>
            <div class="metric-label">You could save!</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="simple-card">
            <div class="metric-value">£0.00</div>
            <div class="metric-label">Extra savings (already cheap!)</div>
        </div>
        """, unsafe_allow_html=True)

# Personalized recommendations
st.markdown("## 🎯 Personal Tips for Your Home")

if user_type == "I use a lot of electricity (high bills)":
    st.markdown("""
    <div class="recommendation">
        <h3>🏠 For High Electricity Usage Homes</h3>
        <p><strong>Biggest money savers for you:</strong></p>
        <ol>
            <li><strong>Replace old fridge</strong> - Can save £30-£40 per month</li>
            <li><strong>Fix boiler problems</strong> - Can save £10-£20 per month</li>
            <li><strong>Use heavy appliances after 8pm</strong> - Can save £5-£15 per month</li>
            <li><strong>Turn off things you're not using</strong> - Can save £5-£10 per month</li>
        </ol>
        <p><strong>Your potential savings: £50-£85 per month (£600-£1,020 per year!)</strong></p>
    </div>
    """, unsafe_allow_html=True)
    
elif user_type == "I use electricity at the wrong times (expensive bills)":
    st.markdown("""
    <div class="recommendation">
        <h3>⏰ For Wrong-Time Usage Homes</h3>
        <p><strong>Easy ways to save money:</strong></p>
        <ol>
            <li><strong>Set dishwasher to run after 8pm</strong> - Save £8-£12 per month</li>
            <li><strong>Cook dinner earlier or use microwave</strong> - Save £10-£15 per month</li>
            <li><strong>Do laundry on weekends or after 8pm</strong> - Save £5-£8 per month</li>
            <li><strong>Check the time before using oven or washing machine</strong> - Save £3-£5 per month</li>
        </ol>
        <p><strong>Your potential savings: £25-£40 per month (£300-£480 per year!)</strong></p>
    </div>
    """, unsafe_allow_html=True)
    
else:
    st.markdown("""
    <div class="recommendation">
        <h3>💡 For Smart Savers</h3>
        <p><strong>Smart ways to save even more:</strong></p>
        <ol>
            <li><strong>Always check the time before using heavy appliances</strong></li>
            <li><strong>Use timers to run things automatically at cheap times</strong></li>
            <li><strong>Do laundry and dishes together during cheap hours</strong></li>
            <li><strong>Consider energy-efficient appliances when replacing old ones</strong></li>
        </ol>
        <p><strong>Every small change adds up to big savings!</strong></p>
    </div>
    """, unsafe_allow_html=True)

# Simple weekly planner
st.markdown("## 📋 Your Weekly Money-Saving Plan")

st.markdown("### 🗓️ Best Times to Use Electricity")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    <div class="recommendation">
        <h3>✅ BEST TIMES (Cheapest)</h3>
        <ul>
            <li><strong>Weekdays:</strong> Before 12pm and after 8pm</li>
            <li><strong>Weekends:</strong> Before 10am and after 6pm</li>
            <li><strong>All day:</strong> Sunday mornings</li>
        </ul>
        <p><strong>Perfect for:</strong> Laundry, dishes, cooking, cleaning</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="recommendation">
        <h3>⚠️ AVOID THESE TIMES (Most Expensive)</h3>
        <ul>
            <li><strong>Weekdays:</strong> 12pm - 8pm (especially 4pm-8pm)</li>
            <li><strong>Weekends:</strong> 10am - 6pm</li>
        </ul>
        <p><strong>Wait until later for:</strong> Laundry, dishes, oven cooking</p>
    </div>
    """, unsafe_allow_html=True)

# Quick action buttons
st.markdown("## 🚀 Quick Actions")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("📱 Set Phone Reminder", help="Get reminded when cheap time starts"):
        st.markdown("""
        <div class="action-button">
            📱 Set a daily reminder for 7:45pm
            <br><small>"Time to run dishwasher and laundry!"</small>
        </div>
        """, unsafe_allow_html=True)

with col2:
    if st.button("📋 Print Weekly Schedule", help="Get a printable schedule"):
        st.markdown("""
        <div class="action-button">
            📋 Print this week's cheap times
            <br><small>Put it on your fridge!</small>
        </div>
        """, unsafe_allow_html=True)

with col3:
    if st.button("💰 Calculate Full Savings", help="See your total potential savings"):
        st.markdown("""
        <div class="action-button">
            💰 See your yearly savings potential
            <br><small>Based on your home type</small>
        </div>
        """, unsafe_allow_html=True)

# Simple footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #7f8c8d; margin: 2rem 0;">
    <h3>💡 Remember: Small Changes = Big Savings!</h3>
    <p>Just changing WHEN you use electricity can save you hundreds of pounds per year.</p>
    <p><strong>Check this dashboard daily - it only takes 30 seconds!</strong></p>
</div>
""", unsafe_allow_html=True)

# Run the app
if __name__ == "__main__":
    st.write("")
