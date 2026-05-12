import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector

# =========================================
# MYSQL CONNECTION (UNCHANGED)
# =========================================
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password=""
)

cursor = db.cursor()

cursor.execute("CREATE DATABASE IF NOT EXISTS expense_tracker")
cursor.execute("USE expense_tracker")

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS categories(
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS expenses(
    id INT AUTO_INCREMENT PRIMARY KEY,
    user VARCHAR(100),
    category VARCHAR(100),
    amount DOUBLE
)
""")

db.commit()

# =========================================
# THEME COLORS — Tech Purple Dark
# =========================================
BG          = "#0b0614"
BG_2        = "#120a22"
CARD        = "#1a1033"
CARD_2      = "#241446"

SIDEBAR     = "#100820"
SIDEBAR_HV  = "#1e1040"
SIDEBAR_SEL = "#2a1560"

ACCENT      = "#a78bfa"   # violet — Update button / highlights
ACCENT_2    = "#c4b5fd"   # soft lavender — labels / headings
HOVER       = "#7c3aed"

TEXT        = "#f3f4f6"
MUTED       = "#a1a1aa"

# Light-palette action buttons
SUCCESS     = "#4ade80"   # mint green  — Add
DANGER      = "#f87171"   # coral red   — Delete
PURPLE      = "#d8b4fe"   # lavender    — Total
GRAY        = "#94a3b8"   # cool slate  — Clear

# Hover shades
SUCCESS_HV  = "#86efac"
DANGER_HV   = "#fca5a5"
PURPLE_HV   = "#e9d5ff"
GRAY_HV     = "#cbd5e1"
ACCENT_HV   = "#c4b5fd"

# Dark text for light buttons
BTN_FG      = "#1e1033"

# Input fields — off-white / light purple tint
INPUT_BG    = "#f0ebff"
INPUT_FG    = "#1e1033"
INPUT_BORDER= "#c4b5fd"

FONT_TITLE  = ("Segoe UI", 18, "bold")
FONT_NAV    = ("Segoe UI", 11, "bold")
FONT_TEXT   = ("Segoe UI", 10)
FONT_SMALL  = ("Segoe UI", 9)
FONT_LOGO   = ("Segoe UI", 14, "bold")
FONT_LABEL  = ("Segoe UI", 9, "bold")

# =========================================
# ROOT WINDOW
# =========================================
root = tk.Tk()
root.title("Expense Tracker Pro")
root.configure(bg=BG)

w, h = 1280, 760
root.update_idletasks()
x = (root.winfo_screenwidth()  // 2) - (w // 2)
y = (root.winfo_screenheight() // 2) - (h // 2)
root.geometry(f"{w}x{h}+{x}+{y}")

# =========================================
# GLOBAL STYLE
# =========================================
style = ttk.Style()
style.theme_use("clam")

style.configure("Treeview",
    background=CARD, fieldbackground=CARD, foreground=TEXT,
    rowheight=32, borderwidth=0, font=("Segoe UI", 10))
style.configure("Treeview.Heading",
    background=CARD_2, foreground=ACCENT_2,
    font=("Segoe UI", 10, "bold"), relief="flat", padding=6)
style.map("Treeview",
    background=[("selected", "#3b1d80")],
    foreground=[("selected", TEXT)])

style.configure("TCombobox",
    fieldbackground=INPUT_BG, background=INPUT_BG,
    foreground=INPUT_FG, selectbackground=ACCENT,
    selectforeground="#ffffff", arrowcolor=ACCENT,
    font=("Segoe UI", 10), padding=5)
style.map("TCombobox",
    fieldbackground=[("readonly", INPUT_BG)],
    foreground=[("readonly", INPUT_FG)],
    background=[("readonly", INPUT_BG)])

style.configure("Vertical.TScrollbar",
    background=CARD_2, troughcolor=CARD,
    arrowcolor=ACCENT_2, borderwidth=0)

# =========================================
# HELPER WIDGETS
# =========================================
HOVER_MAP = {
    SUCCESS: SUCCESS_HV,
    DANGER:  DANGER_HV,
    PURPLE:  PURPLE_HV,
    GRAY:    GRAY_HV,
    ACCENT:  ACCENT_HV,
}

def btn(parent, text, color, cmd, width=10):
    hc = HOVER_MAP.get(color, ACCENT_HV)
    b = tk.Button(
        parent, text=text, command=cmd,
        bg=color, fg=BTN_FG,
        font=("Segoe UI", 10, "bold"),
        relief="flat", cursor="hand2",
        activebackground=hc, activeforeground=BTN_FG,
        padx=16, pady=8, bd=0, width=width
    )
    b.bind("<Enter>", lambda e, b=b, hc=hc: b.config(bg=hc))
    b.bind("<Leave>", lambda e, b=b, c=color: b.config(bg=c))
    return b

def styled_entry(parent, width=30):
    return tk.Entry(
        parent, width=width,
        font=("Segoe UI", 10),
        bg=INPUT_BG, fg=INPUT_FG,
        insertbackground=ACCENT,
        relief="flat", bd=0,
        highlightthickness=2,
        highlightbackground=INPUT_BORDER,
        highlightcolor=ACCENT
    )

def form_label(parent, text):
    return tk.Label(parent, text=text,
        font=FONT_LABEL, bg=CARD, fg=MUTED)

def section_badge(parent, text):
    tk.Label(parent, text=f"  {text}  ",
        font=("Segoe UI", 8, "bold"),
        bg=CARD_2, fg=ACCENT_2,
        padx=6, pady=3
    ).pack(anchor="w", pady=(0, 14))

def make_table(parent, columns, col_widths):
    frame = tk.Frame(parent, bg=CARD)
    frame.pack(fill="both", expand=True, padx=24, pady=(0, 20))
    tree = ttk.Treeview(frame, columns=columns, show="headings")
    for col in columns:
        w_ = col_widths.get(col, 140)
        anch = "center" if col in ("ID", "Amount") else "w"
        tree.heading(col, text=col)
        tree.column(col, width=w_, anchor=anch, minwidth=w_)
    sb = ttk.Scrollbar(frame, orient="vertical",
        command=tree.yview, style="Vertical.TScrollbar")
    tree.configure(yscroll=sb.set)
    sb.pack(side="right", fill="y", padx=(0, 4), pady=8)
    tree.pack(fill="both", expand=True, padx=8, pady=8)
    return frame, tree

# =========================================
# LAYOUT — SIDEBAR + CONTENT
# =========================================
main_frame = tk.Frame(root, bg=BG)
main_frame.pack(fill="both", expand=True)

# ── SIDEBAR ──────────────────────────────
sidebar = tk.Frame(main_frame, bg=SIDEBAR, width=230)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

logo_frame = tk.Frame(sidebar, bg=SIDEBAR, pady=24)
logo_frame.pack(fill="x")
tk.Label(logo_frame, text="💸 ExpenseTracker",
    font=FONT_LOGO, bg=SIDEBAR, fg=TEXT).pack(padx=18, anchor="w")
tk.Label(logo_frame, text="Pro Edition",
    font=FONT_SMALL, bg=SIDEBAR, fg=ACCENT_2).pack(padx=20, anchor="w", pady=(2,0))
tk.Frame(sidebar, bg=CARD_2, height=1).pack(fill="x")

# ── CONTENT AREA ─────────────────────────
content_area = tk.Frame(main_frame, bg=BG)
content_area.pack(side="left", fill="both", expand=True)

content_header = tk.Frame(content_area, bg=BG_2, height=60)
content_header.pack(fill="x")
content_header.pack_propagate(False)

page_title_var = tk.StringVar(value="Users")
page_sub_var   = tk.StringVar(value="Manage application users")

tk.Label(content_header, textvariable=page_title_var,
    font=FONT_TITLE, bg=BG_2, fg=TEXT).pack(side="left", padx=26, pady=14)
tk.Label(content_header, textvariable=page_sub_var,
    font=FONT_SMALL, bg=BG_2, fg=MUTED).pack(side="left", pady=20)

tk.Frame(content_area, bg=ACCENT, height=2).pack(fill="x")

page_container = tk.Frame(content_area, bg=BG)
page_container.pack(fill="both", expand=True)

# =========================================
# PAGE MANAGEMENT
# =========================================
pages = {}
nav_buttons = []

def show_page(name, title, sub, nav_btn):
    for p in pages.values():
        p.pack_forget()
    pages[name].pack(fill="both", expand=True)
    page_title_var.set(title)
    page_sub_var.set(sub)
    for b, _ in nav_buttons:
        b.config(bg=SIDEBAR, fg=MUTED)
    nav_btn.config(bg=SIDEBAR_SEL, fg=TEXT)

# =========================================
# USERS PAGE
# =========================================
user_page = tk.Frame(page_container, bg=BG)
pages["users"] = user_page

u_form = tk.Frame(user_page, bg=CARD, pady=20, padx=24)
u_form.pack(fill="x", padx=24, pady=(22, 10))
section_badge(u_form, "USER DETAILS")

u_fields = tk.Frame(u_form, bg=CARD)
u_fields.pack(fill="x", pady=(0, 16))
form_label(u_fields, "Full Name").grid(row=0, column=0, sticky="w", padx=(0,12), pady=4)
user_entry = styled_entry(u_fields, width=44)
user_entry.grid(row=0, column=1, sticky="w")

ubtn_row = tk.Frame(u_form, bg=CARD)
ubtn_row.pack(anchor="w")

selected_user_id = None

def refresh_users():
    user_tree.delete(*user_tree.get_children())
    cursor.execute("SELECT * FROM users")
    for row in cursor.fetchall():
        user_tree.insert("", "end", values=row)

def add_user():
    if user_entry.get().strip() == "":
        return
    cursor.execute("INSERT INTO users(name) VALUES(%s)", (user_entry.get(),))
    db.commit()
    refresh_users()
    refresh_dropdowns()
    user_entry.delete(0, tk.END)

def select_user(event):
    global selected_user_id
    item = user_tree.focus()
    if item:
        v = user_tree.item(item, "values")
        selected_user_id = v[0]
        user_entry.delete(0, tk.END)
        user_entry.insert(0, v[1])

def update_user():
    global selected_user_id
    if selected_user_id is None:
        return
    cursor.execute("UPDATE users SET name=%s WHERE id=%s",
                   (user_entry.get(), selected_user_id))
    db.commit()
    refresh_users()
    refresh_dropdowns()

def delete_user():
    global selected_user_id
    if selected_user_id is None:
        return
    cursor.execute("DELETE FROM users WHERE id=%s", (selected_user_id,))
    db.commit()
    refresh_users()
    refresh_dropdowns()

def clear_user():
    user_entry.delete(0, tk.END)

btn(ubtn_row, "Add",    SUCCESS, add_user).pack(side="left", padx=(0,6))
btn(ubtn_row, "Update", ACCENT,  update_user).pack(side="left", padx=(0,6))
btn(ubtn_row, "Delete", DANGER,  delete_user).pack(side="left", padx=(0,6))
btn(ubtn_row, "Clear",  GRAY,    clear_user).pack(side="left")

tk.Label(user_page, text="ALL USERS", font=FONT_LABEL,
    bg=BG, fg=MUTED).pack(anchor="w", padx=24, pady=(6,2))
_, user_tree = make_table(user_page,
    columns=("ID", "Name"),
    col_widths={"ID": 80, "Name": 480})
user_tree.bind("<<TreeviewSelect>>", select_user)

# =========================================
# CATEGORIES PAGE
# =========================================
cat_page = tk.Frame(page_container, bg=BG)
pages["categories"] = cat_page

c_form = tk.Frame(cat_page, bg=CARD, pady=20, padx=24)
c_form.pack(fill="x", padx=24, pady=(22, 10))
section_badge(c_form, "CATEGORY DETAILS")

c_fields = tk.Frame(c_form, bg=CARD)
c_fields.pack(fill="x", pady=(0, 16))
form_label(c_fields, "Category Name").grid(row=0, column=0, sticky="w", padx=(0,12), pady=4)
cat_entry = styled_entry(c_fields, width=44)
cat_entry.grid(row=0, column=1, sticky="w")

cbtn_row = tk.Frame(c_form, bg=CARD)
cbtn_row.pack(anchor="w")

selected_cat_id = None

def refresh_categories():
    cat_tree.delete(*cat_tree.get_children())
    cursor.execute("SELECT * FROM categories")
    for row in cursor.fetchall():
        cat_tree.insert("", "end", values=row)

def add_category():
    if cat_entry.get().strip() == "":
        return
    cursor.execute("INSERT INTO categories(name) VALUES(%s)", (cat_entry.get(),))
    db.commit()
    refresh_categories()
    refresh_dropdowns()
    cat_entry.delete(0, tk.END)

def select_cat(event):
    global selected_cat_id
    item = cat_tree.focus()
    if item:
        v = cat_tree.item(item, "values")
        selected_cat_id = v[0]
        cat_entry.delete(0, tk.END)
        cat_entry.insert(0, v[1])

def update_cat():
    global selected_cat_id
    if selected_cat_id is None:
        return
    cursor.execute("UPDATE categories SET name=%s WHERE id=%s",
                   (cat_entry.get(), selected_cat_id))
    db.commit()
    refresh_categories()
    refresh_dropdowns()

def delete_cat():
    global selected_cat_id
    if selected_cat_id is None:
        return
    cursor.execute("DELETE FROM categories WHERE id=%s", (selected_cat_id,))
    db.commit()
    refresh_categories()
    refresh_dropdowns()

def clear_cat():
    cat_entry.delete(0, tk.END)

btn(cbtn_row, "Add",    SUCCESS, add_category).pack(side="left", padx=(0,6))
btn(cbtn_row, "Update", ACCENT,  update_cat).pack(side="left", padx=(0,6))
btn(cbtn_row, "Delete", DANGER,  delete_cat).pack(side="left", padx=(0,6))
btn(cbtn_row, "Clear",  GRAY,    clear_cat).pack(side="left")

tk.Label(cat_page, text="ALL CATEGORIES", font=FONT_LABEL,
    bg=BG, fg=MUTED).pack(anchor="w", padx=24, pady=(6,2))
_, cat_tree = make_table(cat_page,
    columns=("ID", "Category"),
    col_widths={"ID": 80, "Category": 480})
cat_tree.bind("<<TreeviewSelect>>", select_cat)

# =========================================
# EXPENSES PAGE
# =========================================
expense_page = tk.Frame(page_container, bg=BG)
pages["expenses"] = expense_page

e_form = tk.Frame(expense_page, bg=CARD, pady=20, padx=24)
e_form.pack(fill="x", padx=24, pady=(22, 10))
section_badge(e_form, "EXPENSE DETAILS")

e_fields = tk.Frame(e_form, bg=CARD)
e_fields.pack(fill="x", pady=(0, 16))

form_label(e_fields, "User").grid(      row=0, column=0, sticky="w", padx=(0,12), pady=(0,10))
form_label(e_fields, "Category").grid(  row=1, column=0, sticky="w", padx=(0,12), pady=(0,10))
form_label(e_fields, "Amount (৳)").grid(row=2, column=0, sticky="w", padx=(0,12))

user_box  = ttk.Combobox(e_fields, state="readonly", width=38, font=("Segoe UI", 10))
cat_box   = ttk.Combobox(e_fields, state="readonly", width=38, font=("Segoe UI", 10))
amt_entry = styled_entry(e_fields, width=40)

user_box.grid( row=0, column=1, sticky="w", pady=(0,10))
cat_box.grid(  row=1, column=1, sticky="w", pady=(0,10))
amt_entry.grid(row=2, column=1, sticky="w")

ebtn_row = tk.Frame(e_form, bg=CARD)
ebtn_row.pack(anchor="w", pady=(16,0))

selected_exp_id = None

def refresh_expenses():
    exp_tree.delete(*exp_tree.get_children())
    cursor.execute("SELECT * FROM expenses")
    for row in cursor.fetchall():
        exp_tree.insert("", "end", values=row)

def refresh_dropdowns():
    cursor.execute("SELECT name FROM users")
    user_box["values"] = [u[0] for u in cursor.fetchall()]
    cursor.execute("SELECT name FROM categories")
    cat_box["values"]  = [c[0] for c in cursor.fetchall()]

def add_expense():
    if user_box.get() == "" or cat_box.get() == "" or amt_entry.get().strip() == "":
        return
    cursor.execute("INSERT INTO expenses(user,category,amount) VALUES(%s,%s,%s)",
                   (user_box.get(), cat_box.get(), amt_entry.get()))
    db.commit()
    refresh_expenses()
    amt_entry.delete(0, tk.END)

def select_expense(event):
    global selected_exp_id
    item = exp_tree.focus()
    if item:
        v = exp_tree.item(item, "values")
        selected_exp_id = v[0]
        user_box.set(v[1])
        cat_box.set(v[2])
        amt_entry.delete(0, tk.END)
        amt_entry.insert(0, v[3])

def delete_expense():
    global selected_exp_id
    if selected_exp_id is None:
        return
    cursor.execute("DELETE FROM expenses WHERE id=%s", (selected_exp_id,))
    db.commit()
    refresh_expenses()

def total_expense():
    user = user_box.get()
    cursor.execute("SELECT SUM(amount) FROM expenses WHERE user=%s", (user,))
    total = cursor.fetchone()[0]
    if total is None:
        total = 0
    messagebox.showinfo("Total Expense", f"{user} Total Expense = ৳ {total:.2f}")

def clear_expense():
    user_box.set("")
    cat_box.set("")
    amt_entry.delete(0, tk.END)

btn(ebtn_row, "Add",    SUCCESS, add_expense).pack(side="left", padx=(0,6))
btn(ebtn_row, "Delete", DANGER,  delete_expense).pack(side="left", padx=(0,6))
btn(ebtn_row, "Total",  PURPLE,  total_expense).pack(side="left", padx=(0,6))
btn(ebtn_row, "Clear",  GRAY,    clear_expense).pack(side="left")

tk.Label(expense_page, text="ALL EXPENSES", font=FONT_LABEL,
    bg=BG, fg=MUTED).pack(anchor="w", padx=24, pady=(6,2))
_, exp_tree = make_table(expense_page,
    columns=("ID", "User", "Category", "Amount"),
    col_widths={"ID": 60, "User": 210, "Category": 210, "Amount": 130})
exp_tree.bind("<<TreeviewSelect>>", select_expense)

# =========================================
# SIDEBAR NAV BUTTONS
# =========================================
NAV_ITEMS = [
    ("👤  Users",      "users",      "Users",      "Manage application users"),
    ("🏷️  Categories", "categories", "Categories", "Manage expense categories"),
    ("💰  Expenses",   "expenses",   "Expenses",   "Track and manage expenses"),
]

tk.Frame(sidebar, bg=SIDEBAR, height=10).pack()

for label, page_key, title, sub in NAV_ITEMS:
    b = tk.Button(
        sidebar, text=label,
        font=FONT_NAV, bg=SIDEBAR, fg=MUTED,
        activebackground=SIDEBAR_SEL, activeforeground=TEXT,
        relief="flat", bd=0,
        padx=20, pady=13,
        cursor="hand2", anchor="w"
    )
    b.pack(fill="x")
    nav_buttons.append((b, page_key))

    def make_cmd(pk, t, s, button):
        return lambda: show_page(pk, t, s, button)
    b.config(command=make_cmd(page_key, title, sub, b))

    def on_enter(e, button=b):
        if button.cget("bg") != SIDEBAR_SEL:
            button.config(bg=SIDEBAR_HV, fg=TEXT)
    def on_leave(e, button=b):
        if button.cget("bg") != SIDEBAR_SEL:
            button.config(bg=SIDEBAR, fg=MUTED)
    b.bind("<Enter>", on_enter)
    b.bind("<Leave>", on_leave)

# Sidebar footer
tk.Frame(sidebar, bg=SIDEBAR).pack(fill="y", expand=True)
tk.Frame(sidebar, bg=CARD_2, height=1).pack(fill="x")
tk.Label(sidebar, text="v2.0  •  Expense Tracker Pro",
    font=("Segoe UI", 8), bg=SIDEBAR, fg=GRAY).pack(pady=14)

# =========================================
# INIT
# =========================================
refresh_users()
refresh_categories()
refresh_expenses()
refresh_dropdowns()

first_btn = nav_buttons[0][0]
show_page("users", "Users", "Manage application users", first_btn)

root.mainloop()