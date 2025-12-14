import re
import os
from openpyxl import Workbook, load_workbook

def extract_unique_contacts_to_excel(
    text: str,
    name: str = "",
    summary: str = "",
    output_file: str = "contacts.xlsx"
):
    # Regex patterns
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'

    phone_pattern = r'''
        (?:\+?\d{1,3}[\s\-]?)?
        (?:\(?\d{2,4}\)?[\s\-]?)?
        \d{3,4}[\s\-]?\d{3,4}
    '''

    emails = list(set(re.findall(email_pattern, text)))
    phones = list(set(re.findall(phone_pattern, text, re.VERBOSE)))

    # Load or create workbook
    if os.path.exists(output_file):
        wb = load_workbook(output_file)
        ws = wb.active
    else:
        wb = Workbook()
        ws = wb.active
        ws.title = "Contacts"
        ws.append(["Name", "Phone", "Email", "Summary"])

    # 🔹 Collect existing phones & emails
    existing_phones = set()
    existing_emails = set()

    for row in ws.iter_rows(min_row=2, values_only=True):
        _, phone, email, _ = row
        if phone:
            existing_phones.add(phone.strip())
        if email:
            existing_emails.add(email.strip().lower())

    rows_added = 0

    max_len = max(len(emails), len(phones), 1)

    for i in range(max_len):
        phone = phones[i].strip() if i < len(phones) else ""
        email = emails[i].strip().lower() if i < len(emails) else ""

        # ✅ Skip duplicates
        if (phone and phone in existing_phones) or (email and email in existing_emails):
            continue

        ws.append([
            name,
            phone,
            email,
            summary
        ])

        if phone:
            existing_phones.add(phone)
        if email:
            existing_emails.add(email)

        rows_added += 1

    wb.save(output_file)

    return {
        "rows_added": rows_added,
        "phones_found": len(phones),
        "emails_found": len(emails),
        "file": output_file
    }


# text = """
# Sameer Khanzada
# wasadas@gmail.com
# 0340320432
#  supportwalilala@techsolai.com
# +90 301234567
# """

# extract_unique_contacts_to_excel(
#     text=text,
#     name="wali lala",
#     summary="AI Developer & Founder of TECHSOLAI",
#     output_file="leads.xlsx"
# )


import re

EMAIL_PATTERN = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
PHONE_PATTERN = r'''
    (?:\+?\d{1,3}[\s\-]?)?
    (?:\(?\d{2,4}\)?[\s\-]?)?
    \d{3,4}[\s\-]?\d{3,4}
'''

def has_phone_or_email(text: str) -> bool:
    if not text:
        return False

    if re.search(EMAIL_PATTERN, text):
        return True

    if re.search(PHONE_PATTERN, text, re.VERBOSE):
        return True

    return False

# t = """Hi, this is Sameer from TECHSOLAI.
# You can reach me at ali@gmail.com with 03101284817 for more details.
# Let me know your availability.
# """
# if has_phone_or_email(t):
#                 extract_unique_contacts_to_excel(
#                     text=t,
#                     name="Not Defined",
#                     summary="null",
#                     output_file="leads.xlsx"
#                 )