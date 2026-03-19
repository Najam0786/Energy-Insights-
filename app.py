import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import seaborn as sns
import matplotlib.pyplot as plt
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Set page configuration
st.set_page_config(
    page_title="Energy Insights & Recommendations",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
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
    
    return df_a_merged, df_b_merged

# Load the data
df_a, df_b = load_data()

# Header
st.markdown('<h1 class="main-header">⚡ Energy Insights & Recommendations</h1>', unsafe_allow_html=True)
st.markdown("---")

# Sidebar for household selection
st.sidebar.markdown("## 🏠 Select Household")
household = st.sidebar.selectbox(
    "Choose Household to Analyze:",
    ["Household A - High Volume Consumer", "Household B - Poorly-Timed Consumer"],
    index=0
)

# Determine which household data to use
if "Household A" in household:
    df_current = df_a
    df_other = df_b
    current_name = "Household A"
    other_name = "Household B"
    color_theme = '#e74c3c'
else:
    df_current = df_b
    df_other = df_a
    current_name = "Household B"
    other_name = "Household A"
    color_theme = '#3498db'

# Key Metrics Section
st.markdown("## 📊 Key Metrics")
col1, col2, col3, col4 = st.columns(4)

with col1:
    total_bill = df_current['Total_cost'].sum()
    st.markdown(f"""
    <div class="metric-card">
        <h3>Monthly Bill</h3>
        <h2>£{total_bill:.2f}</h2>
        <small>{current_name}</small>
    </div>
    """, unsafe_allow_html=True)

with col2:
    total_energy = df_current['Total_consumption'].sum()
    st.markdown(f"""
    <div class="metric-card">
        <h3>Total Energy</h3>
        <h2>{total_energy:.0f} kWh</h2>
        <small>July 2025</small>
    </div>
    """, unsafe_allow_html=True)

with col3:
    avg_rate = total_bill / total_energy
    st.markdown(f"""
    <div class="metric-card">
        <h3>Avg Rate</h3>
        <h2>£{avg_rate:.3f}/kWh</h2>
        <small>Effective rate</small>
    </div>
    """, unsafe_allow_html=True)

with col4:
    peak_cost_pct = df_current[df_current['is_peak']]['Total_cost'].sum() / total_bill * 100
    st.markdown(f"""
    <div class="metric-card">
        <h3>Peak Cost Share</h3>
        <h2>{peak_cost_pct:.1f}%</h2>
        <small>During peak hours</small>
    </div>
    """, unsafe_allow_html=True)

# Comparison with other household
st.markdown("## 🆚 Household Comparison")
col1, col2 = st.columns(2)

with col1:
    st.markdown(f"### {current_name}")
    current_bill = df_current['Total_cost'].sum()
    current_energy = df_current['Total_consumption'].sum()
    st.write(f"- **Monthly Bill**: £{current_bill:.2f}")
    st.write(f"- **Energy Usage**: {current_energy:.0f} kWh")
    st.write(f"- **Avg Rate**: £{current_bill/current_energy:.3f}/kWh")

with col2:
    st.markdown(f"### {other_name}")
    other_bill = df_other['Total_cost'].sum()
    other_energy = df_other['Total_consumption'].sum()
    st.write(f"- **Monthly Bill**: £{other_bill:.2f}")
    st.write(f"- **Energy Usage**: {other_energy:.0f} kWh")
    st.write(f"- **Avg Rate**: £{other_bill/other_energy:.3f}/kWh")

# Cost Breakdown Chart
st.markdown("## 💰 Cost Breakdown by Appliance")

if "Household A" in household:
    appliances = ['Boiler', 'WashingMachine', 'Dishwasher', 'Fridge', 'LightsEntertainment', 'Standby']
    costs = [
        df_current['Boiler_cost'].sum(),
        df_current['WashingMachine_cost'].sum(),
        df_current['Dishwasher_cost'].sum(),
        df_current['Fridge_cost'].sum(),
        df_current['LightsEntertainment_cost'].sum(),
        df_current['Standby_cost'].sum()
    ]
else:
    appliances = ['WashingMachine', 'Dishwasher', 'Cooking', 'Fridge', 'Standby']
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
    title=f"{current_name} - Cost Breakdown",
    color_discrete_sequence=px.colors.qualitative.Set3
)
fig_cost.update_traces(textposition='inside', textinfo='percent+label')
fig_cost.update_layout(height=500)
st.plotly_chart(fig_cost, use_container_width=True)

