
# 🩸 BloodLink — Smart Blood Donation Management System

**BloodLink — Smart Blood Donation Management System (Inside Dhaka)**

BloodLink aims to make blood donor information easier to organize and search within Dhaka It brings donor registration, blood request handling, donation tracking, hospital information, and analytical reports together in a single application.


## 📝 Project Description :

Finding a suitable blood donor quickly can be challenging, especially when donor information is scattered across different people, groups, and organizations. BloodLink addresses this challenge by providing a centralized blood donation management platform focused on Inside Dhaka. It allows administrators and authorized users to register and manage donor profiles, search for available donors based on blood group and area, manage blood requests, and track completed donations. Donor availability and last donation information can also be maintained, helping users identify potential donors more efficiently.
To make blood donation management more organized and informative, BloodLink includes a directory of hospitals and areas across Dhaka, along with comprehensive reporting and analytics features. The system provides statistics on donor registrations, successful donations, pending blood requests, and blood-group distribution. Its Monthly Analysis section presents month-wise activities through interactive visual charts, helping administrators monitor trends, understand donation patterns, and evaluate the overall activity of the platform.
Furthermore, BloodLink offers essential administrative features, including secure login authentication, user management, activity logging, database backup and restore, CSV report export, and password management. Built with Python, Flask, SQLite, HTML, CSS, and JavaScript, the application can run in a dedicated desktop window using pywebview, or through a web browser and local server. Developed as an academic project, BloodLink demonstrates how software technology can simplify donor information management and support a more organized blood donation process. Its service scope is strictly limited to Inside Dhaka, and it is designed as a management and information system rather than a live blood bank or real-time hospital blood inventory system.


## 🧩 Key Concepts Used :

1. **Object-Oriented and Modular Programming :** Separates application responsibilities into focused Python modules. 
2. **Client–Server Architecture :** Uses a local Flask server to deliver the application's pages and process user actions.
3. **Database Management :** Stores users, donors, requests, donations, hospitals, areas, and activity logs in SQLite.
4. **CRUD Operations :** Supports creating, viewing, updating, searching, and deleting records across management sections.
5. **Authentication and Session Management :** Uses login sessions to protect application pages.
6. **Relational Database Design :** Connects donation records to donors through a foreign-key relationship.
7. **Data Validation :** Checks required form values, selected roles, passwords, and uploaded database files.
8. **Data Filtering and Aggregation :** Searches donor records and calculates summary statistics from stored data.
9. **Data Visualization :** Displays dashboard and monthly statistics through custom JavaScript canvas charts.
10. **Backup and Data Export :** Supports SQLite database backup/restore and CSV report downloads.


## ✨ Project Features :

### 4.1 🔐 Login & Authentication

- Login using a username and password.
- Protects application pages behind a login session.
- Provides logout functionality.
- Records sign-in and sign-out activity.

### 4.2 📊 Dashboard

- Displays key application statistics in summary cards.
- Shows registered donors, blood requests, successful donations, pending requests, available donors, and emergency requests.
- Presents blood-component and recent-request information where available.
- Provides a central overview of the application's records.

### 4.3 📝 Donor Registration

- Adds new donor profiles.
- Records donor name, phone, email, blood group, gender, date of birth, area, address, and emergency contact.
- Generates donor codes automatically (for example, `BLD-00001`).
- Stores donor registration information in the database.

### 4.4 👥 Manage Donors

- Displays registered donor records.
- Searches donor records.
- Changes a donor's availability status.
- Deletes donor records when required.
- Maintains donor details, including last donation information.

### 4.5 🔍 Search Blood Donor

- Searches donors using blood group.
- Filters donors by Dhaka area.
- Filters by donor availability.
- Helps narrow down matching donor records for a blood requirement.

### 4.6 🩸 Blood Request Management

- Creates and stores blood requests.
- Records patient name, required blood group, area, hospital, number of bags, needed date, contact, priority, and notes.
- Generates request codes automatically (for example, `REQ-00001`).
- Updates request status, including Pending, Fulfilled, and Cancelled.
- Supports request searching and deletion.

### 4.7 💉 Donation Management

- Records a donation against a registered donor.
- Stores donation date, hospital, number of bags, and notes.
- Updates the donor's last donation date after a donation is recorded.
- Changes the donor's availability to Unavailable after a recorded donation.
- Supports viewing and deleting donation records.

### 4.8 🏥 Hospital Management

- Includes a directory of **41 Dhaka hospitals**.
- Stores hospital name, area, address, phone number, type, and website information.
- Supports hospital record management.
- Provides access to a hospital's website when a website link is available.

### 4.9 📍 Area Management

- Includes **62 predefined areas**.
- Keeps the service zone set to **Inside Dhaka**.
- Supports area record management.
- Uses area information in donor registration and donor search.

### 4.10 📈 Reports & Analytics

- Shows overall donor, request, and donation statistics.
- Summarizes donors by blood group and area.
- Provides hospital-related request information.
- Displays key counts such as pending requests.
- Exports report data as a CSV file that can be opened in spreadsheet software.

