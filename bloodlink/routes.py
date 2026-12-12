"""
routes.py — All application pages
Python version of MainController.java (same URLs as the Java web app)
"""
import io
import json
import platform
from importlib import metadata
import shutil
import sqlite3
from collections import Counter
from datetime import date, datetime

from flask import (Blueprint, Response, abort, flash, redirect, render_template,
                   request, send_file, session, url_for)

from . import config
from .database import connect, get_db, is_valid_bloodlink_db, log_action, proper_name, resequence_users

bp = Blueprint("main", __name__)
GROUPS = config.BLOOD_GROUPS


# ----------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------
def common(page: str, **extra) -> dict:
    """Values every page needs (same as common() in MainController)."""
    db = get_db()
    data = {
        "page": page,
        "user": session.get("user"),
        "role": session.get("role"),
        "full_name": session.get("full_name"),
        "areas": db.execute("SELECT * FROM areas ORDER BY id").fetchall(),
        "hospitals": db.execute("SELECT * FROM hospitals ORDER BY id").fetchall(),
        "groups": GROUPS,
        "app": config,
    }
    data.update(extra)
    return data


def log(action: str):
    log_action(get_db(), session.get("user"), action)


def count(sql: str, params=()) -> int:
    return get_db().execute(sql, params).fetchone()[0]


def clean(name: str, default: str = "") -> str:
    return (request.form.get(name) or default).strip()


def int_field(name: str, default: int = 1, low: int = 1, high: int = 100) -> int:
    try:
        value = int(request.form.get(name, default))
    except (TypeError, ValueError):
        value = default
    return max(low, min(high, value))


def date_field(name: str):
    """Return an ISO date (YYYY-MM-DD) or None."""
    value = clean(name)
    if not value:
        return None
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError:
        return None


def top_counts(values, limit):
    """Group, count, sort by count (desc) and keep the top N — like the Java streams."""
    values = [v for v in values if v and str(v).strip()]
    return dict(Counter(values).most_common(limit))


def group_counts(rows) -> dict:
    counter = Counter(r["blood_group"] for r in rows)
    return {g: counter.get(g, 0) for g in GROUPS}


# ----------------------------------------------------------------------
# Dashboard
# ----------------------------------------------------------------------
@bp.get("/")
def dashboard():
    db = get_db()
    donors = db.execute("SELECT blood_group FROM donors").fetchall()
    return render_template(
        "dashboard.html",
        **common("dashboard"),
        donorCount=count("SELECT COUNT(*) FROM donors"),
        requestCount=count("SELECT COUNT(*) FROM blood_requests"),
        donationCount=count("SELECT COUNT(*) FROM donations"),
        pendingCount=count("SELECT COUNT(*) FROM blood_requests WHERE status='Pending'"),
        availableCount=count("SELECT COUNT(*) FROM donors WHERE availability='Available'"),
        emergencyCount=count("SELECT COUNT(*) FROM blood_requests "
                             "WHERE priority='Emergency' AND status='Pending'"),
        recentRequests=db.execute("SELECT * FROM blood_requests ORDER BY id DESC LIMIT 5").fetchall(),
        distribution=group_counts(donors),
    )


# ----------------------------------------------------------------------
# Summary (blood donation information page)
# ----------------------------------------------------------------------
# Red-cell compatibility: donor group -> recipient groups that can receive it
CAN_DONATE_TO = {
    "A+": ["A+", "AB+"],
    "A-": ["A+", "A-", "AB+", "AB-"],
    "B+": ["B+", "AB+"],
    "B-": ["B+", "B-", "AB+", "AB-"],
    "O+": ["A+", "B+", "O+", "AB+"],
    "O-": ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"],
    "AB+": ["AB+"],
    "AB-": ["AB+", "AB-"],
}
COMPAT_ORDER = ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]

