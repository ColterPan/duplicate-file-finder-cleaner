"""Tkinter GUI for browsing a folder, reviewing duplicate files, and archiving them."""

import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Optional

from duplicate_finder.cleaner import archive_files, write_report
from duplicate_finder.scanner import find_duplicates

CHECKED = "[x]"
UNCHECKED = "[ ]"
KEEP = "KEEP"


class DuplicateFinderApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Duplicate File Finder & Cleaner")
        self.root.geometry("900x600")

        self.selected_folder: Optional[Path] = None
        self.groups = {}
        # row_id -> (Path, is_keep_row)
        self.row_paths = {}

        self._build_widgets()

    def _build_widgets(self):
        top_frame = ttk.Frame(self.root, padding=8)
        top_frame.pack(fill="x")

        self.path_label = ttk.Label(top_frame, text="No folder selected", foreground="gray")
        self.path_label.pack(side="left", padx=(0, 8))

        ttk.Button(top_frame, text="Browse Folder", command=self.browse_folder).pack(side="right")
        ttk.Button(top_frame, text="Scan", command=self.scan_folder).pack(side="right", padx=8)

        tree_frame = ttk.Frame(self.root, padding=(8, 0))
        tree_frame.pack(fill="both", expand=True)

        columns = ("select", "path", "size")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="tree headings")
        self.tree.heading("#0", text="Group")
        self.tree.heading("select", text="Remove?")
        self.tree.heading("path", text="File Path")
        self.tree.heading("size", text="Size (bytes)")
        self.tree.column("#0", width=180)
        self.tree.column("select", width=90, anchor="center")
        self.tree.column("path", width=480)
        self.tree.column("size", width=100, anchor="e")
        self.tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<Button-1>", self._on_tree_click)

        bottom_frame = ttk.Frame(self.root, padding=8)
        bottom_frame.pack(fill="x")

        self.status_label = ttk.Label(bottom_frame, text="Select a folder to begin.")
        self.status_label.pack(side="left")

        ttk.Button(bottom_frame, text="Export Report (CSV)", command=self.export_report).pack(side="right")
        ttk.Button(
            bottom_frame, text="Archive Selected Duplicates", command=self.archive_selected
        ).pack(side="right", padx=8)

    def browse_folder(self):
        folder = filedialog.askdirectory(title="Select a folder to scan")
        if folder:
            self.selected_folder = Path(folder)
            self.path_label.config(text=str(self.selected_folder), foreground="black")
            self.status_label.config(text="Folder selected. Click Scan to find duplicates.")

    def scan_folder(self):
        if not self.selected_folder:
            messagebox.showwarning("No folder selected", "Please browse to a folder first.")
            return

        self.status_label.config(text="Scanning...")
        self.root.update_idletasks()

        try:
            self.groups = find_duplicates(str(self.selected_folder))
        except OSError as e:
            messagebox.showerror("Scan failed", str(e))
            self.status_label.config(text="Scan failed.")
            return

        self._populate_tree()

    def _populate_tree(self):
        self.tree.delete(*self.tree.get_children())
        self.row_paths.clear()

        removable_count = 0
        total_removable_bytes = 0

        for group_id, (file_hash, paths) in enumerate(self.groups.items(), start=1):
            group_node = self.tree.insert(
                "", "end", text=f"Group {group_id} ({len(paths)} files)", open=True
            )
            for i, path in enumerate(paths):
                try:
                    size = path.stat().st_size
                except OSError:
                    size = 0
                is_keep = i == 0
                marker = KEEP if is_keep else CHECKED
                row_id = self.tree.insert(
                    group_node, "end", values=(marker, str(path), size)
                )
                self.row_paths[row_id] = (path, is_keep)
                if not is_keep:
                    removable_count += 1
                    total_removable_bytes += size

        mb = total_removable_bytes / (1024 * 1024)
        self.status_label.config(
            text=(
                f"Found {len(self.groups)} duplicate group(s), "
                f"{removable_count} removable file(s), "
                f"{mb:.2f} MB reclaimable."
            )
        )

    def _on_tree_click(self, event):
        region = self.tree.identify_region(event.x, event.y)
        if region != "cell":
            return
        column = self.tree.identify_column(event.x)
        row_id = self.tree.identify_row(event.y)
        if column != "#1" or row_id not in self.row_paths:
            return

        path, is_keep = self.row_paths[row_id]
        if is_keep:
            return  # the "keep" row for a group cannot be toggled for removal

        current = self.tree.set(row_id, "select")
        new_marker = UNCHECKED if current == CHECKED else CHECKED
        self.tree.set(row_id, "select", new_marker)

    def _get_selected_for_removal(self):
        return [path for row_id, (path, is_keep) in self.row_paths.items()
                if not is_keep and self.tree.set(row_id, "select") == CHECKED]

    def archive_selected(self):
        if not self.groups:
            messagebox.showinfo("Nothing to do", "Run a scan first.")
            return

        to_remove = self._get_selected_for_removal()
        if not to_remove:
            messagebox.showinfo("Nothing selected", "No files are checked for removal.")
            return

        archive_root = self.selected_folder / "archive" / datetime.now().strftime("%Y%m%d_%H%M%S")

        try:
            moves = archive_files(to_remove, archive_root)
        except OSError as e:
            messagebox.showerror("Archive failed", str(e))
            return

        removed_set = {orig for orig, _new in moves}
        report_path = self.selected_folder / "reports" / f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        write_report(self.groups, removed_set, report_path)

        total_bytes = 0
        for _orig, new_path in moves:
            try:
                total_bytes += new_path.stat().st_size
            except OSError:
                pass

        messagebox.showinfo(
            "Archive complete",
            f"Moved {len(moves)} file(s) ({total_bytes / (1024 * 1024):.2f} MB) to:\n{archive_root}\n\n"
            f"Report saved to:\n{report_path}",
        )

        # Re-scan to refresh the view now that files have moved.
        self.scan_folder()

    def export_report(self):
        if not self.groups:
            messagebox.showinfo("Nothing to export", "Run a scan first.")
            return

        default_name = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        report_path = filedialog.asksaveasfilename(
            title="Save report as",
            defaultextension=".csv",
            initialfile=default_name,
            filetypes=[("CSV files", "*.csv")],
        )
        if not report_path:
            return

        write_report(self.groups, set(), Path(report_path))
        messagebox.showinfo("Report saved", f"Report saved to:\n{report_path}")


def run_app():
    root = tk.Tk()
    DuplicateFinderApp(root)
    root.mainloop()
