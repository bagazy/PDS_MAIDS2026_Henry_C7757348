# PDS Practical : 4.2
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
salary = pd.DataFrame({
    "Salary": [28000, 30000, 32000, 29000, 31000, 30500, 29500]
})
# Calculating for Mean, Median, Std, and Skewness
print(f"Mean: {salary['Salary'].mean():.2f}")
print(f"Median: {salary['Salary'].median():.2f}")
print(f"Standard Deviation: {salary['Salary'].std():.2f}")
print(f"Skewness: {salary['Salary'].skew():.2f}")

# Add a new salary
salary.loc[len(salary)] = 250000
print(salary)
# Calculating for Mean, Median, Std, and Skewness
print(f"Mean: {salary['Salary'].mean():.2f}")
print(f"Median: {salary['Salary'].median():.2f}")
print(f"Standard Deviation: {salary['Salary'].std():.2f}")
print(f"Skewness: {salary['Salary'].skew():.2f}")

# Generate 1000 simulated exam scores
mean = 65
std_dev = 8
num_scores = 1000
scores = np.random.normal(mean, std_dev, num_scores)
# Plot histogram
plt.figure(figsize=(8, 5))
plt.hist(scores, bins=20, color='skyblue', edgecolor='black')
plt.title('Histogram of Simulated Exam Scores')
plt.xlabel('Exam Score')
plt.ylabel('Students')
plt.grid(axis='y', alpha=0.6)
plt.show()

# Percentage scoring above 80
above_80 = (scores > 80).mean() * 100
print(f"% scoring above 80: {above_80:.2f}%")

# Percentage scoring below 50
below_50 = (scores < 50).mean() * 100
print(f"% scoring below 50: {below_50:.2f}%")