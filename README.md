# PEXOVIA Flask Burger Website

PEXOVIA is a modern burger ordering website built with Python Flask. It demonstrates a complete customer ordering flow, from selecting a delivery location to viewing an order confirmation.

## Features

- Modern burger website interface
- Burger menu and product listings
- Shopping cart
- Delivery location selection
- Login page
- Checkout page
- Order confirmation page
- Flask-based routing and signed sessions
- Responsive frontend design

## Technologies Used

- Python 3
- Flask
- HTML5
- CSS3
- JavaScript
- Jinja2
- Git and GitHub
- Vercel

## Requirements

Install the following software before running the project:

- Python 3.10 or newer
- Git
- Visual Studio Code (optional)

Check installation:

```cmd
python --version
git --version
```

## 1. Run Locally on Windows (CMD)

### Step 1: Open the project folder

Open Command Prompt and navigate to your project directory:

```cmd
cd /d D:\pexovia_flask_updated\pexovia_flask_updated
```

### Step 2: Create a virtual environment

```cmd
python -m venv .venv
```

### Step 3: Activate the virtual environment

```cmd
.venv\Scripts\activate
```

### Step 4: Install dependencies

```cmd
python -m pip install -r requirements.txt
```

### Step 5: Start the Flask application

```cmd
python app.py
```

### Step 6: Open the website

Open your browser and visit:

http://127.0.0.1:5000

Keep the CMD window open while using the website.

To stop the Flask server, press `CTRL + C`.

## 2. Clone and Run from GitHub

You can download the project directly from GitHub using Git.

### Step 1: Install Git

Download Git:

https://git-scm.com/downloads

### Step 2: Copy the GitHub repository URL

Open the PEXOVIA GitHub repository, click the green **Code** button, and copy its HTTPS URL.

### Step 3: Clone the repository

Open CMD and run:

```cmd
git clone YOUR_GITHUB_REPOSITORY_URL
```

Replace `YOUR_GITHUB_REPOSITORY_URL` with your actual repository URL.

### Step 4: Open the cloned project

```cmd
cd pexovia-burger
```

If your repository has a different folder name, use that folder name instead.

### Step 5: Create and activate virtual environment

```cmd
python -m venv .venv
.venv\Scripts\activate
```

### Step 6: Install project dependencies

```cmd
python -m pip install -r requirements.txt
```

### Step 7: Run the application

```cmd
python app.py
```

Open:

http://127.0.0.1:5000

## 3. Update an Existing GitHub Clone

If you already cloned the project and want the latest changes:

```cmd
git pull origin main
```

Then install any newly added dependencies if required:

```cmd
python -m pip install -r requirements.txt
```

## 4. Website Order Flow

The website follows this customer journey:

1. Home Page
2. Location Selection
3. Burger Menu
4. Shopping Cart
5. Login Page
6. Checkout
7. Order Confirmation

## 5. Important Demo Limitations

This project is a front-end and order-flow demonstration.

- It uses Flask signed sessions.
- It does not use a database.
- It does not permanently store customer accounts or orders.
- It does not store passwords.
- It does not process real payments.
- It does not send orders to a restaurant.
- Order information is handled through the demo application flow.

## 6. Security Configuration

Before public deployment, configure a strong `SECRET_KEY` environment variable.

Example for Windows CMD:

```cmd
set SECRET_KEY=replace-with-a-long-random-secret
```

Set the same variable in your Vercel project's Environment Variables settings for deployment.

Never publish your actual secret key on GitHub.

## 7. Deployment

The project is configured for Vercel deployment.

Live Website:

https://pexovia-burger.vercel.app/

For deployment, connect the GitHub repository to Vercel and use the existing `vercel.json` configuration.

## 8. Project Structure

```text
pexovia-burger/
│
├── api/
│   └── index.py
│
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── app.js
│   └── images/
│
├── templates/
│   ├── 404.html
│   ├── base.html
│   ├── cart.html
│   ├── checkout.html
│   ├── confirmation.html
│   ├── index.html
│   ├── location.html
│   ├── login.html
│   └── menu.html
│
├── app.py
├── requirements.txt
├── vercel.json
└── README.md
```

## Author

**Project:** PEXOVIA Flask Burger Website  
**Framework:** Python Flask  
**Project Type:** Web Development Demonstration
