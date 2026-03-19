import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Bill Calculator Configuration
st.set_page_config(
    page_title="Bill Calculator",
    page_icon="💰",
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
    
    .calculator-header {
        background: linear-gradient(135deg, #10B981 0%, #059669 100%);
        padding: 2rem;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(16, 185, 129, 0.3);
    }
    
    .calculator-header h1 {
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0;
        text-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    .calculator-header p {
        font-size: 1.1rem;
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
    }
    
    .setup-section {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 3px 15px rgba(0,0,0,0.08);
        border: 1px solid #e5e7eb;
    }
    
    .setup-section h3 {
        color: #1f2937;
        margin-top: 0;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .appliance-card {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 3px 15px rgba(0,0,0,0.08);
        border: 1px solid #e5e7eb;
        transition: all 0.3s ease;
    }
    
    .appliance-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 5px 20px rgba(0,0,0,0.12);
    }
    
    .appliance-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 1rem;
    }
    
    .appliance-title {
        font-size: 1.25rem;
        font-weight: 600;
        color: #1f2937;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .appliance-icon {
        font-size: 2rem;
    }
    
    .cost-display {
        font-size: 1.5rem;
        font-weight: 700;
        color: #059669;
    }
    
    .high-usage {
        color: #dc2626;
    }
    
    .medium-usage {
        color: #d97706;
    }
    
    .low-usage {
        color: #059669;
    }
    
    .bill-result {
        background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
        border-radius: 20px;
        padding: 2rem;
        margin: 2rem 0;
        box-shadow: 0 5px 25px rgba(16, 185, 129, 0.2);
        border: 2px solid #059669;
        text-align: center;
    }
    
    .bill-amount {
        font-size: 4rem;
        font-weight: 800;
        color: #059669;
        line-height: 1;
        margin: 0;
    }
    
    .bill-label {
        font-size: 1.25rem;
        color: #065f46;
        margin: 0.5rem 0 0 0;
        font-weight: 600;
    }
    
    .peak-indicator {
        background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);
        border-left: 5px solid #dc2626;
        border-radius: 10px;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    .offpeak-indicator {
        background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);
        border-left: 5px solid #059669;
        border-radius: 10px;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    .usage-bar {
        background: #e5e7eb;
        border-radius: 10px;
        height: 8px;
        overflow: hidden;
        margin: 0.5rem 0;
    }
    
    .usage-fill {
        height: 100%;
        border-radius: 10px;
        transition: width 0.5s ease;
    }
    
    .usage-fill.high {
        background: linear-gradient(90deg, #dc2626, #ef4444);
    }
    
    .usage-fill.medium {
        background: linear-gradient(90deg, #d97706, #f59e0b);
    }
    
    .usage-fill.low {
        background: linear-gradient(90deg, #059669, #10b981);
    }
    
    .chart-container {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 3px 15px rgba(0,0,0,0.08);
        border: 1px solid #e5e7eb;
    }
    
    .recommendation-box {
        background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%);
        border-left: 5px solid #3b82f6;
        border-radius: 10px;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    .recommendation-box h4 {
        color: #1d4ed8;
        margin-top: 0;
        margin-bottom: 0.5rem;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        border: none;
        padding: 0.75rem 1.5rem;
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #059669 0%, #047857 100%);
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(5, 150, 105, 0.3);
    }
    
    .stSelectbox > div > div > select,
    .stSlider > div > div > div,
    .stNumberInput > div > div > input {
        font-size: 1rem;
        border-radius: 8px;
    }
    
    .timing-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.875rem;
        font-weight: 600;
        margin: 0.25rem;
    }
    
    .timing-badge.peak {
        background: #fee2e2;
        color: #dc2626;
    }
    
    .timing-badge.offpeak {
        background: #d1fae5;
        color: #059669;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="calculator-header">
    <h1>💰 Electricity Bill Calculator</h1>
    <p>Add your appliances and usage to calculate your potential bill and discover savings opportunities</p>
</div>
""", unsafe_allow_html=True)

# Sidebar for tariff setup
st.sidebar.markdown("## ⚡ Tariff Setup")
st.sidebar.markdown("Configure your electricity rates first:")

# Tariff Configuration
with st.sidebar:
    tariff_type = st.selectbox(
        "Tariff Type:",
        ["Time of Use", "Standard Rate", "Economy 7"],
        help="Choose your electricity tariff type"
    )
    
    if tariff_type == "Time of Use":
        st.markdown("### Peak & Off-Peak Rates")
        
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
        
        st.markdown("### Peak Hours")
        
        peak_start = st.selectbox(
            "Peak Start Time:",
            ["06:00", "07:00", "08:00", "09:00", "10:00", "11:00", "12:00", "13:00", "14:00", "15:00", "16:00", "17:00"],
            index=11
        )
        
        peak_end = st.selectbox(
            "Peak End Time:",
            ["18:00", "19:00", "20:00", "21:00", "22:00", "23:00", "00:00"],
            index=3
        )
        
        # Convert to hours for calculations
        peak_start_hour = int(peak_start.split(":")[0])
        peak_end_hour = int(peak_end.split(":")[0])
        
        # Handle midnight wrap-around
        if peak_end_hour < peak_start_hour:
            peak_hours = list(range(peak_start_hour, 24)) + list(range(0, peak_end_hour))
        else:
            peak_hours = list(range(peak_start_hour, peak_end_hour))
        
        offpeak_hours = [h for h in range(24) if h not in peak_hours]
        
        st.markdown(f"**Peak Hours:** {peak_start} - {peak_end}")
        st.markdown(f"**Off-Peak Hours:** All other times")
        
    elif tariff_type == "Standard Rate":
        standard_rate = st.number_input(
            "Standard Rate (£/kWh):",
            min_value=0.0, max_value=1.0, value=0.30, step=0.001,
            help="Your electricity rate"
        )
        peak_rate = standard_rate
        offpeak_rate = standard_rate
        peak_hours = []
        offpeak_hours = list(range(24))
        
    else:  # Economy 7
        peak_rate = st.number_input(
            "Day Rate (£/kWh):",
            min_value=0.0, max_value=1.0, value=0.35, step=0.001
        )
        
        offpeak_rate = st.number_input(
            "Night Rate (£/kWh):",
            min_value=0.0, max_value=1.0, value=0.20, step=0.001
        )
        
        peak_hours = list(range(7, 24))  # 7 AM to 11 PM
        offpeak_hours = list(range(0, 7))  # 11 PM to 7 AM

# Main content area
col1, col2 = st.columns([3, 1])

with col1:
    st.markdown("## 🔌 Add Your Appliances")
    st.markdown("Configure your appliances and usage patterns to calculate your bill:")
    
    # Appliance database with power ratings
    appliance_data = {
        "Washing Machine": {"icon": "🧺", "power": 2.0, "typical_duration": 1.5},
        "Dishwasher": {"icon": "🍽️", "power": 1.8, "typical_duration": 2.0},
        "Tumble Dryer": {"icon": "👕", "power": 2.5, "typical_duration": 1.0},
        "Electric Oven": {"icon": "👨‍🍳", "power": 2.5, "typical_duration": 1.5},
        "Microwave": {"icon": "📦", "power": 1.0, "typical_duration": 0.25},
        "Fridge/Freezer": {"icon": "❄️", "power": 0.15, "typical_duration": 24},  # Continuous
        "Electric Hob": {"icon": "🍳", "power": 2.0, "typical_duration": 0.75},
        "Kettle": {"icon": "☕", "power": 3.0, "typical_duration": 0.1},
        "Electric Heating": {"icon": "🔥", "power": 3.0, "typical_duration": 4.0},
        "Air Conditioner": {"icon": "❄️", "power": 2.0, "typical_duration": 3.0},
        "Water Heater": {"icon": "🚿", "power": 2.5, "typical_duration": 2.0},
        "TV/Entertainment": {"icon": "📺", "power": 0.3, "typical_duration": 4.0},
        "Computer": {"icon": "💻", "power": 0.2, "typical_duration": 6.0},
        "Lighting": {"icon": "💡", "power": 0.1, "typical_duration": 6.0},
        "Vacuum Cleaner": {"icon": "🧹", "power": 1.5, "typical_duration": 0.5}
    }
    
    # Initialize session state for appliances
    if 'user_appliances' not in st.session_state:
        st.session_state.user_appliances = []
    
    # Add appliance section
    with st.expander("➕ Add New Appliance", expanded=True):
        col_add1, col_add2, col_add3 = st.columns(3)
        
        with col_add1:
            selected_appliance = st.selectbox(
                "Select Appliance:",
                list(appliance_data.keys()),
                key="new_appliance"
            )
        
        with col_add2:
            frequency = st.selectbox(
                "How often?",
                ["Daily", "3-4 times/week", "1-2 times/week", "Weekly", "Monthly"],
                key="new_frequency"
            )
        
        with col_add3:
            # Get timing options
            timing_options = ["Morning (6-12)", "Afternoon (12-18)", "Evening (18-22)", "Night (22-6)"]
            if tariff_type == "Time of Use":
                timing_options = ["Morning (6-12)", "Afternoon (12-18)", "Evening (18-22)", "Night (22-6)", "During Peak Hours", "During Off-Peak Hours"]
            
            timing = st.selectbox(
                "When do you use it?",
                timing_options,
                key="new_timing"
            )
        
        if st.button("➕ Add Appliance", use_container_width=True):
            # Calculate monthly usage
            freq_multiplier = {
                "Daily": 30,
                "3-4 times/week": 15,
                "1-2 times/week": 6,
                "Weekly": 4,
                "Monthly": 1
            }
            
            appliance_info = appliance_data[selected_appliance]
            power = appliance_info["power"]
            duration = appliance_info["typical_duration"]
            monthly_hours = freq_multiplier[frequency] * duration
            
            # Determine if peak usage
            is_peak = False
            if tariff_type == "Time of Use":
                if timing == "During Peak Hours":
                    is_peak = True
                elif timing == "During Off-Peak Hours":
                    is_peak = False
                else:
                    # Check if timing overlaps with peak hours
                    if "Morning" in timing:
                        if any(h in peak_hours for h in range(6, 12)):
                            is_peak = True
                    elif "Afternoon" in timing:
                        if any(h in peak_hours for h in range(12, 18)):
                            is_peak = True
                    elif "Evening" in timing:
                        if any(h in peak_hours for h in range(18, 22)):
                            is_peak = True
                    elif "Night" in timing:
                        if any(h in peak_hours for h in range(22, 24)) or any(h in peak_hours for h in range(0, 6)):
                            is_peak = True
            
            # Calculate cost
            rate = peak_rate if is_peak else offpeak_rate
            energy = power * monthly_hours
            cost = energy * rate
            
            # Add to session state
            st.session_state.user_appliances.append({
                "name": selected_appliance,
                "icon": appliance_info["icon"],
                "power": power,
                "frequency": frequency,
                "timing": timing,
                "monthly_hours": monthly_hours,
                "energy": energy,
                "cost": cost,
                "is_peak": is_peak
            })
            
            st.success(f"Added {selected_appliance} to your bill calculation!")
            st.rerun()
    
    # Display added appliances
    if st.session_state.user_appliances:
        st.markdown("### 📋 Your Appliances")
        
        # Sort by cost (highest first)
        sorted_appliances = sorted(st.session_state.user_appliances, key=lambda x: x['cost'], reverse=True)
        
        for i, appliance in enumerate(sorted_appliances):
            # Determine usage level
            if appliance['cost'] > 30:
                usage_class = "high-usage"
                usage_level = "High Usage"
            elif appliance['cost'] > 15:
                usage_class = "medium-usage"
                usage_level = "Medium Usage"
            else:
                usage_class = "low-usage"
                usage_level = "Low Usage"
            
            # Peak/off-peak badge
            peak_badge = "⚡ Peak" if appliance['is_peak'] else "✅ Off-Peak"
            peak_class = "peak" if appliance['is_peak'] else "offpeak"
            
            st.markdown(f"""
            <div class="appliance-card">
                <div class="appliance-header">
                    <div class="appliance-title">
                        <span class="appliance-icon">{appliance['icon']}</span>
                        {appliance['name']}
                    </div>
                    <div class="cost-display {usage_class}">£{appliance['cost']:.2f}/month</div>
                </div>
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                    <span><strong>{appliance['frequency']}</strong> • {appliance['energy']:.1f} kWh/month</span>
                    <span class="timing-badge {peak_class}">{peak_badge}</span>
                </div>
                <div class="usage-bar">
                    <div class="usage-fill {usage_class}" style="width: {min(100, (appliance['cost'] / 50) * 100)}%"></div>
                </div>
                <div style="display: flex; justify-content: space-between; margin-top: 0.5rem;">
                    <small>Power: {appliance['power']} kW • {appliance['monthly_hours']:.1f} hrs/month</small>
                    <small><strong>{usage_level}</strong></small>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Remove appliance option
        if st.button("🗑️ Remove Last Appliance", use_container_width=True):
            if st.session_state.user_appliances:
                removed = st.session_state.user_appliances.pop()
                st.success(f"Removed {removed['name']}")
                st.rerun()
    
    else:
        st.info("👆 Add your first appliance above to start calculating your bill!")

with col2:
    # Bill calculation
    st.markdown("## 💰 Your Calculated Bill")
    
    if st.session_state.user_appliances:
        # Calculate totals
        total_energy = sum(app['energy'] for app in st.session_state.user_appliances)
        total_cost = sum(app['cost'] for app in st.session_state.user_appliances)
        peak_cost = sum(app['cost'] for app in st.session_state.user_appliances if app['is_peak'])
        offpeak_cost = total_cost - peak_cost
        
        # Display bill
        st.markdown(f"""
        <div class="bill-result">
            <div class="bill-amount">£{total_cost:.2f}</div>
            <div class="bill-label">Estimated Monthly Bill</div>
            <div style="margin-top: 1rem;">
                <div style="font-size: 1.1rem; color: #065f46;">
                    {total_energy:.0f} kWh • £{(total_cost/total_energy):.3f}/kWh avg
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Peak vs Off-Peak breakdown
        if tariff_type == "Time of Use":
            peak_pct = (peak_cost / total_cost) * 100 if total_cost > 0 else 0
            
            if peak_pct > 60:
                st.markdown(f"""
                <div class="peak-indicator">
                    <strong>⚠️ High Peak Usage: {peak_pct:.0f}%</strong><br>
                    £{peak_cost:.2f} of your bill comes from peak times!
                </div>
                """, unsafe_allow_html=True)
            elif peak_pct > 30:
                st.markdown(f"""
                <div class="peak-indicator">
                    <strong>⚡ Moderate Peak Usage: {peak_pct:.0f}%</strong><br>
                    £{peak_cost:.2f} of your bill comes from peak times
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="offpeak-indicator">
                    <strong>✅ Good Off-Peak Usage: {100-peak_pct:.0f}%</strong><br>
                    Only £{peak_cost:.2f} of your bill comes from peak times!
                </div>
                """, unsafe_allow_html=True)
        
        # Highest usage appliances
        st.markdown("### 📊 Highest Usage")
        
        top_appliances = sorted(st.session_state.user_appliances, key=lambda x: x['cost'], reverse=True)[:3]
        
        for i, app in enumerate(top_appliances):
            peak_status = "⚡" if app['is_peak'] else "✅"
            st.markdown(f"""
            <div style="background: #f9fafb; padding: 0.75rem; border-radius: 8px; margin: 0.5rem 0;">
                <div style="font-weight: 600;">{peak_status} {app['icon']} {app['name']}</div>
                <div style="font-size: 1.1rem; color: #059669; font-weight: 700;">£{app['cost']:.2f}/month</div>
                <div style="font-size: 0.875rem; color: #6b7280;">{app['frequency']} • {app['timing']}</div>
            </div>
            """, unsafe_allow_html=True)
        
        # Savings potential
        if tariff_type == "Time of Use" and peak_cost > 0:
            potential_savings = peak_cost * 0.5  # Assume 50% savings by shifting
            st.markdown("### 💡 Savings Potential")
            
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%); padding: 1rem; border-radius: 10px; border-left: 5px solid #d97706;">
                <div style="font-weight: 600; color: #92400e;">💰 Shift to Off-Peak</div>
                <div style="font-size: 1.25rem; color: #92400e; font-weight: 700;">Save £{potential_savings:.2f}/month</div>
                <div style="font-size: 0.875rem; color: #78350f;">Move peak usage to off-peak times</div>
            </div>
            """, unsafe_allow_html=True)
    
    else:
        st.info("➕ Add appliances to see your calculated bill!")

# Bottom section with charts and recommendations
if st.session_state.user_appliances:
    st.markdown("---")
    
    col_bottom1, col_bottom2 = st.columns(2)
    
    with col_bottom1:
        # Cost breakdown chart
        st.markdown("### 📊 Cost Breakdown")
        
        appliance_names = [app['name'] for app in st.session_state.user_appliances]
        appliance_costs = [app['cost'] for app in st.session_state.user_appliances]
        
        fig_pie = px.pie(
            values=appliance_costs,
            names=appliance_names,
            title='Cost by Appliance',
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        fig_pie.update_layout(height=400, font=dict(size=14))
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col_bottom2:
        # Peak vs off-peak chart
        if tariff_type == "Time of Use":
            st.markdown("### ⚡ Peak vs Off-Peak Analysis")
            
            peak_cost = sum(app['cost'] for app in st.session_state.user_appliances if app['is_peak'])
            offpeak_cost = sum(app['cost'] for app in st.session_state.user_appliances if not app['is_peak'])
            
            fig_comparison = go.Figure(data=[
                go.Bar(
                    name='Peak Cost',
                    x=['Peak Usage'],
                    y=[peak_cost],
                    marker_color='#dc2626'
                ),
                go.Bar(
                    name='Off-Peak Cost',
                    x=['Off-Peak Usage'],
                    y=[offpeak_cost],
                    marker_color='#059669'
                )
            ])
            
            fig_comparison.update_layout(
                title='Peak vs Off-Peak Costs',
                yaxis_title='Cost (£)',
                height=400,
                font=dict(size=14)
            )
            st.plotly_chart(fig_comparison, use_container_width=True)
    
    # Recommendations
    st.markdown("### 🎯 Personalized Recommendations")
    
    recommendations = []
    
    # High usage appliances
    high_usage_apps = [app for app in st.session_state.user_appliances if app['cost'] > 30]
    if high_usage_apps:
        recommendations.append({
            "title": "🔌 High Usage Appliances",
            "description": f"Your most expensive appliances are: {', '.join([app['name'] for app in high_usage_apps[:3]])}. Consider using them less efficiently or upgrading to more efficient models.",
            "priority": "High"
        })
    
    # Peak usage recommendations
    if tariff_type == "Time of Use":
        peak_apps = [app for app in st.session_state.user_appliances if app['is_peak']]
        if peak_apps:
            recommendations.append({
                "title": "⏰ Shift Peak Usage",
                "description": f"Move {', '.join([app['name'] for app in peak_apps[:3]])} to off-peak hours to save money. Consider using timers or scheduling.",
                "priority": "High"
            })
    
    # General efficiency
    total_energy = sum(app['energy'] for app in st.session_state.user_appliances)
    if total_energy > 500:
        recommendations.append({
            "title": "💡 Energy Efficiency",
            "description": "Your total usage is quite high. Consider LED bulbs, better insulation, and smart thermostats to reduce consumption.",
            "priority": "Medium"
        })
    
    # Display recommendations
    for rec in recommendations[:3]:
        st.markdown(f"""
        <div class="recommendation-box">
            <h4>{rec['title']}</h4>
            <p>{rec['description']}</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Action buttons
    st.markdown("### 🚀 Next Steps")
    
    col_action1, col_action2, col_action3 = st.columns(3)
    
    with col_action1:
        if st.button("🔄 Try Different Timing", use_container_width=True):
            st.info("Modify your appliance timing above to see how it affects your bill!")
    
    with col_action2:
        if st.button("➕ Add More Appliances", use_container_width=True):
            st.info("Add more appliances above to get a complete picture of your bill!")
    
    with col_action3:
        if st.button("💾 Save Configuration", use_container_width=True):
            st.success("Configuration saved feature coming soon!")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #6b7280; margin: 2rem 0;">
    <h3>💰 Your Personal Bill Calculator</h3>
    <p>Build your appliance usage and see exactly how your electricity bill is calculated!</p>
    <p><strong>Try different timing to maximize your savings!</strong></p>
</div>
""", unsafe_allow_html=True)

# Run the app
if __name__ == "__main__":
    st.write("")
