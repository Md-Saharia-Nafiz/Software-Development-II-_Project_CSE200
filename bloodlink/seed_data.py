"""
seed_data.py — Python version of DataInitializer.java

Runs at every start-up (safe to repeat):
  * creates the main account Admin / 1234 (role: Admin, ID 101)
  * creates the default user accounts listed in DEFAULT_USERS (role: User)
  * keeps user IDs serial from 101 (Admin first, then A-Z by full name)
  * adds the 62 Dhaka areas (zone always "Inside Dhaka")
  * adds the 41 Dhaka hospitals with address, phone, type and website
Existing records and user-entered values are never overwritten.
"""
from urllib.parse import quote_plus

from .config import FIXED_AREA_ZONE
from .database import resequence_users

# Default user accounts: (full name, username, password, role)
# Role is "User" or "Admin". IDs are given automatically (102, 103, ...).
DEFAULT_USERS = [
    ("Md. Saharia Nafiz", "Nafiz", "7786", "User"),
    ("Muhammad Nahid Hasan", "Nahid", "3301", "User"),
    ("Sadhan Sarkar", "Sadhan", "3282", "User"),
    ("Dhiren Chakma", "Dhiren", "3286", "User"),
    ("Md Rakib Khan", "Rakib", "3288", "User"),
]

_GOV = [
    'Bangladesh Medical University (BMU)',
    'Dhaka Medical College Hospital',
    'Dhaka Shishu Hospital',
    'Kurmitola General Hospital',
    'Mugda Medical College Hospital',
    'National Institute of Cancer Research & Hospital',
    'National Institute of Cardiovascular Diseases',
    'National Institute of Neurosciences & Hospital',
    'National Institute of Traumatology & Orthopaedic Rehabilitation',
    'Shaheed Suhrawardy Medical College Hospital',
    'Sir Salimullah Medical College Mitford Hospital',
    'National Institute of ENT',
    'National Institute of Diseases of the Chest & Hospital',
    'National Institute of Kidney Diseases & Urology',
    'National Institute of Mental Health',
    'National Institute of Ophthalmology',
    'National Institute of Burn and Plastic Surgery',
    'National Gastroliver Institute & Hospital',
    'Central Police Hospital',
    'Dhaka Dental College Hospital',
    'Ibrahim Cardiac Hospital',
]
GOVERNMENT_HOSPITALS = set(_GOV)

AREAS = [
    'Adabor',
    'Agargaon',
    'Aftabnagar',
    'Azimpur',
    'Badda',
    'Banani',
    'Banasree',
    'Banglamotor',
    'Bangshal',
    'Baridhara',
    'Basabo',
    'Bashundhara R/A',
    'Bijoy Sarani',
    'Cantonment',
    'Chawkbazar',
    'Dhanmondi',
    'Demra',
    'Dhaka University',
    'Eskaton',
    'Farmgate',
    'Gabtoli',
    'Gandaria',
    'Gulistan',
    'Gulshan-1',
    'Gulshan-2',
    'Hazaribagh',
    'Jatrabari',
    'Kafrul',
    'Kalabagan',
    'Kamrangirchar',
    'Karwan Bazar',
    'Khilgaon',
    'Khilkhet',
    'Kotwali',
    'Lalbagh',
    'Malibagh',
    'Mirpur-1',
    'Mirpur-2',
    'Mirpur-10',
    'Mirpur-11',
    'Mirpur-12',
    'Mohammadpur',
    'Motijheel',
    'Mugda',
    'Nakhalpara',
    'New Market',
    'Niketon',
    'Paltan',
    'Pallabi',
    'Panthapath',
    'Rampura',
    'Ramna',
    'Rayerbag',
    'Sabujbagh',
    'Shantinagar',
    'Shahbag',
    'Shyamoli',
    'Sutrapur',
    'Tejgaon',
    'Turag',
    'Uttara',
    'Wari',
]

