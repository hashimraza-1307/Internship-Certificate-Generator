import csv
def read_csv():
    try:
        with open("input/interns.csv", "r") as file:
            reader = csv.DictReader(file)
            interns = list(reader)
    except(FileNotFoundError,PermissionError) as e:
        print('Operation Failed')
        print('Technical Details', e)
        return None
    else:
        if not interns:
            print("CSV file is empty or contains no records.")
            return []
        return interns

import json

def read_json():
    try:
        with open("input/interns.json", "r", encoding="utf-8") as file:
            interns = json.load(file)

    except (FileNotFoundError, PermissionError, json.JSONDecodeError) as e:
        print("Operation Failed")
        print("Technical Details:", e)
        return None

    else:
        if not interns:
            print("JSON file is empty or contains no records.")
            return []

        return interns

def get_intern_details(interns, intern_id):
    for intern in interns:
        if intern["intern_id"] == intern_id:
            return intern
    return None

def display_interns(interns):
    for index, intern in enumerate(interns, start=1):
        print(f"Internship Number {index}")
        print('Intern ID: ', intern["intern_id"])
        print('Name: ', intern["name"])
        print('Email: ', intern["email"])
        print('Track: ', intern["track"])
        print('Batch: ', intern["batch"])
        print('Phase: ', intern["phase"])
        print('Status: ', intern["status"])
        print('Completion Date: ', intern["completion_date"])
        print('\n')

def get_field_value(intern, field):
    if field in intern:
        return intern[field] 
    else:
        return None

def process_interns(interns):
    for intern in interns:
        name = get_field_value(intern,"name")
        if name != None:
            print('Name: ',name)
        else:
            print('Field Not Found')
        email = get_field_value(intern,"email")
        if email != None:
            print('Email: ',email)
        else:
            print('Field Not Found')
        status = get_field_value(intern,"status")
        if status != None:
            print('Status: ',status)
        else:
            print('Field Not Found')
        print()


# Data Validation

def check_missing_fields(intern):
    required_fields = ["intern_id", "name", "email", "track", "batch", "phase", "status"]
    missing_fields = []

    for field in required_fields:
        if field not in intern or intern[field] == "":
            missing_fields.append(field)

    return missing_fields


def check_duplicate_ids(interns):
    seen_ids = []
    duplicate_ids = []

    for intern in interns:
        missing = check_missing_fields(intern)

        if "intern_id" in missing:
            continue

        intern_id = intern["intern_id"]

        if intern_id in seen_ids:
            duplicate_ids.append(intern_id)
        else:
            seen_ids.append(intern_id)

    return duplicate_ids

def check_duplicate_emails(interns):
    seen_emails = []
    duplicate_emails = []
    
    for intern in interns:
        missing = check_missing_fields(intern)
    
        if "email" in missing:
            continue
    
        email = intern["email"]
    
        if email in seen_emails:
                duplicate_emails.append(email)
        else:
            seen_emails.append(email)
    
    return duplicate_emails

def validate_email(email):
    if "@" in email and "." in email:
        username, domain = email.split("@")

        if username and domain and "." in domain:
            return True
        else:
            return False
    else:
        return False


