# BloodLink — Brand Information

## 1. Brand Identity

| Item | Value |
|---|---|
| Brand name | **BloodLink** |
| Full name | BloodLink — Smart Blood Donation Management System |
| Edition | Inside Dhaka |
| Tagline | **Every Drop Connects a Life.** |
| Sidebar caption | OFFLINE BLOOD MANAGEMENT |
| Login caption | SMART BLOOD DONOR MANAGEMENT SYSTEM |
| Version | 1.0.0 |
| Product type | Offline desktop application (Python + Flask + HTML/CSS/JavaScript + SQLite) |

## 2. Mission

BloodLink connects voluntary blood donors with patients who need blood. It does this by
keeping donors, blood requests, donations, hospitals and Dhaka areas in one organised
database, so the right donor can be found quickly by blood group and area.

## 3. Vision

No patient in Dhaka should wait for blood because a willing donor could not be found in time.

## 4. Core Values

- **Life first.** Every feature exists to help a patient get blood sooner.
- **Trust.** Donor information is kept carefully and used only for donation.
- **Simplicity.** Any hospital staff member or volunteer can use it without training.
- **Community.** Every donor is a hero, and every donation is recorded and respected.

## 5. Logo

- File: `static/brand/bloodlink-logo.svg`
- Shape: a red blood drop with a white heartbeat (pulse) line, inside a maroon circle.
- Meaning: the **drop** stands for blood, the **pulse** stands for life, and the **circle** stands for the link between donor and patient.
- In the app sidebar and on the login page the brand is written as **🩸 BloodLink**.
- Keep clear space around the logo. Don't stretch it, recolour it or add effects.

## 6. Colour Palette

These colours are the CSS variables in `static/css/style.css`.

| Name | HEX | Used for |
|---|---|---|
| Blood Maroon | `#741D2B` | Sidebar background (`--red-dark`) |
| Life Red | `#A5233B` | Buttons, active menu, links (`--red`) |
| Soft Rose | `#FBECEF` | Highlights and soft backgrounds (`--red-soft`) |
| Clinic Grey | `#F4F6FA` | Page background (`--bg`) |
| Pure White | `#FFFFFF` | Cards and panels (`--card`) |
| Ink Navy | `#253047` | Main text (`--text`) |
| Muted Slate | `#778096` | Secondary text (`--muted`) |
| Care Green | `#17804E` | Success messages (`--green`) |

Dashboard statistic colours:

| Card | HEX |
|---|---|
| Registered Donors | `#8E24AA` (purple) |
| Blood Requests | `#E11D74` (rose) |
| Successful Donations | `#16A34A` (green) |
| Pending Requests | `#FF6347` (tomato) |
| Available Donors | `#2563EB` (blue) |
| Emergency Requests | `#B00020` (maroon) |

## 7. Typography

- Main typeface: **Segoe UI** (Windows system font), with **Arial** and sans-serif as fallbacks.
- Base size: 14 px.
- Headings: bold, Ink Navy.
- Small captions (for example "OFFLINE BLOOD MANAGEMENT"): uppercase with wide letter spacing.

## 8. Voice & Tone

- Clear, calm and caring. Avoid medical jargon when a simple word works.
- Short, action-based labels: "Save Donor", "Record Donation", "Search Donors".
- In emergencies, be direct: say what is needed, where, and how to contact.

## 9. Icons used in the sidebar

▦ Dashboard · ＋ Donor Registration · ♙ Manage Donors · ⌕ Search Blood Donor · ♡ Blood Requests ·
✚ Donation Management · ＋ Hospital Management · ⌖ Area Management · ▤ Reports & Analytics ·
▥ Monthly Analysis · ♧ User Management · ⇧ Database Backup · ⚙ Settings

## 10. Where the brand appears in the project

| Place | File |
|---|---|
| Sidebar, top bar | `templates/layout.html` |
| Login page | `templates/login.html` |
| Brand panel | Settings page (`templates/settings.html`) |
| Browser/window icon | `static/brand/bloodlink-logo.svg` |
| Colours & fonts | `static/css/style.css` |
| Name, version, mode | `bloodlink/config.py` |