# (name, area, address, phone)
HOSPITAL_DETAILS = [
    ('Anwer Khan Modern Medical College Hospital', 'Dhanmondi', 'House-17, Road-8, Dhanmondi, Dhaka-1205', '10652 / 09678010652'),
    ('Bangladesh Medical College Hospital', 'Dhanmondi', 'House #33, 34 & 35, Road #14/A, Dhanmondi, Dhaka', '44812101-08 / 01730594041'),
    ('Bangladesh Medical University (BMU)', 'Shahbag', 'Bangladesh Medical University, Shahbag, Dhaka-1000', '+8802-55165760-94'),
    ('BIRDEM General Hospital', 'Shahbag', '122 Kazi Nazrul Islam Avenue, Shahbagh, Dhaka-1000', '+8802-41060501-24'),
    ('BRB Hospitals Limited', 'Panthapath', '77 Panthapath, Dhaka-1215', '10647'),
    ('Dhaka Medical College Hospital', 'Shahbag', 'Secretariat Road, Shahbagh, Dhaka-1000', '02-55165001 / 01715016984'),
    ('Dhaka Shishu Hospital', 'Sher-e-Bangla Nagar', 'Sher-e-Bangla Nagar, Dhaka-1207', '02-55059051-60'),
    ('Evercare Hospital Dhaka', 'Bashundhara R/A', 'Plot-81, Block-E, Bashundhara R/A, Dhaka-1229', '10678'),
    ('Farazy Hospital', 'Banasree', 'House #15-19, Block-E, Banasree Main Road, Rampura, Dhaka-1219', '09606-990000'),
    ('Holy Family Red Crescent Medical College Hospital', 'Eskaton', '1 Eskaton Garden Road, Dhaka-1000', '02-41031875-8 / 01716-346930'),
    ('Ibrahim Cardiac Hospital', 'Shahbag', '122 Kazi Nazrul Islam Avenue, Dhaka-1000', '02-41060451-8 / 01713003004'),
    ('Kurmitola General Hospital', 'Kurmitola', 'New Airport Road, Kurmitola, Dhaka Cantonment, Dhaka-1206', '02-55062388'),
    ('Labaid Specialized Hospital', 'Dhanmondi', 'House-06, Road-04, Dhanmondi, Dhaka-1205', '10606'),
    ('Mugda Medical College Hospital', 'Mugda', 'Mugda Medical College Hospital, Mugda, Dhaka-1214', '02-7273400 / 01769-954465'),
    ('National Institute of Cancer Research & Hospital', 'Mohakhali', 'TB Gate Road, Mohakhali, Dhaka-1212', '02-7914409'),
    ('National Institute of Cardiovascular Diseases', 'Sher-e-Bangla Nagar', 'National Institute of Cardiovascular Diseases, Sher-e-Bangla Nagar, Dhaka-1207', '02-9122560-74'),
    ('National Institute of Neurosciences & Hospital', 'Agargaon', 'National Institute of Neurosciences and Hospital, Sher-e-Bangla Nagar, Dhaka-1207', '02-41024570 / 01729053327'),
    ('National Institute of Traumatology & Orthopaedic Rehabilitation', 'Sher-e-Bangla Nagar', 'NITOR, Sher-e-Bangla Nagar, Dhaka-1207', '02-55058902 / 01712140040'),
    ('Popular Medical College Hospital', 'Dhanmondi', 'House-08, Road-02, Dhanmondi, Dhaka-1205', '09666-787800'),
    ('Shaheed Suhrawardy Medical College Hospital', 'Sher-e-Bangla Nagar', 'Sher-e-Bangla Nagar, Dhaka-1207', '02-55026702'),
    ('Sir Salimullah Medical College Mitford Hospital', 'Mitford', 'Mitford, Babubazar, Dhaka-1000', '02-57314786 / 02-57315076'),
    ('Square Hospitals Ltd.', 'West Panthapath', '18/F, West Panthapath, Dhaka-1205', '10616 / 09610010616'),
    ('United Hospital', 'Gulshan-2', 'Plot #15, Road #71, Gulshan-2, Dhaka', '01914001212'),
    ('Green Life Medical College Hospital', 'Green Road', '32, Green Road, Dhanmondi, Dhaka-1205', '10653'),
    ('Ahsania Mission Cancer & General Hospital', 'Uttara', 'Plot-3, Embankment Drive Way, Sector-10, Uttara, Dhaka-1230', '10617'),
    ('Ibn Sina Medical College Hospital', 'Kallyanpur', '1/1-B, Kallyanpur, Dhaka-1216', '10615'),
    ('Central Hospital Limited', 'Dhanmondi', 'House-2, Road-5, Green Road, Dhanmondi, Dhaka-1205', '10627'),
    ('Bangladesh Specialized Hospital', 'Shyamoli', '21, Shyamoli, Mirpur Road, Dhaka-1207', '09666-700100'),
    ('Ibn Sina Specialized Hospital', 'Dhanmondi', 'House-68, Road-15/A, Dhanmondi, Dhaka-1209', '10615'),
    ('Japan Bangladesh Friendship Hospital', 'Dhanmondi', '55, Satmasjid Road, Dhanmondi, Dhaka-1209', '09611-530530'),
    ('Medinova Medical Services', 'Dhanmondi', 'House-71/A, Road-5/A, Dhanmondi, Dhaka-1209', '10658'),
    ('National Heart Foundation Hospital & Research Institute', 'Mirpur', 'Plot-7/2, Section-2, Mirpur, Dhaka-1216', '09666-750075'),
    ('National Institute of Burn and Plastic Surgery', 'Chankharpul', '63, A H M Kamruzzaman Road, Dhaka', '02-55165030'),
    ('National Institute of Diseases of the Chest & Hospital', 'Mohakhali', 'Mohakhali, Dhaka-1212', '02-550671'),
    ('National Institute of Kidney Diseases & Urology', 'Sher-e-Bangla Nagar', 'Sher-e-Bangla Nagar, Dhaka-1207', '02-223374411'),
    ('National Institute of Mental Health', 'Sher-e-Bangla Nagar', 'Sher-e-Bangla Nagar, Dhaka-1207', '02-223374409'),
    ('National Institute of Ophthalmology', 'Sher-e-Bangla Nagar', 'Sher-e-Bangla Nagar, Dhaka-1207', '02-550589'),
    ('National Institute of ENT', 'Tejgaon', 'Love Road, Tejgaon, Dhaka-1208', '02-8878155'),
    ('National Gastroliver Institute & Hospital', 'Mohakhali', 'Mohakhali, Dhaka-1212', '02-41080541'),
    ('Central Police Hospital', 'Rajarbagh', 'Rajarbagh, Dhaka-1217', '01320-202255'),
    ('Dhaka Dental College Hospital', 'Mirpur-14', 'Mirpur-14, Dhaka-1206', '02-48037054'),
]

