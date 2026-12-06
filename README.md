# NGO and NGO-to-NGO Donation & Distribution Management System

A web-based application developed to simplify NGO operations and improve resource management through a centralized platform. The system helps NGOs manage donors, donations, inventory, beneficiaries, distributions, and resource transfers between NGOs.

## Project Overview

The NGO Management System is designed to make donation and resource distribution activities more organized, transparent, and efficient. It allows registered NGOs to manage their resources and collaborate with other NGOs through a single web application.

## Features

- NGO Registration and Secure Login
- NGO Dashboard
- Donor Management
- Donation Management
- Inventory Management
- Beneficiary Management
- Resource Distribution
- NGO-to-NGO Resource Transfer Requests
- Transfer Request Approval and Rejection
- Forgot Password with OTP Verification
- Email Notifications

## Technologies Used

**Frontend:** HTML5, CSS3, Bootstrap, JavaScript

**Backend:** Python, Flask

**Database:** MySQL

**Tools:** Visual Studio Code, MySQL Workbench, Git, GitHub

## Project Structure

```text
NGO-Donation-Distribution-Management-System/
│
├── database/
│   └── ngo_management_system.sql
│
├── static/
├── templates/
├── app.py
├── requirements.txt
├── .env.example
├── README.md
└── .gitignore
```

## Installation and Setup

1. Clone the repository:

   ```bash
   git clone YOUR_GITHUB_REPOSITORY_URL
   ```

2. Open the project folder:

   ```bash
   cd NGO-Donation-Distribution-Management-System
   ```

3. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   ```

   Windows:

   ```bash
   venv\Scripts\activate
   ```

4. Install the required packages:

   ```bash
   pip install -r requirements.txt
   ```

5. Create a `.env` file using `.env.example` and configure your secret key and MySQL password.

6. Import the SQL file from the `database` folder into MySQL Workbench.

7. Run the application:

   ```bash
   python app.py
   ```

8. Open the application in your browser:

   ```text
   http://127.0.0.1:5000/
   ```

## Database

The project uses MySQL to store NGO details, donor information, donations, inventory, beneficiaries, distributions, and transfer requests.

The database export is available in the `database` folder.

## Security

- Passwords are stored using password hashing.
- OTP-based password recovery is implemented.
- Sensitive configuration details are maintained separately using environment variables.

## Project Screenshots

### Home Page
![Home Page](screenshots/home.png)

### Login Page
![Login Page](screenshots/login.png)

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Donations
![Donation Form](screenshots/donation1.png)
![Donation Records](screenshots/donation2.png)

### Inventory
![Inventory Overview](screenshots/inventory1.png)
![Inventory Records](screenshots/inventory2.png)

### Beneficiaries
![Beneficiary Form](screenshots/benificiary1.png)
![Beneficiary Records](screenshots/benificiary2.png)

### Distribution
![Distribution Form](screenshots/distribution1.png)
![Distribution Records](screenshots/distribution2.png)

### NGO-to-NGO Transfer
![Transfer Request Form](screenshots/transfer1.png)
![Transfer Requests](screenshots/transfer2.png)

### Forgot Password
![Forgot Password and OTP](screenshots/forgot%20password.png)

## Future Enhancements

- Additional reporting and analytics features.
- Improved dashboard visualizations.
- More advanced resource coordination between NGOs.

## Author

**Harshada Salode**

Python Full Stack Developer | MCA Student

[GitHub](https://github.com/harshadasalode-star)  
[LinkedIn](https://linkedin.com/in/harshada-salode-105bb530a)