DONATION_BENEFITS = [
    "Blood cannot be made in a laboratory, so hospitals depend completely on voluntary donors.",
    "Every day patients need blood after accidents, surgeries, childbirth complications, burns, cancer treatment, dengue and thalassemia.",
    "One donation can help up to three people, because it is separated into red cells, platelets and plasma.",
    "A healthy adult\u2019s body replaces the donated fluid within a day or two and the red cells within a few weeks.",
    "Before donating you get a quick free check of your pulse, blood pressure, temperature and haemoglobin.",
    "Licensed blood banks screen donated blood for infections such as HIV, hepatitis B and C, syphilis and malaria.",
    "Regular, voluntary unpaid donors are the safest source of blood, which is why WHO encourages voluntary donation.",
    "Rare groups such as O-, A-, B- and AB- are hard to find, so every donor with these groups is especially valuable.",
    "The donation itself takes only about 10\u201315 minutes; the whole visit, including rest and refreshments, takes under an hour.",
    "Donating is a simple way to help your own city and gives a real sense of purpose.",
    "A ready list of donors in Dhaka saves families precious time when they search in an emergency.",
    "Eat a proper meal and drink plenty of water before donating, and rest for a few minutes afterwards.",
    "Never sell or buy blood \u2014 voluntary, free donation keeps the blood supply safe for everyone.",
    "Donate only if you are healthy, 18 or older, weigh at least 50 kg, and wait at least 3 months between donations.",
    "Always donate through a licensed hospital or blood bank, and tell the staff about any illness or medicine.",
]


@bp.get("/summary")
def summary():
    compat = [{"group": g,
               "can": CAN_DONATE_TO[g],
               "cannot": [x for x in COMPAT_ORDER if x not in CAN_DONATE_TO[g]]}
              for g in COMPAT_ORDER]
    return render_template("summary.html", **common("summary"),
                           benefits=DONATION_BENEFITS, compat=compat)


@bp.get("/application-summary")
def application_summary():
    """Overview of how BloodLink works, with live figures from the database."""
    db = get_db()
    stats = {
        "donors": count("SELECT COUNT(*) FROM donors"),
        "available": count("SELECT COUNT(*) FROM donors WHERE availability='Available'"),
        "requests": count("SELECT COUNT(*) FROM blood_requests"),
        "pending": count("SELECT COUNT(*) FROM blood_requests WHERE status='Pending'"),
        "donations": count("SELECT COUNT(*) FROM donations"),
        "hospitals": count("SELECT COUNT(*) FROM hospitals"),
        "areas": count("SELECT COUNT(*) FROM areas"),
        "users": count("SELECT COUNT(*) FROM app_users"),
        "logs": count("SELECT COUNT(*) FROM activity_logs"),
    }
    return render_template("application-summary.html", **common("app-summary"), s=stats,
                           py_version=platform.python_version())


# ----------------------------------------------------------------------
# Donors
# ----------------------------------------------------------------------
@bp.get("/donors/new")
def donor_form():
    return render_template("donor-form.html", **common("donor-form"))


