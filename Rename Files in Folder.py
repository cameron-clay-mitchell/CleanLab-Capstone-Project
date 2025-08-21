import os

# Specify the folder containing the images
folder_path = input("Enter the folder path containing the images: ")

# Specify the prefix or suffix to add to the filenames
prefix = input("Enter a prefix to add to the filenames (leave blank for no prefix): ")
suffix = input("Enter a suffix to add to the filenames (leave blank for no suffix): ")

# Initialize a counter
counter = 1

# Loop through the files in the specified folder
for filename in os.listdir(folder_path):
    # Check if the file is an image (you can add more extensions if needed)
    if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
        # Construct the full file path
        old_file_path = os.path.join(folder_path, filename)

        # Create the new filename with numbering
        new_filename = f"{prefix}{counter}{suffix}{os.path.splitext(filename)[1]}"
        new_file_path = os.path.join(folder_path, new_filename)

        # Rename the file
        os.rename(old_file_path, new_file_path)
        print(f'Renamed: {old_file_path} to {new_file_path}')

        # Increment the counter
        counter += 1

print("Renaming completed.")
