import os

def interactive_batch_rename_folders():
    """
    Allows the user to input the source directory and paste rename pairs
    directly into the script to perform batch folder renaming.
    """
    # 1. Get source directory from user
    while True:
        source_dir = input("Enter the full path to the source folder containing the folders to rename: ").strip()
        if not source_dir:
            print("Source path cannot be empty. Please try again.")
        elif not os.path.isdir(source_dir):
            print(f"Error: The specified path '{source_dir}' is not a valid directory. Please try again.")
        else:
            print(f"Source directory set to: '{source_dir}'")
            break

    # 2. Get rename pairs from user
    print("\nPaste your renaming instructions below, one pair per line (e.g., 'old_name|new_name').")
    print("Press Enter twice (empty line) when you are finished.")
    
    rename_instructions = []
    while True:
        line = input()
        if not line: # User pressed Enter on an empty line
            break
        rename_instructions.append(line)

    if not rename_instructions:
        print("No renaming instructions provided. Exiting.")
        return

    print("\n--- Starting Renaming Process ---")
    print(f"Targeting directory: '{source_dir}'")

    renamed_count = 0
    skipped_count = 0
    error_count = 0

    for line_num, line in enumerate(rename_instructions, 1):
        line = line.strip()
        if not line:
            continue

        parts = line.split('|')

        original_name = ""
        new_name = ""

        if len(parts) == 2:
            original_name = parts[0].strip()
            new_name = parts[1].strip()
        elif len(parts) == 1:
            original_name = parts[0].strip()
            new_name = "" # No new name provided
        else:
            print(f"Warning: Line {line_num} has an invalid format and will be skipped: '{line}'")
            skipped_count += 1
            continue

        # Handle cases where the new name is empty or just whitespace
        if not new_name:
            print(f"Info: Line {line_num} - Skipping rename for '{original_name}' as no new name is provided.")
            skipped_count += 1
            continue

        # Construct full paths
        old_path = os.path.join(source_dir, original_name)
        new_path = os.path.join(source_dir, new_name)

        if not os.path.isdir(old_path):
            print(f"Warning: Line {line_num} - Original folder '{original_name}' not found in '{source_dir}'. Skipping.")
            skipped_count += 1
            continue

        if os.path.exists(new_path):
            print(f"Warning: Line {line_num} - Destination '{new_name}' already exists in '{source_dir}'. Skipping rename for '{original_name}'.")
            skipped_count += 1
            continue

        try:
            os.rename(old_path, new_path)
            print(f"Successfully renamed '{original_name}' to '{new_name}'.")
            renamed_count += 1
        except OSError as e:
            print(f"Error: Line {line_num} - Failed to rename '{original_name}' to '{new_name}': {e}")
            error_count += 1

    print("\n--- Renaming Summary ---")
    print(f"Total instructions received: {len(rename_instructions)}")
    print(f"Folders successfully renamed: {renamed_count}")
    print(f"Folders skipped (not found, no new name, or destination exists): {skipped_count}")
    print(f"Errors encountered: {error_count}")
    print("------------------------")

# --- How to use this script ---
if __name__ == "__main__":
    print("Welcome to the Interactive Batch Folder Renamer!")
    interactive_batch_rename_folders()
    print("\nScript finished. Please check your folders.")