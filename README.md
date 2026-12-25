```markdown
# IT Help Desk Ticket Management System

A web-based IT Help Desk Ticket Management System built using Python and Flask. It allows users to create support tickets, track their status, and verify issue resolution. Administrators can manage tickets and update their progress.

## Features

- User Registration and Login
- Secure Password Hashing
- Create IT Support Tickets
- View Previously Submitted Tickets
- Track Ticket Status
- Admin Dashboard
- Update Ticket Status
- Add Resolution Notes
- User Verification of Resolved Issues
- Reopen Tickets if Issues Are Not Resolved

## Technologies Used

- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript
- Git and GitHub

## Project Structure

```text
IT-Help-Desk-Ticket-System/
├── app.py
├── database.py
├── create_admin.py
├── tickets.db
├── templates/
│   ├── index.html
│   ├── signup.html
│   ├── signin.html
│   ├── dashboard.html
│   ├── admin_dashboard.html
│   ├── create_ticket.html
│   └── tickets.html
└── README.md
```

## Installation and Setup

1. Clone the repository:

```bash
git clone https://github.com/sravanivalluru5-gif/IT-Help-Desk-Ticket-System.git
```

2. Open the project folder:

```bash
cd IT-Help-Desk-Ticket-System
```

3. Create a virtual environment:

```bash
python -m venv venv
```

4. Activate the virtual environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

5. Install Flask:

```bash
pip install flask
```

6. Initialize the database:

```bash
python database.py
```

7. Run the application:

```bash
python app.py
```

8. Open your browser and visit:

```text
http://127.0.0.1:5000/
```

## Project Purpose

This project demonstrates practical skills in Python web development, database management, authentication, and CRUD operations through a real-world IT support ticket workflow.

## Author

Sravani Valluru
```