def validate_date(date):
    from datetime import datetime
    str_date = str(date)
    try:
        result = datetime.strptime(str_date, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validate_records(interns):
    errors = []
    duplicate_ids = check_duplicate_ids(interns)
    duplicate_emails = check_duplicate_emails(interns)

    for intern in interns:
        intern_id = intern.get("intern_id")

        missing = check_missing_fields(intern)

        if missing:
            errors.append({
                "intern_id": intern_id,
                "error": [f"Missing {field}" for field in missing]
            })

        if intern_id in duplicate_ids:
            errors.append({
                "intern_id": intern_id,
                "error": "Duplicate ID"
            })

        email = intern.get("email")

        if email:
            if not validate_email(email):
                errors.append({
                    "intern_id": intern_id,
                    "error": "Invalid email"
                })

            if email in duplicate_emails:
                errors.append({
                    "intern_id": intern_id,
                    "error": "Duplicate email"
                })

        status = intern.get("status")
        date = intern.get("completion_date")

        if status == "Completed":
            if not date or not validate_date(date):
                errors.append({
                    "intern_id": intern_id,
                    "error": "Invalid completion date"
                })

    return errors


def check_completion_status(intern):
    status = intern.get("status")
    if status == "Completed":
        return True
    else:
        return False

def check_completion_date(intern):
    date = intern.get("completion_date")
    if date:
        if validate_date(date):
            return True
        
    return False

def check_eligibility(intern):
    if check_completion_status(intern) and check_completion_date(intern):
        return True
    return False

def filter_eligible_interns(interns):
    eligible_interns = []
    for intern in interns:
        if check_eligibility(intern):
            eligible_interns.append(intern)
    return eligible_interns

# step 5

from datetime import datetime
counter = 1
def generate_certificate_id():
    global counter

    year = datetime.now().year
    certificate_id = f"CERT-{year}-{counter:04d}"
    counter += 1

    return certificate_id

def check_certificate_id(certificate_id, existing_ids):
    if certificate_id in existing_ids:
        return False
    else:
        return True

def assign_certificate_ids(interns):
    existing_ids = []

    for intern in interns:
        certificate_id = generate_certificate_id()

        while not check_certificate_id(certificate_id, existing_ids):
            certificate_id = generate_certificate_id()

        intern["certificate_id"] = certificate_id
        existing_ids.append(certificate_id)

    return interns

# step 6

import os
from reportlab.pdfgen import canvas

def load_template(template_path):
    try:
        if os.path.exists(template_path):
            template = canvas.Canvas(template_path)
            return template
        else:
            print("Template file not found.")
            return None

    except Exception as e:
        print("Operation Failed")
        print("Technical Details:", e)
        return None


from io import BytesIO
from reportlab.pdfgen import canvas

def insert_intern_details(template, intern):
    packet = BytesIO()

    pdf = canvas.Canvas(packet)
    from pypdf import PdfReader

    pdf.setFont("Helvetica-Bold", 24)
    pdf.drawCentredString(300, 500, intern["name"])

    pdf.setFont("Helvetica", 16)
    pdf.drawCentredString(300, 450, intern["track"])

    pdf.drawString(100, 150, "Certificate ID: " + intern["certificate_id"])
    pdf.drawString(100, 120, "Completion Date: " + intern["completion_date"])

    pdf.save()

    packet.seek(0)

    overlay = PdfReader(packet)
    template.pages[0].merge_page(overlay.pages[0])

    return template

def format_certificate(pdf):
    
    pdf.setFont("Helvetica-Bold", 30)
    pdf.setFillColorRGB(0.1, 0.2, 0.4)
    pdf.drawCentredString(300, 750, "CERTIFICATE OF COMPLETION")

    pdf.setStrokeColorRGB(0.7, 0.5, 0.2)
    pdf.setLineWidth(4)
    pdf.rect(30, 30, 540, 780)

    pdf.setFont("Helvetica", 14)
    pdf.setFillColorRGB(0, 0, 0)
    pdf.drawCentredString(300, 680, "This certificate is proudly presented to")

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(80, 80, "Authorized Signature")

    pdf.save()

    return pdf

# step 7

import os
from io import BytesIO
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas

def generate_pdf(template, intern, output_path):
    try:
        packet = BytesIO()
        pdf = canvas.Canvas(packet)

        pdf = insert_intern_details(pdf, intern)
        pdf = format_certificate(pdf)

        pdf.save()
        packet.seek(0)

        overlay = PdfReader(packet)
        writer = PdfWriter()

        page = template.pages[0]
        page.merge_page(overlay.pages[0])

        writer.add_page(page)

        with open(output_path, "wb") as file:
            writer.write(file)

        return output_path

    except Exception as e:
        print("PDF Generation Failed")
        print("Technical Details:", e)
        return None

def generate_all_certificates(interns, template, output_folder):
    generated_files = []

    for intern in interns:
        certificate_id = intern["certificate_id"]

        filename = certificate_id + ".pdf"
        output_path = os.path.join(output_folder, filename)

        result = generate_pdf(template, intern, output_path)

        if result:
            generated_files.append(result)

    return generated_files


import os
from pypdf import PdfReader

def verify_generated_file(file_path):
    if not os.path.exists(file_path):
        return False

    if os.path.getsize(file_path) == 0:
        return False

    try:
        pdf = PdfReader(file_path)

        if len(pdf.pages) > 0:
            return True
        else:
            return False

    except Exception:
        return False


# step 8