@bp.post("/donors/save")
def save_donor():
    name, phone = clean("name"), clean("phone")
    group, area = clean("bloodGroup"), clean("area")
    if not name or not phone or group not in GROUPS or not area:
        flash("Please fill in all required fields (name, mobile number, blood group, area).", "error")
        return redirect(url_for("main.donor_form"))

    db = get_db()
    cur = db.execute(
        """INSERT INTO donors (name, phone, email, blood_group, gender, dob, area, address,
                               last_donation, availability, emergency_contact, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (name, phone, clean("email"), group, clean("gender", "Prefer not to say"),
         date_field("dob"), area, clean("address"), date_field("lastDonation"),
         clean("availability", "Available"), clean("emergencyContact"), date.today().isoformat()),
    )
    code = f"BLD-{cur.lastrowid:05d}"
    db.execute("UPDATE donors SET donor_code=? WHERE id=?", (code, cur.lastrowid))
    log("Registered donor: " + name)
    db.commit()
    flash(f"Donor {name} saved successfully. Donor code: {code}", "success")
    return redirect(url_for("main.donor_list"))


@bp.get("/donors")
def donor_list():
    q = request.args.get("q", "").strip()
    db = get_db()
    if q:
        like = f"%{q}%"
        rows = db.execute(
            "SELECT * FROM donors WHERE name LIKE ? OR phone LIKE ? OR donor_code LIKE ? ORDER BY id",
            (like, like, like)).fetchall()
    else:
        rows = db.execute("SELECT * FROM donors ORDER BY id").fetchall()
    return render_template("donors.html", **common("donors"), q=q, rows=rows)


@bp.post("/donors/<int:donor_id>/availability")
def donor_availability(donor_id):
    value = clean("value")
    if value in ("Available", "Unavailable"):
        db = get_db()
        db.execute("UPDATE donors SET availability=? WHERE id=?", (value, donor_id))
        log("Updated donor availability")
        db.commit()
    return redirect(url_for("main.donor_list"))


@bp.post("/donors/<int:donor_id>/delete")
def delete_donor(donor_id):
    db = get_db()
    linked = count("SELECT COUNT(*) FROM donations WHERE donor_id=?", (donor_id,))
    if linked:
        flash(f"This donor has {linked} donation record(s). Delete those donation records "
              "first from Donation Management.", "error")
        return redirect(url_for("main.donor_list"))
    db.execute("DELETE FROM donors WHERE id=?", (donor_id,))
    log("Deleted donor")
    db.commit()
    flash("Donor deleted.", "success")
    return redirect(url_for("main.donor_list"))


# ----------------------------------------------------------------------
# Search Blood Donor
# ----------------------------------------------------------------------
@bp.get("/search")
def search():
    group = request.args.get("group", "All")
    area = request.args.get("area", "")
    availability = request.args.get("availability", "Available")

    sql, params = "SELECT * FROM donors WHERE 1=1", []
    if group != "All":
        sql += " AND blood_group = ?"
        params.append(group)
    if area.strip():
        sql += " AND LOWER(area) LIKE ?"
        params.append(f"%{area.strip().lower()}%")
    if availability != "All":
        sql += " AND availability = ?"
        params.append(availability)
    rows = get_db().execute(sql + " ORDER BY id", params).fetchall()

    return render_template("search.html", **common("search"), group=group, area=area,
                           availability=availability, rows=rows)


# ----------------------------------------------------------------------
# Blood Requests
# ----------------------------------------------------------------------
@bp.get("/requests")
def request_list():
    rows = get_db().execute("SELECT * FROM blood_requests ORDER BY id").fetchall()
    return render_template("requests.html", **common("requests"), rows=rows)


@bp.get("/requests/new")
def request_form():
    return render_template("request-form.html", **common("requests"))


@bp.post("/requests/save")
def save_request():
    patient, contact = clean("patientName"), clean("contact")
    group, area, hospital = clean("bloodGroup"), clean("area"), clean("hospital")
    if not patient or not contact or group not in GROUPS or not area or not hospital:
        flash("Please fill in all required fields.", "error")
        return redirect(url_for("main.request_form"))

    priority = clean("priority", "Normal")
    if priority not in ("Normal", "Urgent", "Emergency"):
        priority = "Normal"

    db = get_db()
    cur = db.execute(
        """INSERT INTO blood_requests (patient_name, blood_group, area, hospital, bags, needed_date,
                                       contact, priority, status, notes, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Pending', ?, ?)""",
        (patient, group, area, hospital, int_field("bags"), date_field("neededDate"),
         contact, priority, clean("notes"), date.today().isoformat()),
    )
    db.execute("UPDATE blood_requests SET request_code=? WHERE id=?",
               (f"REQ-{cur.lastrowid:05d}", cur.lastrowid))
    log("Created blood request")
    db.commit()
    flash("Blood request created.", "success")
    return redirect(url_for("main.request_list"))


@bp.post("/requests/<int:req_id>/status")
def request_status(req_id):
    status = clean("status")
    if status in ("Pending", "Fulfilled", "Cancelled"):
        db = get_db()
        db.execute("UPDATE blood_requests SET status=? WHERE id=?", (status, req_id))
        log("Changed request status to " + status)
        db.commit()
    return redirect(url_for("main.request_list"))


@bp.post("/requests/<int:req_id>/delete")
def delete_request(req_id):
    db = get_db()
    db.execute("DELETE FROM blood_requests WHERE id=?", (req_id,))
    log("Deleted blood request")
    db.commit()
    return redirect(url_for("main.request_list"))


# ----------------------------------------------------------------------
# Donation Management
# ----------------------------------------------------------------------
@bp.get("/donations")
def donation_list():
    db = get_db()
    rows = db.execute(
        """SELECT dn.*, d.donor_code, d.name AS donor_name, d.blood_group
           FROM donations dn JOIN donors d ON d.id = dn.donor_id
           ORDER BY dn.id""").fetchall()
    donors = db.execute("SELECT id, donor_code, name FROM donors ORDER BY id").fetchall()
    return render_template("donations.html", **common("donations"), rows=rows, donors=donors,
                           today=date.today().isoformat())


@bp.post("/donations/save")
def save_donation():
    db = get_db()
    try:
        donor_id = int(request.form.get("donorId", ""))
    except ValueError:
        donor_id = 0
    donor = db.execute("SELECT * FROM donors WHERE id=?", (donor_id,)).fetchone()
    donation_date = date_field("donationDate")
    if donor is None or donation_date is None:
        flash("Please choose a donor and a valid donation date.", "error")
        return redirect(url_for("main.donation_list"))

    db.execute(
        "INSERT INTO donations (donor_id, donation_date, hospital, bags, notes) VALUES (?, ?, ?, ?, ?)",
        (donor_id, donation_date, clean("hospital"), int_field("bags"), clean("notes")),
    )
    # The donor has just donated -> update last donation and mark unavailable
    db.execute("UPDATE donors SET last_donation=?, availability='Unavailable' WHERE id=?",
               (donation_date, donor_id))
    log("Recorded donation")
    db.commit()
    flash(f"Donation recorded for {donor['name']}. Donor marked Unavailable.", "success")
    return redirect(url_for("main.donation_list"))


@bp.post("/donations/<int:donation_id>/delete")
def delete_donation(donation_id):
    db = get_db()
    db.execute("DELETE FROM donations WHERE id=?", (donation_id,))
    log("Deleted donation")
    db.commit()
    return redirect(url_for("main.donation_list"))


# ----------------------------------------------------------------------
# Hospital Management
# ----------------------------------------------------------------------
@bp.get("/hospitals")
def hospital_list():
    rows = get_db().execute("SELECT * FROM hospitals ORDER BY id").fetchall()
    return render_template("hospitals.html", **common("hospitals"), rows=rows)


@bp.post("/hospitals/save")
def save_hospital():
    name = clean("name")
    if not name:
        flash("Hospital name is required.", "error")
        return redirect(url_for("main.hospital_list"))
    website = clean("website")
    if website and not website.startswith(("https://", "http://")):
        website = ""
    htype = clean("type", "Private")
    if htype not in ("Government", "Private", "Other"):
        htype = "Private"
    db = get_db()
    try:
        db.execute(
            "INSERT INTO hospitals (name, area, address, phone, type, website) VALUES (?, ?, ?, ?, ?, ?)",
            (name, clean("area"), clean("address"), clean("phone"), htype, website),
        )
        log("Added hospital: " + name)
        db.commit()
        flash(f"Hospital '{name}' added.", "success")
    except sqlite3.IntegrityError:
        flash(f"A hospital named '{name}' already exists.", "error")
    return redirect(url_for("main.hospital_list"))


@bp.post("/hospitals/<int:hospital_id>/delete")
def delete_hospital(hospital_id):
    db = get_db()
    db.execute("DELETE FROM hospitals WHERE id=?", (hospital_id,))
    log("Deleted hospital")
    db.commit()
    return redirect(url_for("main.hospital_list"))


# ----------------------------------------------------------------------
# Area Management
# ----------------------------------------------------------------------
@bp.get("/areas")
def area_list():
    rows = get_db().execute("SELECT * FROM areas ORDER BY id").fetchall()
    return render_template("areas.html", **common("areas"), rows=rows)


@bp.post("/areas/save")
def save_area():
    name = clean("name")
    if not name:
        return redirect(url_for("main.area_list"))
    db = get_db()
    try:
        db.execute("INSERT INTO areas (name, zone) VALUES (?, ?)", (name, config.FIXED_AREA_ZONE))
        log("Added area: " + name)
        db.commit()
        flash(f"Area '{name}' added.", "success")
    except sqlite3.IntegrityError:
        flash(f"Area '{name}' already exists.", "error")
    return redirect(url_for("main.area_list"))


@bp.post("/areas/<int:area_id>/delete")
def delete_area(area_id):
    db = get_db()
    db.execute("DELETE FROM areas WHERE id=?", (area_id,))
    log("Deleted area")
    db.commit()
    return redirect(url_for("main.area_list"))


# ----------------------------------------------------------------------
# Reports & Analytics
# ----------------------------------------------------------------------
@bp.get("/reports")
def reports():
    db = get_db()
    donors = db.execute("SELECT blood_group, area, availability FROM donors").fetchall()
    requests_ = db.execute("SELECT hospital, status FROM blood_requests").fetchall()

    total_donors, total_requests = len(donors), len(requests_)
    available = sum(1 for d in donors if d["availability"] == "Available")
    pending = sum(1 for r in requests_ if r["status"] == "Pending")
    donation_total = count("SELECT COUNT(*) FROM donations")
    groups = group_counts(donors)

    return render_template(
        "reports.html",
        **common("reports"),
        donorCount=total_donors,
        requestCount=total_requests,
        donationCount=donation_total,
        pendingCount=pending,
        groupCounts=groups,
        # progress bar percentages (0-100), integer maths like the Java version
        donorPct=0 if total_donors == 0 else available * 100 // total_donors,
        requestPct=0 if total_requests == 0 else (total_requests - pending) * 100 // total_requests,
        donationPct=0 if total_requests == 0 else min(100, donation_total * 100 // total_requests),
        pendingPct=0 if total_requests == 0 else pending * 100 // total_requests,
        topAreas=top_counts([d["area"] for d in donors], 5),
        hospitalCounts=top_counts([r["hospital"] for r in requests_], 5),
        groupsWithDonors={k: v for k, v in groups.items() if v > 0},
    )


@bp.get("/reports/export")
def export_report():
    donors = get_db().execute("SELECT blood_group FROM donors").fetchall()
    pending = count("SELECT COUNT(*) FROM blood_requests WHERE status='Pending'")
    lines = [
        "Report,Value",
        f"Total Donors,{count('SELECT COUNT(*) FROM donors')}",
        f"Blood Requests,{count('SELECT COUNT(*) FROM blood_requests')}",
        f"Donations,{count('SELECT COUNT(*) FROM donations')}",
        f"Pending Requests,{pending}",
        "",
        "Blood Group,Donor Count",
    ]
    lines += [f"{g},{n}" for g, n in group_counts(donors).items()]
    body = "﻿" + "\n".join(lines) + "\n"       # BOM so Excel opens it correctly
    return Response(body, mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=bloodlink_report.csv"})


# ----------------------------------------------------------------------
# Monthly Analysis
# ----------------------------------------------------------------------
@bp.get("/monthly-analysis")
def monthly_analysis():
    return render_template("monthly-analysis.html", **common("monthly-analysis"),
                           months=config.MONTH_NAMES, analysisYear=config.ANALYSIS_YEAR)


@bp.get("/monthly-analysis/<int:month>")
def monthly_analysis_detail(month):
    if month < 1 or month > 11:            # December stays locked, like the Java version
        return redirect(url_for("main.monthly_analysis"))

    db = get_db()
    prefix = f"{config.ANALYSIS_YEAR}-{month:02d}-%"
    month_donors = db.execute("SELECT * FROM donors WHERE created_at LIKE ?", (prefix,)).fetchall()
    month_requests = db.execute("SELECT * FROM blood_requests WHERE created_at LIKE ?", (prefix,)).fetchall()
    month_donations = db.execute("SELECT * FROM donations WHERE donation_date LIKE ?", (prefix,)).fetchall()

    pending = sum(1 for r in month_requests if (r["status"] or "").lower() == "pending")
    blood_groups = group_counts(month_donors)
    top_areas = top_counts([d["area"] for d in month_donors], 5)
    hospital_counts = top_counts([r["hospital"] for r in month_requests], 6)

    chart_json = json.dumps({
        "overview": {"labels": ["Total Donors", "Total Requests", "Successful Donations", "Pending Requests"],
                     "values": [len(month_donors), len(month_requests), len(month_donations), pending]},
        "bloodGroups": {"labels": list(blood_groups.keys()), "values": list(blood_groups.values())},
        "areas": {"labels": list(top_areas.keys()), "values": list(top_areas.values())},
        "hospitals": {"labels": list(hospital_counts.keys()), "values": list(hospital_counts.values())},
    })

    return render_template(
        "monthly-analysis-detail.html",
        **common("monthly-analysis"),
        monthName=config.MONTH_NAMES[month - 1],
        monthNumber=month,
        analysisYear=config.ANALYSIS_YEAR,
        totalDonors=len(month_donors),
        totalRequests=len(month_requests),
        successfulDonations=len(month_donations),
        pendingRequests=pending,
        topAreas=top_areas,
        bloodGroups=blood_groups,
        hospitalCounts=hospital_counts,
        chartJson=chart_json,
    )


# ----------------------------------------------------------------------
# User Management
# ----------------------------------------------------------------------
@bp.get("/users")
def user_list():
    """List users (ID order = A-Z order). ?q= searches by ID number, name or username."""
    q = request.args.get("q", "").strip()
    db = get_db()
    if q:
        like = f"%{q}%"
        rows = db.execute(
            "SELECT * FROM app_users WHERE CAST(id AS TEXT) = ? OR full_name LIKE ? OR username LIKE ? "
            "ORDER BY id", (q, like, like)).fetchall()
    else:
        rows = db.execute("SELECT * FROM app_users ORDER BY id").fetchall()
    return render_template("users.html", **common("users"), rows=rows, q=q)


@bp.post("/users/save")
def save_user():
    full_name, username = proper_name(clean("fullName")), clean("username")
    password, retype = request.form.get("password", ""), request.form.get("retypePassword", "")
    role = clean("role", "User")
    if role not in ("User", "Admin"):
        role = "User"
    if not full_name or not username or not password:
        flash("Full name, username and password are required.", "error")
        return redirect(url_for("main.user_list"))
    if password != retype:
        flash("Password and Retype Password do not match. Please type the same password twice.", "error")
        return redirect(url_for("main.user_list"))
    db = get_db()
    if db.execute("SELECT 1 FROM app_users WHERE username = ? COLLATE NOCASE", (username,)).fetchone():
        flash(f"The username '{username}' is already taken.", "error")
        return redirect(url_for("main.user_list"))
    try:
        db.execute("INSERT INTO app_users (full_name, username, password, role) VALUES (?, ?, ?, ?)",
                   (full_name, username, password, role))
    except sqlite3.IntegrityError:
        flash(f"The username '{username}' is already taken.", "error")
        return redirect(url_for("main.user_list"))
    resequence_users(db)                     # keeps IDs serial: 101, 102, 103 ...
    new_id = db.execute("SELECT id FROM app_users WHERE username = ?", (username,)).fetchone()["id"]
    log("Added user: " + username)
    db.commit()
    flash(f"User '{full_name}' created with ID {new_id}.", "success")
    return redirect(url_for("main.user_list"))


@bp.post("/users/<int:user_id>/delete")
def delete_user(user_id):
    """Delete a user only after that user's own password is confirmed."""
    db = get_db()
    target = db.execute("SELECT * FROM app_users WHERE id=?", (user_id,)).fetchone()
    if target is None:
        return redirect(url_for("main.user_list"))
    name = target["full_name"] or target["username"]
    if target["username"].lower() == "admin":
        flash("The main Admin account cannot be deleted.", "error")
    elif target["username"] == session.get("user"):
        flash("You cannot delete the account you are signed in with.", "error")
    elif request.form.get("password", "") != target["password"]:
        log("Failed delete attempt for user: " + target["username"])
        db.commit()
        # "id|name" -> the User Management page shows the popup and the 5-second notice
        flash(f"{target['id']}|{name}", "delete-failed")
    else:
        db.execute("DELETE FROM app_users WHERE id=?", (user_id,))
        resequence_users(db)                 # close the gap in the ID serial
        log("Deleted user: " + target["username"])
        db.commit()
        flash(f"User '{name}' deleted. User IDs have been re-arranged in serial order.", "success")
    return redirect(url_for("main.user_list"))


# ----------------------------------------------------------------------
# Settings
# ----------------------------------------------------------------------
def _version(package: str) -> str:
    try:
        return metadata.version(package)
    except metadata.PackageNotFoundError:
        return "not installed"


def system_info() -> dict:
    """Version details shown on the Settings page."""
    return {
        "python": platform.python_version(),
        "python_impl": platform.python_implementation(),
        "flask": _version("flask"),
        "werkzeug": _version("werkzeug"),
        "jinja": _version("jinja2"),
        "pywebview": _version("pywebview"),
        "sqlite": sqlite3.sqlite_version,
        "os": f"{platform.system()} {platform.release()}",
    }


@bp.get("/settings")
def settings():
    return render_template("settings.html", **common("settings"), info=system_info())


@bp.post("/settings/password")
def change_password():
    old, new, confirm = (request.form.get(k, "") for k in ("oldPassword", "newPassword", "confirmPassword"))
    db = get_db()
    user = db.execute("SELECT * FROM app_users WHERE username=?", (session.get("user"),)).fetchone()
    if user is None or user["password"] != old or len(new) < 6 or new != confirm:
        return render_template(
            "settings.html", **common("settings"), info=system_info(),
            error="Current password is incorrect, or new passwords do not match / are shorter than 6 characters.")
    db.execute("UPDATE app_users SET password=? WHERE id=?", (new, user["id"]))
    log("Changed password")
    db.commit()
    return render_template("settings.html", **common("settings"), info=system_info(), success="Password updated successfully.")


# ----------------------------------------------------------------------
# Database Backup / Restore
# ----------------------------------------------------------------------
@bp.get("/backup")
def backup():
    return render_template("backup.html", **common("backup"))


@bp.get("/backup/download")
def backup_download():
    if not config.DB_PATH.exists():
        abort(404)
    # Use SQLite's online backup so the copy is consistent even while the app runs
    tmp = config.DATA_DIR / "_download_tmp.db"
    src, dst = connect(), sqlite3.connect(str(tmp))
    try:
        src.backup(dst)
    finally:
        dst.close()
        src.close()
    data = tmp.read_bytes()
    tmp.unlink(missing_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    return send_file(io.BytesIO(data), as_attachment=True,
                     download_name=f"BloodLink_Backup_{stamp}.db",
                     mimetype="application/octet-stream")


@bp.post("/backup/restore")
def backup_restore():
    file = request.files.get("file")
    if file is None or not file.filename:
        return redirect(url_for("main.backup"))

    upload = config.DATA_DIR / "_restore_upload.db"
    file.save(str(upload))
    if not is_valid_bloodlink_db(upload):
        upload.unlink(missing_ok=True)
        return render_template("backup.html", **common("backup"),
                               error="This file is not a valid BloodLink database backup. Nothing was changed.")

    # Keep a safety copy of the current database before replacing it
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safety = config.DATA_DIR / f"bloodlink_before_restore_{stamp}.db"
    shutil.copy2(config.DB_PATH, safety)

    get_db().commit()
    src, dst = sqlite3.connect(str(upload)), connect()
    try:
        src.backup(dst)                   # copy the backup into the live database
    finally:
        src.close()
        dst.close()
    upload.unlink(missing_ok=True)

    # The restored database may not contain the signed-in user any more
    still_there = connect().execute("SELECT 1 FROM app_users WHERE username=?",
                                    (session.get("user"),)).fetchone()
    if not still_there:
        session.clear()
        return redirect(url_for("auth.login"))
    return render_template("backup.html", **common("backup"),
                           success=f"Database restored successfully. The previous database was saved as "
                                   f"data/{safety.name}.")
