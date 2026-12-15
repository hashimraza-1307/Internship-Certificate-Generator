# Internship Certificate Generator

A Python-based automation project that generates internship completion certificates in PDF format using intern information stored in CSV or JSON files.

## Overview

The Internship Certificate Generator automates the process of creating internship completion certificates. It reads intern records, validates the provided information, checks completion eligibility, and generates personalized PDF certificates.

The project also maintains processed records, error reports, and application logs to make certificate generation more organized and reliable.

## Features

- **CSV and JSON Support:** Read intern records from CSV and JSON files.
- **Data Validation:** Check required fields, email addresses, dates, duplicate IDs, and duplicate emails.
- **Eligibility Checking:** Verify internship completion status and completion date.
- **Certificate ID Generation:** Generate unique certificate IDs.
- **PDF Certificate Generation:** Create personalized certificates using a PDF template.
- **Certificate Verification:** Verify generated certificate records.
- **Error Reporting:** Save invalid records and validation errors.
- **Logging:** Maintain application logs for tracking execution.
- **Automated Workflow:** Process intern records through a structured pipeline.

## Technologies Used

- Python
- pypdf
- ReportLab
- CSV
- JSON
- Logging

## Project Structure

```text
Internship-Certificate-Generator/
│
├── input/
│   ├── interns.csv
│   └── interns.json
│
├── templates/
│   └── certificate.pdf
│
├── output/
│   ├── certificates/
│   ├── reports/
│   └── processed_data/
│
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

**1. Clone the repository**

```bash
git clone https://github.com/hashimraza-1307/Internship-Certificate-Generator.git
```

**2. Navigate to the project directory**

```bash
cd Internship-Certificate-Generator
```

**3. Create a virtual environment (recommended)**

```bash
python -m venv venv
```

**4. Activate the virtual environment**

Windows:

```bash
venv\Scripts\activate
```

**5. Install dependencies**

```bash
pip install -r requirements.txt
```

## Usage

1. Place your intern records in the `input` folder.
2. Provide records in CSV or JSON format.
3. Make sure the certificate PDF template is available inside the `templates` folder.
4. Run the program:

```bash
python main.py
```

5. Follow the instructions displayed in the terminal.
6. Find generated certificates and reports in the `output` directory.

## Output

The program generates:

- Personalized PDF internship certificates.
- Processed intern records.
- Error reports for invalid records.
- Application logs.

## Learning Objectives

This project demonstrates practical implementation of:

- Python functions and modular programming.
- File handling with CSV and JSON.
- Data validation and exception handling.
- PDF manipulation and generation.
- Dynamic data processing.
- Logging and automation.

## Future Improvements

- Graphical user interface.
- QR-code-based certificate verification.
- Database integration.
- Email automation for certificate delivery.

## Author

**Muhammad Hashim Raza**

GitHub: [hashimraza-1307](https://github.com/hashimraza-1307)

---

*Built as a Python automation project to simplify internship certificate generation.*