# Bank Management System

## Project Overview
The Bank Management System is a web-based application developed using Python Flask and MySQL. It allows users to register, log in, create a bank account, deposit money, withdraw money, and view their transaction history.

This project is developed for educational purposes.

## Features
- User Registration and Login
- Secure Password Hashing
- Create Bank Account
- Deposit Money
- Withdraw Money
- Check Account Balance
- View Transaction History
- User Session Management

## Technologies Used
- Python
- Flask
- HTML
- CSS
- MySQL
- Git and GitHub

## Project Structure
```text
BankManagementSystem/
│
├── app.py
├── database.py
├── requirements.txt
├── .gitignore
├── templates/
├── static/
└── README.md
```

## Installation and Setup

1. Clone the repository:
```bash
git clone https://github.com/shreyaa-tandel/Bank-Management-System.git
```

2. Open the project folder:
```bash
cd Bank-Management-System
```

3. Create a virtual environment:
```bash
py -m venv venv
```

4. Activate the virtual environment:
```powershell
.\venv\Scripts\activate
```

5. Install required packages:
```bash
pip install -r requirements.txt
```

6. Create a MySQL database named `bank_management` and create the required tables.

7. Create a `.env` file and configure your own database credentials and Flask secret key.

8. Run the application:
```bash
py app.py
```

9. Open your browser:
```text
http://127.0.0.1:5003
```

## Author
Developed as a Python Flask and MySQL project.

## Note
This is an educational banking project. It does not perform real banking transactions.