### 4.11 📅 Monthly Analysis

- Provides month-wise analysis for the configured analysis year (**2026** in this version).
- Shows monthly donor registrations, blood requests, successful donations, and pending requests.
- Displays blood-group, area, and hospital breakdowns.
- Uses line, doughnut, and bar-style charts.
- The December detail page is locked in the current implementation.

### 4.12 🧬 Summary & Blood Compatibility

- Explains the Dhaka-only scope of the application.
- Presents educational information about blood donation.
- Includes a blood-group compatibility reference chart.
- Provides general information intended to help users understand blood donation.

### 4.13 📋 Application Summary

- Describes the application's purpose and workflow.
- Explains where application data is stored.
- Identifies its intended users and main management areas.
- Shows live record counts and explains the reporting sections.

### 4.14 👤 User Management

- Allows the administrator to add User and Admin accounts.
- Requires password confirmation when creating an account.
- Searches users by ID, name, or username.
- Requires the target user's password before deleting that account.
- Protects the primary Admin account from deletion.
- Assigns user IDs sequentially from 101, with the primary Admin first and other users arranged alphabetically by name.

### 4.15 💾 Database Backup & Restore

- Downloads a backup of the SQLite database.
- Checks an uploaded file to verify that it contains the required BloodLink database tables.
- Creates a safety copy of the current database before restoring another valid backup.
- Helps protect application records during database replacement.

### 4.16 ⚙️ Settings & Password Change

- Displays application and environment information.
- Shows installed software/runtime version details.
- Provides application brand information.
- Allows the signed-in user to change their password after entering the current password and confirming a new password.

### 4.17 📝 Activity Logging

- Stores activity records such as sign-in/sign-out and selected management actions.
- Keeps an application activity history in the `activity_logs` database table.

### 4.18 🖥️ Desktop, Browser & Server Modes

- Opens in a dedicated desktop window using pywebview when available.
- Can open in the default web browser.
- Can run as a local server for manual browser access.
- Uses a local host address rather than requiring a public web server.


## 🎯 Purpose of the Project :

1. To organize blood donor information in one centralized application.
2. To help locate donor records by blood group and area within Dhaka.
3. To maintain structured records of blood requests and their current status.
4. To record completed donations and maintain donor availability information.
5. To keep useful hospital and area information accessible to application users.
6. To analyze donor registrations, requests, and donations through reports and monthly charts.
7. To demonstrate how programming, databases, authentication, and data visualization can support a community-focused application.
8. To provide a simple and user-friendly interface for managing blood donation-related activities.

9. To support efficient donor and blood request management through organized database operations.

10. To maintain accurate records of donor details, donation history, and request updates.

11. To provide role-based user management for controlling access to application features.

12. To improve data management through database backup, restore, and CSV export facilities.

13. To maintain activity logs for tracking important actions performed within the application.

14. To present important information through dashboards, statistics, and visual charts for easier understanding.

15. To demonstrate the practical application of software development concepts in solving a community-related problem.


## 🧠 Concepts Practiced :

1. Python programming and modular application structure.
2. Flask routing, request handling, templates, and session-based authentication.
3. SQLite database creation, SQL queries, and relational data handling.
4. CRUD operations and form processing.
5. HTML, CSS, JavaScript, and Jinja2 template integration.
6. Data aggregation, CSV generation, and JavaScript chart visualization.
7. Database backup and restore, input validation, and application debugging.
8. User role management and access control.
9. Donor searching and filtering based on blood group, location, and availability.
10. Managing blood requests, donation records, and donor availability status.
11. Generating reports, monthly statistics, and analytical summaries.
12. Desktop application development using pywebview and running Flask in browser and server modes.


## ▶️ How to Run :

### Requirements
- Windows is the easiest supported setup because the project includes `RUN_BLOODLINK.bat`.
- Python **3.10 or newer**.
- Internet access for installing the required Python packages on the first run.
- A modern browser; pywebview is used for the dedicated desktop window.

### Run on Windows

1. **Download the project:** Download or clone this repository to your computer.
2. **Extract the ZIP:** If you downloaded a ZIP file, extract it first.
3. **Open the project folder:** Open the extracted `BloodLink-inside_Dhaka-Python` folder.
4. **Install Python:** Install Python 3.10 or newer and enable **Add Python to PATH** during installation.
5. **Start the application:** Double-click `RUN_BLOODLINK.bat`.
6. **Wait for setup:** On the first run, the batch file installs the required packages from `requirements.txt` and pywebview if needed.
7. **Open BloodLink:** The application should open in its own desktop window when desktop-window support is available.
8. **Sign in:** Use the initial demo administrator credentials shown below, unless they have been changed.
9. **Use the application:** Open the dashboard and choose a section from the navigation menu to manage donors, requests, donations, hospitals, reports, and other records.
10. **Close safely:** Close the application window, or press `Ctrl + C` in the terminal if running in browser/server mode.

### Default Demo Login

| Field | Value |
|---|---|
| Username | `Admin` |
| Password | `1234` |

Change the default password after signing in. The ZIP also contains preconfigured demo user accounts; use the User Management section to review accounts in your own local copy.

