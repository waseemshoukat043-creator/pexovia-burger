# PEXOVIA Flask Burger Website

## Local run (Windows CMD)
```cmd
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## Order flow
Location -> Menu -> Cart -> Login -> Checkout -> Confirmation.

## Important demo limitations
This is a front-end/order-flow demonstration. It uses Flask signed sessions, has no database, does not store passwords, does not process payments, and does not send orders to a restaurant. Set a strong `SECRET_KEY` environment variable before public deployment. Vercel deployments need a persistent environment variable for `SECRET_KEY`.
