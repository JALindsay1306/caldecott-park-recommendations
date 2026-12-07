class Ride:
    used_ids = set()
    def __init__(self, id, name, wait, min_age, status, category):
        if id in self.used_ids:
            raise ValueError("Duplicate ride ID found")
        self.used_ids.add(id)

        try:
            if int(wait) < 0:
                raise ValueError("Wait time cannot be negative")
        except (ValueError, TypeError):
            raise ValueError("Wait time must be a valid integer")
        
        try:
            if int(min_age) < 0:
                raise ValueError("Minimum age cannot be negative")
        except (ValueError, TypeError):
            raise ValueError("Minimum age must be a valid integer")
                
        if status != "Open" and status != "Closed":
            raise ValueError("Status must be either 'Open' or 'Closed'")
    
        if type(name) != str:
            raise ValueError("Ride name must be a string")
        self.id = id
        self.name = name
        self.wait = int(wait)
        self.min_age = int(min_age)
        self.status = status
        self.category = category
    def to_row(self):
        return {
            "id": self.id,
            "name": self.name,
            "wait": self.wait,
            "min_age": self.min_age,
            "status": self.status,
            "category": self.category
        }

def create_rides(df):
    rides = []
    valid_rides = []
    failed_rows = []

    for index, row in df.iterrows():
        try:
            ride = Ride(
            row["id"],
            row["name"],
            row["wait"],
            row["min_age"],
            row["status"],
            row["category"]
        )

            rides.append(ride)
        except ValueError as e:
            failed_row = row.to_dict()
            failed_row["fail_reason"] = str(e)
            failed_rows.append(failed_row)
    

    return rides, failed_rows