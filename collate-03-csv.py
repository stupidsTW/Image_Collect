import os
import shutil
from datetime import datetime, timedelta
from PIL import Image
import csv

def get_image_capture_time(image_path):
    """
    Retrieves the capture time of an image from its EXIF data.
    Returns a datetime object or None if not found.
    """
    try:
        with Image.open(image_path) as img:
            exif_data = img._getexif()
            if exif_data:
                # 36867 is the tag for DateTimeOriginal
                if 36867 in exif_data:
                    date_str = exif_data[36867]
                    return datetime.strptime(date_str, '%Y:%m:%d %H:%M:%S')
    except Exception as e:
        print(f"Could not read EXIF data for {image_path}: {e}")
    return None

def organize_images_by_time(source_folder, time_range_minutes, group_name="groups"):
    """
    Collates images based on their capture time within a specified range
    and moves them into new, time-based folders with format: YYYYMMDD-NN-HHMMSS-groups
    Returns a list of (folder_name, date_str, sn) for CSV export.
    """
    if not os.path.isdir(source_folder):
        print(f"Error: Source folder '{source_folder}' does not exist.")
        return []

    time_delta = timedelta(minutes=time_range_minutes)
    image_groups = []
    grouped_folder_info = []  # Will store (folder_name, YYYYMMDD, NN)

    # Get all image files in the source folder
    image_files = []
    for filename in os.listdir(source_folder):
        filepath = os.path.join(source_folder, filename)
        if os.path.isfile(filepath) and filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff')):
            image_files.append((filepath, get_image_capture_time(filepath)))

    # Filter out images without capture time and sort by capture time
    valid_images = sorted([img for img in image_files if img[1] is not None], key=lambda x: x[1])

    if not valid_images:
        print("No images with capture time found in the specified folder.")
        return []

    current_group = []
    for filepath, capture_time in valid_images:
        if not current_group:
            current_group.append((filepath, capture_time))
        else:
            first_in_group_time = current_group[0][1]
            if capture_time - first_in_group_time <= time_delta:
                current_group.append((filepath, capture_time))
            else:
                image_groups.append(current_group)
                current_group = [(filepath, capture_time)]

    if current_group:
        image_groups.append(current_group)

    # Track daily sequence number (NN)
    daily_sequence = {}

    # Create folders and move images
    for group in image_groups:
        if not group:
            continue

        first_image_time = group[0][1]
        date_key = first_image_time.strftime('%Y%m%d')        # e.g., 20250415
        time_str = first_image_time.strftime('%H%M%S')        # e.g., 142330

        # Increment daily sequence number
        if date_key not in daily_sequence:
            daily_sequence[date_key] = 1
        else:
            daily_sequence[date_key] += 1

        sn = f"{daily_sequence[date_key]:02d}"  # Two-digit sequence: 01, 02, ...

        # Folder name: YYYYMMDD-NN-HHMMSS-groups
        folder_name = f"{date_key}-{sn}-{time_str}-{group_name}"
        destination_folder = os.path.join(source_folder, folder_name)

        os.makedirs(destination_folder, exist_ok=True)
        print(f"\nCreated folder: {destination_folder}")

        for filepath, _ in group:
            try:
                shutil.move(filepath, destination_folder)
                print(f"  Moved: {os.path.basename(filepath)}")
            except Exception as e:
                print(f"  Error moving {os.path.basename(filepath)}: {e}")

        # Store info for CSV: (folder_name, YYYYMMDD, SN)
        grouped_folder_info.append((folder_name, date_key, sn))

    print("\nImage organization complete!")
    return grouped_folder_info

def export_to_csv(data, output_file="grouped_folders_summary.csv"):
    """
    Exports a list of (folder_name, date_str, sn) to CSV with headers:
    Folder Name, Date, SN
    """
    if not data:
        print("No folder data to export to CSV.")
        return

    with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
        csv_writer = csv.writer(csvfile)
        csv_writer.writerow(['Folder Name', 'Date', 'SN'])  # New header
        csv_writer.writerows(data)
    print(f"CSV summary exported to: {os.path.abspath(output_file)}")

if __name__ == "__main__":
    source_folder_input = input("Enter the source image folder path: ").strip()

    # You can change the default suffix here if needed
    user_group_suffix = input("Enter folder suffix (default: 'groups'): ").strip()
    if not user_group_suffix:
        user_group_suffix = "groups"

    while True:
        try:
            time_range_input = float(input("Enter the time range in minutes to group images (e.g., 5 for 5 minutes): "))
            if time_range_input <= 0:
                print("Time range must be a positive number.")
            else:
                break
        except ValueError:
            print("Invalid input. Please enter a number for the time range.")

    # Organize images
    grouped_data = organize_images_by_time(source_folder_input, time_range_input, user_group_suffix)

    # Export to CSV in source folder
    if grouped_data:
        csv_path = os.path.join(source_folder_input, "grouped_folders_summary.csv")
        export_to_csv(grouped_data, csv_path)
    else:
        print("No grouped folders were created, so no CSV file will be generated.")