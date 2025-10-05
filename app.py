#!/usr/bin/env python3
"""
Property Abacus - A Streamlit app for property valuation calculations
Tool to compute offer to properties
"""

import streamlit as st
import sqlite3
import pandas as pd
from PIL import Image
import os

# Page configuration
st.set_page_config(
    page_title="Property Abacus",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Database connection functions
@st.cache_data
def get_refurbish_items():
    """Fetch all refurbish cost items from database"""
    conn = sqlite3.connect("property.db")
    query = "SELECT ID, Item, Price_unit FROM Refurbish_Cost ORDER BY Item"
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

@st.cache_data
def get_operational_costs():
    """Fetch all operational cost items from database"""
    conn = sqlite3.connect("property.db")
    query = "SELECT Item, Cost_Percent FROM Operational_Cost"
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def get_operational_rate(item_name):
    """Get specific operational cost rate by item name"""
    operational_costs = get_operational_costs()
    rate = operational_costs[operational_costs['Item'] == item_name]['Cost_Percent'].iloc[0]
    return rate

# Calculation functions
def calculate_duv_ltv(done_up_value):
    """Calculate DUV_LTV (75% of Done-Up Value)"""
    return round(0.75 * done_up_value, 2)

def calculate_stamp_duty(asking_price):
    """Calculate stamp duty cost"""
    stamp_duty_rate = get_operational_rate("Stamp_duty")
    return round((stamp_duty_rate * asking_price) / 100, 2)

def calculate_legal_fees():
    """Get legal fees from database"""
    return get_operational_rate("Solicitor")

def calculate_broker_fees():
    """Get broker fees from database"""
    return get_operational_rate("Broker")

def calculate_total_cost(total_refurbish_cost, stamp_duty_cost, legal_fees, broker_fees):
    """Calculate total cost"""
    return total_refurbish_cost + stamp_duty_cost + legal_fees + broker_fees

def calculate_maximum_offer_not_leaving_cash(duv_ltv, total_cost):
    """Calculate maximum offer not leaving cash"""
    return duv_ltv - total_cost

def calculate_management_cost(pcm):
    """Calculate monthly management cost"""
    management_rate = get_operational_rate("Management")
    return round((pcm * management_rate) / 100, 2)

def calculate_maintenance_cost(pcm):
    """Calculate monthly maintenance cost"""
    maintenance_rate = get_operational_rate("Maintenance")
    return round((pcm * maintenance_rate) / 100, 2)

def calculate_borrowing_cost(duv_ltv):
    """Calculate monthly borrowing cost"""
    finance_interest_rate = get_operational_rate("Finance_interest")
    return round(duv_ltv * (finance_interest_rate / 1200), 2)

def calculate_monthly_cash_flow(rent_price, management_cost, maintenance_cost, borrowing_cost):
    """Calculate monthly cash flow"""
    return rent_price - (management_cost + maintenance_cost + borrowing_cost)

def calculate_cash_leaving_in_property(monthly_cash_flow, months_to_recover):
    """Calculate cash leaving in the property"""
    return monthly_cash_flow * months_to_recover

def calculate_maximum_offer_leaving_cash(max_offer_not_leaving, cash_leaving):
    """Calculate maximum offer leaving cash"""
    return max_offer_not_leaving + cash_leaving

def calculate_total_cash_needed_not_leaving(max_offer_not_leaving, total_refurbish_cost, legal_fees, broker_fees):
    """Calculate total cash needed not leaving cash"""
    stamp_duty_on_offer = (get_operational_rate("Stamp_duty") * max_offer_not_leaving) / 100
    return (max_offer_not_leaving * 0.25) + stamp_duty_on_offer + total_refurbish_cost + legal_fees + broker_fees

def calculate_total_cash_needed_leaving(max_offer_leaving, total_refurbish_cost, legal_fees, broker_fees):
    """Calculate total cash needed leaving cash"""
    stamp_duty_on_offer = (get_operational_rate("Stamp_duty") * max_offer_leaving) / 100
    return (max_offer_leaving * 0.25) + stamp_duty_on_offer + total_refurbish_cost + legal_fees + broker_fees

# Main app
def main():
    # Header with logo
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        # Load and display logo
        if os.path.exists("Logo.jpg"):
            logo = Image.open("Logo.jpg")
            st.image(logo, width=200)
        
        st.title("Property Abacus")
        st.subheader("Tool to compute offer to properties")
        
    st.markdown("---")
    
    # Create two columns for layout
    left_col, right_col = st.columns([1, 1])
    
    with left_col:
        st.header("📊 Input Parameters")
        
        # Main input module
        st.subheader("Main Module")
        asking_price = st.number_input("Asking Price (£)", min_value=0.0, value=100000.0, step=1000.0, format="%.2f")
        done_up_value = st.number_input("Done-Up Value (£)", min_value=0.0, value=115000.0, step=1000.0, format="%.2f")
        rent_price_pcm = st.number_input("Rent Price (PCM) (£)", min_value=0.0, value=900.0, step=50.0, format="%.2f")
        months_to_recover = st.number_input("Months to recover the invested capital", min_value=1, value=48, step=1)
        
        st.markdown("---")
        
        # Refurbish cost module
        st.subheader("Refurbish Cost Module")
        
        # Get refurbish items from database
        refurbish_items = get_refurbish_items()
        
        # Initialize session state for refurbish quantities if not exists
        if 'refurbish_quantities' not in st.session_state:
            st.session_state.refurbish_quantities = {}
        
        total_refurbish_cost = 0
        
        st.write("Select refurbish items and quantities:")
        
        # Create input fields for each refurbish item
        for idx, row in refurbish_items.iterrows():
            item_id = row['ID']
            item_name = row['Item']
            price_unit = row['Price_unit']
            
            # Create columns for item display
            item_col1, item_col2, item_col3, item_col4 = st.columns([3, 1, 1, 1])
            
            with item_col1:
                st.write(f"{item_name}")
            with item_col2:
                st.write(f"£{price_unit:.2f}")
            with item_col3:
                quantity = st.number_input(
                    f"Units",
                    min_value=0,
                    value=st.session_state.refurbish_quantities.get(item_id, 0),
                    key=f"refurbish_{item_id}",
                    step=1
                )
                st.session_state.refurbish_quantities[item_id] = quantity
            with item_col4:
                item_cost = quantity * price_unit
                st.write(f"£{item_cost:.2f}")
            
            # Calculate cost for this item
            total_refurbish_cost += item_cost
        
        # Display total refurbish cost
        st.markdown("---")
        st.metric("**Total Refurbish Cost**", f"£{total_refurbish_cost:,.2f}")
    
    with right_col:
        st.header("📈 Calculations & Results")
        
        # Perform all calculations
        duv_ltv = calculate_duv_ltv(done_up_value)
        stamp_duty_cost = calculate_stamp_duty(asking_price)
        legal_fees = calculate_legal_fees()
        broker_fees = calculate_broker_fees()
        total_cost = calculate_total_cost(total_refurbish_cost, stamp_duty_cost, legal_fees, broker_fees)
        
        max_offer_not_leaving = calculate_maximum_offer_not_leaving_cash(duv_ltv, total_cost)
        
        # Monthly costs
        management_cost = calculate_management_cost(rent_price_pcm)
        maintenance_cost = calculate_maintenance_cost(rent_price_pcm)
        borrowing_cost = calculate_borrowing_cost(duv_ltv)
        monthly_cash_flow = calculate_monthly_cash_flow(rent_price_pcm, management_cost, maintenance_cost, borrowing_cost)
        
        cash_leaving = calculate_cash_leaving_in_property(monthly_cash_flow, months_to_recover)
        max_offer_leaving = calculate_maximum_offer_leaving_cash(max_offer_not_leaving, cash_leaving)
        
        total_cash_needed_not_leaving = calculate_total_cash_needed_not_leaving(max_offer_not_leaving, total_refurbish_cost, legal_fees, broker_fees)
        total_cash_needed_leaving = calculate_total_cash_needed_leaving(max_offer_leaving, total_refurbish_cost, legal_fees, broker_fees)
        
        # Summary outputs section
        st.subheader("Summary Outputs")
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Maximum Offer not-leaving cash", f"£{max_offer_not_leaving:,.2f}")
            st.metric("Maximum Offer leaving cash", f"£{max_offer_leaving:,.2f}")
            st.metric("Total Refurbish Cost", f"£{total_refurbish_cost:,.2f}")
        
        with col2:
            st.metric("Total cash needed not-leaving cash", f"£{total_cash_needed_not_leaving:,.2f}")
            st.metric("Total cash needed leaving cash", f"£{total_cash_needed_leaving:,.2f}")
            st.metric("Cash leaving in the property", f"£{cash_leaving:,.2f}")
        
        st.markdown("---")
        
        # Detailed outputs in the Abacus Module
        st.subheader("Detailed Outputs - Abacus Module")
        
        st.metric("DUV_LTV (75%)", f"£{duv_ltv:,.2f}")
        
        st.write("**List of Costs:**")
        cost_data = {
            "Cost Item": ["Total Refurbish Cost", "Stamp Duty", "Legal Fees", "Broker Fees", "**Total Cost**"],
            "Amount (£)": [f"{total_refurbish_cost:,.2f}", f"{stamp_duty_cost:,.2f}", f"{legal_fees:,.2f}", f"{broker_fees:,.2f}", f"**{total_cost:,.2f}**"]
        }
        cost_df = pd.DataFrame(cost_data)
        st.dataframe(cost_df, use_container_width=True, hide_index=True)
        
        st.write("**Monthly Cash Flow Breakdown:**")
        cash_flow_data = {
            "Item": ["Rent Price", "Management", "Maintenance", "Borrowing Cost", "**Monthly Cash Flow**"],
            "Amount (£)": [f"{rent_price_pcm:,.2f}", f"-{management_cost:,.2f}", f"-{maintenance_cost:,.2f}", f"-{borrowing_cost:,.2f}", f"**{monthly_cash_flow:,.2f}**"]
        }
        cash_flow_df = pd.DataFrame(cash_flow_data)
        st.dataframe(cash_flow_df, use_container_width=True, hide_index=True)

if __name__ == "__main__":
    main()

# To run the app, use the command in terminal:
# /usr/local/bin/python3 -m streamlit run app.py
# Alternatively, you can use:
# streamlit run app.py --server.port 8501  