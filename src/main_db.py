from asyncio import log
from access_control import has_permission
from storage import read_csv_file, write_csv_file
from class_creator import create_rides
from database import create_database, save_rides, log_login_event

def main_db():
    df = read_csv_file("../data/rides.csv")
    login_events_df = read_csv_file("../data/login_events.csv")

    if df is None:
        return

    rides, failed_rows = create_rides(df)
    valid_rides = [ride.to_row() for ride in rides]
    write_csv_file("../data/valid_rides.csv", valid_rides)
    write_csv_file("../data/failed_rides.csv", failed_rows)

    create_database()
    save_rides(rides)

    if login_events_df is not None:
        for _, row in login_events_df.iterrows():
            account = row['account']
            time = row['time']
            outcome = row.get('outcome', 'success')  # Default to 'success' if not provided
            log_login_event(account=account, occured_at=time, outcome=outcome)

if __name__ == "__main__":
    main_db()