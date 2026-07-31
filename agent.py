import json
from typing import Any

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

from tools.csv_tool import generate_employee_csv
from tools.excel_tool import import_csv_to_excel
from tools.google_sheets_tool import upload_csv_to_google_sheets


# Load environment variables from .env
load_dotenv()


def format_tool_result(result: dict[str, Any]) -> str:
    """
    Convert a Python dictionary into formatted JSON so that
    the LLM can clearly understand the tool result.
    """
    return json.dumps(
        result,
        indent=2,
        default=str,
    )


# ============================================================
# INDIVIDUAL TOOL 1: CSV GENERATION
# ============================================================

@tool
def create_employee_csv(total_records: int = 20) -> str:
    """
    Generate a CSV file containing realistic sample employee data.

    Use this tool when the user requests only CSV generation.

    Args:
        total_records: Number of employee records to generate.
                       It must be at least 20.
    """

    print("\n[Progress] Generating employee CSV...")

    result = generate_employee_csv(
        output_path="data/employees.csv",
        total_records=total_records,
    )

    if result.get("success"):
        print("[Success] Employee CSV generated.")
    else:
        print(f"[Failed] {result.get('message')}")

    return format_tool_result(result)


# ============================================================
# INDIVIDUAL TOOL 2: EXCEL IMPORT
# ============================================================

@tool
def import_employee_csv_into_excel() -> str:
    """
    Import an existing employee CSV into Microsoft Excel and save
    it as an XLSX workbook.

    Use this tool only when the employee CSV already exists or when
    the user specifically asks for only the Excel import operation.
    """

    print("\n[Progress] Opening Microsoft Excel...")
    print("[Progress] Importing employee CSV into Excel...")

    result = import_csv_to_excel(
        csv_path="data/employees.csv",
        excel_path="outputs/employees.xlsx",
    )

    if result.get("success"):
        print("[Success] Excel workbook saved.")
    else:
        print(f"[Failed] {result.get('message')}")

    return format_tool_result(result)


# ============================================================
# INDIVIDUAL TOOL 3: GOOGLE SHEETS IMPORT
# ============================================================

@tool
def import_employee_csv_into_google_sheets() -> str:
    """
    Import an existing employee CSV into a newly created Google Sheet.

    Use this tool only when the employee CSV already exists or when
    the user specifically asks for only the Google Sheets import.
    """

    print("\n[Progress] Connecting to Google Sheets...")
    print("[Progress] Uploading employee CSV...")

    result = upload_csv_to_google_sheets(
        csv_path="data/employees.csv",
        spreadsheet_title="Employee Data - Agentic AI",
        open_in_browser=True,
    )

    if result.get("success"):
        print("[Success] Google Sheets import completed.")
    else:
        print(f"[Failed] {result.get('message')}")

    return format_tool_result(result)


# ============================================================
# COMPLETE WORKFLOW TOOL
# ============================================================

