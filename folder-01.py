import os

def create_numbered_folders():
    """
    Allows the user to input a number range and creates folders
    named by the numbers within that range, formatted with three digits.
    """
    while True:
        try:
            start_str = input("Enter the starting number of the range: ")
            start = int(start_str)
            break
        except ValueError:
            print("Invalid input. Please enter an integer for the start number.")

    while True:
        try:
            end_str = input("Enter the ending number of the range: ")
            end = int(end_str)
            if end < start:
                print("End number cannot be less than the start number. Please try again.")
            else:
                break
        except ValueError:
            print("Invalid input. Please enter an integer for the end number.")

    print(f"Creating folders from {start} to {end}...")

    for i in range(start, end + 1):
        folder_name = f"{i:03d}"  # Formats the number with 3 digits, e.g., 001, 010, 100
        try:
            os.makedirs(folder_name, exist_ok=True)
            print(f"Folder '{folder_name}' created successfully.")
        except OSError as e:
            print(f"Error creating folder '{folder_name}': {e}")

if __name__ == "__main__":
    create_numbered_folders()