import tkinter as tk
from tkinter import messagebox, filedialog, ttk
import os
import pandas as pd
from PIL import Image, ImageTk
import imagehash
import webbrowser
import random

# Define button size
button_width = 20  # Width in characters
button_height = 13  # Height in lines
button_width2 = 10  # Width in characters
button_height2 = 5  # Height in lines
button_bg = "black"
button_fg = "white"
def update_message(msg):
    message_label.config(text=msg)

def select_folder():
    folder_path = filedialog.askdirectory()
    if folder_path:
        folder_path_entry.delete(0, tk.END)
        folder_path_entry.insert(0, folder_path)

# Function to open Clean Lab Studio
def open_clean_lab_studio():
    webbrowser.open("https://cleanlab.ai/")

# Function to open EZGIF
def open_ezgif():
    webbrowser.open("https://ezgif.com/video-to-jpg")

def show_csv_fields():
    clear_all_fields()
    show_folder_path_fields()
    create_csv_button.grid(row=4, column=0, columnspan=3, pady=10)
    add_back_button(5)

def show_rename_fields():
    clear_all_fields()
    show_folder_path_fields()
    prefix_label.grid(row=1, column=0, padx=5, pady=5)
    suffix_label.grid(row=2, column=0, padx=5, pady=5)
    prefix_entry.grid(row=1, column=1, padx=5, pady=5)
    suffix_entry.grid(row=2, column=1, padx=5, pady=5)
    rename_button.grid(row=3, column=0, columnspan=3, pady=10)
    add_back_button(4)

def show_unique_fields():
    clear_all_fields()
    show_folder_path_fields()
    threshold_label.grid(row=1, column=0, padx=5, pady=5)
    threshold_entry.grid(row=1, column=1, padx=5, pady=5)
    extract_unique_button.grid(row=2, column=0, columnspan=3, pady=10)
    add_back_button(3)

def show_labeler_fields():
    clear_all_fields()
    labeler_app = ImageLabelerApp(root)
    add_back_button(10)

def clear_all_fields():
    for widget in input_frame.winfo_children():
        widget.grid_forget()
    for widget in button_frame.winfo_children():
        widget.grid_forget()
    
    if hasattr(clear_all_fields, "welcome_label"):
        clear_all_fields.welcome_label.grid_forget() 

def show_folder_path_fields():
    folder_path_label.grid(row=0, column=0, padx=5, pady=5)
    folder_path_entry.grid(row=0, column=1, padx=5, pady=5)
    browse_button.grid(row=0, column=2, padx=5, pady=5)

def add_back_button(row):
    back_button = tk.Button(button_frame, text="Back", command=show_initial_screen,  width=button_width2, height=button_height2, bg=button_bg, fg=button_fg)
    back_button.grid(row=row, column=0, columnspan=3, pady=10)

def show_initial_screen():
    clear_all_fields()
    
    # Welcome Label (only show this label during the initial screen)
    clear_all_fields.welcome_label = tk.Label(root, text="Welcome to the Clean Lab Data Assistance Tool!", font=("Arial", 14), bg="#f0f0f0")
    clear_all_fields.welcome_label.grid(row=0, column=0, columnspan=3, pady=(10, 5))

    # Show the main functionality buttons
    tk.Button(button_frame, text="Create CSV", command=show_csv_fields,  width=button_width, height=button_height, bg=button_bg, fg=button_fg).grid(row=1, column=0, padx=5)
    tk.Button(button_frame, text="Rename Files", command=show_rename_fields,  width=button_width, height=button_height, bg=button_bg, fg=button_fg).grid(row=1, column=1, padx=5)
    tk.Button(button_frame, text="Extract Unique Images", command=show_unique_fields,  width=button_width, height=button_height, bg=button_bg, fg=button_fg).grid(row=1, column=2, padx=5)
    tk.Button(button_frame, text="Clean Lab Studio", command=open_clean_lab_studio,  width=button_width, height=button_height, bg=button_bg, fg=button_fg).grid(row=2, column=0, padx=5)
    tk.Button(button_frame, text="Go to EZGIF", command=open_ezgif,  width=button_width, height=button_height, bg=button_bg, fg=button_fg).grid(row=2, column=1, padx=5)
    tk.Button(button_frame, text="Image Labeler", command=show_labeler_fields,  width=button_width, height=button_height, bg=button_bg, fg=button_fg).grid(row=2, column=2, padx=5)

