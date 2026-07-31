# 🤖 Agentic Spreadsheet Automation Agent

An autonomous AI Agent that understands natural language instructions and dynamically selects the appropriate tools to automate spreadsheet workflows.

The agent can generate employee data, import it into Microsoft Excel, upload it to Google Sheets, and return a structured execution report—all from a single natural language command.

---

# 🚀 Features

- Natural Language Command Processing
- AI Tool Selection
- Employee CSV Generation
- Microsoft Excel Automation
- Excel Workbook (.xlsx) Creation
- Google Sheets Integration
- Automatic Data Verification
- Structured Execution Report
- Error Handling
- Modular Tool Architecture

---

# 📸 Demo

Example Prompt

```
Create a sample employee CSV with 20 realistic records and import it into Microsoft Excel and Google Sheets.
```

Example Workflow

```
User Prompt
        │
        ▼
AI Agent (Gemini)
        │
        ▼
Tool Selection
        │
 ┌───────────────┬────────────────┬────────────────────┐
 │               │                │
 ▼               ▼                ▼
CSV Tool     Excel Tool    Google Sheets Tool
 │               │                │
 └───────────────┴────────────────┘
                │
                ▼
         Final Execution Report
```

---

# 📂 Project Structure

```
agentic-spreadsheet-agent/
│
├── agent.py
├── main.py
├── requirements.txt
├── README.md
├── .env
├── credentials.json
├── token.json
│
├── data/
│   └── employees.csv
│
├── outputs/
│   └── employees.xlsx
│
├── tools/
│   ├── __init__.py
│   ├── csv_tool.py
│   ├── excel_tool.py
│   └── google_sheets_tool.py
│
├── logs/
│
└── tests/
```

---

# ⚙️ Technologies Used

- Python 3.12
- Gemini API
- LangChain
- Pandas
- Faker
- pywin32
- Google Sheets API
- OpenPyXL
- Python Dotenv

---

# 🛠️ Installation

Clone the repository

```bash
git clone https://github.com/yourusername/agentic-spreadsheet-agent.git
```

Move into project

```bash
cd agentic-spreadsheet-agent
```

Create Virtual Environment

```bash
python -m venv venv
```

Activate

Windows

```bash
venv\Scripts\activate
```

Linux / macOS

```bash
source venv/bin/activate
```

Install Dependencies

```bash
pip install -r requirements.txt
```

---

# 🔑 Environment Variables

Create a `.env` file inside the project root.

```
GOOGLE_API_KEY=YOUR_GEMINI_API_KEY
```

---

# Google Credentials

Download your OAuth Desktop Credentials from Google Cloud Console.

Place

```
credentials.json
```

inside the project root.

The first execution automatically creates

```
token.json
```

---

# ▶️ Run the Agent

```bash
python main.py
```

---

# Example Prompts

### Complete Workflow

```
Create a sample employee CSV and import it into Microsoft Excel and Google Sheets.
```

### Generate 50 Employees

```
Generate 50 employee records and import them into Excel and Google Sheets.
```

### Only CSV

```
Generate an employee CSV.
```

### Only Excel

```
Import the existing employee CSV into Microsoft Excel.
```

### Only Google Sheets

```
Upload the employee CSV into Google Sheets.
```

---

# Workflow

```
Receive Prompt
      │
      ▼
LLM understands request
      │
      ▼
Select Tool
      │
      ▼
Generate CSV
      │
      ▼
Import into Excel
      │
      ▼
Upload to Google Sheets
      │
      ▼
Verify Results
      │
      ▼
Return Final Report
```

---

# Sample Output

```
CSV Generation ............ Success

Excel Import .............. Success

Google Sheets Import ...... Success

Verification .............. Success
```

---

# Assignment Requirements Covered

| Requirement | Status |
|-------------|--------|
| Natural Language Input | ✅ |
| AI Tool Selection | ✅ |
| CSV Generation | ✅ |
| Microsoft Excel Automation | ✅ |
| Google Sheets API | ✅ |
| Error Handling | ✅ |
| Structured Report | ✅ |
| Dynamic Tool Calling | ✅ |

---

# Future Improvements

- Conversation Memory
- Retry Mechanism
- Docker Support
- MCP Integration
- FastAPI API
- REST Endpoints
- Logging Dashboard
- Unit Tests
- Multi-format Export (CSV/XLSX/ODS)

---

# Author

**Md Shahfahad Khan**

Machine Learning Engineer | AI/ML Developer

GitHub:
https://github.com/shahfahad09

LinkedIn:
https://www.linkedin.com/in/md-shahfahad-khan/

Portfolio:
https://shahfahadkhan.netlify.app/