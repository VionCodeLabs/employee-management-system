# Employee Management System

A Windows desktop HR management application built with **Python, PySide6, and SQLite**. Developed as a hands-on software engineering project under **VionCodeLabs**.

## Overview

The application brings employee records and day-to-day HR operations into a single desktop interface. It follows a layered architecture to keep database access, business rules, reports, and presentation separate.

## Features

- Employee and department management
- Attendance recording and history
- Employee movement requests, approvals, and returns
- Salary records, history, and effective-date tracking (no payment processing)
- HR and salary reports with filtering, Excel export, and printing
- Dashboard statistics and charts
- Local login, account management, and role-based permissions
- Company settings, appearance themes, and database backup/restore

## Roles

| Role | Intended access |
| --- | --- |
| ADMIN | Full application management |
| HR_MANAGER | HR operations and HR reports |
| ACCOUNTANT | Salary management and salary reports; read-only HR data |
| VIEWER | Read-only HR information and permitted reports |

## Tech stack

- Python
- PySide6 (Qt desktop GUI)
- SQLite
- openpyxl (Excel exports)
- PyInstaller (local Windows executable build)

## Project structure

```text
database/       Database connection and schema
models/         Data models
repositories/   SQL and persistence operations
services/       Business logic, authentication, and permissions
reports/        Report queries and aggregation
gui/            Desktop interface and charts
main.py         Application entry point
```

## Running locally (development)

Use a Python environment with the project's dependencies installed, including `PySide6` and `openpyxl`. From the project root:

```powershell
python main.py
```

The current development entry point uses `employee_demo.db`. **Do not use demo data as real employee records.** The database file is intentionally excluded from version control. First-run setup and the required schema should be checked before using a fresh local database.

## Screenshots
## Application Screenshots

### Dashboard
![Employee Management Dashboard](screenshots/dashboard.png)

### Employees Management
![Employees Management](screenshots/employees.png)

### Reports Management
![Reports Management](screenshots/reports.png)

### System Settings
![System Settings](screenshots/settings.png)


## Development status

A functional local Windows desktop build has been tested by the developer. This repository is a portfolio and learning project, **not a certified production-ready HR system**. Automated regression and security testing remain areas for further work.

## Data and privacy

SQLite databases, local secrets, backups, virtual environments, and build outputs are excluded from Git. Do not commit credentials or private employee information.

## Maintainer

**VionCodeLabs**
