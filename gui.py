
"""KeyForge's Tkinter interface. Run with: python gui.py"""

import tkinter as tk
from tkinter import ttk, messagebox

import KeyForge
import storage


class KeyForgeGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("KeyForge")
        self.root.geometry("680x560")
        self.root.minsize(620, 500)
        self.key = None

        self.service = tk.StringVar()
        self.username = tk.StringVar()
        self.password = tk.StringVar()
        self.length = tk.IntVar(value=10)
        self.search = tk.StringVar()
        self.password.trace_add("write", self.update_checklist)

        self.show_login()

    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_login(self):
        self.clear()
        setup = not KeyForge.master_exists()

        frame = ttk.Frame(self.root, padding=35)
        frame.pack(expand=True)

        ttk.Label(
            frame, text="KeyForge",
            font=("Arial", 24, "bold")
        ).pack(pady=12)

        ttk.Label(
            frame,
            text="Create a master password" if setup else "Unlock your vault"
        ).pack(pady=8)

        ttk.Label(frame, text="Master password").pack(anchor="w")
        master_entry = ttk.Entry(frame, width=34, show="*")
        master_entry.pack(pady=6)

        if setup:
            ttk.Label(
                frame, text="Confirm master password"
            ).pack(anchor="w")

            confirm_entry = ttk.Entry(frame, width=34, show="*")
            confirm_entry.pack(pady=6)

            def create_master():
                master = master_entry.get()

                if len(master) < 10:
                    messagebox.showerror(
                        "Invalid password",
                        "Choose a master password of at least 10 characters."
                    )
                    return

                if master != confirm_entry.get():
                    messagebox.showerror(
                        "Mismatch",
                        "Master passwords do not match."
                    )
                    return

                try:
                    KeyForge.save_master(master)
                    self.key = KeyForge.unlock_vault(master)
                except (OSError, ValueError) as error:
                    messagebox.showerror("Setup failed", str(error))
                    return

                if self.key is None:
                    messagebox.showerror(
                        "Setup failed",
                        "Could not unlock the new vault."
                    )
                    return

                self.show_vault()

            ttk.Button(
                frame, text="Create vault", command=create_master
            ).pack(pady=14)

            confirm_entry.bind(
                "<Return>", lambda event: create_master()
            )

        else:
            def login():
                try:
                    self.key = KeyForge.unlock_vault(master_entry.get())
                except (OSError, ValueError, KeyError) as error:
                    messagebox.showerror(
                        "Error",
                        f"Cannot open master configuration: {error}"
                    )
                    return

                if self.key is None:
                    messagebox.showerror(
                        "Access denied",
                        "Incorrect master password."
                    )
                    return

                self.show_vault()

            ttk.Button(
                frame, text="Unlock", command=login
            ).pack(pady=14)

            master_entry.bind(
                "<Return>", lambda event: login()
            )

    def show_vault(self):
        self.clear()

        top = ttk.Frame(self.root, padding=12)
        top.pack(fill="x")

        ttk.Label(
            top, text="KeyForge",
            font=("Arial", 20, "bold")
        ).pack(side="left")

        ttk.Button(
            top, text="Lock", command=self.lock
        ).pack(side="right")

        tabs = ttk.Notebook(self.root)
        tabs.pack(
            fill="both", expand=True,
            padx=12, pady=(0, 12)
        )

        create_tab = ttk.Frame(tabs, padding=18)
        saved_tab = ttk.Frame(tabs, padding=18)

        tabs.add(create_tab, text="Create password")
        tabs.add(saved_tab, text="Saved accounts")

        ttk.Label(
            create_tab, text="Service / website"
        ).pack(anchor="w")

        ttk.Entry(
            create_tab, textvariable=self.service
        ).pack(fill="x", pady=(0, 10))

        ttk.Label(
            create_tab, text="Username / email"
        ).pack(anchor="w")

        ttk.Entry(
            create_tab, textvariable=self.username
        ).pack(fill="x", pady=(0, 10))

        ttk.Label(
            create_tab, text="Password"
        ).pack(anchor="w")

        pw_row = ttk.Frame(create_tab)
        pw_row.pack(fill="x")

        self.password_entry = ttk.Entry(
            pw_row,
            textvariable=self.password,
            show="*"
        )
        self.password_entry.pack(
            side="left", fill="x", expand=True
        )

        self.revealing = False

        ttk.Button(
            pw_row,
            text="Show / Hide",
            command=self.toggle_password
        ).pack(side="left", padx=6)

        self.check_labels = {}

        requirements = {
            "length": "At least 10 characters",
            "upper": "Uppercase letter",
            "lower": "Lowercase letter",
            "number": "Number",
            "special": "Special character (!@#$%&*-_+?~.)"
        }

        checks = ttk.Frame(create_tab)
        checks.pack(fill="x", pady=12)

        for code, label in requirements.items():
            widget = tk.Label(
                checks,
                text="✗  " + label,
                fg="#b61b1b",
                anchor="w"
            )
            widget.pack(fill="x")
            self.check_labels[code] = (widget, label)

        self.update_checklist()

        buttons = ttk.Frame(create_tab)
        buttons.pack(fill="x", pady=7)

        ttk.Label(
            buttons, text="Length (10–20):"
        ).pack(side="left")

        ttk.Spinbox(
            buttons,
            from_=10,
            to=20,
            textvariable=self.length,
            width=5
        ).pack(side="left", padx=8)

        ttk.Button(
            buttons,
            text="Generate",
            command=self.generate
        ).pack(side="left", padx=8)

        ttk.Button(
            create_tab,
            text="Save account",
            command=self.save_account
        ).pack(anchor="w", pady=12)

        search_row = ttk.Frame(saved_tab)
        search_row.pack(fill="x", pady=(0, 10))

        ttk.Entry(
            search_row,
            textvariable=self.search
        ).pack(side="left", fill="x", expand=True)

        ttk.Button(
            search_row,
            text="Search",
            command=self.refresh_accounts
        ).pack(side="left", padx=5)

        ttk.Button(
            search_row,
            text="Show all",
            command=self.clear_search
        ).pack(side="left")

        self.accounts = ttk.Treeview(
            saved_tab,
            columns=("service", "username"),
            show="headings",
            height=10
        )

        self.accounts.heading("service", text="Service")
        self.accounts.heading("username", text="Username")
        self.accounts.column("service", width=200)
        self.accounts.column("username", width=280)
        self.accounts.pack(fill="both", expand=True)

        actions = ttk.Frame(saved_tab)
        actions.pack(fill="x", pady=10)

        ttk.Button(
            actions,
            text="Reveal password",
            command=self.reveal_account
        ).pack(side="left")

        ttk.Button(
            actions,
            text="Edit",
            command=self.edit_account
        ).pack(side="left", padx=7)

        ttk.Button(
            actions,
            text="Delete",
            command=self.delete_account
        ).pack(side="left")

        self.refresh_accounts()

    def update_checklist(self, *_):
        if not hasattr(self, "check_labels"):
            return

        results = KeyForge.check_password(self.password.get())

        for name, (widget, description) in self.check_labels.items():
            ok = results[name]
            widget.config(
                text=("✓  " if ok else "✗  ") + description,
                fg="#009b4b" if ok else "#b61b1b"
            )

    def toggle_password(self):
        self.revealing = not self.revealing
        self.password_entry.config(
            show="" if self.revealing else "*"
        )

    def generate(self):
        try:
            new_password = KeyForge.generate_password(self.length.get())
            self.password.set(new_password)
        except (ValueError, tk.TclError) as error:
            messagebox.showerror("Invalid length", str(error))

    def save_account(self):
        service = self.service.get().strip()
        username = self.username.get().strip()
        password = self.password.get()

        if not service or not username:
            messagebox.showerror(
                "Missing information",
                "Enter a service and username."
            )
            return

        if not all(KeyForge.check_password(password).values()):
            messagebox.showerror(
                "Invalid password",
                "Meet all five password requirements first."
            )
            return

        try:
            storage.add_or_update_credential(
                storage.Credential(service, username, password),
                self.key
            )

            self.password.set("")
            messagebox.showinfo(
                "Saved",
                "Account saved successfully."
            )
            self.refresh_accounts()

        except Exception as error:
            messagebox.showerror("Save failed", str(error))

    def clear_search(self):
        self.search.set("")
        self.refresh_accounts()

    def refresh_accounts(self):
        for item in self.accounts.get_children():
            self.accounts.delete(item)

        try:
            matches = storage.search_credential(
                self.search.get(), self.key
            )

            for account in matches:
                self.accounts.insert(
                    "", "end",
                    values=(account.service, account.username)
                )

        except Exception as error:
            messagebox.showerror("Read failed", str(error))

    def selected_account(self):
        selection = self.accounts.selection()

        if not selection:
            messagebox.showinfo(
                "Select an account",
                "Select a saved account first."
            )
            return None

        return self.accounts.item(selection[0], "values")

    def reveal_account(self):
        selected = self.selected_account()

        if not selected:
            return

        try:
            credentials = storage.load_data(self.key)

            for account in credentials:
                if (account.service, account.username) == tuple(selected):
                    messagebox.showinfo(
                        "Password",
                        f"{account.service}\nPassword: {account.password}"
                    )
                    return

        except Exception as error:
            messagebox.showerror("Read failed", str(error))

    def edit_account(self):
        selected = self.selected_account()

        if not selected:
            return

        try:
            credentials = storage.load_data(self.key)

            for account in credentials:
                if (account.service, account.username) == tuple(selected):
                    self.service.set(account.service)
                    self.username.set(account.username)
                    self.password.set(account.password)

                    messagebox.showinfo(
                        "Edit",
                        "Edit the fields in the Create password tab, "
                        "then click Save account."
                    )
                    return

        except Exception as error:
            messagebox.showerror("Read failed", str(error))

    def delete_account(self):
        selected = self.selected_account()

        if not selected:
            return

        if not messagebox.askyesno(
            "Confirm deletion",
            f"Delete {selected[0]} ({selected[1]})?"
        ):
            return

        try:
            storage.delete_credential(
                selected[0], selected[1], self.key
            )
            self.refresh_accounts()

        except Exception as error:
            messagebox.showerror("Delete failed", str(error))

    def lock(self):
        self.key = None
        self.password.set("")
        self.show_login()


if __name__ == "__main__":
    root = tk.Tk()
    KeyForgeGUI(root)
    root.mainloop()
