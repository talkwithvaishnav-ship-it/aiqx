import gspread
from google.oauth2.service_account import Credentials
import random
import os
import json

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

# GOOGLE CREDENTIALS
if "GOOGLE_CREDENTIALS" in os.environ:
    credentials = json.loads(os.environ["GOOGLE_CREDENTIALS"])

    creds = Credentials.from_service_account_info(
        credentials,
        scopes=SCOPES
    )
else:
    creds = Credentials.from_service_account_file(
        "google/credentials.json",
        scopes=SCOPES
    )

client = gspread.authorize(creds)

# GOOGLE SHEET
SHEET_ID = os.getenv(
    "GOOGLE_SHEET_ID",
    "16iCjst2Fib5w4e1SmfB_Lfm9nAx2Wz45w2q-NCfoh4Q"
)

print("Google Sheet ID:", SHEET_ID)

spreadsheet = client.open_by_key(SHEET_ID)

print("✅ Google Sheet connected successfully")
print("📄 Sheet:", spreadsheet.title)

sheet = spreadsheet.sheet1

# LICENSE KEY
def generate_license():
    while True:
        key = str(random.randint(10000000, 99999999))

        try:
            sheet.find(key)
        except gspread.exceptions.CellNotFound:
            return key


# ACTIVE CHECK
def is_active(trader_id):
    trader_id = str(trader_id).strip()

    if not trader_id:
        return False

    values = sheet.get_all_values()

    for row in values[1:]:
        if len(row) >= 3:
            license_key = str(row[0]).strip()
            status = str(row[2]).strip().lower()

            if license_key == trader_id and status == "active":
                return True

    return False


# SAVE LICENSE
def save_license(trader_id, country, deposit, plan):

    trader_id = str(trader_id).strip()
   plan = str(plan).strip().lower()

    print("====================================")
    print("📝 SAVING LICENSE")
    print("Trader ID:", trader_id)
    print("Country:", country)
    print("Deposit:", deposit)
    print("Plan:", plan)
    print("====================================")

    # Read column A
    column_a = sheet.col_values(1)

    # Header is row 1
next_row = None

# Find first empty row after header
for row_num in range(2, len(column_a) + 2):
    value = column_a[row_num - 1] if row_num - 1 < len(column_a) else ""

    if not str(value).strip():
        next_row = row_num
        break

if next_row is None:
    next_row = len(column_a) + 1

    print("📍 Writing to row:", next_row)

    # Exact A:E update
    sheet.update(
        f"A{next_row}:E{next_row}",
        [[
            trader_id,
            plan,
            "Active",
            "",
            ""
        ]],
        value_input_option="USER_ENTERED"
    )

    print("✅ DATA WRITTEN TO GOOGLE SHEET")

    # Read back and verify
    check = sheet.get(f"A{next_row}:E{next_row}")

    print("🔍 SHEET READ-BACK:")
    print(check)

    if check and check[0][0] == trader_id:
        print("✅ LICENSE VERIFIED IN GOOGLE SHEET")
    else:
        raise Exception(
            f"Google Sheet write verification failed for row {next_row}"
        )

    return trader_id
