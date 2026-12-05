"""
Password Toolkit - Sliding GUI Wizard
--------------------------------------
Maximized-window GUI where each selection animates into the next screen
(slide-left / slide-right transitions), built with CustomTkinter.

Requirements:
    pip install customtkinter

Run:
    python password_toolkit_slides.py
"""

import string
import re
import secrets
import tkinter as tk
import customtkinter as ctk

# ------------------------------------------------------------------
# THEME
# ------------------------------------------------------------------
BG_COLOR = "#0d0b1a"
CARD_COLOR = "#161329"
CARD_COLOR_SOFT = "#1b1638"
CARD_BORDER = "#2e2757"
INDIGO = "#6366f1"
VIOLET = "#8b5cf6"
CYAN = "#22d3ee"
PINK = "#ec4899"
TEXT_MAIN = "#f1f0fb"
TEXT_MUTED = "#a3a0c2"
DANGER = "#f87171"
SUCCESS = "#34d399"
WARNING = "#fbbf24"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

FONT_TITLE = ("Segoe UI", 44, "bold")
FONT_SUBTITLE = ("Segoe UI", 16)
FONT_LABEL = ("Segoe UI", 18, "bold")
FONT_BODY = ("Segoe UI", 15)
FONT_MONO = ("Consolas", 25, "bold")

STRENGTH_COLORS = {"Weak": DANGER, "Medium": WARNING, "Strong": CYAN, "Very Strong": SUCCESS}
STRENGTH_ICONS = {"Weak": "⚠", "Medium": "◐", "Strong": "◕", "Very Strong": "●"}

CHAR_TYPE_META = {
    "lower": ("🔡", "Lowercase (a-z)"),
    "upper": ("🔠", "Uppercase (A-Z)"),
    "digits": ("🔢", "Numbers (0-9)"),
    "special": ("✦", "Special (!@#$%)"),
}


# ------------------------------------------------------------------
# CORE LOGIC (secure RNG via `secrets`)
# ------------------------------------------------------------------
def generate_password(length, use_lower, use_upper, use_digits, use_special):
    lower = string.ascii_lowercase
    upper = string.ascii_uppercase
    digits = string.digits
    symbols = "!@#$%^&*()-_=+[]{};:,.<>?/"

    pool = ""
    required_chars = []

    if use_lower:
        pool += lower
        required_chars.append(secrets.choice(lower))
    if use_upper:
        pool += upper
        required_chars.append(secrets.choice(upper))
    if use_digits:
        pool += digits
        required_chars.append(secrets.choice(digits))
    if use_special:
        pool += symbols
        required_chars.append(secrets.choice(symbols))

    if not pool:
        return None

    remaining_length = max(length - len(required_chars), 0)
    password = required_chars + [secrets.choice(pool) for _ in range(remaining_length)]

    for i in range(len(password) - 1, 0, -1):
        j = secrets.randbelow(i + 1)
        password[i], password[j] = password[j], password[i]

    return ''.join(password)


