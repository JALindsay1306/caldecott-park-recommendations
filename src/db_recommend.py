from class_creator import create_rides
from access_control import has_permission
from database import read_rides, log_login_event, create_ride, update_ride
from security_analysis import analyse_login_events
import questionary

def recommend_rides(account):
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
    suggested_rides = read_rides(account=account, age=visitor_age, category=preferred_category, max_wait=max_wait_time)
    if suggested_rides.empty:
        print("No rides match your criteria.")
        return
    else:
        suggested_rides = suggested_rides[suggested_rides['status'] == 'Open']
        if suggested_rides.empty:
            print("No rides match your criteria.")
            return
        else:
            suggested_rides = suggested_rides.sort_values(by='wait')
            print("Suggested Rides:")
            print(suggested_rides[['name', 'wait', 'min_age', 'status', 'category']])

def new_ride(account):
    if not has_permission(account, "create_ride"):
        raise PermissionError("User does not have permission to create rides")

    raw_id = input("Enter the ride ID: ").strip()
    try:
        ride_id = int(raw_id)
        if ride_id < 0:
            raise ValueError
    except ValueError:
        print("Please enter a valid, non-negative integer for ride ID.")
        return

    existing_rides = read_rides(account=account)
    if not existing_rides.empty and ride_id in existing_rides["id"].tolist():
        print(f"Ride ID {ride_id} already exists. Please choose a unique ride ID.")
        return
    existing_rides = read_rides(account=account)
    if ride_id in existing_rides['id'].astype(str).values:
        print(f"Ride ID {ride_id} already exists. Please choose a unique ride ID.")
        return
    name = input("Enter the ride name: ")
    wait = input("Enter the wait time (in minutes): ")
    min_age = input("Enter the minimum age requirement: ")
    status = questionary.select(
        "Select the ride status:",
        choices=["Open", "Closed"]
    ).ask()
    category = questionary.select(
        "Select the ride category:",
        choices=["Thrill", "Water", "Family"]
    ).ask()

    try:
        ride_id = int(ride_id)
        wait = int(wait)
        min_age = int(min_age)

        if ride_id < 0 or wait < 0 or min_age < 0:
            raise ValueError("Ride ID, wait time, and minimum age must be non-negative integers.")

    except ValueError:
        print("Please enter valid, non-negative integers for ride ID, wait time, and minimum age.")
        return

    create_ride(account=account, ride_id=ride_id, name=name, wait=wait, min_age=min_age, status=status, category=category)
    print(f"Ride '{name}' created successfully.")

def edit_ride(account):
    if not has_permission(account, "update_ride"):
        raise PermissionError("User does not have permission to update rides")

    wait = input("Enter the new wait time (in minutes) or leave blank to keep current: ")
    status = questionary.select(
        "Select the new ride status or leave blank to keep current:",
        choices=["Open", "Closed", "Keep Current"]
    ).ask()

    try:
        if wait:
            wait = int(wait)
            if wait < 0:
                raise ValueError("Wait time must be a non-negative integer.")
        else:
            wait = None

        if status == "Keep Current":
            status = None

    except ValueError:
        print("Please enter valid, non-negative integers for ride ID and wait time.")
        return

    update_ride(account=account, wait=wait, status=status)
    print(f"Ride updated successfully.")

def average_wait_time_by_category(account):
    rides = read_rides(account = account)
    if rides.empty:
        print("No rides available.")
        return
    avg_wait_times = rides.groupby('category')['wait'].mean().round(2).reset_index()
    print("Average Wait Time by Category:")
    print(avg_wait_times)


if __name__ == "__main__":
    account = input("Please enter your account ID: ").strip()

    choices = [
        "Recommend Rides",
        "Average Wait Time by Category",
        "Create Ride" if has_permission(account, "create_ride") else None,
        "Update Ride" if has_permission(account, "update_ride") else None,
        "Login Events Analysis" if has_permission(account, "view_security_reports") else None
    ]
    choices = [c for c in choices if c is not None]

    action = questionary.select(
        "What would you like to do?",
        choices=choices,
    ).ask()

    if action == "Recommend Rides":
        recommend_rides(account)
    elif action == "Average Wait Time by Category":
        average_wait_time_by_category(account)
    elif action == "Create Ride":
        new_ride(account)
    elif action == "Update Ride":
        edit_ride(account)
    elif action == "Login Events Analysis":
        analyse_login_events(account)
    else:
        print("Selection cancelled.")