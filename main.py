import csv
import json
import logging
import os
import shutil
from datetime import datetime
from io import BytesIO

from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas

# STEP 1: READ INPUT FILES

def read_csv(file_path):
    try:
        with open(file_path, "r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            interns = list(reader)

    except (FileNotFoundError, PermissionError, OSError) as e:
        print("CSV Reading Failed")
        print("Technical Details:", e)
        return None

    if not interns:
        print("CSV file is empty or contains no records.")
        return []

    return interns


def read_json(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            interns = json.load(file)

    except (FileNotFoundError, PermissionError, OSError, json.JSONDecodeError) as e:
        print("JSON Reading Failed")
        print("Technical Details:", e)
        return None

    if not isinstance(interns, list):
        print("JSON data must contain a list of intern records.")
        return None

    if not interns:
        print("JSON file is empty or contains no records.")
        return []

    if not all(isinstance(intern, dict) for intern in interns):
        print("Every intern record in JSON must be an object.")
        return None

    return interns



def get_intern_details(interns, intern_id):
    for intern in interns:
        if intern.get("intern_id") == intern_id:
            return intern
    return None


def display_interns(interns):
    for index, intern in enumerate(interns, start=1):
        print(f"\nInternship Number {index}")
        print("Intern ID:", intern.get("intern_id", "Not Found"))
        print("Name:", intern.get("name", "Not Found"))
        print("Email:", intern.get("email", "Not Found"))
        print("Track:", intern.get("track", "Not Found"))
        print("Batch:", intern.get("batch", "Not Found"))
        print("Phase:", intern.get("phase", "Not Found"))
        print("Status:", intern.get("status", "Not Found"))
        print("Completion Date:", intern.get("completion_date", "Not Found"))


def get_field_value(intern, field):
    return intern.get(field)


def process_interns(interns):
    for intern in interns:
        for field in ["name", "email", "status"]:
            value = get_field_value(intern, field)

            if value is not None:
                print(f"{field.capitalize()}: {value}")
            else:
                print(f"{field.capitalize()}: Field Not Found")

        print()


# STEP 2: DATA VALIDATION


def check_missing_fields(intern):
    required_fields = [
        "intern_id", "name", "email", "track",
        "batch", "phase", "status"
    ]

    missing_fields = []

    for field in required_fields:
        value = intern.get(field)

        if value is None or str(value).strip() == "":
            missing_fields.append(field)

    return missing_fields


def check_duplicate_ids(interns):
    seen_ids = set()
    duplicate_ids = set()

    for intern in interns:
        intern_id = intern.get("intern_id")

        if intern_id is None or str(intern_id).strip() == "":
            continue

        normalized_id = str(intern_id).strip().casefold()

        if normalized_id in seen_ids:
            duplicate_ids.add(normalized_id)
        else:
            seen_ids.add(normalized_id)

    return duplicate_ids


def check_duplicate_emails(interns):
    seen_emails = []
    duplicate_emails = []

    for intern in interns:
        email = intern.get("email")

        if email is None or str(email).strip() == "":
            continue

        email = str(email).strip().lower()

        if email in seen_emails:
            if email not in duplicate_emails:
                duplicate_emails.append(email)
        else:
            seen_emails.append(email)

    return duplicate_emails


def validate_email(email):
    if not isinstance(email, str):
        return False

    email = email.strip()

    if email.count("@") != 1:
        return False

    username, domain = email.split("@")

    if not username or not domain:
        return False

    if "." not in domain:
        return False

    if domain.startswith(".") or domain.endswith("."):
        return False

    if " " in email:
        return False

    return True


def validate_date(date):
    if not isinstance(date, str):
        return False

    try:
        datetime.strptime(date.strip(), "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validate_records(interns):
    errors = []
    duplicate_ids = check_duplicate_ids(interns)
    duplicate_emails = check_duplicate_emails(interns)

    for index, intern in enumerate(interns, start=1):
        intern_id = intern.get("intern_id")

        missing = check_missing_fields(intern)

        if missing:
            errors.append({
                "record_number": index,
                "intern_id": intern_id,
                "error": [f"Missing {field}" for field in missing]
            })

        if (
            intern_id is not None
            and str(intern_id).strip().casefold() in duplicate_ids
        ):
            errors.append({
                "record_number": index,
                "intern_id": intern_id,
                "error": "Duplicate ID"
            })

        email = intern.get("email")

        if email is not None and str(email).strip() != "":
            if not validate_email(email):
                errors.append({
                    "record_number": index,
                    "intern_id": intern_id,
                    "error": "Invalid email"
                })

            if str(email).strip().lower() in duplicate_emails:
                errors.append({
                    "record_number": index,
                    "intern_id": intern_id,
                    "error": "Duplicate email"
                })

        status = intern.get("status")
        completion_date = intern.get("completion_date")

        if str(status).strip().casefold() == "completed":
            if not completion_date or not validate_date(completion_date):
                errors.append({
                    "record_number": index,
                    "intern_id": intern_id,
                    "error": "Invalid completion date"
                })

    return errors


# STEP 3: CHECK COMPLETION AND ELIGIBILITY


def check_completion_status(intern):
    status = intern.get("status", "")
    return str(status).strip().casefold() == "completed"


def check_completion_date(intern):
    date = intern.get("completion_date")
    return bool(date) and validate_date(date)


def check_eligibility(intern):
    return check_completion_status(intern) and check_completion_date(intern)


def filter_eligible_interns(interns):
    eligible_interns = []

    for intern in interns:
        if check_eligibility(intern):
            eligible_interns.append(intern)

    return eligible_interns



# STEP 4 / STEP 5: CERTIFICATE ID GENERATION

counter = 1

def generate_certificate_id(existing_ids=None):
    global counter

    if existing_ids is None:
        existing_ids = []

    year = datetime.now().year

    while True:
        certificate_id = f"CERT-{year}-{counter:04d}"
        counter += 1

        if certificate_id not in existing_ids:
            return certificate_id


def check_certificate_id(certificate_id, existing_ids):
    return certificate_id not in existing_ids


def assign_certificate_ids(interns, existing_ids=None):
    if existing_ids is None:
        existing_ids = []

    existing_ids = list(existing_ids)

    for intern in interns:
        certificate_id = generate_certificate_id(existing_ids)

        while not check_certificate_id(certificate_id, existing_ids):
            certificate_id = generate_certificate_id(existing_ids)

        intern["certificate_id"] = certificate_id
        existing_ids.append(certificate_id)

    return interns


def get_existing_certificate_ids(output_folder):
    existing_ids = []

    if not os.path.exists(output_folder):
        return existing_ids

    for filename in os.listdir(output_folder):
        if filename.lower().endswith(".pdf"):
            certificate_id = os.path.splitext(filename)[0]
            existing_ids.append(certificate_id)

    return existing_ids

def load_certificate_registry(output_dir):
    registry_path = os.path.join(
        output_dir,
        "processed_data",
        "certificate_registry.json"
    )

    processed_path = os.path.join(
        output_dir,
        "processed_data",
        "processed_interns.json"
    )

    registry = {}

    # Load permanent registry first
    if os.path.exists(registry_path):
        try:
            with open(registry_path, "r", encoding="utf-8") as file:
                registry = json.load(file)
        except (OSError, json.JSONDecodeError):
            registry = {}

    # Recover previous records if registry does not exist yet
    elif os.path.exists(processed_path):
        try:
            with open(processed_path, "r", encoding="utf-8") as file:
                interns = json.load(file)

            for intern in interns:
                intern_id = str(intern.get("intern_id", "")).strip().casefold()
                certificate_id = intern.get("certificate_id")

                if intern_id and certificate_id:
                    registry[intern_id] = certificate_id

        except (OSError, json.JSONDecodeError):
            pass

    return registry


def save_certificate_registry(registry, output_dir):
    registry_path = os.path.join(
        output_dir,
        "processed_data",
        "certificate_registry.json"
    )

    try:
        os.makedirs(os.path.dirname(registry_path), exist_ok=True)

        with open(registry_path, "w", encoding="utf-8") as file:
            json.dump(registry, file, indent=4)

        return True

    except (OSError, TypeError) as e:
        log_error(f"Certificate registry saving failed: {e}")
        return False

# STEP 6: LOAD AND FORMAT CERTIFICATE TEMPLATE

def load_template(template_path):
    try:
        if not os.path.exists(template_path):
            print("Template file not found.")
            return None

        template = PdfReader(template_path)

        if len(template.pages) == 0:
            print("Template PDF contains no pages.")
            return None

        return template_path

    except Exception as e:
        print("Template Loading Failed")
        print("Technical Details:", e)
        return None


def fit_font_size(pdf, text, font, size, max_width):
    # Long names/tracks are shrunk so they stay inside their blank area.
    while size > 8 and pdf.stringWidth(text, font, size) > max_width:
        size -= 1
    return size


def insert_intern_details(pdf, intern):
    # Positions match the blank areas of templates/certificate.pdf
    # (A4 landscape, 841.89 x 595.28 points).
    pdf.setFillColorRGB(0.043, 0.122, 0.294)

    name = str(intern.get("name", ""))
    size = fit_font_size(pdf, name, "Helvetica-Bold", 30, 480)
    pdf.setFont("Helvetica-Bold", size)
    pdf.drawCentredString(420.9, 368, name)

    track = str(intern.get("track", ""))
    size = fit_font_size(pdf, track, "Helvetica-Bold", 13, 235)
    pdf.setFont("Helvetica-Bold", size)
    pdf.drawCentredString(275, 256, track)

    date = str(intern.get("completion_date", ""))
    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawCentredString(567, 256, date)

    certificate_id = str(intern.get("certificate_id", ""))
    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawCentredString(185, 124, certificate_id)



# STEP 7: GENERATE AND VERIFY PDF CERTIFICATES


def generate_pdf(template_path, intern, output_path):
    try:
        template = PdfReader(template_path)

        if len(template.pages) == 0:
            print("Template PDF contains no pages.")
            return None

        packet = BytesIO()

        page = template.pages[0]
        page_width = float(page.mediabox.width)
        page_height = float(page.mediabox.height)

        pdf = canvas.Canvas(
            packet,
            pagesize=(page_width, page_height)
        )

        insert_intern_details(pdf, intern)

        pdf.save()
        packet.seek(0)

        overlay = PdfReader(packet)

        # Attach template to writer before merging
        writer = PdfWriter(clone_from=template_path)

        writer.pages[0].merge_page(overlay.pages[0])

        output_directory = os.path.dirname(output_path)

        if output_directory:
            os.makedirs(output_directory, exist_ok=True)

        with open(output_path, "wb") as file:
            writer.write(file)

        return output_path

    except Exception as e:
        print("PDF Generation Failed")
        print("Technical Details:", e)
        return None



def generate_all_certificates(interns, template_path, output_folder):
    generated_files = []

    os.makedirs(output_folder, exist_ok=True)

    for intern in interns:
        certificate_id = intern["certificate_id"]
        filename = certificate_id + ".pdf"
        output_path = os.path.join(output_folder, filename)

        result = generate_pdf(
            template_path,
            intern,
            output_path
        )

        if result:
            generated_files.append(result)

    return generated_files


def verify_generated_file(file_path):
    if not os.path.exists(file_path):
        return False

    if os.path.getsize(file_path) == 0:
        return False

    try:
        pdf = PdfReader(file_path)
        return len(pdf.pages) > 0

    except Exception:
        return False



# STEP 8: OUTPUT FOLDERS AND FILE SAVING

def create_output_folder(output_dir):
    folders = [
        os.path.join(output_dir, "certificates"),
        os.path.join(output_dir, "reports"),
        os.path.join(output_dir, "processed_data")
    ]

    try:
        for folder in folders:
            os.makedirs(folder, exist_ok=True)

        return True

    except OSError as e:
        print("Folder Creation Failed")
        print("Technical Details:", e)
        return False


def save_certificate(file_path, output_folder):
    try:
        if not os.path.exists(file_path):
            print("Certificate file not found.")
            return None

        os.makedirs(output_folder, exist_ok=True)

        filename = os.path.basename(file_path)
        destination = os.path.join(output_folder, filename)

        shutil.copy2(file_path, destination)

        return destination

    except OSError as e:
        print("Certificate Saving Failed")
        print("Technical Details:", e)
        return None


def save_processed_data(interns, output_path):
    try:
        output_directory = os.path.dirname(output_path)

        if output_directory:
            os.makedirs(output_directory, exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as file:
            json.dump(interns, file, indent=4, ensure_ascii=False)

        return True

    except (OSError, TypeError) as e:
        print("Processed Data Saving Failed")
        print("Technical Details:", e)
        return False


def save_error_report(errors, output_path):
    try:
        output_directory = os.path.dirname(output_path)

        if output_directory:
            os.makedirs(output_directory, exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as file:
            json.dump(errors, file, indent=4, ensure_ascii=False)

        return True

    except (OSError, TypeError) as e:
        print("Error Report Saving Failed")
        print("Technical Details:", e)
        return False


# STEP 9: LOGGING SYSTEM


logger = logging.getLogger("InternshipGenerator")


def setup_logger(output_dir="output", dry_run=False):
    # The log file is created inside the chosen --output folder (not a fixed
    # "output" folder), and nothing is written to disk in dry-run mode.
    logger.setLevel(logging.INFO)
    logger.propagate = False

    for handler in list(logger.handlers):
        handler.close()
        logger.removeHandler(handler)

    console = logging.StreamHandler()
    console.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
    logger.addHandler(console)

    if not dry_run:
        os.makedirs(os.path.join(output_dir, "reports"), exist_ok=True)

        file_handler = logging.FileHandler(
            os.path.join(output_dir, "reports", "project.log"),
            encoding="utf-8"
        )
        file_handler.setFormatter(logging.Formatter(
            "%(asctime)s - %(levelname)s - %(message)s",
            "%Y-%m-%d %H:%M:%S"
        ))
        logger.addHandler(file_handler)

    return logger


def log_success(message):
    logger.info(message)


def log_error(message):
    logger.error(message)


def log_summary(summary):
    logger.info("PROJECT EXECUTION SUMMARY")

    for key, value in summary.items():
        logger.info(f"{key}: {value}")


# STEP 10: MAIN PIPELINE

TEMPLATE_PATH = "templates/certificate.pdf"


def get_user_input():
    print("\nSelect Input File:")
    print("1. CSV")
    print("2. JSON")

    while True:
        choice = input("Enter your choice: ").strip()

        if choice in ["1", "2"]:
            return choice

        print("Invalid choice. Please try again.")


def select_file_reader(file_path):
    file_extension = os.path.splitext(file_path)[1].lower()

    if file_extension == ".csv":
        return read_csv(file_path)

    elif file_extension == ".json":
        return read_json(file_path)

    else:
        print("Unsupported file format. Please provide a CSV or JSON file.")
        return None



def run_pipeline(input_path, output_dir, template_path=TEMPLATE_PATH, dry_run=False):
    certificate_folder = os.path.join(output_dir, "certificates")
    processed_data_path = os.path.join(
        output_dir, "processed_data", "processed_interns.json"
    )
    error_report_path = os.path.join(
        output_dir, "reports", "error_report.json"
    )

    # Read input
    interns = select_file_reader(input_path)

    if interns is None:
        log_error("Input file reading failed.")
        return None

    if not interns:
        log_error("No records found.")
        return None

    log_success("Input file read successfully.")

    # Validate records
    errors = validate_records(interns)
    log_success("Record validation completed.")

    for error in errors:
        log_error(
            f"Record {error['record_number']} "
            f"(ID: {error['intern_id'] or 'Not Found'}) rejected: "
            f"{error['error']}"
        )

    invalid_record_numbers = {
        error["record_number"] for error in errors
    }

    valid_interns = [
        intern
        for index, intern in enumerate(interns, start=1)
        if index not in invalid_record_numbers
    ]

    log_success("Invalid records filtered.")

    # Eligibility check
    eligible_interns = filter_eligible_interns(valid_interns)

    for intern in valid_interns:
        if not check_eligibility(intern):
            log_error(
                f"Intern {intern.get('intern_id')} skipped: "
                f"not eligible (status: {intern.get('status')})"
            )

    log_success("Eligibility checking completed.")

    # Load existing certificate registry
    registry = load_certificate_registry(output_dir)

    existing_ids = get_existing_certificate_ids(certificate_folder)

    new_interns = []
    already_generated = 0

    # Separate existing and new interns
    for intern in eligible_interns:
        intern_id = str(intern.get("intern_id", "")).strip().casefold()

        existing_certificate_id = registry.get(intern_id)

        if existing_certificate_id:
            certificate_path = os.path.join(
                certificate_folder,
                existing_certificate_id + ".pdf"
            )

            if os.path.exists(certificate_path):
                intern["certificate_id"] = existing_certificate_id
                already_generated += 1

                log_success(
                    f"Duplicate skipped: certificate already exists "
                    f"for {intern.get('name')} "
                    f"({existing_certificate_id})"
                )

            else:
                # Preserve the old ID if its PDF is missing
                intern["certificate_id"] = existing_certificate_id
                new_interns.append(intern)

        else:
            new_interns.append(intern)

    # Assign IDs only to interns who need a certificate
    for intern in new_interns:
        if not intern.get("certificate_id"):
            certificate_id = generate_certificate_id(existing_ids)
            intern["certificate_id"] = certificate_id
            existing_ids.append(certificate_id)

    log_success("Certificate ID assignment completed.")

    # Generate certificates
    generated_files = []

    if new_interns:
        template = load_template(template_path)

        if template is None:
            log_error("Certificate template could not be loaded.")

        elif dry_run:
            for intern in new_interns:
                log_success(
                    f"Dry-run: would generate "
                    f"{intern['certificate_id']}.pdf "
                    f"for {intern.get('name')}"
                )

        else:
            generated_files = generate_all_certificates(
                new_interns,
                template,
                certificate_folder
            )

    else:
        log_success("No new certificates required.")

    # Verify certificates
    verified_count = 0

    for file_path in generated_files:
        if verify_generated_file(file_path):
            verified_count += 1
            log_success(f"Certificate verified: {file_path}")

        else:
            log_error(f"Certificate verification failed: {file_path}")

    # Update registry only for verified certificates
    if not dry_run:
        for intern in new_interns:
            certificate_id = intern.get("certificate_id")

            certificate_path = os.path.join(
                certificate_folder,
                certificate_id + ".pdf"
            )

            if verify_generated_file(certificate_path):
                intern_id = str(
                    intern.get("intern_id", "")
                ).strip().casefold()

                registry[intern_id] = certificate_id

        registry_saved = save_certificate_registry(
            registry,
            output_dir
        )

        if registry_saved:
            log_success("Certificate registry saved successfully.")
        else:
            log_error("Certificate registry could not be saved.")

    # Save processed data and error report
    if dry_run:
        processed_saved = "Not saved (dry-run)"
        report_saved = "Not saved (dry-run)"
        log_success("Dry-run: no files were written.")

    else:
        processed_saved = save_processed_data(
            valid_interns,
            processed_data_path
        )

        if processed_saved:
            log_success("Processed data saved successfully.")
        else:
            log_error("Processed data could not be saved.")

        report_saved = save_error_report(
            errors,
            error_report_path
        )

        if report_saved:
            log_success("Error report saved successfully.")
        else:
            log_error("Error report could not be saved.")

    # Execution summary
    summary = {
        "Total Interns": len(interns),
        "Valid Interns": len(valid_interns),
        "Eligible Interns": len(eligible_interns),
        "Skipped (Not Eligible)": (
            len(valid_interns) - len(eligible_interns)
        ),
        "Generated Certificates": verified_count,
        "Already Generated (Skipped)": already_generated,
        "Failed Certificates": (
            0 if dry_run else len(new_interns) - verified_count
        ),
        "Validation Errors": len(errors),
        "Processed Data Saved": processed_saved,
        "Error Report Saved": report_saved,
        "Dry Run": dry_run
    }

    log_success("Pipeline execution completed.")

    return summary


def display_summary(summary):
    print("\n========== PROJECT SUMMARY ==========")

    for key, value in summary.items():
        print(f"{key}: {value}")

    print("=====================================")

    log_summary(summary)


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Internship Certificate Generator"
    )

    parser.add_argument(
    "--input",
    required=True,
    help="Path of input CSV or JSON file"
)

    parser.add_argument(
        "--output",
        default="output",
        help="Directory where generated files will be saved"
    )

    parser.add_argument(
        "--template",
        default=TEMPLATE_PATH,
        help="Path of the certificate template PDF"
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and preview results without writing any file"
    )

    args = parser.parse_args()
    input_path = args.input
    output_dir = args.output

    if not args.dry_run:
        if not create_output_folder(output_dir):
            print("Unable to create output folders.")
            return

    setup_logger(output_dir, args.dry_run)

    log_success("Internship Certificate Generator Started.")

    try:
        summary = run_pipeline(input_path, output_dir, args.template, args.dry_run)

        if summary is not None:
            display_summary(summary)

            if summary["Failed Certificates"] > 0:
                logger.warning("Project completed with certificate generation failures.")
            else:
                log_success("Project completed successfully.")
        else:
            print("Project execution failed.")
            log_error("Pipeline could not be completed.")

    except Exception as e:
        print("Unexpected Error:", e)
        log_error(f"Unexpected Error: {e}")


if __name__ == "__main__":
    main()