# Hourly Consumption Pattern
st.markdown("## ⏰ Hourly Consumption Patterns")

# Calculate hourly averages
df_current['hour'] = df_current['timestamp_min_artificial'].dt.hour
hourly_avg = df_current.groupby('hour')['Total_consumption'].mean().reset_index()

fig_hourly = px.line(
    hourly_avg,
    x='hour',
    y='Total_consumption',
    title=f"{current_name} - Average Hourly Consumption",
    labels={'hour': 'Hour of Day', 'Total_consumption': 'Average kWh per 5-min'},
    color_discrete_sequence=[color_theme]
)

# Add peak hour shading
fig_hourly.add_vrect(
    x0=12, x1=20,
    fillcolor="red", opacity=0.1,
    annotation_text="Peak Hours (12-20)",
    annotation_position="top left"
)

fig_hourly.update_layout(height=400)
st.plotly_chart(fig_hourly, use_container_width=True)

# Peak vs Off-Peak Analysis
st.markdown("## 📈 Peak vs Off-Peak Analysis")

peak_data = df_current[df_current['is_peak']]
offpeak_data = df_current[~df_current['is_peak']]

peak_cost = peak_data['Total_cost'].sum()
offpeak_cost = offpeak_data['Total_cost'].sum()
peak_energy = peak_data['Total_consumption'].sum()
offpeak_energy = offpeak_data['Total_consumption'].sum()

col1, col2 = st.columns(2)

with col1:
    fig_peak_pie = go.Figure(data=[
        go.Pie(
            labels=['Peak Cost', 'Off-Peak Cost'],
            values=[peak_cost, offpeak_cost],
            hole=0.3,
            marker_colors=['#ff6b6b', '#4ecdc4']
        )
    ])
    fig_peak_pie.update_layout(
        title=f"{current_name} - Cost Distribution",
        height=300
    )
    st.plotly_chart(fig_peak_pie, use_container_width=True)

with col2:
    fig_energy_bar = go.Figure(data=[
        go.Bar(
            x=['Peak Energy', 'Off-Peak Energy'],
            y=[peak_energy, offpeak_energy],
            marker_color=['#ff6b6b', '#4ecdc4']
        )
    ])
    fig_energy_bar.update_layout(
        title=f"{current_name} - Energy Consumption",
        yaxis_title="Energy (kWh)",
        height=300
    )
    st.plotly_chart(fig_energy_bar, use_container_width=True)

# Savings Calculator
st.markdown("## 💡 Savings Calculator")

st.markdown("### What-If Scenarios")
st.markdown("Adjust the sliders to see potential savings:")

col1, col2 = st.columns(2)

