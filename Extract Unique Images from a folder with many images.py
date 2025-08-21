import os
from PIL import Image
import imagehash

def hash_image(image_path):
    try:
        with Image.open(image_path) as img:
            img = img.convert("RGB")  # Ensure the image is in RGB mode
            img_hash = imagehash.average_hash(img)  # Use perceptual hash
            return img_hash  # Return as an imagehash object
    except Exception as e:
        print(f"Error processing {image_path}: {e}")
        return None  # Return None if there was an error

def are_images_similar(hash1, hash2, threshold=5):
    return hash1 - hash2 < threshold  # Adjust threshold for similarity

def extract_unique_images(folder_path, similarity_threshold=5):
    if not os.path.exists(folder_path):
        print(f"The specified path does not exist: {folder_path}")
        return  # Exit the function if the path is invalid
    unique_images = {}
    
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
            image_path = os.path.join(folder_path, filename)
            img_hash = hash_image(image_path)
            is_unique = True
            
            for existing_hash in unique_images.keys():
                if are_images_similar(img_hash, existing_hash, similarity_threshold):
                    is_unique = False
                    break
            
            if is_unique:
                unique_images[img_hash] = image_path

    # Save unique images to a new folder
    unique_folder = os.path.join(folder_path, "unique_images")
    os.makedirs(unique_folder, exist_ok=True)
    
    for img_path in unique_images.values():
        img_name = os.path.basename(img_path)
        new_path = os.path.join(unique_folder, img_name)
        Image.open(img_path).save(new_path)

    print(f"Unique images extracted to: {unique_folder}")

try:
    threshold_input = input("Please enter the similarity threshold (default is 5): ")
    # Use the default value if the input is empty
    threshold_input = int(threshold_input) if threshold_input else 5
except ValueError:
    print("Invalid input. Using default threshold of 5.")
    threshold_input = 5
        
extract_unique_images(input("Please enter the path to your folder containing your images: "), similarity_threshold=threshold_input)