# Website values written by earlier versions of this app (safe to replace).
_OLD = [
    'https://akmmch.com/',
    'https://amcghbd.org/',
    'https://bmc-bd.org/',
    'https://brbhospital.com/',
    'https://bsh.com.bd/',
    'https://centralhospitalltd.com/',
    'https://dmch.gov.bd/',
    'https://dsh.org.bd/',
    'https://farazyhospital.com/',
    'https://greenlifehospital.com.bd/',
    'https://hrm.dghs.gov.bd/public/facility-registry/',
    'https://jbfh.org/',
    'https://labaidgroup.com/specialized/',
    'https://medinova.com.bd/',
    'https://popularmedicalcollege.com/',
    'https://www.birdembd.org/',
    'https://www.bmu.ac.bd/',
    'https://www.evercarebd.com/',
    'https://www.holyfamily.com.bd/',
    'https://www.ibnsinatrust.com/',
    'https://www.nhf.org.bd/',
    'https://www.squarehospital.com/',
    'https://www.uhlbd.com/',
]
OLD_SEEDED_WEBSITES = set(_OLD)

# Official hospital websites
HOSPITAL_WEBSITES = {
    'Dhaka Medical College Hospital': 'https://dmch.gov.bd/',
    'Dhaka Shishu Hospital': 'https://bshi.gov.bd/',
    'Bangladesh Medical University (BMU)': 'https://www.bmu.ac.bd/',
    'Holy Family Red Crescent Medical College Hospital': 'https://hfrcmc.edu.bd/',
    'Green Life Medical College Hospital': 'https://greenlifehospital.com.bd/',
    'Anwer Khan Modern Medical College Hospital': 'https://akmmc.edu.bd/',
    'Bangladesh Medical College Hospital': 'https://bmc-bd.org/',
    'National Institute of Cardiovascular Diseases': 'https://www.nicvd.gov.bd/',
    'Popular Medical College Hospital': 'https://popular-hospital.com/',
    'BIRDEM General Hospital': 'https://www.birdembd.org/',
    'Evercare Hospital Dhaka': 'https://www.evercarebd.com/',
    'Labaid Specialized Hospital': 'https://www.labaidgroup.com/',
    'Square Hospitals Ltd.': 'https://www.squarehospital.com/',
    'United Hospital': 'https://www.uhlbd.com/',
    'Ibn Sina Medical College Hospital': 'https://www.ibnsinatrust.com/',
    'Ibn Sina Specialized Hospital': 'https://www.ibnsinatrust.com/',
    'Ahsania Mission Cancer & General Hospital': 'https://amcghbd.org/',
    'National Heart Foundation Hospital & Research Institute': 'https://www.nhf.org.bd/',
    'BRB Hospitals Limited': 'https://brbhospital.com/',
    'Farazy Hospital': 'https://farazyhospital.com/',
    'Bangladesh Specialized Hospital': 'https://bsh.com.bd/',
    'Central Hospital Limited': 'https://centralhospitalltd.com/',
    'Japan Bangladesh Friendship Hospital': 'https://jbfh.org/',
    'Medinova Medical Services': 'https://medinova.com.bd/',
}


