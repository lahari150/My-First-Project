# E-Commerce Order Tracking System

A Flask and MySQL academic project based on the accompanying Software Engineering project report.

## Features
- Customer registration and login
- Product browsing
- Order placement with stock validation
- Customer order history
- Order tracking using an order ID
- Administrator dashboard
- Product creation
- Order status and payment status updates
- Password hashing and role-based administrator access

## Technology stack
- Frontend: HTML, CSS, JavaScript, Bootstrap 5
- Backend: Python Flask
- Database: MySQL
- ORM: Flask-SQLAlchemy
- Version control: Git and GitHub

## Requirements
- Python 3.10 or newer
- MySQL Server
- VS Code (recommended)

## Setup on Windows

1. Install Python and MySQL Server.
2. Open MySQL Workbench or the MySQL command line and run the contents of `schema.sql`.
3. Open this project folder in VS Code.
4. Open the VS Code terminal and create a virtual environment:

   ```bash
   py -m venv .venv
   .venv\Scripts\activate
   ```

5. Install packages:

   ```bash
   pip install -r requirements.txt
   ```

6. Copy `.env.example` to `.env` and update the MySQL password and secret key. Set the database URL in your terminal before running, or install `python-dotenv` and load `.env`. The simplest PowerShell command is:

   ```powershell
   $env:DATABASE_URL="mysql+pymysql://root:YOUR_MYSQL_PASSWORD@localhost/ecommerce_tracking"
   $env:SECRET_KEY="replace-this-with-a-long-random-secret"
   ```

7. Create the tables and sample data:

   ```bash
   py seed.py
   ```

8. Start the application:

   ```bash
   py app.py
   ```

9. Open `http://127.0.0.1:5000` in your browser.

## Demo administrator account
- Email: `admin@example.com`
- Temporary password: `Admin@12345`

Change or remove this demo account before any public or real deployment. Do not use the sample credentials for a real system.

## How to test
1. Register a customer account.
2. Log in as the customer and place an order.
3. Copy the tracking ID shown after placing the order.
4. Open **Track Order** and enter the tracking ID.
5. Log out and sign in using the demo administrator account.
6. Open the administrator dashboard and update the order status.
7. Return to customer tracking to confirm the updated status.

## Important project scope notes
- This is an academic demonstration application. It does not process real payments.
- Payment status is updated by an administrator for demonstration purposes.
- Live GPS tracking, courier API integration and route optimization are not implemented, matching the initial-version exclusions in the project report.
- Before production use, add CSRF protection, stronger configuration and secret management, audit logging, automated tests, rate limiting, and deployment hardening.

## Repository contents
- `app.py`: Flask routes, database models, authentication and order workflows
- `seed.py`: creates database tables, demo admin and sample products
- `templates/`: HTML pages
- `static/`: CSS and JavaScript
- `schema.sql`: MySQL database creation script
- `Project_Report.docx`: academic project documentation (add your report here)
