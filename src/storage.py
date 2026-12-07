import pandas as pd

def read_csv_file(file_path):
    try:
        return pd.read_csv(file_path)
    except FileNotFoundError:
        print(f"Error: {file_path} not found.")
    except pd.errors.EmptyDataError:
        print("Error: CSV file is empty.")
    except pd.errors.ParserError:
        print("Error: Invalid CSV format.")

    return None

def write_csv_file(file_path, data):
    df = pd.DataFrame(data)
    df.to_csv(file_path, index=False)