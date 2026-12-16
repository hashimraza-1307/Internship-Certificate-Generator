# Internship Certificate Generator

A Python-based automation project that generates internship completion certificates in PDF format using intern information stored in CSV or JSON files.

## Overview

The Internship Certificate Generator automates the process of creating internship completion certificates. It reads intern records, validates the provided information, checks completion eligibility, assigns unique certificate IDs, and generates personalized PDF certificates.

The project also maintains processed records, error reports, and application logs to make certificate generation more organized and reliable.

## Features

- **CSV and JSON Support:** Read intern records from CSV and JSON files.
- **Data Validation:** Validate required fields, email addresses, completion dates, duplicate IDs, and duplicate email addresses.
- **Eligibility Checking:** Verify internship completion status and completion date.
- **Certificate ID Generation:** Generate unique certificate IDs for eligible interns.
- **PDF Certificate Generation:** Create personalized certificates using a PDF template.
- **Certificate Verification:** Verify generated certificate records.
- **Error Reporting:** Save invalid records and validation errors in organized reports.
- **Logging:** Maintain application logs to track program execution.
- **Dry Run Mode:** Preview certificate generation without creating PDF files.
- **Command-Line Interface:** Support different input files, output directories, and certificate templates.
- **Automated Workflow:** Process intern records through a structured pipeline.

## Technologies Used

- Python
- pypdf
- ReportLab
- CSV
- JSON
- Logging
- argparse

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

### 1. Clone the repository

```bash
git clone https://github.com/hashimraza-1307/Internship-Certificate-Generator.git
```

### 2. Navigate to the project directory

```bash
cd Internship-Certificate-Generator
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

**Windows:**

```bash
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

## Usage

Before running the program, place your intern records inside the `input` folder and ensure that the certificate PDF template is available inside the `templates` folder.

### Run with CSV input

```bash
python main.py --input input/interns.csv
```

### Run with JSON input

```bash
python main.py --input input/interns.json
```

### Specify a custom output directory

```bash
python main.py --input input/interns.csv --output custom_output
```

### Specify a custom certificate template

```bash
python main.py --input input/interns.csv --template templates/certificate.pdf
```

### Run in Dry Run Mode

```bash
python main.py --input input/interns.csv --dry-run
```

Dry Run Mode allows users to preview the certificate generation process without actually generating PDF certificates or saving processed output files.

### View available command-line options

```bash
python main.py --help
```

**Note:** Input files are not included in the repository. Users must provide their own CSV or JSON files with the required fields.

## Output

The program generates the following outputs:

- **Certificates:** Personalized PDF internship completion certificates.
- **Processed Data:** Records of processed intern information.
- **Error Reports:** Details of invalid records and validation errors.
- **Application Logs:** Execution information and error tracking.

All generated output files are organized inside the specified output directory.

## Validation and Testing

The project has been tested with multiple edge cases, including:

- Empty CSV files.
- Missing required columns.
- Invalid email addresses.
- Duplicate intern IDs.
- Pending completion status.
- Invalid completion date formats.
- Duplicate email addresses.
- Missing input files.
- Invalid JSON files.
- Invalid or corrupted PDF templates.

These tests help ensure that the program handles incorrect input and file-related errors without unexpected crashes.

## Learning Objectives

This project demonstrates practical implementation of:

- Python functions and modular programming.
- File handling with CSV and JSON.
- Data validation and exception handling.
- PDF manipulation and generation.
- Dynamic data processing.
- Logging and automation.
- Command-line argument handling.
- Structured project organization.

## Future Improvements

- Graphical User Interface (GUI).
- QR-code-based certificate verification.
- Database integration.
- Email automation for certificate delivery.
- Excel file support.

## Author

**Muhammad Hashim Raza**

GitHub: [hashimraza-1307](https://github.com/hashimraza-1307)

Project Repository: [Internship Certificate Generator](https://github.com/hashimraza-1307/Internship-Certificate-Generator)

---

*Built as a Python automation project to simplify internship certificate generation.*