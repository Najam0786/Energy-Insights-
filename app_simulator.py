import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Simulator Configuration
st.set_page_config(
    page_title="Bill Simulator",
    page_icon="🧮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Professional Styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .simulator-header {
        background: linear-gradient(135deg, #3B82F6 0%, #1D4ED8 100%);
        padding: 2rem;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(59, 130, 246, 0.3);
    }
    
    .simulator-header h1 {
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0;
        text-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    .simulator-header p {
        font-size: 1.1rem;
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
    }
    
    .input-section {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 3px 15px rgba(0,0,0,0.08);
        border: 1px solid #e5e7eb;
    }
    
    .input-section h3 {
        color: #1f2937;
        margin-top: 0;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .result-card {
        background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
        border-radius: 15px;
        padding: 2rem;
        margin: 1rem 0;
        box-shadow: 0 5px 20px rgba(0,0,0,0.1);
        border: 1px solid #cbd5e1;
    }
    
    .big-number {
        font-size: 3rem;
        font-weight: 700;
        color: #1f2937;
        line-height: 1;
        margin: 0;
    }
    
    .big-number.bill {
        color: #dc2626;
    }
    
    .big-number.savings {
        color: #059669;
    }
    
    .metric-label {
        font-size: 1.1rem;
        color: #6b7280;
        margin: 0.5rem 0 0 0;
        font-weight: 500;
    }
    
    .savings-card {
        background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);
        border-left: 5px solid #059669;
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    
    .warning-card {
        background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
        border-left: 5px solid #d97706;
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    
    .danger-card {
        background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);
        border-left: 5px solid #dc2626;
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    
    .appliance-item {
        background: white;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        border: 1px solid #e5e7eb;
        transition: all 0.2s ease;
    }
    
    .appliance-item:hover {
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        transform: translateY(-2px);
    }
    
    .chart-container {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 3px 15px rgba(0,0,0,0.08);
        border: 1px solid #e5e7eb;
    }
    
    .recommendation-item {
        background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%);
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        border-left: 4px solid #3b82f6;
    }
    
    .recommendation-item h4 {
        color: #1d4ed8;
        margin-top: 0;
        margin-bottom: 0.5rem;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
        color: white;
        border: none;
        padding: 0.75rem 1.5rem;
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #2563eb 0%, #1e40af 100%);
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(37, 99, 235, 0.3);
    }
    
    .stSelectbox > div > div > select,
    .stSlider > div > div > div,
    .stNumberInput > div > div > input {
        font-size: 1rem;
        border-radius: 8px;
    }
    
    .stTextInput > div > div > input {
        font-size: 1rem;
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)

# Load reference data for patterns
@st.cache_data
def load_reference_data():
    # Load the original data to understand patterns
    df_a = pd.read_csv('data/household_a_consumption.csv', parse_dates=['timestamp_min_artificial'])
    df_b = pd.read_csv('data/household_b_consumption.csv', parse_dates=['timestamp_min_artificial'])
    df_tariff = pd.read_csv('data/tariff_table.csv', parse_dates=['day', 'start_time', 'end_time'])
    
    return df_a, df_b, df_tariff

df_a, df_b, df_tariff = load_reference_data()

# Header
st.markdown("""
<div class="simulator-header">
    <h1>🧮 Electricity Bill Simulator</h1>
    <p>Input your details to understand your bill and discover savings opportunities</p>
</div>
""", unsafe_allow_html=True)

# Sidebar for user inputs
st.sidebar.markdown("## 📋 Your Information")
st.sidebar.markdown("Fill in your details below to get personalized analysis:")

# User Inputs Section
with st.sidebar:
    # Basic Information
    st.markdown("### 🏠 Basic Info")
    
    household_name = st.text_input("Household Name:", value="My Home", help="Give your household a name")
    
    monthly_bill = st.number_input(
        "Current Monthly Bill (£):",
        min_value=0, max_value=1000, value=150, step=5,
        help="Your current electricity bill per month"
    )
    
    monthly_units = st.number_input(
        "Monthly Units (kWh):",
        min_value=0, max_value=2000, value=500, step=10,
        help="Your monthly electricity consumption in kWh"
    )
    
    # Tariff Information
    st.markdown("### ⚡ Tariff Information")
    
    tariff_type = st.selectbox(
        "Tariff Type:",
        ["Standard Variable", "Time of Use", "Economy 7", "Fixed Rate"],
        help="Choose your electricity tariff type"
    )
    
    if tariff_type == "Time of Use":
        st.markdown("#### Peak/Off-Peak Rates")
        
        peak_rate = st.number_input(
            "Peak Rate (£/kWh):",
            min_value=0.0, max_value=1.0, value=0.498, step=0.001,
            help="Electricity price during peak hours"
        )
        
        offpeak_rate = st.number_input(
            "Off-Peak Rate (£/kWh):",
            min_value=0.0, max_value=1.0, value=0.243, step=0.001,
            help="Electricity price during off-peak hours"
        )
        
        st.markdown("#### Peak Hours")
        peak_start = st.selectbox(
            "Peak Start Time:",
            ["06:00", "07:00", "08:00", "09:00", "10:00", "11:00", "12:00", "13:00", "14:00", "15:00", "16:00", "17:00", "18:00"],
            index=11
        )
        
        peak_end = st.selectbox(
            "Peak End Time:",
            ["17:00", "18:00", "19:00", "20:00", "21:00", "22:00", "23:00"],
            index=3
        )
        
        weekend_peak = st.checkbox("Different weekend rates?", value=False)
        
        if weekend_peak:
            weekend_peak_rate = st.number_input(
                "Weekend Peak Rate (£/kWh):",
                min_value=0.0, max_value=1.0, value=0.452, step=0.001
            )
            
            weekend_peak_start = st.selectbox(
                "Weekend Peak Start:",
                ["08:00", "09:00", "10:00", "11:00", "12:00", "13:00", "14:00", "15:00", "16:00", "17:00"],
                index=3
            )
            
            weekend_peak_end = st.selectbox(
                "Weekend Peak End:",
                ["17:00", "18:00", "19:00", "20:00", "21:00"],
                index=2
            )
    
    else:
        # For other tariff types, use average rate
        avg_rate = monthly_bill / monthly_units if monthly_units > 0 else 0.3
        peak_rate = avg_rate
        offpeak_rate = avg_rate
    
    # Appliance Information
    st.markdown("### 🔌 Appliance Usage")
    
    st.markdown("How often do you use these appliances?")
    
    appliances_usage = {}
    
    appliances = [
        ("Washing Machine", "🧺"),
        ("Dishwasher", "🍽️"),
        ("Tumble Dryer", "👕"),
        ("Electric Oven", "👨‍🍳"),
        ("Fridge/Freezer", "❄️"),
        ("Electric Heating", "🔥"),
        ("Air Conditioning", "❄️"),
        ("Water Heating", "🚿")
    ]
    
    for appliance, icon in appliances:
        frequency = st.selectbox(
            f"{icon} {appliance}:",
            ["Daily", "3-4 times/week", "1-2 times/week", "Rarely", "Never"],
            key=f"freq_{appliance}"
        )
        
        if frequency != "Never":
            timing = st.selectbox(
                f"When do you usually use {appliance}?",
                ["Morning (6-12)", "Afternoon (12-18)", "Evening (18-22)", "Night (22-6)", "Anytime"],
                key=f"time_{appliance}"
            )
            
            appliances_usage[appliance] = {
                "frequency": frequency,
                "timing": timing,
                "icon": icon
            }
        else:
            appliances_usage[appliance] = {
                "frequency": "Never",
                "timing": "Anytime",
                "icon": icon
            }

# Main Content Area
col1, col2 = st.columns([2, 1])

with col1:
    # Current Bill Analysis
    st.markdown("### 📊 Your Current Bill Analysis")
    
    # Calculate average rate
    avg_rate = monthly_bill / monthly_units if monthly_units > 0 else 0
    
    # Determine bill category
    if monthly_bill > 200:
        bill_category = "High"
        bill_color = "danger-card"
        advice = "Your bill is quite high. Significant savings possible!"
    elif monthly_bill > 100:
        bill_category = "Medium"
        bill_color = "warning-card"
        advice = "Your bill is moderate. Good savings opportunities exist."
    else:
        bill_category = "Low"
        bill_color = "savings-card"
        advice = "Your bill is reasonable. Still room for optimization!"
    
    st.markdown(f"""
    <div class="{bill_color}">
        <h3>Current Monthly Bill: £{monthly_bill:.2f}</h3>
        <p><strong>Category:</strong> {bill_category} Bill</p>
        <p><strong>Units Used:</strong> {monthly_units} kWh</p>
        <p><strong>Average Rate:</strong> £{avg_rate:.3f} per kWh</p>
        <p><strong>{advice}</strong></p>
    </div>
    """, unsafe_allow_html=True)
    
    # Peak vs Off-Peak Analysis (if time of use)
    if tariff_type == "Time of Use":
        st.markdown("### ⚡ Peak vs Off-Peak Analysis")
        
        # Estimate peak usage based on appliance timing
        peak_hours = []
        if weekend_peak:
            # Weekday peak hours
            peak_start_hour = int(peak_start.split(":")[0])
            peak_end_hour = int(peak_end.split(":")[0])
            weekday_peak_hours = list(range(peak_start_hour, peak_end_hour))
            
            # Weekend peak hours
            weekend_start_hour = int(weekend_peak_start.split(":")[0])
            weekend_end_hour = int(weekend_peak_end.split(":")[0])
            weekend_peak_hours = list(range(weekend_start_hour, weekend_end_hour))
        else:
            peak_start_hour = int(peak_start.split(":")[0])
            peak_end_hour = int(peak_end.split(":")[0])
            weekday_peak_hours = list(range(peak_start_hour, peak_end_hour))
            weekend_peak_hours = weekday_peak_hours
        
        # Calculate estimated peak usage
        peak_usage_percentage = 0
        total_appliances = len([a for a in appliances_usage.values() if a["frequency"] != "Never"])
        
        if total_appliances > 0:
            peak_appliances = 0
            for appliance, usage in appliances_usage.items():
                if usage["frequency"] != "Never":
                    timing = usage["timing"]
                    if timing == "Morning (6-12)":
                        if any(h in weekday_peak_hours for h in range(6, 12)):
                            peak_appliances += 1
                    elif timing == "Afternoon (12-18)":
                        if any(h in weekday_peak_hours for h in range(12, 18)):
                            peak_appliances += 1
                    elif timing == "Evening (18-22)":
                        if any(h in weekday_peak_hours for h in range(18, 22)):
                            peak_appliances += 1
            
            peak_usage_percentage = (peak_appliances / total_appliances) * 100
        
        # Calculate costs
        peak_units = (monthly_units * peak_usage_percentage / 100)
        offpeak_units = monthly_units - peak_units
        
        if weekend_peak:
            # Simplified calculation for weekend rates
            peak_cost = (peak_units * 0.7 * peak_rate) + (peak_units * 0.3 * weekend_peak_rate)
        else:
            peak_cost = peak_units * peak_rate
        
        offpeak_cost = offpeak_units * offpeak_rate
        total_calculated_cost = peak_cost + offpeak_cost
        
        # Display analysis
        col1_1, col1_2 = st.columns(2)
        
        with col1_1:
            fig_pie = go.Figure(data=[
                go.Pie(
                    labels=['Peak Usage Cost', 'Off-Peak Usage Cost'],
                    values=[peak_cost, offpeak_cost],
                    hole=0.6,
                    marker_colors=['#dc2626', '#059669'],
                    textinfo='label+percent',
                    textfont_size=12
                )
            ])
            fig_pie.update_layout(
                title=f"Cost Distribution (Peak: {peak_usage_percentage:.0f}%)",
                height=350,
                font=dict(size=14)
            )
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with col1_2:
            fig_bar = go.Figure(data=[
                go.Bar(
                    x=['Peak Units', 'Off-Peak Units'],
                    y=[peak_units, offpeak_units],
                    marker_color=['#dc2626', '#059669'],
                    text=[f'{peak_units:.0f} kWh', f'{offpeak_units:.0f} kWh'],
                    textposition='auto',
                )
            ])
            fig_bar.update_layout(
                title="Energy Usage Distribution",
                yaxis_title="Units (kWh)",
                height=350,
                font=dict(size=14)
            )
            st.plotly_chart(fig_bar, use_container_width=True)
        
        # Peak usage advice
        if peak_usage_percentage > 60:
            st.markdown(f"""
            <div class="danger-card">
                <h4>⚠️ High Peak Usage Detected!</h4>
                <p><strong>{peak_usage_percentage:.0f}%</strong> of your usage is during expensive peak times.</p>
                <p><strong>Peak Cost:</strong> £{peak_cost:.2f} | <strong>Off-Peak Cost:</strong> £{offpeak_cost:.2f}</p>
                <p><strong>Potential Savings:</strong> £{peak_cost * 0.5:.2f}/month by shifting to off-peak times!</p>
            </div>
            """, unsafe_allow_html=True)
        elif peak_usage_percentage > 40:
            st.markdown(f"""
            <div class="warning-card">
                <h4>⚡ Moderate Peak Usage</h4>
                <p><strong>{peak_usage_percentage:.0f}%</strong> of your usage is during peak times.</p>
                <p><strong>Peak Cost:</strong> £{peak_cost:.2f} | <strong>Off-Peak Cost:</strong> £{offpeak_cost:.2f}</p>
                <p><strong>Potential Savings:</strong> £{peak_cost * 0.3:.2f}/month by optimizing timing!</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="savings-card">
                <h4>✅ Good Timing Control</h4>
                <p>Only <strong>{peak_usage_percentage:.0f}%</strong> of your usage is during peak times.</p>
                <p><strong>Peak Cost:</strong> £{peak_cost:.2f} | <strong>Off-Peak Cost:</strong> £{offpeak_cost:.2f}</p>
                <p>You're already managing your usage well!</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Appliance Analysis
    st.markdown("### 🔌 Your Appliance Usage Analysis")
    
    # Calculate appliance costs
    appliance_costs = {}
    appliance_powers = {
        "Washing Machine": 2.0,
        "Dishwasher": 1.8,
        "Tumble Dryer": 2.5,
        "Electric Oven": 2.5,
        "Fridge/Freezer": 0.15,  # Continuous but low power
        "Electric Heating": 3.0,
        "Air Conditioning": 2.0,
        "Water Heating": 2.5
    }
    
    for appliance, usage in appliances_usage.items():
        if usage["frequency"] != "Never":
            power = appliance_powers.get(appliance, 2.0)
            
            # Estimate monthly usage hours
            if usage["frequency"] == "Daily":
                hours_per_month = 30
            elif usage["frequency"] == "3-4 times/week":
                hours_per_month = 15
            elif usage["frequency"] == "1-2 times/week":
                hours_per_month = 6
            else:  # Rarely
                hours_per_month = 2
            
            # Estimate if used during peak
            timing = usage["timing"]
            is_peak_timing = False
            
            if tariff_type == "Time of Use":
                if timing == "Evening (18-22)" and peak_start_hour <= 18 and peak_end_hour >= 22:
                    is_peak_timing = True
                elif timing == "Afternoon (12-18)" and peak_start_hour <= 12 and peak_end_hour >= 18:
                    is_peak_timing = True
                elif timing == "Morning (6-12)" and peak_start_hour <= 6 and peak_end_hour >= 12:
                    is_peak_timing = True
            
            rate = peak_rate if is_peak_timing else offpeak_rate
            
            # Calculate cost
            energy = power * hours_per_month
            cost = energy * rate
            
            appliance_costs[appliance] = {
                "cost": cost,
                "energy": energy,
                "timing": timing,
                "is_peak": is_peak_timing,
                "icon": usage["icon"]
            }
    
    # Sort appliances by cost
    sorted_appliances = sorted(appliance_costs.items(), key=lambda x: x[1]["cost"], reverse=True)
    
    # Display appliance cards
    for appliance, data in sorted_appliances[:5]:  # Top 5 appliances
        peak_status = "⚡ Peak" if data["is_peak"] else "✅ Off-Peak"
        peak_color = "#dc2626" if data["is_peak"] else "#059669"
        
        st.markdown(f"""
        <div class="appliance-item">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h4 style="margin: 0; color: #1f2937;">{data['icon']} {appliance}</h4>
                    <p style="margin: 0.25rem 0; color: #6b7280;">{data['energy']:.1f} kWh/month • {data['timing']}</p>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 1.25rem; font-weight: 700; color: #1f2937;">£{data['cost']:.2f}</div>
                    <div style="font-size: 0.875rem; color: {peak_color}; font-weight: 600;">{peak_status}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Appliance cost breakdown chart
    if appliance_costs:
        appliance_names = list(appliance_costs.keys())
        appliance_costs_list = [data["cost"] for data in appliance_costs.values()]
        
        fig_appliance = px.pie(
            values=appliance_costs_list,
            names=appliance_names,
            title='Cost by Appliance',
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig_appliance.update_traces(textposition='inside', textinfo='percent+label')
        fig_appliance.update_layout(height=400, font=dict(size=14))
        st.plotly_chart(fig_appliance, use_container_width=True)

with col2:
    # Savings Calculator
    st.markdown("### 💰 Savings Calculator")
    
    st.markdown("#### Try Different Scenarios:")
    
    # Scenario 1: Shift to off-peak
    st.markdown("**1. Shift Usage to Off-Peak**")
    
    shift_percentage = st.slider(
        "Shift peak usage to off-peak:",
        min_value=0, max_value=100, value=50, step=5,
        help="What percentage of peak usage can you move to cheaper times?"
    )
    
    if tariff_type == "Time of Use" and peak_usage_percentage > 0:
        current_peak_cost = peak_cost
        potential_savings = current_peak_cost * (shift_percentage / 100) * ((peak_rate - offpeak_rate) / peak_rate)
        
        st.markdown(f"""
        <div class="savings-card">
            <h4>💡 Potential Savings</h4>
            <p><strong>Monthly:</strong> £{potential_savings:.2f}</p>
            <p><strong>Annually:</strong> £{potential_savings * 12:.2f}</p>
            <p><strong>New Bill:</strong> £{monthly_bill - potential_savings:.2f}</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Scenario 2: Reduce usage
    st.markdown("**2. Reduce Overall Usage**")
    
    reduction_percentage = st.slider(
        "Reduce consumption by:",
        min_value=0, max_value=30, value=10, step=5,
        help="What percentage reduction can you achieve?"
    )
    
    usage_savings = monthly_bill * (reduction_percentage / 100)
    
    st.markdown(f"""
    <div class="savings-card">
        <h4>💡 Usage Reduction Savings</h4>
        <p><strong>Monthly:</strong> £{usage_savings:.2f}</p>
        <p><strong>Annually:</strong> £{usage_savings * 12:.2f}</p>
        <p><strong>New Bill:</strong> £{monthly_bill - usage_savings:.2f}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Scenario 3: Upgrade appliances
    st.markdown("**3. Upgrade Efficient Appliances**")
    
    upgrade_savings = 0
    if "Fridge/Freezer" in appliance_costs:
        fridge_savings = appliance_costs["Fridge/Freezer"]["cost"] * 0.3  # 30% savings with efficient fridge
        upgrade_savings += fridge_savings
    
    if "Washing Machine" in appliance_costs:
        washing_savings = appliance_costs["Washing Machine"]["cost"] * 0.2  # 20% savings
        upgrade_savings += washing_savings
    
    if upgrade_savings > 0:
        st.markdown(f"""
        <div class="savings-card">
            <h4>🔄 Appliance Upgrade Savings</h4>
            <p><strong>Monthly:</strong> £{upgrade_savings:.2f}</p>
            <p><strong>Annually:</strong> £{upgrade_savings * 12:.2f}</p>
            <p><strong>Payback Period:</strong> ~{500 / upgrade_savings:.0f} months</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Total potential savings
    total_savings = 0
    if tariff_type == "Time of Use" and peak_usage_percentage > 0:
        total_savings += potential_savings
    total_savings += usage_savings
    total_savings += upgrade_savings
    
    if total_savings > 0:
        st.markdown(f"""
        <div class="result-card">
            <div class="big-number savings">£{total_savings:.2f}</div>
            <div class="metric-label">Total Monthly Savings Potential</div>
            <div class="metric-label">£{total_savings * 12:.2f} per year!</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Personalized Recommendations
    st.markdown("### 🎯 Personalized Recommendations")
    
    recommendations = []
    
    # High bill recommendations
    if monthly_bill > 200:
        recommendations.append({
            "title": "🏠 High Bill Action Plan",
            "description": "Focus on reducing overall consumption and upgrading inefficient appliances.",
            "priority": "High"
        })
    
    # Peak usage recommendations
    if tariff_type == "Time of Use" and peak_usage_percentage > 50:
        recommendations.append({
            "title": "⏰ Optimize Your Timing",
            "description": "Shift washing machine, dishwasher, and oven use to off-peak hours.",
            "priority": "High"
        })
    
    # Appliance-specific recommendations
    for appliance, data in sorted_appliances[:3]:
        if data["cost"] > 30:
            recommendations.append({
                "title": f"{data['icon']} {appliance}",
                "description": f"This appliance costs £{data['cost']:.2f}/month. Consider upgrading or reducing usage.",
                "priority": "Medium"
            })
    
    # General recommendations
    if monthly_units > 800:
        recommendations.append({
            "title": "💡 Energy Efficiency",
            "description": "Your usage is high. Consider LED bulbs, better insulation, and smart thermostats.",
            "priority": "Medium"
        })
    
    # Display recommendations
    for rec in recommendations[:5]:  # Top 5 recommendations
        priority_color = "#dc2626" if rec["priority"] == "High" else "#3b82f6"
        
        st.markdown(f"""
        <div class="recommendation-item">
            <h4 style="color: {priority_color};">{rec['title']}</h4>
            <p>{rec['description']}</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Quick actions
    st.markdown("### 🚀 Quick Actions")
    
    if st.button("📱 Download Your Report", use_container_width=True):
        st.success("Report download feature coming soon!")
    
    if st.button("🔄 Try Different Scenarios", use_container_width=True):
        st.rerun()
    
    if st.button("📧 Email Recommendations", use_container_width=True):
        st.success("Email feature coming soon!")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #6b7280; margin: 2rem 0;">
    <h3>🧮 Your Personal Bill Simulator</h3>
    <p>Understanding your electricity bill has never been easier!</p>
    <p><strong>Try different scenarios to maximize your savings!</strong></p>
</div>
""", unsafe_allow_html=True)

# Run the app
if __name__ == "__main__":
    st.write("")