def create_csv_file():
    folder_path = folder_path_entry.get().strip()
    if not folder_path:
        update_message("Please enter a folder path.")
        return

    if not os.path.exists(folder_path):
        update_message(f"The specified path does not exist: {folder_path}")
        return

    image_files = [f for f in os.listdir(folder_path) if f.endswith(('.png', '.jpg', '.jpeg', '.bmp'))]
    if not image_files:
        update_message("No image files found in the specified folder.")
        return

    df = pd.DataFrame({'image': image_files, 'labels': ['' for _ in image_files]})
    csv_file_path = os.path.join(folder_path, 'metadata.csv')
    df.to_csv(csv_file_path, index=False)
    update_message(f"CSV file saved successfully at: {csv_file_path}")

def rename_files():
    folder_path = folder_path_entry.get().strip()
    prefix = prefix_entry.get().strip()
    suffix = suffix_entry.get().strip()

    if not folder_path:
        update_message("Please enter a folder path.")
        return

    if not os.path.exists(folder_path):
        update_message(f"The specified path does not exist: {folder_path}")
        return

    counter = 1
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
            old_file_path = os.path.join(folder_path, filename)
            new_filename = f"{prefix}{counter}{suffix}{os.path.splitext(filename)[1]}"
            new_file_path = os.path.join(folder_path, new_filename)

            os.rename(old_file_path, new_file_path)
            counter += 1

    update_message("Renaming completed.")

def extract_unique_images(folder_path, similarity_threshold=5):
    if not os.path.exists(folder_path):
        update_message(f"The specified path does not exist: {folder_path}")
        return
    
    unique_images = {}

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
    
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
            image_path = os.path.join(folder_path, filename)
            img_hash = hash_image(image_path)  
            if img_hash is None:
                continue  # Skip if there was an error hashing the image

            is_unique = True
            
            for existing_hash in unique_images.keys():
                if are_images_similar(img_hash, existing_hash, similarity_threshold):  
                    is_unique = False
                    break
            
            if is_unique:
                unique_images[img_hash] = image_path

    if not unique_images:
        update_message("No unique images were found based on the specified threshold.")
        return

    unique_folder = os.path.join(folder_path, "unique_images")
    os.makedirs(unique_folder, exist_ok=True)
    
    for img_path in unique_images.values():
        img_name = os.path.basename(img_path)
        new_path = os.path.join(unique_folder, img_name)
        Image.open(img_path).save(new_path)

    update_message(f"Unique images extracted to: {unique_folder}")

def filter_unique_images():
    folder_path = folder_path_entry.get().strip()
    if not folder_path:
        update_message("Please enter a folder path.")
        return

    if not os.path.exists(folder_path):
        update_message(f"The specified path does not exist: {folder_path}")
        return

    try:
        threshold_input = threshold_entry.get().strip()
        threshold_input = int(threshold_input) if threshold_input else 5
    except ValueError:
        update_message("Invalid input for threshold. Using default value of 5.")
        threshold_input = 5

    extract_unique_images(folder_path, similarity_threshold=threshold_input)

