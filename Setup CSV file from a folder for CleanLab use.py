import pandas as pd
import os

# Specify the path to the folder containing images
folder_path = input("Please enter the file path to your folder with images: ")

# List all image files in the folder
image_files = [f for f in os.listdir(folder_path) if f.endswith(('.png', '.jpg', '.jpeg', '.bmp'))]

# Create a DataFrame with the image file paths and an empty labels column
df = pd.DataFrame({
    'image': [file for file in image_files],
    'labels': ['' for _ in image_files]  # Create an empty labels column
})

# Display the DataFrame
print(df)

# Construct the full path for the CSV file
csv_file_path = os.path.join(folder_path, 'metadata.csv')

# Save the DataFrame to a CSV file in the same folder as the images
df.to_csv(csv_file_path, index=False)

print(f"CSV file saved successfully at: {csv_file_path}")
