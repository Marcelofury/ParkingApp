import tkinter as tk


def toast(root, text, bg='#1e88e5', duration=1800):
    """Show a small non-blocking toast notification."""
    t = tk.Toplevel(root)
    t.overrideredirect(True)
    t.config(bg=bg)
    # position near top-left of main window
    try:
        x = root.winfo_rootx() + 20
        y = root.winfo_rooty() + 20
    except Exception:
        x, y = 50, 50
    t.geometry(f'+{x}+{y}')
    lbl = tk.Label(t, text=text, bg=bg, fg='white', font=('Segoe UI', 10, 'bold'), padx=8, pady=4)
    lbl.pack()
    t.after(duration, t.destroy)