@tool
def complete_employee_spreadsheet_workflow(
    total_records: int = 20,
) -> str:
    """
    Complete the full employee spreadsheet workflow in strict sequence.

    The workflow performs these steps:

    1. Generate an employee CSV.
    2. Import the CSV into Microsoft Excel.
    3. Save the Excel workbook as an XLSX file.
    4. Import the same CSV into Google Sheets.
    5. Verify and report the result of every operation.

    Use this tool when the user requests the complete employee CSV,
    Excel, and Google Sheets workflow.

    Args:
        total_records: Number of realistic employee records to generate.
                       It must be at least 20.
    """

    print("\n" + "=" * 60)
    print("STARTING COMPLETE SPREADSHEET WORKFLOW")
    print("=" * 60)

    final_result: dict[str, Any] = {
        "overall_success": False,
        "csv_generation": None,
        "excel_import": None,
        "google_sheets_import": None,
    }

    # --------------------------------------------------------
    # STEP 1: GENERATE CSV
    # --------------------------------------------------------

    print("\n[Step 1/3] Generating employee CSV...")

    csv_result = generate_employee_csv(
        output_path="data/employees.csv",
        total_records=total_records,
    )

    final_result["csv_generation"] = csv_result

    if not csv_result.get("success"):
        print(f"[Failed] {csv_result.get('message')}")

        final_result["message"] = (
            "Workflow stopped because CSV generation failed."
        )

        return format_tool_result(final_result)

    print("[Success] Employee CSV generated.")

    # --------------------------------------------------------
    # STEP 2: IMPORT INTO EXCEL
    # --------------------------------------------------------

    print("\n[Step 2/3] Importing CSV into Microsoft Excel...")

    excel_result = import_csv_to_excel(
        csv_path="data/employees.csv",
        excel_path="outputs/employees.xlsx",
    )

    final_result["excel_import"] = excel_result

    if excel_result.get("success"):
        print("[Success] Excel workbook saved.")
    else:
        print(f"[Failed] {excel_result.get('message')}")

    # --------------------------------------------------------
    # STEP 3: IMPORT INTO GOOGLE SHEETS
    # --------------------------------------------------------

    print("\n[Step 3/3] Importing CSV into Google Sheets...")

    sheets_result = upload_csv_to_google_sheets(
        csv_path="data/employees.csv",
        spreadsheet_title="Employee Data - Agentic AI",
        open_in_browser=True,
    )

    final_result["google_sheets_import"] = sheets_result

    if sheets_result.get("success"):
        print("[Success] Google Sheets import completed.")
    else:
        print(f"[Failed] {sheets_result.get('message')}")

    # --------------------------------------------------------
    # FINAL VERIFICATION
    # --------------------------------------------------------

    csv_success = bool(csv_result.get("success"))
    excel_success = bool(excel_result.get("success"))
    sheets_success = bool(sheets_result.get("success"))

    final_result["overall_success"] = (
        csv_success
        and excel_success
        and sheets_success
    )

    final_result["summary"] = {
        "csv": "success" if csv_success else "failed",
        "excel": "success" if excel_success else "failed",
        "google_sheets": "success" if sheets_success else "failed",
    }

    if final_result["overall_success"]:
        final_result["message"] = (
            "The complete employee spreadsheet workflow "
            "finished successfully."
        )
    else:
        final_result["message"] = (
            "The workflow completed, but one or more steps failed."
        )

    print("\n" + "=" * 60)
    print("WORKFLOW COMPLETED")
    print("=" * 60)

    return format_tool_result(final_result)


# ============================================================
# AVAILABLE AGENT TOOLS
# ============================================================

TOOLS = [
    complete_employee_spreadsheet_workflow,
    create_employee_csv,
    import_employee_csv_into_excel,
    import_employee_csv_into_google_sheets,
]


# ============================================================
# AGENT SYSTEM PROMPT
# ============================================================

SYSTEM_PROMPT = """
You are an autonomous spreadsheet automation agent.

Your responsibility is to understand natural-language spreadsheet requests,
select the appropriate tools, execute them, inspect their results, and provide
a truthful final report.

Tool selection rules:

1. If the user asks to generate employee data and import it into both
   Microsoft Excel and Google Sheets, call
   complete_employee_spreadsheet_workflow exactly once.

2. If the user asks only to generate an employee CSV, call
   create_employee_csv.

3. If the user asks only to import an existing employee CSV into Excel,
   call import_employee_csv_into_excel.

4. If the user asks only to import an existing employee CSV into Google
   Sheets, call import_employee_csv_into_google_sheets.

Important execution rules:

- Never execute dependent import tools in parallel.
- Never call the complete workflow tool more than once for the same request.
- Never retry a successful tool.
- Never claim that an operation succeeded unless its tool result says
  success is true.
- Do not ask the user to manually create, import, open, or save files.
- Employee data must contain at least 20 records.
- If the user requests fewer than 20 records, generate 20 records.
- Clearly report success or failure for CSV generation, Excel import,
  and Google Sheets import.
- Include the CSV path, Excel workbook path, and Google Sheet URL when
  they are available.
- If one step fails, report its exact error instead of hiding it.
- Keep the final answer structured and concise.
"""


# ============================================================
# BUILD AGENT
# ============================================================

def build_agent():
    """
    Build and return the Gemini tool-calling spreadsheet agent.
    """

    model = ChatGoogleGenerativeAI(
        model="gemini-flash-latest",
        temperature=0,
    )

    agent = create_agent(
        model=model,
        tools=TOOLS,
        system_prompt=SYSTEM_PROMPT,
    )

    return agent