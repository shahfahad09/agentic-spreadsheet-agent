import csv
import webbrowser
from pathlib import Path
from typing import Any

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from tools.logger import logger


# Permission to create and edit Google Sheets.
SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]


def get_google_credentials(
    credentials_path: str = "credentials.json",
    token_path: str = "token.json",
) -> Credentials:
    """
    Authenticate the user using Google OAuth.

    On the first execution, a browser window opens for login.
    After successful login, token.json is saved for future executions.
    """

    credentials_file = Path(credentials_path).resolve()
    token_file = Path(token_path).resolve()

    logger.info("Checking Google OAuth credentials...")

    if not credentials_file.exists():
        logger.error(
            "Google credentials file was not found: %s",
            credentials_file,
        )
        raise FileNotFoundError(
            f"Google credentials file was not found: {credentials_file}"
        )

    credentials = None

    if token_file.exists():
        logger.info("Loading existing Google OAuth token: %s", token_file)

        credentials = Credentials.from_authorized_user_file(
            str(token_file),
            SCOPES,
        )

    if not credentials or not credentials.valid:
        if credentials and credentials.expired and credentials.refresh_token:
            logger.info("Refreshing expired Google OAuth token...")
            credentials.refresh(Request())
        else:
            logger.info("Starting Google OAuth browser authentication...")

            flow = InstalledAppFlow.from_client_secrets_file(
                str(credentials_file),
                SCOPES,
            )

            credentials = flow.run_local_server(port=0)

        token_file.write_text(
            credentials.to_json(),
            encoding="utf-8",
        )

        logger.info("Google OAuth token saved successfully: %s", token_file)

    logger.info("Google authentication completed successfully.")

    return credentials


def read_csv_data(csv_path: str) -> list[list[str]]:
    """
    Read all rows from a CSV file.
    """

    csv_file = Path(csv_path).resolve()

    logger.info("Reading CSV file for Google Sheets upload: %s", csv_file)

    if not csv_file.exists():
        logger.error("CSV file was not found: %s", csv_file)
        raise FileNotFoundError(f"CSV file was not found: {csv_file}")

    with csv_file.open(
        mode="r",
        encoding="utf-8-sig",
        newline="",
    ) as file:
        reader = csv.reader(file)
        rows = list(reader)

    if not rows:
        logger.error("CSV file is empty: %s", csv_file)
        raise ValueError("The CSV file is empty.")

    logger.info(
        "CSV file loaded successfully with %s rows and %s columns.",
        len(rows),
        len(rows[0]),
    )

    return rows


def upload_csv_to_google_sheets(
    csv_path: str = "data/employees.csv",
    spreadsheet_title: str = "Employee Data - Agentic AI",
    open_in_browser: bool = True,
) -> dict[str, Any]:
    """
    Create a Google Spreadsheet, upload CSV data, verify the upload,
    and optionally open the spreadsheet in a browser.
    """

    service = None
    spreadsheet_id = None
    spreadsheet_url = None

    logger.info("Starting Google Sheets import workflow...")

    try:
        print("[Google Sheets] Authenticating...")
        logger.info("Authenticating with Google Sheets API...")

        credentials = get_google_credentials()

        logger.info("Building Google Sheets API service...")

        service = build(
            "sheets",
            "v4",
            credentials=credentials,
            cache_discovery=False,
        )

        print("[Google Sheets] Reading CSV data...")
        rows = read_csv_data(csv_path)

        print("[Google Sheets] Creating spreadsheet...")
        logger.info(
            "Creating Google Spreadsheet with title: %s",
            spreadsheet_title,
        )

        spreadsheet_body = {
            "properties": {
                "title": spreadsheet_title,
            },
            "sheets": [
                {
                    "properties": {
                        "title": "Employees",
                    }
                }
            ],
        }

        spreadsheet = (
            service.spreadsheets()
            .create(
                body=spreadsheet_body,
                fields="spreadsheetId,spreadsheetUrl",
            )
            .execute()
        )

        spreadsheet_id = spreadsheet["spreadsheetId"]
        spreadsheet_url = spreadsheet["spreadsheetUrl"]

        logger.info(
            "Google Spreadsheet created successfully. Spreadsheet ID: %s",
            spreadsheet_id,
        )

        print("[Google Sheets] Uploading employee data...")
        logger.info(
            "Uploading %s rows to Google Sheets...",
            len(rows),
        )

        update_response = (
            service.spreadsheets()
            .values()
            .update(
                spreadsheetId=spreadsheet_id,
                range="Employees!A1",
                valueInputOption="USER_ENTERED",
                body={
                    "majorDimension": "ROWS",
                    "values": rows,
                },
            )
            .execute()
        )

        updated_rows = update_response.get("updatedRows", 0)
        updated_columns = update_response.get("updatedColumns", 0)
        updated_cells = update_response.get("updatedCells", 0)

        logger.info(
            "Google Sheets upload completed. Rows: %s, Columns: %s, Cells: %s",
            updated_rows,
            updated_columns,
            updated_cells,
        )

        print("[Google Sheets] Verifying uploaded data...")
        logger.info("Verifying uploaded Google Sheets data...")

        verification_response = (
            service.spreadsheets()
            .values()
            .get(
                spreadsheetId=spreadsheet_id,
                range="Employees!A1:Z1000",
            )
            .execute()
        )

        uploaded_values = verification_response.get("values", [])

        expected_row_count = len(rows)
        actual_row_count = len(uploaded_values)

        header_matches = bool(uploaded_values) and uploaded_values[0] == rows[0]

        verified = (
            actual_row_count == expected_row_count
            and header_matches
        )

        if not verified:
            logger.warning(
                "Google Sheets verification failed. Expected rows: %s, "
                "actual rows: %s, header matches: %s",
                expected_row_count,
                actual_row_count,
                header_matches,
            )
        else:
            logger.info(
                "Google Sheets data verified successfully. Total rows: %s",
                actual_row_count,
            )

        if open_in_browser:
            logger.info("Opening Google Spreadsheet in the default browser...")
            webbrowser.open(spreadsheet_url)

        return {
            "success": verified,
            "message": (
                "CSV imported into Google Sheets successfully."
                if verified
                else "Data uploaded, but verification failed."
            ),
            "spreadsheet_id": spreadsheet_id,
            "spreadsheet_url": spreadsheet_url,
            "expected_rows": expected_row_count,
            "actual_rows": actual_row_count,
            "updated_rows": updated_rows,
            "updated_columns": updated_columns,
            "updated_cells": updated_cells,
            "verified": verified,
        }

    except Exception as error:
        logger.exception("Google Sheets import workflow failed.")

        return {
            "success": False,
            "message": (
                f"Google Sheets import failed: "
                f"{type(error).__name__}: {error}"
            ),
            "spreadsheet_id": spreadsheet_id,
            "spreadsheet_url": spreadsheet_url,
            "expected_rows": 0,
            "actual_rows": 0,
            "updated_rows": 0,
            "updated_columns": 0,
            "updated_cells": 0,
            "verified": False,
        }

    finally:
        logger.info("Google Sheets import workflow finished.")


if __name__ == "__main__":
    result = upload_csv_to_google_sheets()

    print("\nGoogle Sheets Result")
    print("-" * 40)

    for key, value in result.items():
        print(f"{key}: {value}")