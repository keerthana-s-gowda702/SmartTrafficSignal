import cv2
import numpy as np
import random
import pickle  # To save/load Q-table

# Video path
video_path = r"C:\Users\Keerthana S\Desktop\arrays\vid1.mp4"
cap = cv2.VideoCapture(video_path)

if not cap.isOpened():
    print(f"Error: Could not open video file at {video_path}")
    exit()
else:
    print("Video opened successfully")

fgbg = cv2.createBackgroundSubtractorMOG2()

# Detection zone
zone_y_start = 200
zone_y_end = 400

# Q-learning setup
actions = [10, 15, 20, 25, 30]  # Possible green light durations
q_table = {}  # State-action Q-values
alpha = 0.1  # Learning rate
gamma = 0.9  # Discount factor
epsilon = 0.2  # Exploration rate

def get_state(vehicle_count):
    """Discretize vehicle count into bins (state)"""
    if vehicle_count < 5:
        return 0
    elif vehicle_count < 10:
        return 1
    elif vehicle_count < 15:
        return 2
    else:
        return 3

def choose_action(state):
    """Epsilon-greedy action selection"""
    if state not in q_table:
        q_table[state] = np.zeros(len(actions))
    if random.uniform(0,1) < epsilon:
        return random.choice(range(len(actions)))
    else:
        return int(np.argmax(q_table[state]))

def update_q_table(state, action, reward, next_state):
    if next_state not in q_table:
        q_table[next_state] = np.zeros(len(actions))
    q_table[state][action] = q_table[state][action] + alpha * (
        reward + gamma * np.max(q_table[next_state]) - q_table[state][action]
    )

while True:
    ret, frame = cap.read()
    if not ret:
        break

    fgmask = fgbg.apply(frame)
    _, thresh = cv2.threshold(fgmask, 244, 255, cv2.THRESH_BINARY)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    vehicle_count_zone = 0

    for cnt in contours:
        if cv2.contourArea(cnt) > 500:
            x, y, w, h = cv2.boundingRect(cnt)
            if zone_y_start <= y <= zone_y_end:
                vehicle_count_zone += 1
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

    # RL-based decision
    state = get_state(vehicle_count_zone)
    action_idx = choose_action(state)
    green_time = actions[action_idx]

    # Simulate reward: higher reward if green_time is proportional to traffic
    reward = -abs(green_time - vehicle_count_zone * 2)  # simple reward function
    next_state = state  # For simplicity, using current state as next_state
    update_q_table(state, action_idx, reward, next_state)

    # Display info
    cv2.putText(frame, f"Vehicles 1km before signal: {vehicle_count_zone}", (10, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,255), 2)
    cv2.putText(frame, f"Next signal green time: {green_time} sec", (10, 80),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,0,0), 2)

    cv2.imshow("AI-based Smart Traffic Monitoring", frame)

    if cv2.waitKey(30) & 0xFF == 27:
        break

# Save Q-table for future use
with open("q_table.pkl", "wb") as f:
    pickle.dump(q_table, f)

cap.release()
cv2.destroyAllWindows()
