import tkinter as tk
import random
import time

# Create main window
root = tk.Tk()
root.title("Smart Traffic Signal Simulation")
root.geometry("400x400")

# Directions
directions = ["North", "East", "South", "West"]

# Labels for vehicle count
vehicle_labels = {}
for i, dir in enumerate(directions):
    lbl = tk.Label(root, text=f"{dir}: 0 vehicles", font=("Arial", 12))
    lbl.pack()
    vehicle_labels[dir] = lbl

# Canvas for traffic lights
canvas = tk.Canvas(root, width=200, height=200)
canvas.pack(pady=20)

lights = {
    dir: canvas.create_oval(20, 20 + i*40, 50, 50 + i*40, fill="grey")
    for i, dir in enumerate(directions)
}

total_cycle_time = 60  # total seconds per cycle

def update_traffic():
    # Simulate vehicle count
    vehicle_counts = {dir: random.randint(5, 50) for dir in directions}
    total_vehicles = sum(vehicle_counts.values())

    # Calculate green light duration
    green_times = {}
    for dir in directions:
        green_times[dir] = max(10, int((vehicle_counts[dir] / total_vehicles) * total_cycle_time))

    # Update labels
    for dir in directions:
        vehicle_labels[dir].config(text=f"{dir}: {vehicle_counts[dir]} vehicles → Green: {green_times[dir]} sec")

    # Light sequence
    for dir in directions:
        # Set all to red
        for d in directions:
            canvas.itemconfig(lights[d], fill="red")
        # Set current to green
        canvas.itemconfig(lights[dir], fill="green")
        root.update()
        time.sleep(green_times[dir] / 10)  # scaled down for simulation

    # Repeat every cycle
    root.after(100, update_traffic)

# Start simulation
root.after(100, update_traffic)
root.mainloop()