def check_password_strength(password):
    mistakes = []
    suggestions = []
    score = 0
    length = len(password)

    if length < 8:
        mistakes.append("Password is too short (less than 8 characters).")
        suggestions.append("Use at least 8-12 characters, ideally 16+.")
    elif length < 12:
        score += 1
        suggestions.append("Consider using 12+ characters for better security.")
    else:
        score += 2

    if not re.search(r"[a-z]", password):
        mistakes.append("No lowercase letters found.")
        suggestions.append("Add lowercase letters (a-z).")
    else:
        score += 1

    if not re.search(r"[A-Z]", password):
        mistakes.append("No uppercase letters found.")
        suggestions.append("Add uppercase letters (A-Z).")
    else:
        score += 1

    if not re.search(r"[0-9]", password):
        mistakes.append("No digits found.")
        suggestions.append("Add numbers (0-9).")
    else:
        score += 1

    if not re.search(r"[!@#$%^&*()\-_=+\[\]{};:,.<>?/]", password):
        mistakes.append("No special characters found.")
        suggestions.append("Add special characters (!@#$%^&* etc.).")
    else:
        score += 1

    if re.search(r"(.)\1{2,}", password):
        mistakes.append("Contains repeated characters (e.g., 'aaa', '111').")
        suggestions.append("Avoid repeating the same character multiple times in a row.")
        score -= 1

    common_patterns = ["1234", "abcd", "password", "qwerty", "admin", "letmein"]
    lowered = password.lower()
    for pattern in common_patterns:
        if pattern in lowered:
            mistakes.append(f"Contains a common/predictable pattern: '{pattern}'.")
            suggestions.append("Avoid common words, keyboard patterns, and dictionary words.")
            score -= 1
            break

    if re.search(r"(012|123|234|345|456|567|678|789|890)", password):
        mistakes.append("Contains sequential numbers (e.g., '123').")
        suggestions.append("Avoid sequential number patterns.")
        score -= 1

    if re.search(r"(abc|bcd|cde|def|xyz)", lowered):
        mistakes.append("Contains sequential letters (e.g., 'abc').")
        suggestions.append("Avoid sequential letter patterns.")
        score -= 1

    if score <= 2:
        strength_label = "Weak"
    elif score <= 4:
        strength_label = "Medium"
    elif score <= 5:
        strength_label = "Strong"
    else:
        strength_label = "Very Strong"

    return strength_label, mistakes, suggestions, score


