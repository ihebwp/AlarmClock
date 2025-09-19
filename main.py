import tkinter as tk
from tkinter import ttk, messagebox
import datetime
import time
import threading
import pygame
import sqlite3

# Initialize pygame for sound
pygame.mixer.init()
ALARM_FILE = "alarm.mp3"

# Connect to SQLite database (create if not exists)
conn = sqlite3.connect("alarms.db")
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS alarms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    time TEXT
)
""")
conn.commit()

current_alarm = None  # currently active alarm time

# ---------------- Alarm Functions ----------------
def play_alarm():
    pygame.mixer.music.load(ALARM_FILE)
    pygame.mixer.music.play(-1)  # loop until stopped
    status_label.config(text="⏰ Wake up! Alarm ringing!")

def stop_alarm():
    pygame.mixer.music.stop()
    status_label.config(text="Alarm stopped")

def snooze_alarm():
    global current_alarm
    if current_alarm:
        alarm_dt = datetime.datetime.strptime(current_alarm, "%H:%M:%S")
        new_alarm_dt = alarm_dt + datetime.timedelta(minutes=5)
        new_alarm = new_alarm_dt.strftime("%H:%M:%S")
        save_alarm(new_alarm)
        status_label.config(text=f"Snoozed to {new_alarm}")
        stop_alarm()

def alarm_thread(alarm_time):
    global current_alarm
    current_alarm = alarm_time
    while True:
        now = datetime.datetime.now().strftime("%H:%M:%S")
        if now == alarm_time:
            play_alarm()
            break
        time.sleep(1)

def set_alarm():
    h = hour_var.get()
    m = minute_var.get()
    s = second_var.get()
    alarm_time = f"{h:02}:{m:02}:{s:02}"
    save_alarm(alarm_time)
    status_label.config(text=f"Alarm set for {alarm_time}")
    threading.Thread(target=alarm_thread, args=(alarm_time,), daemon=True).start()

def save_alarm(alarm_time):
    cursor.execute("INSERT INTO alarms (time) VALUES (?)", (alarm_time,))
    conn.commit()
    load_alarms()

def load_alarms():
    alarm_listbox.delete(0, tk.END)
    cursor.execute("SELECT time FROM alarms")
    for row in cursor.fetchall():
        alarm_listbox.insert(tk.END, row[0])

# ---------------- GUI ----------------
root = tk.Tk()
root.title("Alarm Clock")
root.geometry("400x400")

# Current time label
current_time_label = tk.Label(root, text="", font=("Arial", 24))
current_time_label.pack(pady=10)

def update_clock():
    now = datetime.datetime.now().strftime("%H:%M:%S")
    current_time_label.config(text=now)
    root.after(1000, update_clock)

# Dropdowns for hour/minute/second
frame = tk.Frame(root)
frame.pack(pady=10)

hour_var = tk.IntVar(value=0)
minute_var = tk.IntVar(value=0)
second_var = tk.IntVar(value=0)

ttk.Combobox(frame, textvariable=hour_var, values=list(range(24)), width=5).grid(row=0, column=0)
ttk.Combobox(frame, textvariable=minute_var, values=list(range(60)), width=5).grid(row=0, column=1)
ttk.Combobox(frame, textvariable=second_var, values=list(range(60)), width=5).grid(row=0, column=2)

# Buttons
tk.Button(root, text="Set Alarm", command=set_alarm).pack(pady=5)
tk.Button(root, text="Stop Alarm", command=stop_alarm).pack(pady=5)
tk.Button(root, text="Snooze +5 min", command=snooze_alarm).pack(pady=5)

# Status label
status_label = tk.Label(root, text="", fg="blue")
status_label.pack(pady=5)

# Saved alarms list
tk.Label(root, text="Saved Alarms:").pack()
alarm_listbox = tk.Listbox(root, height=5)
alarm_listbox.pack(fill=tk.X, padx=20)

# Load existing alarms from DB
load_alarms()

# Start live clock
update_clock()

# Run app
root.mainloop()

# Close DB on exit
conn.close()
