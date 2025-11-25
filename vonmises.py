"""
Abaqus Output Analyzer
----------------------
A script to parse Abaqus output files, filter data based on specific headers,
and calculate the mean Von Mises stress.

Author: Julian Silva Junior
Date: 2025
"""

import tkinter as tk
from tkinter import filedialog, messagebox
import os
import statistics

def main():
    # === File Selection Window ===
    root = tk.Tk()
    root.withdraw()  # Hides the main root window
    
    file_path = filedialog.askopenfilename(
        title="Select the Abaqus output file",
        filetypes=[("All files", "*.*")]
    )

    if not file_path:
        messagebox.showinfo("Cancelled", "No file selected.")
        return

    # === Define Output Files ===
    folder = os.path.dirname(file_path)
    base_name = os.path.splitext(os.path.basename(file_path))[0]
    filtered_txt = os.path.join(folder, f"{base_name}_filtered.txt")
    summary_txt = os.path.join(folder, f"{base_name}_summary.txt")

    # === Header Marker ===
    # This defines the start of the relevant data block
    header = "Part Instance  Element ID        Type        Int. Pt.        S, Mises"

    # === Read File and Find Header ===
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
    except Exception as e:
        messagebox.showerror("Error", f"Could not read file:\n{e}")
        return

    start_index = None
    for i, line in enumerate(lines):
        if header in line:
            start_index = i
            break

    if start_index is None:
        messagebox.showerror("Error", "Header containing 'S, Mises' not found in the file.")
        return

    # === Filter Lines Starting from Header ===
    filtered_lines = lines[start_index:]
    
    try:
        with open(filtered_txt, "w", encoding="utf-8") as f:
            f.writelines(filtered_lines)
    except IOError as e:
        messagebox.showerror("Error", f"Could not save filtered file:\n{e}")
        return

    # === Extract Last Numerical Column (S, Mises) ===
    values = []
    # Skip the header line itself when iterating for values
    for line in filtered_lines[1:]:
        parts = line.strip().split()
        # Basic check to ensure line has enough columns
        if len(parts) > 4:
            try:
                # Assuming the value is always the last column
                values.append(float(parts[-1]))
            except ValueError:
                continue

    # === Calculate Statistics ===
    if not values:
        messagebox.showerror("Error", "No numerical values found after the header.")
        return

    mean_val = statistics.mean(values)
    count = len(values)

    # === Save Summary ===
    try:
        with open(summary_txt, "w", encoding="utf-8") as f:
            f.write(f"File: {os.path.basename(file_path)}\n")
            f.write(f"Number of entries: {count}\n")
            f.write(f"Mean S, Mises: {mean_val:.6f} MPa\n")
    except IOError as e:
        messagebox.showerror("Error", f"Could not save summary file:\n{e}")
        return

    # === Final Feedback ===
    messagebox.showinfo("Done", f"Processing complete!\n\n"
                                f"Entries: {count}\n"
                                f"Mean: {mean_val:.6f} MPa\n\n"
                                f"Files saved:\n{filtered_txt}\n{summary_txt}")

if __name__ == "__main__":
    main()