import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import seaborn as sns
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Set page configuration
st.set_page_config(
    page_title="Energy Insights & Recommendations",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced CSS for professional styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .peak-indicator {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        font-weight: bold;
        animation: pulse 2s infinite;
    }
    .offpeak-indicator {
        background: linear-gradient(135deg, #4ecdc4 0%, #44a3aa 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        font-weight: bold;
    }
    .insight-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
        margin: 1rem 0;
    }
    .savings-positive {
        color: #27ae60;
        font-weight: bold;
    }
    .savings-negative {
        color: #e74c3c;
        font-weight: bold;
    }
    .best-time-box {
        background: linear-gradient(135deg, #27ae60 0%, #2ecc71 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        margin: 0.5rem 0;
    }
    .warning-box {
        background: linear-gradient(135deg, #f39c12 0%, #e67e22 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        margin: 0.5rem 0;
    }
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.7; }
        100% { opacity: 1; }
    }
    .appliance-card {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Load data
@st.cache_data
def load_data():
    # Load household data
    df_a = pd.read_csv('data/household_a_consumption.csv', parse_dates=['timestamp_min_artificial'])
    df_b = pd.read_csv('data/household_b_consumption.csv', parse_dates=['timestamp_min_artificial'])
    df_tariff = pd.read_csv('data/tariff_table.csv', parse_dates=['day', 'start_time', 'end_time'])
    
    # Merge with tariff data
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
    df_a_merged['day_of_week'] = df_a_merged['timestamp_min_artificial'].dt.day_name()
    df_a_merged['date'] = df_a_merged['timestamp_min_artificial'].dt.date
    
    df_b_merged['hour'] = df_b_merged['timestamp_min_artificial'].dt.hour
    df_b_merged['day_of_week'] = df_b_merged['timestamp_min_artificial'].dt.day_name()
    df_b_merged['date'] = df_b_merged['timestamp_min_artificial'].dt.date
    
    return df_a_merged, df_b_merged, df_tariff

# Load the data
df_a, df_b, df_tariff = load_data()

# Header
st.markdown('<h1 class="main-header">⚡ Energy Insights & Recommendations</h1>', unsafe_allow_html=True)
st.markdown("---")

# Current Time and Tariff Status
current_time = datetime.now()
current_hour = current_time.hour
current_day = current_time.strftime('%A')

# Determine current tariff
if current_day in ['Saturday', 'Sunday']:
    # Weekend rates
    if 10 <= current_hour < 18:
        current_rate = 0.452
        is_peak = True
        tariff_status = "Weekend Peak"
        status_color = "peak-indicator"
    else:
        current_rate = 0.221
        is_peak = False
        tariff_status = "Weekend Off-Peak"
        status_color = "offpeak-indicator"
else:
    # Weekday rates
    if 12 <= current_hour < 20:
        current_rate = 0.498
        is_peak = True
        tariff_status = "Weekday Peak"
        status_color = "peak-indicator"
    else:
        current_rate = 0.243
        is_peak = False
        tariff_status = "Weekday Off-Peak"
        status_color = "offpeak-indicator"

# Current Tariff Status
st.markdown(f'<div class="{status_color}">⚡ Current Time: {current_time.strftime("%H:%M")} | {tariff_status} | £{current_rate}/kWh</div>', unsafe_allow_html=True)

# Sidebar for controls
st.sidebar.markdown("## 🏠 Household Selection & Filters")

household = st.sidebar.selectbox(
    "Choose Household:",
    ["Household A - High Volume Consumer", "Household B - Poorly-Timed Consumer"],
    index=0
)

# Time filters
st.sidebar.markdown("### 📅 Time Filters")
time_filter = st.sidebar.selectbox(
    "Time Period:",
    ["Full Month", "Last Week", "Last 3 Days", "Today Only"]
)

peak_filter = st.sidebar.selectbox(
    "Show Period:",
    ["All Day", "Peak Hours Only", "Off-Peak Hours Only"]
)

# Determine which household data to use
if "Household A" in household:
    df_current = df_a.copy()
    df_other = df_b.copy()
    current_name = "Household A"
    other_name = "Household B"
    color_theme = '#e74c3c'
    appliances = ['Boiler', 'WashingMachine', 'Dishwasher', 'Fridge', 'LightsEntertainment', 'Standby']
else:
    df_current = df_b.copy()
    df_other = df_a.copy()
    current_name = "Household B"
    other_name = "Household A"
    color_theme = '#3498db'
    appliances = ['WashingMachine', 'Dishwasher', 'Cooking', 'Fridge', 'Standby']

# Apply time filters
if time_filter == "Last Week":
    cutoff_date = current_time.date() - timedelta(days=7)
    df_current = df_current[df_current['date'] >= cutoff_date]
elif time_filter == "Last 3 Days":
    cutoff_date = current_time.date() - timedelta(days=3)
    df_current = df_current[df_current['date'] >= cutoff_date]
elif time_filter == "Today Only":
    today = current_time.date()
    df_current = df_current[df_current['date'] == today]

if peak_filter == "Peak Hours Only":
    df_current = df_current[df_current['is_peak'] == True]
elif peak_filter == "Off-Peak Hours Only":
    df_current = df_current[df_current['is_peak'] == False]

# Key Metrics Section
st.markdown("## 📊 Current Metrics")

col1, col2, col3, col4 = st.columns(4)

with col1:
    total_bill = df_current['Total_cost'].sum()
    st.markdown(f"""
    <div class="metric-card">
        <h3>Current Bill</h3>
        <h2>£{total_bill:.2f}</h2>
        <small>{time_filter}</small>
    </div>
    """, unsafe_allow_html=True)

with col2:
    total_energy = df_current['Total_consumption'].sum()
    st.markdown(f"""
    <div class="metric-card">
        <h3>Energy Used</h3>
        <h2>{total_energy:.1f} kWh</h2>
        <small>{time_filter}</small>
    </div>
    """, unsafe_allow_html=True)

with col3:
    avg_rate = total_bill / total_energy if total_energy > 0 else 0
    st.markdown(f"""
    <div class="metric-card">
        <h3>Avg Rate</h3>
        <h2>£{avg_rate:.3f}/kWh</h2>
        <small>Effective rate</small>
    </div>
    """, unsafe_allow_html=True)

with col4:
    if len(df_current) > 0:
        peak_cost_pct = df_current[df_current['is_peak']]['Total_cost'].sum() / total_bill * 100
    else:
        peak_cost_pct = 0
    st.markdown(f"""
    <div class="metric-card">
        <h3>Peak Share</h3>
        <h2>{peak_cost_pct:.1f}%</h2>
        <small>Of total cost</small>
    </div>
    """, unsafe_allow_html=True)

# Best Times to Use Appliances
st.markdown("## 🕐 Best Times to Use Appliances")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### ⚡ Current Status & Recommendations")
    
    if is_peak:
        st.markdown("""
        <div class="warning-box">
            ⚠️ **PEAK HOURS - EXPENSIVE TIME!**
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("**Wait for off-peak hours to run:**")
        for appliance in ['Washing Machine', 'Dishwasher', 'Cooking']:
            if appliance in ['Washing Machine', 'Dishwasher'] or (appliance == 'Cooking' and "Household B" in household):
                st.markdown(f"- 🕐 **{appliance}** - Save 50% by waiting!")
    else:
        st.markdown("""
        <div class="best-time-box">
            ✅ **OFF-PEAK HOURS - GREAT TIME!**
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("**Perfect time to run:**")
        for appliance in ['Washing Machine', 'Dishwasher', 'Cooking']:
            if appliance in ['Washing Machine', 'Dishwasher'] or (appliance == 'Cooking' and "Household B" in household):
                st.markdown(f"- ✅ **{appliance}** - Lowest rates now!")

with col2:
    st.markdown("### 📅 Today's Schedule")
    
    # Create hourly schedule for today
    today_schedule = []
    for hour in range(24):
        if current_day in ['Saturday', 'Sunday']:
            if 10 <= hour < 18:
                rate = 0.452
                status = "Peak"
            else:
                rate = 0.221
                status = "Off-Peak"
        else:
            if 12 <= hour < 20:
                rate = 0.498
                status = "Peak"
            else:
                rate = 0.243
                status = "Off-Peak"
        
        today_schedule.append({
            'Hour': f"{hour:02d}:00",
            'Rate': rate,
            'Status': status,
            'Current': hour == current_hour
        })
    
    schedule_df = pd.DataFrame(today_schedule)
    
    fig_schedule = px.bar(
        schedule_df,
        x='Hour',
        y='Rate',
        color='Status',
        color_discrete_map={'Peak': '#ff6b6b', 'Off-Peak': '#4ecdc4'},
        title="Today's Hourly Electricity Rates"
    )
    
    # Highlight current hour
    current_hour_data = schedule_df[schedule_df['Current'] == True]
    if not current_hour_data.empty:
        fig_schedule.add_vline(
            x=current_hour, 
            line_color="yellow", 
            line_width=4,
            annotation_text="NOW"
        )
    
    fig_schedule.update_layout(height=300, showlegend=False)
    st.plotly_chart(fig_schedule, use_container_width=True)

# Interactive Appliance Simulator
st.markdown("## 🎮 Appliance Cost Simulator")

st.markdown("### 💡 See how much it costs to run appliances RIGHT NOW")

col1, col2, col3 = st.columns(3)

with col1:
    if "Household A" in household:
        selected_appliance = st.selectbox(
            "Choose Appliance:",
            ['Washing Machine', 'Dishwasher', 'Lights & Entertainment']
        )
    else:
        selected_appliance = st.selectbox(
            "Choose Appliance:",
            ['Washing Machine', 'Dishwasher', 'Cooking']
        )

with col2:
    duration_hours = st.slider(
        "Duration (hours):",
        min_value=0.5, max_value=4.0, value=1.0, step=0.5
    )

with col3:
    timing_option = st.selectbox(
        "When to run:",
        ['Right Now', 'Wait for Off-Peak', 'Best Time Today']
    )

# Calculate costs for simulator
appliance_power = {
    'Washing Machine': 2.0,  # kW
    'Dishwasher': 1.8,
    'Cooking': 2.5,
    'Lights & Entertainment': 0.5
}

power = appliance_power.get(selected_appliance, 1.0)
energy_kwh = power * duration_hours

if timing_option == 'Right Now':
    rate = current_rate
elif timing_option == 'Wait for Off-Peak':
    rate = 0.221 if current_day in ['Saturday', 'Sunday'] else 0.243
else:  # Best Time Today
    rate = 0.221 if current_day in ['Saturday', 'Sunday'] else 0.243

cost = energy_kwh * rate

st.markdown(f"""
### 💰 Cost Breakdown:
- **Appliance**: {selected_appliance}
- **Power**: {power} kW
- **Duration**: {duration_hours} hours
- **Energy**: {energy_kwh:.2f} kWh
- **Rate**: £{rate}/kWh
- **## Total Cost: £{cost:.2f}**
""")

# Enhanced Cost Breakdown
st.markdown("## 💰 Detailed Cost Analysis")

col1, col2 = st.columns(2)

with col1:
    st.markdown(f"### {current_name} - Cost Breakdown")
    
    if "Household A" in household:
        costs = [
            df_current['Boiler_cost'].sum(),
            df_current['WashingMachine_cost'].sum(),
            df_current['Dishwasher_cost'].sum(),
            df_current['Fridge_cost'].sum(),
            df_current['LightsEntertainment_cost'].sum(),
            df_current['Standby_cost'].sum()
        ]
    else:
        costs = [
            df_current['WashingMachine_cost'].sum(),
            df_current['Dishwasher_cost'].sum(),
            df_current['Cooking_cost'].sum(),
            df_current['Fridge_cost'].sum(),
            df_current['Standby_cost'].sum()
        ]
    
    fig_cost = px.pie(
        values=costs,
        names=appliances,
        title=f"{current_name} - Cost Distribution",
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    fig_cost.update_traces(textposition='inside', textinfo='percent+label')
    fig_cost.update_layout(height=400)
    st.plotly_chart(fig_cost, use_container_width=True)

with col2:
    st.markdown("### 📈 Peak vs Off-Peak Comparison")
    
    if len(df_current) > 0:
        peak_data = df_current[df_current['is_peak']]
        offpeak_data = df_current[~df_current['is_peak']]
        
        fig_comparison = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Energy Consumption (kWh)', 'Cost (£)'),
            vertical_spacing=0.1
        )
        
        # Energy comparison
        fig_comparison.add_trace(
            go.Bar(
                x=['Peak Hours', 'Off-Peak Hours'],
                y=[peak_data['Total_consumption'].sum(), offpeak_data['Total_consumption'].sum()],
                name='Energy',
                marker_color=['#ff6b6b', '#4ecdc4']
            ),
            row=1, col=1
        )
        
        # Cost comparison
        fig_comparison.add_trace(
            go.Bar(
                x=['Peak Hours', 'Off-Peak Hours'],
                y=[peak_data['Total_cost'].sum(), offpeak_data['Total_cost'].sum()],
                name='Cost',
                marker_color=['#ff6b6b', '#4ecdc4']
            ),
            row=2, col=1
        )
        
        fig_comparison.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig_comparison, use_container_width=True)
    else:
        st.write("No data available for selected filters")

# Advanced Savings Calculator
st.markdown("## 💡 Advanced Savings Calculator")

st.markdown("### 🎯 Set Your Goals & Calculate Savings")

col1, col2 = st.columns(2)

with col1:
    st.markdown("#### 📊 Current Usage Patterns")
    
    # Show current peak vs off-peak usage
    if len(df_current) > 0:
        peak_percentage = (df_current[df_current['is_peak']]['Total_consumption'].sum() / 
                          df_current['Total_consumption'].sum() * 100)
        offpeak_percentage = 100 - peak_percentage
        
        st.write(f"- **Peak Usage**: {peak_percentage:.1f}%")
        st.write(f"- **Off-Peak Usage**: {offpeak_percentage:.1f}%")
        st.write(f"- **Peak Cost Share**: {df_current[df_current['is_peak']]['Total_cost'].sum() / df_current['Total_cost'].sum() * 100:.1f}%")

with col2:
    st.markdown("#### 🎯 Target Improvements")
    
    if "Household A" in household:
        st.markdown("**Appliance Efficiency Targets:**")
        
        fridge_improvement = st.slider("Fridge Efficiency Improvement (%)", 0, 75, 50, 5)
        boiler_improvement = st.slider("Boiler Efficiency Improvement (%)", 0, 30, 15, 5)
        behavior_shift = st.slider("Behavioral Shift to Off-Peak (%)", 0, 100, 25, 5)
        
        # Calculate savings
        current_fridge_cost = df_current['Fridge_cost'].sum()
        current_boiler_cost = df_current['Boiler_cost'].sum()
        current_peak_cost = df_current[df_current['is_peak']]['Total_cost'].sum()
        
        fridge_savings = current_fridge_cost * (fridge_improvement / 100)
        boiler_savings = current_boiler_cost * (boiler_improvement / 100)
        behavior_savings = current_peak_cost * (behavior_shift / 100) * 0.5  # Assume 50% rate difference
        
        total_savings = fridge_savings + boiler_savings + behavior_savings
        
    else:
        st.markdown("**Behavioral Change Targets:**")
        
        cooking_shift = st.slider("Cooking Shifted to Off-Peak (%)", 0, 100, 80, 10)
        dishwasher_shift = st.slider("Dishwasher Shifted to Off-Peak (%)", 0, 100, 90, 10)
        washing_shift = st.slider("Washing Machine Shifted to Off-Peak (%)", 0, 100, 70, 10)
        
        # Calculate savings
        current_cooking_cost = df_current['Cooking_cost'].sum()
        current_dishwasher_cost = df_current['Dishwasher_cost'].sum()
        current_washing_cost = df_current['WashingMachine_cost'].sum()
        
        rate_savings_factor = 0.5  # Assume 50% rate difference
        
        cooking_savings = current_cooking_cost * (cooking_shift / 100) * rate_savings_factor
        dishwasher_savings = current_dishwasher_cost * (dishwasher_shift / 100) * rate_savings_factor
        washing_savings = current_washing_cost * (washing_shift / 100) * rate_savings_factor
        
        total_savings = cooking_savings + dishwasher_savings + washing_savings

# Display savings results
st.markdown(f"""
### 💰 Projected Monthly Savings: **£{total_savings:.2f}**
### 📅 Annual Savings: **£{total_savings*12:.2f}**
### 📊 Bill Reduction: **{(total_savings/df_current['Total_cost'].sum()*100):.1f}%**
""", unsafe_allow_html=True)

# Daily Action Plan
st.markdown("## 📋 Daily Action Plan")

st.markdown("### 🕐 Today's Energy Schedule")

# Create actionable schedule
schedule_actions = []
for hour in range(current_hour, 24):
    if current_day in ['Saturday', 'Sunday']:
        if 10 <= hour < 18:
            status = "🔴 EXPENSIVE - Avoid heavy usage"
            color = "warning-box"
        else:
            status = "✅ CHEAP - Good time for appliances"
            color = "best-time-box"
    else:
        if 12 <= hour < 20:
            status = "🔴 EXPENSIVE - Avoid heavy usage"
            color = "warning-box"
        else:
            status = "✅ CHEAP - Good time for appliances"
            color = "best-time-box"
    
    schedule_actions.append({
        'hour': hour,
        'status': status,
        'color': color
    })

# Show next 8 hours
st.markdown("**Next 8 Hours:**")
for action in schedule_actions[:8]:
    st.markdown(f"- **{action['hour']:02d}:00 - {action['status']}**")

# Personalized recommendations
st.markdown("## 🎯 Personalized Recommendations")

col1, col2 = st.columns(2)

with col1:
    if "Household A" in household:
        st.markdown("""
        <div class="insight-box">
            <h4>🏠 For Household A - High Volume Consumer:</h4>
            <ol>
                <li><strong>Immediate:</strong> Shift washing/dishwasher to after 8pm</li>
                <li><strong>This Week:</strong> Replace old fridge (saves £35/month)</li>
                <li><strong>This Month:</strong> Service boiler for efficiency</li>
                <li><strong>Ongoing:</strong> Use smart plugs to cut standby power</li>
            </ol>
            <p><em>Focus on appliance efficiency for biggest impact!</em></p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="insight-box">
            <h4>🏠 For Household B - Poorly-Timed Consumer:</h4>
            <ol>
                <li><strong>Today:</strong> Cook after 8pm or on weekend</li>
                <li><strong>This Week:</strong> Set dishwasher timer for after 8pm</li>
                <li><strong>This Weekend:</strong> Do laundry on Saturday/Sunday</li>
                <li><strong>Habit:</strong> Check peak hours before using appliances</li>
            </ol>
            <p><em>Behavioral changes can save 38% with no cost!</em></p>
        </div>
        """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="insight-box">
        <h4>⚡ Quick Energy Saving Tips:</h4>
        <ul>
            <li>🕐 **Peak Hours**: 12pm-8pm (weekdays), 10am-6pm (weekends)</li>
            <li>💡 **Best Rates**: After 8pm and all weekend morning</li>
            <li>📱 **Set Reminders**: Alert before peak hours start</li>
            <li>⏰ **Use Timers**: Set appliances to run automatically</li>
            <li>📊 **Track Usage**: Monitor your daily consumption</li>
        </ul>
        <p><em>Small changes = Big savings over time!</em></p>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
### 🎯 About This Enhanced Dashboard
This interactive energy management tool provides real-time insights and actionable recommendations for reducing electricity costs through smart timing and efficiency improvements.

**Features:** Live tariff tracking, appliance cost simulator, personalized recommendations, and daily scheduling optimization.
""")

# Run the app
if __name__ == "__main__":
    st.write("")
