import json
import pandas as pd

# 1. Load the JSON data
# Make sure to save your provided JSON text into a file named 'data.json'
with open('sih_2026_all_problem_statements.json', 'r', encoding='utf-8') as file:
    data = json.load(file)

# 2. Extract the relevant data
# The useful tabular information is stored inside the "row_cells" key of each dictionary
rows = [item['row_cells'] for item in data if 'row_cells' in item]

# 3. Define the column headers based on the structure of your data
headers = [
    "Serial Number", 
    "Ministry/Organization", 
    "Raw Combined Text", 
    "Problem Statement ID", 
    "Title", 
    "Description", 
    "Organization", 
    "Department", 
    "Category", 
    "Theme", 
    "Youtube Link", 
    "Dataset Link", 
    "Contact Info", 
    "Category (Duplicate)", 
    "SIH ID", 
    "Submission Count", 
    "Theme (Duplicate)", 
    "Deadline Date"
]

# 4. Create a pandas DataFrame
df = pd.DataFrame(rows, columns=headers)

# 5. Export to CSV
csv_filename = 'problem_statements.csv'
df.to_csv(csv_filename, index=False, encoding='utf-8')
print(f"Successfully saved to {csv_filename}")

# 6. Export to Excel
excel_filename = 'problem_statements.xlsx'
df.to_excel(excel_filename, index=False)
print(f"Successfully saved to {excel_filename}")