#!/usr/bin/env python3
"""
ProfileApp 2026 — Ultra Modern Edition (Fixed & Stable)
A stunning desktop profile manager designed and built by Shahrad Shokri.
- Sleek dark theme with red accents on black background
- Powered by ttkbootstrap (no custom theme creation)
- Full multi-select, WhatsApp sharing, modern UI
"""

import json
import os
import webbrowser
import urllib.parse
from datetime import datetime
import tkinter as tk
import ttkbootstrap as ttk
from tkinter import messagebox, simpledialog


DB_PATH = "profiles.json"
CREATOR_NAME = "Shahrad Shokri"


# ─── Utility Functions ───────────────────────────────────────────────
def load_profiles():
    if not os.path.exists(DB_PATH):
        return []
    try:
        with open(DB_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def save_profiles(profiles):
    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(profiles, f, indent=4, ensure_ascii=False)


def calculate_age(birth_year):
    return max(0, datetime.now().year - birth_year)


def get_generation(by):
    if 1965 <= by <= 1980: return "Gen X"
    if 1981 <= by <= 1996: return "Millennial"
    if 1997 <= by <= 2012: return "Gen Z"
    if by >= 2013: return "Gen Alpha"
    return "Silent / Boomer"


def get_career_phase(age):
    if age < 18: return "Student"
    if 18 <= age <= 24: return "Early Career / Student"
    if 25 <= age <= 40: return "Professional Growth"
    if 41 <= age <= 65: return "Senior / Leadership"
    return "Experienced / Retired"


# ─── Custom Dialog ───────────────────────────────────────────────────
class ProfileDialog(simpledialog.Dialog):
    def __init__(self, parent, profile=None, title="Profile"):
        self.profile = profile
        super().__init__(parent, title)

    def body(self, master):
        master.configure(bg="#0f0f1a")
        fields = ["First Name", "Last Name", "Birth Year", "Occupation", "National ID"]
        self.entries = {}
        for i, field in enumerate(fields):
            label = ttk.Label(master, text=field, font=("Segoe UI Variable", 11), foreground="#ff6699")
            label.grid(row=i, column=0, sticky="w", padx=20, pady=10)

            entry = ttk.Entry(master, width=30, bootstyle="secondary")
            entry.grid(row=i, column=1, padx=20, pady=10)
            self.entries[field] = entry

        if self.profile:
            self.entries["First Name"].insert(0, self.profile["first_name"])
            self.entries["Last Name"].insert(0, self.profile["last_name"])
            self.entries["Birth Year"].insert(0, str(self.profile["birth_year"]))
            self.entries["Occupation"].insert(0, self.profile["occupation"])
            if self.profile.get("national_id"):
                self.entries["National ID"].insert(0, self.profile["national_id"])

        return self.entries["First Name"]

    def validate(self):
        try:
            first = self.entries["First Name"].get().strip()
            last = self.entries["Last Name"].get().strip()
            year = int(self.entries["Birth Year"].get().strip())
            if not first or not last:
                raise ValueError
            if not (1900 <= year <= datetime.now().year):
                raise ValueError
            return True
        except Exception:
            messagebox.showerror("❌ Invalid Input", "Please enter:\n• Valid names\n• Birth year between 1900–present")
            return False

    def apply(self):
        first = self.entries["First Name"].get().strip().title()
        last = self.entries["Last Name"].get().strip().title()
        year = int(self.entries["Birth Year"].get().strip())
        occ = self.entries["Occupation"].get().strip()
        nid = self.entries["National ID"].get().strip() or None

        age = calculate_age(year)
        self.result = {
            "id": self.profile["id"] if self.profile else datetime.now().strftime("%Y%m%d%H%M%S"),
            "first_name": first,
            "last_name": last,
            "full_name": f"{first} {last}",
            "birth_year": year,
            "age": age,
            "occupation": occ,
            "national_id": nid,
            "generation": get_generation(year),
            "career_phase": get_career_phase(age),
            "created_at": self.profile["created_at"] if self.profile else datetime.now().isoformat()
        }


# ─── Main App ────────────────────────────────────────────────────────
class ProfileApp2026:
    def __init__(self, root):
        self.root = root
        self.root.title("💼 ProfileApp 2026 — by Shahrad Shokri")
        self.root.geometry("950x700")
        self.root.minsize(850, 600)

        # Use built-in 'darkly' theme (no custom theme name)
        style = ttk.Style("darkly")

        # Customize colors to match your red-on-black vision
        style.configure("TButton", font=("Segoe UI Variable", 10, "bold"), padding=6)
        style.configure("Treeview",
                        background="#12121c",
                        foreground="white",
                        fieldbackground="#12121c",
                        font=("Segoe UI Variable", 10),
                        rowheight=32)
        style.configure("Treeview.Heading",
                        background="#1e1e2d",
                        foreground="#ff4da6",  # Vibrant red-pink
                        font=("Segoe UI Variable", 10, "bold"))
        style.map("Treeview", background=[("selected", "#5a1f3a")])

        self.root.configure(bg="#0f0f1a")

        # Header
        header = ttk.Frame(root)
        header.pack(fill=tk.X, padx=30, pady=(25, 15))

        title = ttk.Label(
            header,
            text="👤 Personal Profile Manager",
            font=("Segoe UI Variable", 22, "bold"),
            foreground="#ff4da6"
        )
        title.pack()

        subtitle = ttk.Label(
            header,
            text=f"Designed & Built by {CREATOR_NAME} • Store, manage, and share profiles instantly",
            font=("Segoe UI Variable", 11),
            foreground="#b0b0d0"
        )
        subtitle.pack()

        # Button bar
        btn_card = ttk.Frame(root, padding=15)
        btn_card.pack(pady=15, padx=30, fill=tk.X)

        buttons_config = [
            ("➕ Add", self.add_profile, "success"),
            ("🔄 Refresh", self.load_table, "info"),
            ("👁️ View", self.view_profile, "primary"),
            ("✏️ Edit", self.edit_profile, "warning"),
            ("🗑️ Delete", self.delete_profile, "danger"),
            ("📲 Send Selected", self.send_selected_to_whatsapp, "info"),
            ("📤 Send All", self.send_all_to_whatsapp, "dark")
        ]

        for text, cmd, bootstyle in buttons_config:
            btn = ttk.Button(btn_card, text=text, command=cmd, bootstyle=bootstyle)
            btn.pack(side=tk.LEFT, padx=6, ipadx=8)

        # Treeview
        tree_frame = ttk.Frame(root, padding=10)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=(0, 20))

        columns = ("ID", "Full Name", "Age", "Occupation", "Generation", "Career Phase")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", selectmode="extended")
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor=tk.CENTER, minwidth=100)
        self.tree.column("Full Name", width=240, anchor=tk.W)
        self.tree.column("Occupation", width=190, anchor=tk.W)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        self.load_table()

        # Footer
        footer = ttk.Label(
            root,
            text=f"© 2026 {CREATOR_NAME} — All rights reserved",
            font=("Segoe UI Variable", 9),
            foreground="#707090"
        )
        footer.pack(side=tk.BOTTOM, pady=10)

    def load_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        profiles = load_profiles()
        for p in profiles:
            self.tree.insert("", tk.END, values=(
                p["id"],
                p["full_name"],
                p["age"],
                p["occupation"],
                p["generation"],
                p["career_phase"]
            ))

    def get_selected_ids(self):
        selected = self.tree.selection()
        if not selected:
            return None
        return [self.tree.item(item)["values"][0] for item in selected]

    def add_profile(self):
        dialog = ProfileDialog(self.root, title="➕ Add New Profile")
        if hasattr(dialog, 'result') and dialog.result:
            profiles = load_profiles()
            profiles.append(dialog.result)
            save_profiles(profiles)
            self.load_table()

    def view_profile(self):
        ids = self.get_selected_ids()
        if not ids:
            messagebox.showwarning("⚠️ Warning", "Please select a profile.")
            return
        pid = ids[0]
        profiles = load_profiles()
        for p in profiles:
            if p["id"] == pid:
                details = "\n".join([
                    f"{k.replace('_', ' ').title()}: {v or '—'}"
                    for k, v in p.items()
                    if k not in ("id", "created_at")
                ])
                messagebox.showinfo("📄 Profile Details", details)
                return

    def edit_profile(self):
        ids = self.get_selected_ids()
        if not ids:
            messagebox.showwarning("⚠️ Warning", "Please select a profile to edit.")
            return
        if len(ids) > 1:
            messagebox.showinfo("ℹ️ Info", "Editing only the first selected profile.")
        pid = ids[0]
        profiles = load_profiles()
        for i, p in enumerate(profiles):
            if p["id"] == pid:
                dialog = ProfileDialog(self.root, profile=p, title="✏️ Edit Profile")
                if hasattr(dialog, 'result') and dialog.result:
                    profiles[i] = dialog.result
                    save_profiles(profiles)
                    self.load_table()
                return

    def delete_profile(self):
        ids = self.get_selected_ids()
        if not ids:
            messagebox.showwarning("⚠️ Warning", "Please select profile(s) to delete.")
            return
        if messagebox.askyesno("❓ Confirm Deletion", f"Delete {len(ids)} profile(s)?\nThis cannot be undone."):
            profiles = [p for p in load_profiles() if p["id"] not in ids]
            save_profiles(profiles)
            self.load_table()

    def _format_profile_for_whatsapp(self, profile):
        return (
            f"👤 *{profile['full_name']}*\n"
            f"   Age: {profile['age']}\n"
            f"   Birth: {profile['birth_year']}\n"
            f"   Job: {profile['occupation']}\n"
            f"   Gen: {profile['generation']}\n"
            f"   Phase: {profile['career_phase']}\n"
        )

    def _send_to_whatsapp(self, message_body):
        number = simpledialog.askstring(
            "📱 WhatsApp Share",
            "Enter recipient's WhatsApp number (with country code):\nExample: +989151234567",
            initialvalue="+98915..."
        )
        if not number or not number.strip().startswith("+"):
            messagebox.showwarning("⚠️ Invalid", "Number must start with '+' (e.g., +98915...)")
            return

        clean_number = "".join(filter(str.isdigit, number))
        if len(clean_number) < 10:
            messagebox.showerror("❌ Error", "Invalid phone number length.")
            return

        full_message = (
            "💼 *Profile(s) from ProfileApp 2026*\n"
            "━━━━━━━━━━━━━━\n"
            f"{message_body}\n"
            "━━━━━━━━━━━━━━\n"
            f"Sent by {CREATOR_NAME}'s ProfileApp 2026"
        )

        encoded_msg = urllib.parse.quote(full_message)
        wa_url = f"https://api.whatsapp.com/send?phone={clean_number}&text={encoded_msg}"

        try:
            webbrowser.open(wa_url)
            messagebox.showinfo("✅ WhatsApp", f"Opening chat with:\n{number}\n\n— {CREATOR_NAME}")
        except Exception as e:
            messagebox.showerror("❌ Error", f"Failed to open WhatsApp:\n{str(e)}")

    def send_selected_to_whatsapp(self):
        ids = self.get_selected_ids()
        if not ids:
            messagebox.showwarning("⚠️ Warning", "Please select at least one profile.")
            return

        profiles = load_profiles()
        selected_profiles = [p for p in profiles if p["id"] in ids]
        message = "\n".join(self._format_profile_for_whatsapp(p) for p in selected_profiles)
        self._send_to_whatsapp(message)

    def send_all_to_whatsapp(self):
        profiles = load_profiles()
        if not profiles:
            messagebox.showwarning("📭 Empty", "No profiles to send.")
            return

        if not messagebox.askyesno("📤 Send All", f"Send all {len(profiles)} profiles via WhatsApp?"):
            return

        message = "\n".join(self._format_profile_for_whatsapp(p) for p in profiles)
        self._send_to_whatsapp(message)


# ─── Run App ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    root = ttk.Window(themename="darkly")  # ← Only built-in theme
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass
    app = ProfileApp2026(root)
    root.mainloop()