with col1:
    if "Household A" in household:
        st.markdown("**Appliance Upgrades**")
        
        fridge_efficiency = st.slider(
            "Fridge Efficiency Improvement (%)",
            min_value=0, max_value=75, value=50, step=5
        )
        
        boiler_efficiency = st.slider(
            "Boiler Efficiency Improvement (%)",
            min_value=0, max_value=30, value=15, step=5
        )
        
        # Calculate savings
        current_fridge_cost = df_current['Fridge_cost'].sum()
        current_boiler_cost = df_current['Boiler_cost'].sum()
        
        fridge_savings = current_fridge_cost * (fridge_efficiency / 100)
        boiler_savings = current_boiler_cost * (boiler_efficiency / 100)
        
        total_upgrade_savings = fridge_savings + boiler_savings
        
        st.markdown(f"""
        <div class="insight-box">
            <h4>Potential Monthly Savings:</h4>
            <p>Fridge Upgrade: <span class="savings-positive">£{fridge_savings:.2f}</span></p>
            <p>Boiler Upgrade: <span class="savings-positive">£{boiler_savings:.2f}</span></p>
            <p><strong>Total: <span class="savings-positive">£{total_upgrade_savings:.2f}/month</span></strong></p>
            <p>Annual Savings: <span class="savings-positive">£{total_upgrade_savings*12:.2f}</span></p>
        </div>
        """, unsafe_allow_html=True)
        
    else:
        st.markdown("**Behavioral Changes**")
        
        cooking_shift = st.slider(
            "Cooking Shifted to Off-Peak (%)",
            min_value=0, max_value=100, value=80, step=10
        )
        
        dishwasher_shift = st.slider(
            "Dishwasher Shifted to Off-Peak (%)",
            min_value=0, max_value=100, value=90, step=10
        )
        
        washing_shift = st.slider(
            "Washing Machine Shifted to Off-Peak (%)",
            min_value=0, max_value=100, value=70, step=10
        )
        
        # Calculate savings (simplified)
        current_cooking_cost = df_current['Cooking_cost'].sum()
        current_dishwasher_cost = df_current['Dishwasher_cost'].sum()
        current_washing_cost = df_current['WashingMachine_cost'].sum()
        
        # Assume 50% rate difference between peak and off-peak
        rate_savings_factor = 0.5
        
        cooking_savings = current_cooking_cost * (cooking_shift / 100) * rate_savings_factor
        dishwasher_savings = current_dishwasher_cost * (dishwasher_shift / 100) * rate_savings_factor
        washing_savings = current_washing_cost * (washing_shift / 100) * rate_savings_factor
        
        total_behavior_savings = cooking_savings + dishwasher_savings + washing_savings
        
        st.markdown(f"""
        <div class="insight-box">
            <h4>Potential Monthly Savings:</h4>
            <p>Cooking Timing: <span class="savings-positive">£{cooking_savings:.2f}</span></p>
            <p>Dishwasher Timing: <span class="savings-positive">£{dishwasher_savings:.2f}</span></p>
            <p>Washing Timing: <span class="savings-positive">£{washing_savings:.2f}</span></p>
            <p><strong>Total: <span class="savings-positive">£{total_behavior_savings:.2f}/month</span></strong></p>
            <p>Annual Savings: <span class="savings-positive">£{total_behavior_savings*12:.2f}</span></p>
        </div>
        """, unsafe_allow_html=True)

with col2:
    st.markdown("### 💡 Key Recommendations")
    
    if "Household A" in household:
        st.markdown("""
        <div class="insight-box">
            <h4>🎯 Top Priority Actions:</h4>
            <ol>
                <li><strong>Replace Fridge</strong> - Biggest impact (up to 75% baseload reduction)</li>
                <li><strong>Service Boiler</strong> - Second biggest cost driver</li>
                <li><strong>Smart Plugs</strong> - Reduce standby power</li>
                <li><strong>Time Shifting</strong> - Move flexible loads to off-peak</li>
            </ol>
            <p><em>Focus on appliance efficiency for maximum savings!</em></p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="insight-box">
            <h4>🎯 Top Priority Actions:</h4>
            <ol>
                <li><strong>Shift Cooking Time</strong> - Avoid 12-20 peak hours</li>
                <li><strong>Dishwasher Timer</strong> - Run after 8pm or weekends</li>
                <li><strong>Weekend Laundry</strong> - Use cheapest off-peak rates</li>
                <li><strong>Peak Awareness</strong> - Monitor usage during expensive hours</li>
            </ol>
            <p><em>Behavioral changes can save 38% with no investment!</em></p>
        </div>
        """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
### 📊 About This Dashboard
This interactive dashboard provides real-time insights into household energy consumption patterns and cost optimization opportunities. 
Data analysis covers July 2025 with 5-minute interval measurements and time-of-use tariff optimization.

**Methodology:** Advanced statistical analysis including correlation analysis, baseload calculation, and peak/off-peak optimization strategies.
""")

# Run the app
if __name__ == "__main__":
    st.write("")
