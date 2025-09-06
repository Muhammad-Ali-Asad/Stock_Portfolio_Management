import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from datetime import datetime

# API Configuration
API_URL = "http://localhost:8000/api"

def get_token():
    return st.session_state.get('token')

def get_headers():
    token = get_token()
    if not token:
        return {}
    return {"Authorization": f"Bearer {token}"}

def login():
    st.title("Login")
    
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")
    
    if st.button("Login"):
        response = requests.post(
            f"{API_URL}/auth/login",
            data={"username": email, "password": password}
        )
        
        if response.status_code == 200:
            st.session_state.token = response.json()["access_token"]
            st.success("Logged in successfully!")
            st.rerun()
        else:
            st.error("Invalid credentials")

def register():
    st.title("Register")
    
    full_name = st.text_input("Full Name")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")
    
    if st.button("Register"):
        response = requests.post(
            f"{API_URL}/auth/register",
            json={"full_name": full_name, "email": email, "password": password}
        )
        
        if response.status_code == 200:
            st.session_state.token = response.json()["access_token"]
            st.success("Registered successfully!")
            st.rerun()
        else:
            st.error("Registration failed")

def setup_profile():
    st.title("Setup Profile")
    
    income_range = st.selectbox(
        "Income Range",
        ["0-50000", "50001-100000", "100001+"]
    )
    
    risk_appetite = st.selectbox(
        "Risk Appetite",
        ["low", "medium", "high"]
    )
    
    investment_duration = st.number_input(
        "Investment Duration (months)",
        min_value=1,
        value=12
    )
    
    religion = st.text_input("Religion (optional)")
    
    ethical_beliefs = st.multiselect(
        "Ethical Beliefs",
        ["shariah_compliant", "no_alcohol", "no_gambling"]
    )
    
    if st.button("Save Profile"):
        response = requests.post(
            f"{API_URL}/profile/setup",
            headers=get_headers(),
            json={
                "income_range": income_range,
                "risk_appetite": risk_appetite,
                "investment_duration": investment_duration,
                "religion": religion,
                "ethical_beliefs": ethical_beliefs
            }
        )
        
        if response.status_code == 200:
            st.success("Profile updated successfully!")
        else:
            st.error("Failed to update profile")

def view_portfolio():
    st.title("Portfolio")
    
    # Get portfolio data
    response = requests.get(
        f"{API_URL}/portfolio",
        headers=get_headers()
    )
    
    if response.status_code == 200:
        portfolio = response.json()
        
        if portfolio:
            # Create DataFrame
            df = pd.DataFrame(portfolio)
            
            # Display summary
            summary_response = requests.get(
                f"{API_URL}/portfolio/summary",
                headers=get_headers()
            )
            if summary_response.status_code == 200:
                summary = summary_response.json()
                col1, col2, col3, col4 = st.columns(4)
                
                col1.metric("Total Value", f"${summary['total_value']:,.2f}")
                col2.metric("Total Cost", f"${summary['total_cost']:,.2f}")
                col3.metric("Total Gain/Loss", f"${summary['total_gain_loss']:,.2f}")
                col4.metric("Return", f"{summary['gain_loss_percentage']:.2f}%")
            
            # Display portfolio table
            st.dataframe(df)
            
            # Create pie chart of portfolio composition
            fig = px.pie(df, values='quantity', names='ticker', title='Portfolio Composition')
            st.plotly_chart(fig)
        else:
            st.info("Your portfolio is empty")
    else:
        st.error("Failed to load portfolio")

def stock_recommendations():
    st.title("Stock Recommendations")
    
    response = requests.get(
        f"{API_URL}/stocks/recommendations",
        headers=get_headers()
    )
    
    if response.status_code == 200:
        stocks = response.json()
        if stocks:
            df = pd.DataFrame(stocks)
            st.dataframe(df)
            
            # Add stock to portfolio
            selected_stock = st.selectbox("Select Stock to Add", df['ticker'].tolist())
            quantity = st.number_input("Quantity", min_value=0.1, step=0.1)
            
            if st.button("Add to Portfolio"):
                response = requests.post(
                    f"{API_URL}/portfolio/add",
                    headers=get_headers(),
                    json={
                        "ticker": selected_stock,
                        "quantity": quantity,
                        "buy_price": float(df[df['ticker'] == selected_stock]['price'].iloc[0]),
                        "buy_date": datetime.now().isoformat(),
                        "current_price": float(df[df['ticker'] == selected_stock]['price'].iloc[0])
                    }
                )
                
                if response.status_code == 200:
                    st.success(f"Added {quantity} shares of {selected_stock} to portfolio!")
                else:
                    st.error("Failed to add stock to portfolio")
        else:
            st.info("No recommendations available")
    else:
        st.error("Failed to load recommendations")

def main():
    st.sidebar.title("Navigation")
    
    if not get_token():
        page = st.sidebar.radio("Go to", ["Login", "Register"])
        
        if page == "Login":
            login()
        else:
            register()
    else:
        page = st.sidebar.radio(
            "Go to",
            ["Profile Setup", "Portfolio", "Stock Recommendations"]
        )
        
        if st.sidebar.button("Logout"):
            st.session_state.token = None
            st.experimental_rerun()
        
        if page == "Profile Setup":
            setup_profile()
        elif page == "Portfolio":
            view_portfolio()
        else:
            stock_recommendations()

if __name__ == "__main__":
    st.set_page_config(
        page_title="Stock Portfolio Manager",
        page_icon="📈",
        layout="wide"
    )
    main()