# ------------------------------------------------------------------
# SLIDING CONTAINER (handles the animated slide-in / slide-out)
# ------------------------------------------------------------------
class SlidingContainer(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.slides = {}
        self.current = None
        self._animating = False

    def register(self, name, frame):
        frame.place(relx=1.5, rely=0, relwidth=1, relheight=1)
        self.slides[name] = frame

    def show_first(self, name):
        self.current = name
        self.slides[name].place(relx=0, rely=0, relwidth=1, relheight=1)
        self.slides[name].lift()

    def go_to(self, name, direction=1, steps=18, delay=10):
        if self._animating or name == self.current:
            return
        self._animating = True

        old = self.slides[self.current]
        new = self.slides[name]
        start_new_x = 1.0 * direction
        new.place(relx=start_new_x, rely=0, relwidth=1, relheight=1)
        new.lift()

        def ease(t):
            return t * t * (3 - 2 * t)  # smoothstep easing

        def animate(i=0):
            t = ease(i / steps)
            old_x = -1.0 * direction * t
            new_x = start_new_x - (1.0 * direction * t)
            old.place(relx=old_x)
            new.place(relx=new_x)
            if i < steps:
                self.after(delay, lambda: animate(i + 1))
            else:
                old.place(relx=1.5)
                new.place(relx=0)
                self.current = name
                self._animating = False

        animate()


# ------------------------------------------------------------------
# GLASS CARD — a slim accent-colored edge wrapping a dark glass panel
# ------------------------------------------------------------------
class GlassFrame(ctk.CTkFrame):
    def __init__(self, master, accent=INDIGO, **kwargs):
        super().__init__(master, fg_color=accent, corner_radius=28, **kwargs)
        self.body = ctk.CTkFrame(
            self, fg_color=CARD_COLOR, corner_radius=25,
            border_width=1, border_color=CARD_BORDER,
        )
        self.body.pack(fill="both", expand=True, padx=2, pady=2)

    def set_accent(self, color):
        self.configure(fg_color=color)


# ------------------------------------------------------------------
# MAIN APP
# ------------------------------------------------------------------
class PasswordToolkitApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Password Toolkit")
        self.configure(fg_color=BG_COLOR)

        try:
            self.state("zoomed")  # Windows / some Linux WMs
        except Exception:
            try:
                self.attributes("-zoomed", True)  # Linux fallback
            except Exception:
                w = self.winfo_screenwidth()
                h = self.winfo_screenheight()
                self.geometry(f"{w}x{h}+0+0")

        self.bind("<Escape>", lambda e: self.attributes("-fullscreen", False))
        self.bind("<F11>", self._toggle_fullscreen)

        # State collected across slides
        self.char_flags = {"lower": True, "upper": True, "digits": True, "special": False}
        self.chip_buttons = {}
        self.length_value = 12
        self.current_password = ""

        self._build_layout()

    def _toggle_fullscreen(self, event=None):
        is_full = self.attributes("-fullscreen")
        self.attributes("-fullscreen", not is_full)

    # ---------------- LAYOUT ----------------
    def _build_layout(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=50, pady=(28, 6))

        icon_chip = ctk.CTkFrame(
            header, width=72, height=72, corner_radius=36,
            fg_color=CARD_COLOR, border_width=1, border_color=CARD_BORDER,
        )
        icon_chip.pack(pady=(0, 12))
        icon_chip.pack_propagate(False)
        ctk.CTkLabel(icon_chip, text="🔐", font=("Segoe UI Emoji", 28)).pack(expand=True)

        ctk.CTkLabel(header, text="Password Toolkit", font=FONT_TITLE,
                     text_color=TEXT_MAIN).pack(anchor="center")
        ctk.CTkLabel(header, text="Every choice slides you to the next step",
                     font=FONT_SUBTITLE, text_color=TEXT_MUTED).pack(anchor="center", pady=(6, 0))

        ctk.CTkFrame(header, width=90, height=3, corner_radius=2,
                     fg_color=VIOLET).pack(pady=(14, 0))

        self.container = SlidingContainer(self)
        self.container.pack(fill="both", expand=True, padx=50, pady=(18, 40))

        self._build_slide_mode()
        self._build_slide_char_types()
        self._build_slide_length()
        self._build_slide_check_input()
        self._build_slide_result()

        self.container.show_first("mode")

    # ---------------- SLIDE 1: choose mode ----------------
    def _build_slide_mode(self):
        frame = GlassFrame(self.container, accent=INDIGO)
        self.container.register("mode", frame)

        wrapper = ctk.CTkFrame(frame.body, fg_color="transparent")
        wrapper.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(wrapper, text="What would you like to do?",
                     font=("Segoe UI", 32, "bold"), text_color=TEXT_MAIN).pack(pady=(0, 40))

        btn_row = ctk.CTkFrame(wrapper, fg_color="transparent")
        btn_row.pack()

        ctk.CTkButton(
            btn_row, text="✨  Create Password", width=340, height=80,
            corner_radius=20, font=("Segoe UI", 21, "bold"),
            fg_color=INDIGO, hover_color=VIOLET,
            command=lambda: self.container.go_to("char_types", direction=1),
        ).grid(row=0, column=0, padx=20)

        ctk.CTkButton(
            btn_row, text="🔍  Check Strength", width=340, height=80,
            corner_radius=20, font=("Segoe UI", 21, "bold"),
            fg_color=PINK, hover_color=VIOLET,
            command=lambda: self.container.go_to("check_input", direction=1),
        ).grid(row=0, column=1, padx=20)

    # ---------------- SLIDE 2: character types (create flow) ----------------
    def _build_slide_char_types(self):
        frame = GlassFrame(self.container, accent=VIOLET)
        self.container.register("char_types", frame)

        wrapper = ctk.CTkFrame(frame.body, fg_color="transparent")
        wrapper.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(wrapper, text="Choose which character types to include",
                     font=("Segoe UI", 25, "bold"), text_color=TEXT_MAIN).pack(pady=(0, 28))

        grid = ctk.CTkFrame(wrapper, fg_color="transparent")
        grid.pack()

        positions = [("lower", 0, 0), ("upper", 0, 1), ("digits", 1, 0), ("special", 1, 1)]
        for key, r, c in positions:
            icon, label = CHAR_TYPE_META[key]
            chip = self._make_chip(grid, key, label, icon)
            chip.grid(row=r, column=c, padx=10, pady=10)

        self.char_types_error = ctk.CTkLabel(wrapper, text="", font=FONT_BODY, text_color=DANGER)
        self.char_types_error.pack(pady=(16, 0))

        nav_row = ctk.CTkFrame(wrapper, fg_color="transparent")
        nav_row.pack(pady=(20, 0))

        ctk.CTkButton(
            nav_row, text="← Back", width=140, height=52, corner_radius=16,
            font=("Segoe UI", 15, "bold"), fg_color="transparent", border_width=1,
            border_color=CARD_BORDER, text_color=TEXT_MUTED, hover_color=CARD_COLOR_SOFT,
            command=lambda: self.container.go_to("mode", direction=-1),
        ).grid(row=0, column=0, padx=10)

        ctk.CTkButton(
            nav_row, text="Next →", width=180, height=52, corner_radius=16,
            font=FONT_LABEL, fg_color=INDIGO, hover_color=VIOLET,
            command=self._on_char_types_next,
        ).grid(row=0, column=1, padx=10)

    def _make_chip(self, parent, key, label, icon):
        is_on = self.char_flags[key]
        btn = ctk.CTkButton(
            parent, text=f"{icon}   {label}", width=250, height=56, corner_radius=17,
            font=("Segoe UI", 15, "bold"),
            fg_color=INDIGO if is_on else "transparent",
            border_width=0 if is_on else 1, border_color=CARD_BORDER,
            text_color=TEXT_MAIN if is_on else TEXT_MUTED,
            hover_color=VIOLET,
            command=lambda: self._toggle_chip(key),
        )
        self.chip_buttons[key] = btn
        return btn

    def _toggle_chip(self, key):
        self.char_flags[key] = not self.char_flags[key]
        is_on = self.char_flags[key]
        self.chip_buttons[key].configure(
            fg_color=INDIGO if is_on else "transparent",
            border_width=0 if is_on else 1,
            text_color=TEXT_MAIN if is_on else TEXT_MUTED,
        )

    def _on_char_types_next(self):
        if not any(self.char_flags.values()):
            self.char_types_error.configure(text="Select at least one character type.")
            return
        self.char_types_error.configure(text="")
        self.container.go_to("length", direction=1)

    # ---------------- SLIDE 3: length (create flow) ----------------
    def _build_slide_length(self):
        frame = GlassFrame(self.container, accent=CYAN)
        self.container.register("length", frame)

        wrapper = ctk.CTkFrame(frame.body, fg_color="transparent")
        wrapper.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(wrapper, text="Choose the password length",
                     font=("Segoe UI", 25, "bold"), text_color=TEXT_MAIN).pack(pady=(0, 24))

        value_chip = ctk.CTkFrame(wrapper, corner_radius=20, fg_color=BG_COLOR,
                                   border_width=1, border_color=CARD_BORDER)
        value_chip.pack(pady=(0, 22))
        self.length_display = ctk.CTkLabel(
            value_chip, text=f"{self.length_value} characters",
            font=("Segoe UI", 30, "bold"), text_color=CYAN,
        )
        self.length_display.pack(padx=34, pady=14)

        slider = ctk.CTkSlider(
            wrapper, from_=4, to=32, number_of_steps=28, width=500, height=20,
            corner_radius=10, progress_color=INDIGO, button_color=CYAN,
            button_hover_color=VIOLET, command=self._on_length_change,
        )
        slider.set(self.length_value)
        slider.pack(pady=(0, 36))

        nav_row = ctk.CTkFrame(wrapper, fg_color="transparent")
        nav_row.pack()

        ctk.CTkButton(
            nav_row, text="← Back", width=140, height=52, corner_radius=16,
            font=("Segoe UI", 15, "bold"), fg_color="transparent", border_width=1,
            border_color=CARD_BORDER, text_color=TEXT_MUTED, hover_color=CARD_COLOR_SOFT,
            command=lambda: self.container.go_to("char_types", direction=-1),
        ).grid(row=0, column=0, padx=10)

        ctk.CTkButton(
            nav_row, text="Generate Password →", width=270, height=52, corner_radius=16,
            font=FONT_LABEL, fg_color=PINK, hover_color=VIOLET,
            command=self._on_generate_clicked,
        ).grid(row=0, column=1, padx=10)

    def _on_length_change(self, value):
        self.length_value = int(value)
        self.length_display.configure(text=f"{int(value)} characters")

    def _on_generate_clicked(self):
        password = generate_password(
            self.length_value, self.char_flags["lower"], self.char_flags["upper"],
            self.char_flags["digits"], self.char_flags["special"],
        )
        strength_label, mistakes, suggestions, score = check_password_strength(password)
        self._populate_result(password, strength_label, mistakes, suggestions, score,
                               back_target="length", reveal=True)
        self.container.go_to("result", direction=1)

    # ---------------- SLIDE (check flow): enter password ----------------
    def _build_slide_check_input(self):
        frame = GlassFrame(self.container, accent=PINK)
        self.container.register("check_input", frame)

        wrapper = ctk.CTkFrame(frame.body, fg_color="transparent")
        wrapper.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(wrapper, text="Enter a password to check",
                     font=("Segoe UI", 25, "bold"), text_color=TEXT_MAIN).pack(pady=(0, 24))

        entry_row = ctk.CTkFrame(wrapper, fg_color="transparent")
        entry_row.pack(pady=(0, 12))

        self.check_entry = ctk.CTkEntry(
            entry_row, placeholder_text="Type your password...", show="•",
            width=420, height=56, corner_radius=16, font=("Segoe UI", 16),
            fg_color=BG_COLOR, border_color=CARD_BORDER, border_width=1,
            text_color=TEXT_MAIN,
        )
        self.check_entry.grid(row=0, column=0, padx=(0, 14))
        self.check_entry.bind("<Return>", lambda e: self._on_check_clicked())

        self.show_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            entry_row, text="Show", variable=self.show_var, font=("Segoe UI", 15),
            text_color=TEXT_MUTED, fg_color=INDIGO, hover_color=VIOLET,
            command=lambda: self.check_entry.configure(
                show="" if self.show_var.get() else "•"),
        ).grid(row=0, column=1)

        self.check_error = ctk.CTkLabel(wrapper, text="", font=FONT_BODY, text_color=DANGER)
        self.check_error.pack(pady=(8, 0))

        nav_row = ctk.CTkFrame(wrapper, fg_color="transparent")
        nav_row.pack(pady=(26, 0))

        ctk.CTkButton(
            nav_row, text="← Back", width=140, height=52, corner_radius=16,
            font=("Segoe UI", 15, "bold"), fg_color="transparent", border_width=1,
            border_color=CARD_BORDER, text_color=TEXT_MUTED, hover_color=CARD_COLOR_SOFT,
            command=lambda: self.container.go_to("mode", direction=-1),
        ).grid(row=0, column=0, padx=10)

        ctk.CTkButton(
            nav_row, text="Check Strength →", width=230, height=52, corner_radius=16,
            font=FONT_LABEL, fg_color=PINK, hover_color=VIOLET,
            command=self._on_check_clicked,
        ).grid(row=0, column=1, padx=10)

    def _on_check_clicked(self):
        password = self.check_entry.get()
        if not password:
            self.check_error.configure(text="Please enter a password.")
            return
        self.check_error.configure(text="")
        strength_label, mistakes, suggestions, score = check_password_strength(password)
        self._populate_result(password, strength_label, mistakes, suggestions, score,
                               back_target="check_input", reveal=self.show_var.get())
        self.container.go_to("result", direction=1)

    # ---------------- SLIDE: result ----------------
    def _build_slide_result(self):
        frame = GlassFrame(self.container, accent=INDIGO)
        self.container.register("result", frame)
        self.result_frame = frame

        outer = ctk.CTkFrame(frame.body, fg_color="transparent")
        outer.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.8, relheight=0.85)
        outer.grid_columnconfigure(0, weight=1)
        outer.grid_rowconfigure(5, weight=1)

        self.result_pwd_frame = ctk.CTkFrame(outer, fg_color=BG_COLOR, corner_radius=16,
                                              border_width=1, border_color=CARD_BORDER)
        self.result_pwd_frame.grid(row=0, column=0, sticky="ew", pady=(0, 18))
        self.result_pwd_frame.grid_columnconfigure(0, weight=1)

        self.result_pwd_text = tk.Text(
            self.result_pwd_frame, height=1, width=34, wrap="none", bd=0,
            highlightthickness=0, bg=BG_COLOR, font=FONT_MONO, fg=TEXT_MAIN,
            insertbackground=TEXT_MAIN, padx=0, pady=0, cursor="arrow",
        )
        self.result_pwd_text.grid(row=0, column=0, sticky="ew", padx=24, pady=22)
        self.result_pwd_text.tag_config("lower", foreground=TEXT_MAIN)
        self.result_pwd_text.tag_config("upper", foreground=CYAN)
        self.result_pwd_text.tag_config("digit", foreground=PINK)
        self.result_pwd_text.tag_config("symbol", foreground=WARNING)
        self.result_pwd_text.configure(state="disabled")

        self.copy_btn = ctk.CTkButton(
            self.result_pwd_frame, text="Copy", width=96, height=40, corner_radius=14,
            fg_color="transparent", border_width=1, border_color=CARD_BORDER,
            text_color=TEXT_MUTED, hover_color=CARD_COLOR_SOFT, font=("Segoe UI", 14, "bold"),
            command=self._copy_password,
        )
        self.copy_btn.grid(row=0, column=1, padx=18)

        strength_row = ctk.CTkFrame(outer, fg_color="transparent")
        strength_row.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        strength_row.grid_columnconfigure(0, weight=1)

        self.result_strength_label = ctk.CTkLabel(
            strength_row, text="", font=("Segoe UI", 23, "bold"), text_color=TEXT_MAIN)
        self.result_strength_label.grid(row=0, column=0, sticky="w")

        self.result_score_label = ctk.CTkLabel(
            strength_row, text="", font=("Segoe UI", 16), text_color=TEXT_MUTED)
        self.result_score_label.grid(row=0, column=1, sticky="e")

        segments_row = ctk.CTkFrame(outer, fg_color="transparent")
        segments_row.grid(row=2, column=0, sticky="ew", pady=(0, 18))
        self.strength_segments = []
        for i in range(5):
            seg = ctk.CTkFrame(segments_row, height=10, corner_radius=5, fg_color=CARD_BORDER)
            seg.grid(row=0, column=i, sticky="ew", padx=4)
            segments_row.grid_columnconfigure(i, weight=1)
            self.strength_segments.append(seg)

        self.result_details = ctk.CTkScrollableFrame(
            outer, fg_color="transparent", scrollbar_button_color=CARD_BORDER,
            scrollbar_button_hover_color=VIOLET,
        )
        self.result_details.grid(row=5, column=0, sticky="nsew")
        self.result_details.grid_columnconfigure(0, weight=1)

        nav_row = ctk.CTkFrame(outer, fg_color="transparent")
        nav_row.grid(row=6, column=0, pady=(20, 0))

        self._result_back_target = "mode"

        ctk.CTkButton(
            nav_row, text="← Back", width=160, height=54, corner_radius=16,
            font=("Segoe UI", 15, "bold"), fg_color="transparent", border_width=1,
            border_color=CARD_BORDER, text_color=TEXT_MUTED, hover_color=CARD_COLOR_SOFT,
            command=lambda: self.container.go_to(self._result_back_target, direction=-1),
        ).grid(row=0, column=0, padx=10)

        ctk.CTkButton(
            nav_row, text="Start Over", width=180, height=54, corner_radius=16,
            font=FONT_LABEL, fg_color=INDIGO, hover_color=VIOLET,
            command=lambda: self.container.go_to("mode", direction=-1),
        ).grid(row=0, column=1, padx=10)

    def _copy_password(self):
        if not self.current_password:
            return
        self.clipboard_clear()
        self.clipboard_append(self.current_password)
        self.copy_btn.configure(text="✓ Copied", fg_color=SUCCESS,
                                 text_color=BG_COLOR, border_width=0)
        self.after(1200, self._reset_copy_button)

    def _reset_copy_button(self):
        self.copy_btn.configure(text="Copy", fg_color="transparent",
                                 text_color=TEXT_MUTED, border_width=1)

    def _set_password_display(self, password, reveal):
        self.result_pwd_text.configure(state="normal")
        self.result_pwd_text.delete("1.0", "end")
        if reveal:
            for ch in password:
                if ch.islower():
                    tag = "lower"
                elif ch.isupper():
                    tag = "upper"
                elif ch.isdigit():
                    tag = "digit"
                else:
                    tag = "symbol"
                self.result_pwd_text.insert("end", ch, tag)
        else:
            self.result_pwd_text.insert("end", "•" * len(password), "lower")
        self.result_pwd_text.configure(state="disabled")

    def _populate_result(self, password, strength_label, mistakes, suggestions, score,
                          back_target, reveal=True):
        self._result_back_target = back_target
        self.current_password = password
        color = STRENGTH_COLORS.get(strength_label, TEXT_MUTED)
        icon = STRENGTH_ICONS.get(strength_label, "•")

        self._set_password_display(password, reveal)
        self.result_frame.set_accent(color)

        self.result_strength_label.configure(text=f"{icon}  {strength_label}", text_color=color)
        self.result_score_label.configure(text=f"Score: {score}")

        filled = max(1, min(5, round((max(score, 0) / 7) * 5)))
        for i, seg in enumerate(self.strength_segments):
            seg.configure(fg_color=color if i < filled else CARD_BORDER)

        for widget in self.result_details.winfo_children():
            widget.destroy()

        row = 0
        if mistakes:
            ctk.CTkLabel(self.result_details, text="⚠ Mistakes found", font=FONT_LABEL,
                         text_color=DANGER).grid(row=row, column=0, sticky="w", pady=(0, 6))
            row += 1
            for m in mistakes:
                ctk.CTkLabel(self.result_details, text=f"•  {m}", font=FONT_BODY,
                             text_color=TEXT_MUTED, justify="left",
                             wraplength=650).grid(row=row, column=0, sticky="w", pady=2)
                row += 1
        else:
            ctk.CTkLabel(self.result_details, text="✓ No major mistakes found!", font=FONT_LABEL,
                         text_color=SUCCESS).grid(row=row, column=0, sticky="w", pady=(0, 10))
            row += 1

        if suggestions:
            row += 1
            ctk.CTkLabel(self.result_details, text="💡 Suggestions", font=FONT_LABEL,
                         text_color=CYAN).grid(row=row, column=0, sticky="w", pady=(10, 6))
            row += 1
            for s in suggestions:
                ctk.CTkLabel(self.result_details, text=f"•  {s}", font=FONT_BODY,
                             text_color=TEXT_MUTED, justify="left",
                             wraplength=650).grid(row=row, column=0, sticky="w", pady=2)
                row += 1


if __name__ == "__main__":
    app = PasswordToolkitApp()
    app.mainloop()