# Image Labeler functionality
class ImageLabelerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Labeler")

        self.folder_path = ""
        self.image_label = None
        self.image_display = None
        self.image_labels = {}
        self.labels = []

        # Button to select folder
        self.select_folder_button = tk.Button(root, text="Select Folder", command=self.select_folder,  width=button_width2, height=button_height2, bg=button_bg, fg=button_fg)
        self.select_folder_button.grid(row=1, column=0, padx=5)

        # Label to display the image
        self.image_label = tk.Label(root)
        self.image_label.grid(row=2, column=1, padx=5)

        # Dropdown for labels
        self.label_var = tk.StringVar()
        self.label_dropdown = ttk.Combobox(root, textvariable=self.label_var)
        self.label_dropdown.grid(row=3, column=1, padx=5)

        # Button to submit label
        self.submit_button = tk.Button(root, text="Submit Label", command=self.submit_label,  width=button_width2, height=button_height2, bg=button_bg, fg=button_fg)
        self.submit_button.grid(row=4, column=1, padx=5)

        # Button to show a new random image
        self.new_image_button = tk.Button(root, text="New Image", command=self.show_random_image,  width=button_width2, height=button_height2, bg=button_bg, fg=button_fg)
        self.new_image_button.grid(row=1, column=2, padx=5)

        # Button to load CSV
        self.load_csv_button = tk.Button(root, text="Load CSV", command=self.load_csv,  width=button_width2, height=button_height2, bg=button_bg, fg=button_fg)
        self.load_csv_button.grid(row=1, column=1, padx=5)

        # Back button to return to the main screen
        self.back_button = tk.Button(root, text="Back", command=self.back_to_main,  width=button_width2, height=button_height2, bg=button_bg, fg=button_fg)
        self.back_button.grid(row=5, column=1, padx=5, pady=5)

        # Label to display submission results
        self.result_label = tk.Label(root, text="", wraplength=400)
        self.result_label.grid(row=6, column=1, padx=5)

    def back_to_main(self):
        # Clear the Image Labeler UI elements
        self.root.destroy()

        def update_message(msg):
            message_label.config(text=msg)

        def select_folder():
            folder_path = filedialog.askdirectory()
            if folder_path:
                folder_path_entry.delete(0, tk.END)
                folder_path_entry.insert(0, folder_path)

        # Function to open Clean Lab Studio
        def open_clean_lab_studio():
            webbrowser.open("https://cleanlab.ai/")

        # Function to open EZGIF
        def open_ezgif():
            webbrowser.open("https://ezgif.com/video-to-jpg")

        def show_csv_fields():
            clear_all_fields()
            show_folder_path_fields()
            create_csv_button.grid(row=4, column=0, columnspan=3, pady=10)
            add_back_button(5)

        def show_rename_fields():
            clear_all_fields()
            show_folder_path_fields()
            prefix_label.grid(row=1, column=0, padx=5, pady=5)
            suffix_label.grid(row=2, column=0, padx=5, pady=5)
            prefix_entry.grid(row=1, column=1, padx=5, pady=5)
            suffix_entry.grid(row=2, column=1, padx=5, pady=5)
            rename_button.grid(row=3, column=0, columnspan=3, pady=10)
            add_back_button(4)

        def show_unique_fields():
            clear_all_fields()
            show_folder_path_fields()
            threshold_label.grid(row=1, column=0, padx=5, pady=5)
            threshold_entry.grid(row=1, column=1, padx=5, pady=5)
            extract_unique_button.grid(row=2, column=0, columnspan=3, pady=10)
            add_back_button(3)

        def show_labeler_fields():
            clear_all_fields()
            labeler_app = ImageLabelerApp(root)
            add_back_button(10)

        def clear_all_fields():
            for widget in input_frame.winfo_children():
                widget.grid_forget()
            for widget in button_frame.winfo_children():
                widget.grid_forget()
            
            if hasattr(clear_all_fields, "welcome_label"):
                clear_all_fields.welcome_label.grid_forget() 

        def show_folder_path_fields():
            folder_path_label.grid(row=0, column=0, padx=5, pady=5)
            folder_path_entry.grid(row=0, column=1, padx=5, pady=5)
            browse_button.grid(row=0, column=2, padx=5, pady=5)

        def add_back_button(row):
            back_button = tk.Button(button_frame, text="Back", command=show_initial_screen,  width=button_width2, height=button_height2, bg=button_bg, fg=button_fg)
            back_button.grid(row=row, column=0, columnspan=3, pady=10)

        def show_initial_screen():
            clear_all_fields()
            
            # Welcome Label (only show this label during the initial screen)
            clear_all_fields.welcome_label = tk.Label(root, text="Welcome to the Clean Lab Data Assistance Tool!", font=("Arial", 14), bg="#f0f0f0")
            clear_all_fields.welcome_label.grid(row=0, column=0, columnspan=3, pady=(10, 5))

            # Show the main functionality buttons
            tk.Button(button_frame, text="Create CSV", command=show_csv_fields,  width=button_width, height=button_height, bg=button_bg, fg=button_fg).grid(row=1, column=0, padx=5)
            tk.Button(button_frame, text="Rename Files", command=show_rename_fields,  width=button_width, height=button_height, bg=button_bg, fg=button_fg).grid(row=1, column=1, padx=5)
            tk.Button(button_frame, text="Extract Unique Images", command=show_unique_fields,  width=button_width, height=button_height, bg=button_bg, fg=button_fg).grid(row=1, column=2, padx=5)
            tk.Button(button_frame, text="Clean Lab Studio", command=open_clean_lab_studio,  width=button_width, height=button_height, bg=button_bg, fg=button_fg).grid(row=2, column=0, padx=5)
            tk.Button(button_frame, text="Go to EZGIF", command=open_ezgif,  width=button_width, height=button_height, bg=button_bg, fg=button_fg).grid(row=2, column=1, padx=5)
            tk.Button(button_frame, text="Image Labeler", command=show_labeler_fields,  width=button_width, height=button_height, bg=button_bg, fg=button_fg).grid(row=2, column=2, padx=5)

        def create_csv_file():
            folder_path = folder_path_entry.get().strip()
            if not folder_path:
                update_message("Please enter a folder path.")
                return

            if not os.path.exists(folder_path):
                update_message(f"The specified path does not exist: {folder_path}")
                return

            image_files = [f for f in os.listdir(folder_path) if f.endswith(('.png', '.jpg', '.jpeg', '.bmp'))]
            if not image_files:
                update_message("No image files found in the specified folder.")
                return

            df = pd.DataFrame({'image': image_files, 'labels': ['' for _ in image_files]})
            csv_file_path = os.path.join(folder_path, 'metadata.csv')
            df.to_csv(csv_file_path, index=False)
            update_message(f"CSV file saved successfully at: {csv_file_path}")

        def rename_files():
            folder_path = folder_path_entry.get().strip()
            prefix = prefix_entry.get().strip()
            suffix = suffix_entry.get().strip()

            if not folder_path:
                update_message("Please enter a folder path.")
                return

            if not os.path.exists(folder_path):
                update_message(f"The specified path does not exist: {folder_path}")
                return

            counter = 1
            for filename in os.listdir(folder_path):
                if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
                    old_file_path = os.path.join(folder_path, filename)
                    new_filename = f"{prefix}{counter}{suffix}{os.path.splitext(filename)[1]}"
                    new_file_path = os.path.join(folder_path, new_filename)

                    os.rename(old_file_path, new_file_path)
                    counter += 1

            update_message("Renaming completed.")

        def extract_unique_images(folder_path, similarity_threshold=5):
            if not os.path.exists(folder_path):
                update_message(f"The specified path does not exist: {folder_path}")
                return
            
            unique_images = {}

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
            
            for filename in os.listdir(folder_path):
                if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
                    image_path = os.path.join(folder_path, filename)
                    img_hash = hash_image(image_path)  
                    if img_hash is None:
                        continue  # Skip if there was an error hashing the image

                    is_unique = True
                    
                    for existing_hash in unique_images.keys():
                        if are_images_similar(img_hash, existing_hash, similarity_threshold):  
                            is_unique = False
                            break
                    
                    if is_unique:
                        unique_images[img_hash] = image_path

            if not unique_images:
                update_message("No unique images were found based on the specified threshold.")
                return

            unique_folder = os.path.join(folder_path, "unique_images")
            os.makedirs(unique_folder, exist_ok=True)
            
            for img_path in unique_images.values():
                img_name = os.path.basename(img_path)
                new_path = os.path.join(unique_folder, img_name)
                Image.open(img_path).save(new_path)

            update_message(f"Unique images extracted to: {unique_folder}")

        def filter_unique_images():
            folder_path = folder_path_entry.get().strip()
            if not folder_path:
                update_message("Please enter a folder path.")
                return

            if not os.path.exists(folder_path):
                update_message(f"The specified path does not exist: {folder_path}")
                return

            try:
                threshold_input = threshold_entry.get().strip()
                threshold_input = int(threshold_input) if threshold_input else 5
            except ValueError:
                update_message("Invalid input for threshold. Using default value of 5.")
                threshold_input = 5

            extract_unique_images(folder_path, similarity_threshold=threshold_input)
    
        # Create the main window
        root = tk.Tk()
        root.title("Clean Lab Data Assistance Tool")
        root.geometry("1000x700")
        root.configure(bg="#f0f0f0")

        # Create frames
        input_frame = tk.Frame(root, bg="#f0f0f0")
        input_frame.grid(row=0, column=0, padx=10, pady=10)

        # Folder Path
        folder_path_label = tk.Label(input_frame, text="Folder Path:", bg="#f0f0f0")
        folder_path_entry = tk.Entry(input_frame, width=40)
        browse_button = tk.Button(input_frame, text="Browse", command=select_folder,  width=button_width2, height=button_height2, bg=button_bg, fg=button_fg)

        # Entry Labels
        prefix_label = tk.Label(input_frame, text="Prefix:", bg="#f0f0f0")
        suffix_label = tk.Label(input_frame, text="Suffix:", bg="#f0f0f0")
        threshold_label = tk.Label(input_frame, text="Similarity Threshold:", bg="#f0f0f0")

        # Entry Fields
        prefix_entry = tk.Entry(input_frame, width=20)
        suffix_entry = tk.Entry(input_frame, width=20)
        threshold_entry = tk.Entry(input_frame, width=5)

        # Buttons for each functionality
        button_frame = tk.Frame(root, bg="#f0f0f0")
        button_frame.grid(row=1, column=0, padx=10, pady=10)

        create_csv_button = tk.Button(button_frame, text="Create CSV", command=create_csv_file,  width=button_width, height=button_height, bg=button_bg, fg=button_fg)
        rename_button = tk.Button(button_frame, text="Rename Files", command=rename_files,  width=button_width, height=button_height, bg=button_bg, fg=button_fg)
        extract_unique_button = tk.Button(button_frame, text="Extract Unique Images", command=filter_unique_images,  width=button_width, height=button_height, bg=button_bg, fg=button_fg)
        ezgif_button = tk.Button(button_frame, text="Go to EZGIF", command=open_ezgif,  width=button_width, height=button_height, bg=button_bg, fg=button_fg)
        clean_lab_button = tk.Button(button_frame, text="Clean Lab Studio", command=open_clean_lab_studio,  width=button_width, height=button_height, bg=button_bg, fg=button_fg)
        labeler_button = tk.Button(button_frame, text="Image Labeler", command=show_labeler_fields,  width=button_width, height=button_height, bg=button_bg, fg=button_fg)

        # Message Label
        message_label = tk.Label(root, text="", fg="red", bg="#f0f0f0")
        message_label.grid(row=2, column=0, padx=10, pady=10)

        # Show initial screen
        show_initial_screen()

        # Start the GUI loop
        root.mainloop()

    def clear_labeler_fields(self):
        # Hide all labeler-related widgets
        for widget in self.root.winfo_children():
            widget.grid_forget()

    def load_csv(self):
        csv_file_path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if csv_file_path:
            try:
                df = pd.read_csv(csv_file_path)
                for index, row in df.iterrows():
                    self.image_labels[row['image']] = row['labels']
                self.labels = df['labels'].unique().tolist()  # Load unique labels
                self.label_dropdown['values'] = self.labels
                messagebox.showinfo("Success", "CSV loaded successfully.")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load CSV: {e}")

    def select_folder(self):
        self.folder_path = filedialog.askdirectory()
        if self.folder_path:
            self.show_random_image()

    def show_random_image(self):
        image_files = [f for f in os.listdir(self.folder_path) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif'))]
        if image_files:
            self.current_image = random.choice(image_files)
            image_path = os.path.join(self.folder_path, self.current_image)

            try:
                image = Image.open(image_path)
                image.thumbnail((400, 400))  # Resize image to fit in the window
                self.image_display = ImageTk.PhotoImage(image)
                self.image_label.config(image=self.image_display)
                self.image_label.image = self.image_display  # Keep a reference to avoid garbage collection
                self.result_label.config(text="")  # Clear previous result
            except Exception as e:
                messagebox.showerror("Error", f"Failed to open image: {e}")
        else:
            self.image_label.config(text="No images found in the selected folder.")

    def submit_label(self):
        selected_label = self.label_var.get()
        if selected_label and hasattr(self, 'current_image'):
            actual_label = self.image_labels.get(self.current_image, "Unknown")
            result_message = f"Label '{selected_label}' submitted for the image '{self.current_image}'. \nClean Lab label: '{actual_label}'"
            self.result_label.config(text=result_message)  # Update the result label
            if selected_label == actual_label:
                messagebox.showinfo("Success", "Labels match!")
            else:
                messagebox.showwarning("Mismatch", "Labels do not match.")
        else:
            messagebox.showwarning("Warning", "No label selected or no image displayed.")

# Create the main window
root = tk.Tk()
root.title("Clean Lab Data Assistance Tool")
root.geometry("1000x700")
root.configure(bg="#f0f0f0")

# Create frames
input_frame = tk.Frame(root, bg="#f0f0f0")
input_frame.grid(row=0, column=0, padx=10, pady=10)

# Folder Path
folder_path_label = tk.Label(input_frame, text="Folder Path:", bg="#f0f0f0")
folder_path_entry = tk.Entry(input_frame, width=40)
browse_button = tk.Button(input_frame, text="Browse", command=select_folder,  width=button_width2, height=button_height2, bg=button_bg, fg=button_fg)

# Entry Labels
prefix_label = tk.Label(input_frame, text="Prefix:", bg="#f0f0f0")
suffix_label = tk.Label(input_frame, text="Suffix:", bg="#f0f0f0")
threshold_label = tk.Label(input_frame, text="Similarity Threshold:", bg="#f0f0f0")

# Entry Fields
prefix_entry = tk.Entry(input_frame, width=20)
suffix_entry = tk.Entry(input_frame, width=20)
threshold_entry = tk.Entry(input_frame, width=5)

# Buttons for each functionality
button_frame = tk.Frame(root, bg="#f0f0f0")
button_frame.grid(row=1, column=0, padx=10, pady=10)

create_csv_button = tk.Button(button_frame, text="Create CSV", command=create_csv_file,  width=button_width, height=button_height, bg=button_bg, fg=button_fg)
rename_button = tk.Button(button_frame, text="Rename Files", command=rename_files,  width=button_width, height=button_height, bg=button_bg, fg=button_fg)
extract_unique_button = tk.Button(button_frame, text="Extract Unique Images", command=filter_unique_images,  width=button_width, height=button_height, bg=button_bg, fg=button_fg)
ezgif_button = tk.Button(button_frame, text="Go to EZGIF", command=open_ezgif,  width=button_width, height=button_height, bg=button_bg, fg=button_fg)
clean_lab_button = tk.Button(button_frame, text="Clean Lab Studio", command=open_clean_lab_studio,  width=button_width, height=button_height, bg=button_bg, fg=button_fg)
labeler_button = tk.Button(button_frame, text="Image Labeler", command=show_labeler_fields,  width=button_width, height=button_height, bg=button_bg, fg=button_fg)

# Message Label
message_label = tk.Label(root, text="", fg="red", bg="#f0f0f0")
message_label.grid(row=2, column=0, padx=10, pady=10)

# Show initial screen
show_initial_screen()

# Start the GUI loop
root.mainloop()
