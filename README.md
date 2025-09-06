# Stock Portfolio Management Application

A full-stack application for managing stock portfolios with personalized recommendations based on user preferences and ethical beliefs.

## Tech Stack

- Backend: FastAPI (Python)
- Database: MongoDB
- Frontend: Streamlit
- Stock Data: yfinance

## Features

- User Authentication (JWT)
- User Profile Setup
  - Income Range
  - Risk Appetite
  - Investment Duration
  - Religious/Ethical Preferences
- Stock Recommendations
  - Based on Risk Profile
  - Ethical/Religious Filters
- Portfolio Management
  - Add/Remove Stocks
  - Track Performance
  - Visualizations

## Setup Instructions

1. Install MongoDB and ensure it's running on localhost:27017

2. Create a Python virtual environment and activate it:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Start the FastAPI backend:
```bash
cd backend
uvicorn main:app --reload
or
uvicorn backend.main:app --reload
```

5. In a new terminal, sync stock data to MongoDB:
```bash
python backend/utils/sync_stocks.py
```

6. Start the Streamlit frontend:
```bash
cd frontend
streamlit run app.py
```

7. Access the application:
- Frontend: http://localhost:8501
- Backend API docs: http://localhost:8000/docs

## Environment Variables

Create a `.env` file in the root directory with the following variables:
```
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=stock_portfolio
SECRET_KEY=your-secret-key-for-jwt
```

## Project Structure

```
stock_portfolio/
├── backend/
│   ├── models/
│   │   ├── user.py
│   │   ├── stock.py
│   │   ├── portfolio.py
│   │   └── user_profile.py
│   ├── routers/
│   │   ├── auth.py
│   │   ├── stocks.py
│   │   ├── portfolio.py
│   │   └── user_profile.py
│   ├── utils/
│   │   ├── auth.py
│   │   ├── stock_recommendations.py
│   │   └── sync_stocks.py
│   ├── database/
│   │   └── mongodb.py
│   ├── config.py
│   └── main.py
├── frontend/
│   └── app.py
├── tickers.py
├── requirements.txt
└── README.md
```
