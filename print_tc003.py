import pandas as pd

try:
    df = pd.read_excel('TestcasesF.xlsx', sheet_name='Test Steps')
    tc003 = df[df['TestCaseID'] == 'TC003']
    with open('tc003_out.txt', 'w') as f:
        f.write(tc003.head(3).to_string())
except Exception as e:
    with open('tc003_out.txt', 'w') as f:
        f.write(f"Error: {e}")
