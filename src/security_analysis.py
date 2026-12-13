import pandas as pd
from database import read_login_events
from matplotlib import pyplot as plt

def analyse_login_events(account: str, threshold: int = 5):
    events = read_login_events(account)
    events['time'] = pd.to_datetime(events['time'], utc=True)
    failures = events[events['outcome'] == 'failure'].copy()
    failures["window"] = failures['time'].dt.floor('15min')
    failure_counts = failures.groupby(['account', 'window']).size().reset_index(name='failure_count')
    alerts = failure_counts[failure_counts['failure_count'] > threshold]
    print(f"Alert threshold: {threshold}")
    if alerts.empty:
        print("No suspicious login activities detected.")
    else:
        print(alerts.to_string(index=False))
    plt.bar(failure_counts["account"],failure_counts["failure_count"])
    plt.axhline(y=threshold, color='r', linestyle='--', label='Alert Threshold')
    plt.title("Failed Login Attempts by Account")
    plt.xlabel("Account")
    plt.ylabel("Number of Failed Attempts")
    plt.legend()
    plt.tight_layout()
    plt.show()
