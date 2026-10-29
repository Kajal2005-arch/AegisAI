import pandas as pd
import random

random.seed(42)  # makes results reproducible
data = []

# Generate 500 normal packets
for _ in range(500):
    packet_size = random.randint(40, 1500)
    protocol = random.choice([6, 17])
    duration = round(random.uniform(0.01, 2.0), 2)
    frequency = random.randint(1, 80)       # overlaps with attack range now
    label = 0
    data.append([packet_size, protocol, duration, frequency, label])

# Generate 500 attack packets
for _ in range(500):
    packet_size = random.randint(500, 1500)
    protocol = random.choice([6, 17])
    duration = round(random.uniform(0.0, 0.6), 2)
    frequency = random.randint(20, 200)     # overlaps with normal range now
    label = 1
    data.append([packet_size, protocol, duration, frequency, label])

df = pd.DataFrame(data, columns=["packet_size", "protocol", "duration", "frequency", "label"])

# Add 5% label noise -- flips a small number of labels to simulate
# real-world imperfect/ambiguous traffic (no real dataset is 100% clean)
noise_fraction = 0.05
noisy_indices = df.sample(frac=noise_fraction, random_state=42).index
df.loc[noisy_indices, "label"] = 1 - df.loc[noisy_indices, "label"]

df.to_csv("synthetic_traffic.csv", index=False)
print("Dataset created successfully (with realistic overlap + noise)!")
print(df.head())