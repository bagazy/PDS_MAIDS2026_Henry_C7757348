# PDS Practical : 4.1

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

#Create a Dictionary of series
d = {'Name':pd.Series(['Tom','James','Ricky','Vin','Steve','Smith','Jack',
'Lee','Chanchal','Gasper','Naviya','Andres']),
'Age':pd.Series([25,26,25,23,30,29,23,34,40,30,51,46]),
'Rating':pd.Series([4.23,3.24,3.98,2.56,3.20,4.6,3.8,3.78,2.98,4.80,4.10,3,65])}

#Create a DataFrame
df = pd.DataFrame(d)

# Calculate for Mean
print ("Mean Values in the Distribution")
# Select only numeric columns for mean calculation
print(df.mean(numeric_only=True))

# Calculate for Median
print ("*******************************")
print ("Median Values in the Distribution")
# Select only numeric columns for median calculation
print(df.median(numeric_only=True))

# Calculating Mode
df = pd.DataFrame(d)
print(df.mode())

# Calculate the standard deviation
print(df.std(numeric_only=True))

# Measuring Skewness
print(df.skew(numeric_only=True))

# Creating a moderately symmetric dataset
np.random.seed(42) # for reproducibility
symmetric_data = np.random.normal(loc=30, scale=5, size=20).round(1)
symmetric_data = symmetric_data[symmetric_data > 0]
df_symmetric = pd.DataFrame({'Value': symmetric_data})
print("Original Symmetric Dataset (first 5 rows):\n",df_symmetric.head())
print("\n--- Initial Statistics ---")
print(f"Mean: {df_symmetric['Value'].mean():.2f}")
print(f"Median: {df_symmetric['Value'].median():.2f}")
print(f"Skewness: {df_symmetric['Value'].skew():.2f}")

# Adding a high outlier
df_high_outlier = df_symmetric.copy()
df_high_outlier.loc[len(df_high_outlier)] = 100 # Add a very high value
print("Dataset with High Outlier (last 5 rows):\n",
df_high_outlier.tail())
print("\n--- Statistics with High Outlier ---")
print(f"Mean: {df_high_outlier['Value'].mean():.2f}")
print(f"Median: {df_high_outlier['Value'].median():.2f}")
print(f"Skewness: {df_high_outlier['Value'].skew():.2f}")
print("\nExplanation:\n- The Mean increased significantly, pulled towards the high outlier.\n- The Median changed much less, as it's only affected by its position.\n- The Skewness became strongly positive (right-skewed), indicating the presence of a high value pulling the 'tail' to the right.")

# 3. Adding a low outlier
df_low_outlier = df_symmetric.copy()
df_low_outlier.loc[len(df_low_outlier)] = 5 # Add a very low value
print("Dataset with Low Outlier (last 5 rows):\n",
df_low_outlier.tail())
print("\n--- Statistics with Low Outlier ---")
print(f"Mean: {df_low_outlier['Value'].mean():.2f}")
print(f"Median: {df_low_outlier['Value'].median():.2f}")
print(f"Skewness: {df_low_outlier['Value'].skew():.2f}")
print("\nExplanation:\n- The Mean decreased, pulled towards the low outlier.\n- The Median again changed relatively little.\n- The Skewness became negative (left-skewed), indicating the presence of a low value pulling the 'tail' to the left.")

# Normal distribution
mu, sigma = 0.5, 0.1
s = np.random.normal(mu, sigma, 1000)
# Creating bins and histogram
count, bins, ignored = plt.hist(s, 20, density=True)
# Plot the distribution curve
plt.plot(bins, 1/(sigma * np.sqrt(2 * np.pi)) *
np.exp( - (bins - mu)**2 / (2 * sigma**2) ), linewidth=3, color='y')
plt.show()


#Practical 1
def plot_normal_distribution(mu, sigma, num_samples=1000,
                             bins=30, color='skyblue',
                             label='Generated Data'):
    # Generate random samples from a normal distribution
    s = np.random.normal(mu, sigma, num_samples)
    # Create the histogram
    count, bins, ignored = plt.hist(
        s,
        bins=bins,
        density=True,
        color=color,
        edgecolor='black',
        alpha=0.6,
        label=label
    )
    # Plot the theoretical probability distribution curve
    # Using the 'bins' from the histogram to define the x-axis for the curve
    x = np.linspace(min(bins), max(bins), 100)
    pdf = (1 / (sigma * np.sqrt(2 * np.pi))) * np.exp(-((x - mu) ** 2) / (2 * sigma ** 2))
    plt.plot(x,
             pdf,
             linewidth=2,
             color='red',
             label=f'PDF (mu={mu},sigma={sigma})'
    )
    plt.title(f'Normal Distribution: mu={mu}, sigma={sigma}')
    plt.xlabel('Value')
    plt.ylabel('Density')
    plt.legend()
    plt.grid(True)

# Task Part 1: Generate and Visualize Multiple Normal Distributions
plt.figure(figsize=(15, 5))
plt.subplot(1, 3, 1)
plot_normal_distribution(mu=0, sigma=1, color='lightgreen',
label='Dist 1 Data')
plt.subplot(1, 3, 2)
plot_normal_distribution(mu=5, sigma=0.5, color='salmon',
label='Dist 2 Data')
plt.subplot(1, 3, 3)
plot_normal_distribution(mu=-2, sigma=2, color='lightblue',
label='Dist 3 Data')
plt.tight_layout()
plt.show()
# Task Part 2: Analysis and Discussion
print(
    "\nExplanation:\n- When μ increases, the entire distribution shifts to the right, When μ decreases, the entire distribution shifts to the left."
    "\n- A smaller σ produces a narrower and taller curve because the data values are clustered closely around the mean (μ), A larger σ produces a wider and flatter curve because the data values are spread out over a larger range."
)

# Task Part 3: Challenge (Optional) skewed distribution
plt.figure(figsize=(15, 5))
skewed_data = np.random.exponential(scale=1.0, size=1000)
plt.hist(skewed_data, bins=20, density=True, color='orange', edgecolor='black', alpha=0.6)
plt.title('Skewed Distribution')
plt.xlabel('Value')
plt.ylabel('Density')
plt.grid(True)
plt.show()

# Python correlation
# Loading iris dataset
df = sns.load_dataset('iris')
#without regression
sns.pairplot(df, kind="scatter")
plt.show()

#Visualize the Correlation Matrix (Heatmap)
# Calculate the correlation matrix
correlation_matrix = df.corr(numeric_only=True)
# Create the heatmap
plt.figure(figsize=(8, 6))
sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', fmt=".2f")
plt.title('Overall Feature Correlation in Iris Dataset')
plt.show()