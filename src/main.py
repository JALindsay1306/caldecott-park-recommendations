from storage import read_csv_file, write_csv_file
from class_creator import create_rides
import questionary

def main():
    df = read_csv_file("../data/rides.csv")

    if df is None:
        return

    rides, failed_rows = create_rides(df)
    valid_rides = [ride.to_row() for ride in rides]
    write_csv_file("../data/valid_rides.csv", valid_rides)
    write_csv_file("../data/failed_rides.csv", failed_rows)

    print(f"Successful records: {len(rides)}")
    print(f"Failed records: {len(failed_rows)}")

    visitor_age = input("What is your age? ")
    try:
        visitor_age = int(visitor_age)

        if visitor_age < 0:
            raise ValueError("Age cannot be negative.")

    except ValueError:
        print("Please enter a valid, non-negative integer.")
        return
    preferred_category = questionary.select(
        "What type of ride do you prefer?",
        choices=["Thrill", "Water", "Family"]
    ).ask()
    max_wait_time = input("What is the maximum wait time you are willing to tolerate (in minutes)? ")
    try:
        max_wait_time = int(max_wait_time)

        if max_wait_time < 0:
            raise ValueError("Maximum wait time cannot be negative.")
    except ValueError:
        print("Please enter a valid, non-negative integer for maximum wait time.")
        return
    suggested_rides = []

    for ride in rides: 
        if (ride.min_age <= int(visitor_age) and
            ride.category == preferred_category and
            ride.wait <= int(max_wait_time) and
            ride.status == "Open"):
            suggested_rides.append(ride)    

    suggested_rides.sort(key=lambda ride: ride.wait)
    closed_rides = [ride for ride in suggested_rides if ride.status == "Closed"]
    for ride in suggested_rides:
        if ride in closed_rides:
            suggested_rides.remove(ride)
    if not suggested_rides:
        print("No rides match your criteria.")
        return
    else:
        suggested_rides_to_row = [ride.to_row() for ride in suggested_rides]
        write_csv_file("../data/suggested_rides.csv", suggested_rides_to_row)
        print(f"Suggested rides for you are: {', '.join(ride.name for ride in suggested_rides)}")
        if closed_rides:
            write_csv_file("../data/closed_rides.csv", [ride.to_row() for ride in closed_rides])        
            print(f"Closed rides that match your criteria are: {', '.join(ride.name for ride in closed_rides)}")
        else:
            print("No closed rides match your criteria.")
            return
if __name__ == "__main__":
    main()