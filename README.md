# BloodLink — Smart Blood Donation Management System (Python Desktop Version)

This is an exact Python replication of the BloodLink Java (Spring Boot) Web Application. It retains the identical 13 sections, design (same CSS), URLs, and database structure. Only the "I'm not a robot" CAPTCHA security page has been removed—entering a valid Username and Password now logs you in directly.

| Component | Technology |
|---|---|
| Backend | Python 3.10+ + Flask |
| Frontend | HTML (Jinja2 Templates) + CSS + JavaScript |
| Database | SQLite (`data/bloodlink.db`) |
| Desktop Window | pywebview (falls back to Edge/Chrome App Window or Browser if unavailable) |
| Charts | Custom Offline Canvas Charts (`static/js/charts.js`), no internet required |

---

## 1. Login

```
Username: Admin
Password: 1234
```

Initially, there is only **one Admin** account. Additional users can be added later via **User Management**.

---

## 2. How to Run (Windows)

1. Extract the ZIP archive.
2. Ensure Python 3.10 or a newer version is installed. Check **"Add python.exe to PATH"** during installation.
3. Double-click **`RUN_BLOODLINK.bat`**. On the first run, it will automatically install Flask and pywebview (requires an internet connection).
4. BloodLink will open in a dedicated Desktop Window.

Alternatively, run via Command Prompt or VS Code Terminal:

```bash
python -m pip install -r requirements.txt
python main.py
```

| Command | Action |
|---|---|
| `python main.py` | Opens in a Desktop Window |
| `python main.py --browser` | Opens in your default Web Browser |
| `python main.py --server` | Starts the server only; manually open `http://127.0.0.1:8080` |

To close the application, simply close the window or press **Ctrl + C** in the terminal.

---

## 3. Features (Same 13 Sections as the Java Version)

1. **Dashboard**: Registered Donors, Blood Requests, Successful Donations, Pending Requests, Available Donors, Emergency Requests, Blood Components, and Recent Requests.
2. **Donor Registration**: Register new donors with auto-generated Donor Codes (`BLD-00001`).
3. **Manage Donors**: Search donors, toggle availability status, and delete records.
4. **Search Blood Donor**: Filter donors by Blood Group, Area, and Availability.
5. **Blood Requests**: Create requests, update status (Pending/Fulfilled/Cancelled), delete requests, and auto-generate Request Codes (`REQ-00001`).
6. **Donation Management**: Recording a donation automatically updates the donor's Last Donation date and marks the donor as Unavailable.
7. **Hospital Management**: Lists 41 hospitals in Dhaka; clicking a hospital's name opens its official website.
8. **Area Management**: Lists 62 areas in Dhaka (Zone: Inside Dhaka).
9. **Reports & Analytics**: Summary cards, counts by Blood Group / Area / Hospital, and CSV Export.
10. **Monthly Analysis**: Data from January to November 2026 (December Locked) featuring Line, Doughnut, and Bar charts.
11. **Summary**: Dhaka-only service notice, 15 health benefits of blood donation, and a blood compatibility chart (who can donate to whom).
12. **Application Summary**: Overview of what the app is, how it works, where data is stored, target users, and how Reports & Monthly Analysis are generated (with live counts).
13. **User Management**: Add Users/Admins (with Password + Retype Password confirmation), search users by ID or Name, and delete accounts (requires the target account's password; the primary Admin cannot be deleted). User IDs start sequentially from 101, sorted alphabetically (A–Z) by name.
14. **Database Backup**: Download backups and restore databases (automatically saves a backup of the old database before restoring).
15. **Settings**: Application Information, **Brand Information**, and Password Change.

*(Note: Items 11 & 12 correspond to the two unnumbered summary sections in the navigation menu alongside the core 13 sections.)*

On the first run, demo data is added: 42 Donors, 26 Blood Requests, 19 Donations, 41 Hospitals, and 62 Areas.

---

## 4. Database

- **Location**: `data/bloodlink.db` (created automatically on first run)
- **Tables**: `app_users`, `donors`, `blood_requests`, `donations`, `hospitals`, `areas`, `activity_logs`
- **Foreign Key**: `donations.donor_id` references `donors.id`
- **Resetting Data**: To start fresh, close the app and delete `data/bloodlink.db`. It will be recreated with demo data on the next launch.

---

## 5. Project Structure

```
BloodLink-inside-Dhaka/
├── main.py                 ← Entry point to launch the Desktop App
├── RUN_BLOODLINK.bat       ← Double-click file to launch the app
├── requirements.txt        ← Flask, pywebview
├── README-BN.md            ← Bengali Documentation
├── BRAND_INFO.md           ← Brand Information (name, logo, colors, fonts)
├── data/                   ← bloodlink.db (created on first run)
├── bloodlink/              ← Python Backend
│   ├── __init__.py         ← create_app()           (BloodLinkApplication.java)
│   ├── config.py           ← Settings               (application.properties)
│   ├── database.py         ← SQLite Tables & Conn   (model/ + repo/)
│   ├── seed_data.py        ← Admin, Area, Hospital  (DataInitializer.java)
│   ├── sample_data.py      ← Demo Donor/Req/Donat.  (SampleDataInitializer.java)
│   ├── auth.py             ← Login/Logout           (AuthController + LoginInterceptor)
│   └── routes.py           ← All Pages              (MainController.java)
├── templates/              ← HTML Pages (Jinja2)
└── static/
    ├── css/style.css       ← Styling
    ├── js/app.js
    ├── js/charts.js        ← Offline Chart
    ├── js/monthly-analysis.js
    └── brand/bloodlink-logo.svg
```

---

## 6. Java → Python Migration Summary

| Java | Python |
|---|---|
| Spring Boot | Flask |
| Thymeleaf | Jinja2 |
| H2 Database (`bloodlink.mv.db`) | SQLite (`bloodlink.db`) |
| JPA Entity / Repository | SQL Table + `sqlite3` Queries |
| LoginInterceptor | `before_request` Hook |
| CAPTCHA Page | **Removed** |
| Chart.js (from Internet) | Custom Offline Chart |
| `mvn spring-boot:run` | `python main.py` |

---

## 7. Security Note

This is an academic/demo project. Passwords are stored in plain text in the database, and CAPTCHA verification has been removed. Before real deployment, add password hashing, CSRF protection, and role-based permissions.