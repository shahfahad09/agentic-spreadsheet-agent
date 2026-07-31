import gc
import time
from pathlib import Path
from typing import Any

import pythoncom
import win32com.client

from tools.logger import logger


def import_csv_to_excel(
    csv_path: str = "data/employees.csv",
    excel_path: str = "outputs/employees.xlsx",
) -> dict[str, Any]:
    """
    Launch Microsoft Excel, open the CSV file, save it as XLSX,
    verify the generated workbook, and close Excel safely.
    """

    excel = None
    workbook = None
    com_initialized = False

    logger.info("Starting Microsoft Excel import workflow...")

    try:
        csv_file = Path(csv_path).resolve()
        excel_file = Path(excel_path).resolve()

        logger.info("CSV source file: %s", csv_file)
        logger.info("Excel output file: %s", excel_file)

        if not csv_file.exists():
            logger.error("CSV file was not found: %s", csv_file)
            raise FileNotFoundError(f"CSV file not found: {csv_file}")

        excel_file.parent.mkdir(parents=True, exist_ok=True)

        if excel_file.exists():
            logger.info("Deleting existing Excel workbook: %s", excel_file)
            excel_file.unlink()

        logger.info("Initializing COM automation...")
        pythoncom.CoInitialize()
        com_initialized = True

        print(f"[Excel] CSV file: {csv_file}")
        print("[Excel] Starting a new Excel instance...")
        logger.info("Starting a new Microsoft Excel instance...")

        excel = win32com.client.DispatchEx("Excel.Application")

        excel.Visible = True
        excel.DisplayAlerts = False
        excel.AskToUpdateLinks = False

        print("[Excel] Opening CSV...")
        logger.info("Opening CSV file in Microsoft Excel...")

        workbook = excel.Workbooks.Open(
            Filename=str(csv_file),
            Local=True,
        )

        print("[Excel] Saving XLSX workbook...")
        logger.info("Saving workbook in XLSX format...")

        workbook.SaveAs(
            Filename=str(excel_file),
            FileFormat=51,
        )

        workbook.Save()

        time.sleep(1)

        logger.info("Verifying generated Excel workbook...")

        if not excel_file.exists():
            raise RuntimeError(
                "Excel reported success, but the XLSX file was not created."
            )

        file_size = excel_file.stat().st_size

        if file_size == 0:
            raise RuntimeError("The generated Excel workbook is empty.")

        logger.info(
            "Excel workbook created and verified successfully. File size: %s bytes",
            file_size,
        )

        return {
            "success": True,
            "message": "CSV imported into Microsoft Excel successfully.",
            "csv_file": str(csv_file),
            "excel_file": str(excel_file),
            "verified": True,
            "file_size_bytes": file_size,
        }

    except Exception as error:
        logger.exception("Microsoft Excel import workflow failed.")

        return {
            "success": False,
            "message": f"Excel import failed: {type(error).__name__}: {error}",
            "csv_file": str(csv_file) if "csv_file" in locals() else None,
            "excel_file": None,
            "verified": False,
            "file_size_bytes": 0,
        }

    finally:
        if workbook is not None:
            try:
                logger.info("Closing Excel workbook...")
                workbook.Close(SaveChanges=False)
            except Exception:
                logger.exception("Failed to close the Excel workbook safely.")

        if excel is not None:
            try:
                logger.info("Closing Microsoft Excel application...")
                excel.Quit()
            except Exception:
                logger.exception("Failed to close Microsoft Excel safely.")

        workbook = None
        excel = None

        gc.collect()

        if com_initialized:
            try:
                pythoncom.CoUninitialize()
                logger.info("COM automation released successfully.")
            except Exception:
                logger.exception("Failed to release COM automation.")

        logger.info("Microsoft Excel import workflow finished.")


if __name__ == "__main__":
    result = import_csv_to_excel()

    print("\nExcel Result")
    print("-" * 40)

    for key, value in result.items():
        print(f"{key}: {value}")