def hospital_website(name: str) -> str:
    """Official website, or a Google search link when no official site is known."""
    return HOSPITAL_WEBSITES.get(name) or (
        "https://www.google.com/search?q=" + quote_plus(name + " Dhaka official website"))


def seed(con):
    # ---- Main administrator account ----
    first_run = con.execute("SELECT COUNT(*) FROM app_users").fetchone()[0] == 0
    if con.execute("SELECT COUNT(*) FROM app_users WHERE LOWER(username) = 'admin'").fetchone()[0] == 0:
        con.execute(
            "INSERT INTO app_users (username, full_name, password, role) VALUES (?, ?, ?, ?)",
            ("Admin", "Administrator", "1234", "Admin"),
        )

    # ---- Default user accounts (only on the very first run, so a user you
    #      delete later is never added back automatically) ----
    for full_name, username, password, role in (DEFAULT_USERS if first_run else []):
        con.execute(
            "INSERT OR IGNORE INTO app_users (username, full_name, password, role) VALUES (?, ?, ?, ?)",
            (username, full_name, password, role),
        )

    # Older versions used the role "Staff" -> now called "User"
    con.execute("UPDATE app_users SET role = 'User' WHERE role IS NULL OR role NOT IN ('User', 'Admin')")
    resequence_users(con)

    # ---- Dhaka areas ----
    for name in AREAS:
        con.execute("INSERT OR IGNORE INTO areas (name, zone) VALUES (?, ?)", (name, FIXED_AREA_ZONE))
    con.execute("UPDATE areas SET zone = ? WHERE zone IS NULL OR zone <> ?", (FIXED_AREA_ZONE, FIXED_AREA_ZONE))

    # ---- Hospitals ----
    for name, area, address, phone in HOSPITAL_DETAILS:
        row = con.execute("SELECT * FROM hospitals WHERE name = ?", (name,)).fetchone()
        htype = "Government" if name in GOVERNMENT_HOSPITALS else "Private"
        if row is None:
            con.execute(
                "INSERT INTO hospitals (name, area, address, phone, type, website) VALUES (?, ?, ?, ?, ?, ?)",
                (name, area, address, phone, htype, hospital_website(name)),
            )
            continue
        website = row["website"]
        if not website or website in OLD_SEEDED_WEBSITES:
            website = hospital_website(name)
        con.execute(
            "UPDATE hospitals SET area = ?, address = ?, phone = ?, type = ?, website = ? WHERE id = ?",
            (row["area"] or area, row["address"] or address, row["phone"] or phone, htype, website, row["id"]),
        )