### Run from VS Code / Terminal

Open a terminal in the project folder and run:

```bash
python -m pip install -r requirements.txt
python main.py
```

Optional launch modes:

```bash
python main.py --browser
```
Opens BloodLink in the default web browser.

```bash
python main.py --server
```
Starts the local server only. Then open the URL printed in the terminal (normally `http://127.0.0.1:8080`).

### Dependencies

The `requirements.txt` file contains:

- Flask
- pywebview

Other modules used by the application, such as SQLite, are included with Python.

### Demo Data

On initial database creation, the project seeds sample records. The included sample-data initializer defines **256 donors, 83 blood requests, and 44 donations**, alongside **41 hospitals and 62 areas**. Existing non-empty tables are not re-seeded with duplicate sample records.

https://github.com/user-attachments/assets/1e8078fd-2119-4524-a51c-ec71a1f77e24


## 🖼️ Output Short Video :

🎬 **Explore BloodLink through this short demonstration video.** It showcases the system's key features, including donor management, blood searching, request handling, donation tracking, and analytics, highlighting how BloodLink simplifies blood donation management across Dhaka City.


## 📚 What I Learned from This Project :

- How to plan and build a multi-section application using Python and Flask.
- How to connect a desktop-style application interface to a local Flask server.
- How to design SQLite tables and work with related records using SQL.
- How to implement donor registration, searching, request management, and donation tracking.
- How to process HTML forms and render dynamic pages using Jinja2.
- How to create dashboard summaries and monthly reports from database records.
- How to visualize statistics with JavaScript and custom canvas charts.
- How to implement login sessions, user management, and activity logging.
- How to export CSV reports and perform database backup and restore.
- How to test, debug, and organize a complete application across multiple modules.


## 🛠️ Technology Stack :

| Layer | Technology |
|---|---|
| Programming Language | Python 3.10+ |
| Backend Framework | Flask |
| Frontend | HTML5, CSS3, JavaScript |
| Template Engine | Jinja2 |
| Database | SQLite |
| Desktop Window | pywebview |
| Charts | Custom JavaScript Canvas Charts |
| Data Export | CSV |


## 📁 Project Structure :

BloodLink-inside_Dhaka-Python/
│
├── main.py                      # Application entry point
├── RUN_BLOODLINK.bat             # Windows launcher
├── requirements.txt              # Python dependencies
├── BRAND_INFO.md                 # Brand identity and design details
├── README.md                     # Project documentation
│
├── bloodlink/
│   ├── __init__.py               # Flask application factory
│   ├── config.py                 # Application configuration
│   ├── database.py               # SQLite connection and schema
│   ├── auth.py                   # Login, logout, access control
│   ├── routes.py                 # Application routes and features
│   ├── seed_data.py              # Default users, hospitals, and areas
│   └── sample_data.py            # Sample donors, requests, and donations
│
├── data/
│   ├── bloodlink.db              # Local SQLite database (created/used at runtime)
│   └── secret.key                # Flask session signing key
│
├── templates/                    # Jinja2 HTML pages
│
└── static/
    ├── brand/                    # BloodLink logo
    ├── css/                      # Application styles
    └── js/                       # Application JavaScript and charts

    

## 🗄️ Database Tables :

| Table | Purpose |
|---|---|
| app_users | Stores application user and admin accounts |
| donors | Stores donor profile and availability information |
| blood_requests | Stores patient blood requests and their statuses |
| donations | Stores donation records linked to donors |
| hospitals | Stores hospital directory information |
| areas | Stores supported Dhaka areas |
| activity_logs | Stores application activity history |


## 🔐 Security & Usage Notes :

- This is an academic/demo application, not a production-ready medical or emergency-response service.
- The current implementation stores account passwords in plain text. Do not use real or reused passwords; production use requires secure password hashing and other security improvements.
- CAPTCHA verification is not implemented in this Python version.
- Before publishing the repository, do **not** commit a personal or live `data/bloodlink.db` file or `data/secret.key`. Keep local database and secret files out of version control, and provide only safe demo data if a database sample is needed.
- Donor contact details are sensitive personal information. Use fictional/sample records for public demonstrations and obtain appropriate permission before handling real donor data.
- Donor availability and blood compatibility information are administrative references only. Confirm donor consent, eligibility, compatibility, and clinical requirements with qualified healthcare professionals and the receiving hospital.
- Hospital listings and contact details should be verified before real-world use.


## ## 👨‍💻 Developed By

**Project Title :** BloodLink – Smart Blood Donation Management System (Inside Dhaka)
**Course :** CSE 200 - Software Development II

**Programming Language :** Python 3.10+
**Project Type :** Python-Based Blood Donation Management System / Flask Web Application.

**Developer :** Md. Saharia Nafiz , Muhammad Nahid Hasan , Sadhan Sarkar , Dhiren Chakma , Md Rakib Khan

<img width="439" height="60" alt="image" src="https://github.com/user-attachments/assets/45512d06-7248-47bf-833d-759c8bc7b2fd" />
