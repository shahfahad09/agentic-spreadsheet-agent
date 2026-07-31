from pathlib import Path

import pandas as pd
from faker import Faker

from tools.logger import logger


fake = Faker("en_IN")


def generate_employee_csv(
    output_path: str = "data/employees.csv",
    total_records: int = 20,
) -> dict:
    """
    Generate realistic sample employee data and save it as a CSV file.
    """

    logger.info("Starting employee CSV generation...")

    try:
        if total_records < 20:
            logger.warning(
                f"Requested {total_records} records. Minimum allowed is 20."
            )
            raise ValueError("At least 20 employee records are required.")

        departments = [
            "Engineering",
            "Human Resources",
            "Sales",
            "Marketing",
            "Finance",
            "Operations",
            "Customer Support",
            "Product",
        ]

        employees = []

        for index in range(1, total_records + 1):
            employees.append(
                {
                    "Employee ID": f"EMP{index:03d}",
                    "Name": fake.name(),
                    "Department": fake.random_element(departments),
                    "Email": fake.unique.company_email(),
                    "Phone": fake.phone_number(),
                    "Salary": fake.random_int(
                        min=30000,
                        max=120000,
                        step=1000,
                    ),
                    "Joining Date": fake.date_between(
                        start_date="-5y",
                        end_date="today",
                    ).isoformat(),
                    "City": fake.city(),
                }
            )

        dataframe = pd.DataFrame(employees)

        file_path = Path(output_path)
        file_path.parent.mkdir(parents=True, exist_ok=True)

        logger.info(f"Saving CSV to: {file_path.resolve()}")

        dataframe.to_csv(file_path, index=False)

        logger.info(
            f"Employee CSV generated successfully with {len(dataframe)} records."
        )

        return {
            "success": True,
            "message": "Employee CSV generated successfully.",
            "file_path": str(file_path.resolve()),
            "rows_created": len(dataframe),
            "columns": list(dataframe.columns),
        }

    except Exception as error:
        logger.exception("Employee CSV generation failed.")

        return {
            "success": False,
            "message": f"CSV generation failed: {error}",
            "file_path": None,
            "rows_created": 0,
        }


if __name__ == "__main__":
    result = generate_employee_csv()
    print(result)