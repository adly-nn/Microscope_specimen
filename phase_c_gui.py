"""
CSC 442 — Project 1: Microscope Specimen Size Calculator
Phase C: Python-Based GUI  (Tkinter — extends Phases A & B)

Run:  python phase_c_gui.py
Requires:  pip install Pillow
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import sqlite3
import datetime

try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

# ─── Colour palette (Dark Scientific Theme) ───────────────────────────────────
PALETTE_CANVAS     = "#0a0e1a"   # deep near-black background
PALETTE_PANEL      = "#111827"   # card / section background
PALETTE_GLOW_CYAN  = "#00e5ff"   # primary glowing accent
PALETTE_LIME       = "#39ff14"   # result value highlight
PALETTE_TEXTPRIME  = "#e8f4f8"   # soft white body text
PALETTE_TEXTSUB    = "#8bafc4"   # muted secondary text
PALETTE_BORDER     = "#1e3a4a"   # subtle border tint
PALETTE_DANGER     = "#ff4c60"   # destructive action red

# ─── Shared data ──────────────────────────────────────────────────────────────
OPTICAL_APPARATUS_CATALOGUE = {
    "Compound Light Microscope — 4×  obj., 10×  eye. (40×)":    40,
    "Compound Light Microscope — 10× obj., 10×  eye. (100×)":   100,
    "Compound Light Microscope — 40× obj., 10×  eye. (400×)":   400,
    "Compound Light Microscope — 100×obj., 10×  eye. (1000×)":  1000,
    "Stereo / Dissecting Microscope                   (45×)":    45,
    "Scanning Electron Microscope  — SEM           (100 000×)":  100_000,
    "Transmission Electron Microscope — TEM        (500 000×)":  500_000,
    "Fluorescence Microscope                         (1000×)":   1000,
    "Phase Contrast Microscope                        (400×)":   400,
    "Confocal Laser Scanning Microscope              (1000×)":   1000,
}

DIMENSIONAL_RATIOS = {
    "nm":  1_000_000,
    "µm":  1_000,
    "mm":  1,
    "cm":  0.1,
    "m":   0.001,
}

LEDGER_FILEPATH = "calculation_ledger.db"


# ─── Database helpers ─────────────────────────────────────────────────────────

def bootstrap_ledger():
    aperture_conn = sqlite3.connect(LEDGER_FILEPATH)
    aperture_conn.execute("""
        CREATE TABLE IF NOT EXISTS computation_records (
            record_id           INTEGER PRIMARY KEY AUTOINCREMENT,
            prism_identifier    TEXT    NOT NULL,
            apparatus_label     TEXT    NOT NULL,
            amp_quotient        REAL    NOT NULL,
            retinal_proj_mm     REAL    NOT NULL,
            corpuscular_mag     REAL    NOT NULL,
            dimensional_unit    TEXT    NOT NULL,
            utc_timestamp       TEXT    NOT NULL
        )
    """)
    aperture_conn.commit()
    aperture_conn.close()


def inscribe_entry(prism_identifier, apparatus_label, amp_quotient,
                    retinal_proj_mm, corpuscular_mag, dimensional_unit):
    aperture_conn = sqlite3.connect(LEDGER_FILEPATH)
    aperture_conn.execute("""
        INSERT INTO computation_records
            (prism_identifier, apparatus_label, amp_quotient,
             retinal_proj_mm, corpuscular_mag, dimensional_unit, utc_timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (prism_identifier, apparatus_label, amp_quotient, retinal_proj_mm,
          corpuscular_mag, dimensional_unit,
          datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")))
    aperture_conn.commit()
    aperture_conn.close()


def retrieve_all_entries():
    aperture_conn = sqlite3.connect(LEDGER_FILEPATH)
    cursor = aperture_conn.cursor()
    cursor.execute("SELECT * FROM computation_records ORDER BY record_id DESC")
    row_set = cursor.fetchall()
    aperture_conn.close()
    return row_set


def excise_entry_by_id(target_id):
    aperture_conn = sqlite3.connect(LEDGER_FILEPATH)
    aperture_conn.execute("DELETE FROM computation_records WHERE record_id = ?", (target_id,))
    aperture_conn.commit()
    aperture_conn.close()


def expunge_entire_ledger():
    aperture_conn = sqlite3.connect(LEDGER_FILEPATH)
    aperture_conn.execute("DELETE FROM computation_records")
    aperture_conn.commit()
    aperture_conn.close()


# ─── Widget factory helpers ───────────────────────────────────────────────────

def forge_label(parent, text, pt=11, bold=False, fg=None, bg=None, **kw):
    weight = "bold" if bold else "normal"
    return tk.Label(
        parent, text=text,
        bg=bg or PALETTE_PANEL,
        fg=fg or PALETTE_TEXTPRIME,
        font=("Consolas", pt, weight), **kw
    )


def forge_entry(parent, textvariable=None, width=36):
    return tk.Entry(
        parent,
        textvariable=textvariable,
        width=width,
        bg="#1a2035",
        fg=PALETTE_TEXTPRIME,
        insertbackground=PALETTE_GLOW_CYAN,
        relief="flat",
        font=("Consolas", 11),
        highlightthickness=1,
        highlightbackground=PALETTE_BORDER,
        highlightcolor=PALETTE_GLOW_CYAN,
    )


def forge_button(parent, label, callback, destructive=False):
    bg_col = PALETTE_DANGER if destructive else PALETTE_GLOW_CYAN
    return tk.Button(
        parent,
        text=label,
        command=callback,
        bg=bg_col,
        fg=PALETTE_CANVAS,
        activebackground=PALETTE_LIME,
        activeforeground=PALETTE_CANVAS,
        relief="flat",
        font=("Consolas", 11, "bold"),
        padx=14,
        pady=6,
        cursor="hand2",
    )


# ─── Main application window ──────────────────────────────────────────────────

class MicroscopeCalculatorGUI(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("Microscope Specimen Size Calculator — Phase C")
        self.geometry("960x760")
        self.minsize(860, 680)
        self.configure(bg=PALETTE_CANVAS)
        bootstrap_ledger()

        self._specimen_filepath = tk.StringVar()
        self._photoreference = None   # keeps PIL image reference alive

        self._configure_ttk_styles()
        self._assemble_layout()

    # ── TTK styling ───────────────────────────────────────────────────────────

    def _configure_ttk_styles(self):
        sty = ttk.Style(self)
        sty.theme_use("clam")

        sty.configure(
            "TCombobox",
            fieldbackground="#1a2035",
            background=PALETTE_PANEL,
            foreground=PALETTE_TEXTPRIME,
            selectbackground=PALETTE_GLOW_CYAN,
            selectforeground=PALETTE_CANVAS,
            arrowcolor=PALETTE_GLOW_CYAN,
            bordercolor=PALETTE_BORDER,
        )
        sty.map("TCombobox",
                fieldbackground=[("readonly", "#1a2035")],
                foreground=[("readonly", PALETTE_TEXTPRIME)])

        sty.configure(
            "Ledger.Treeview",
            background=PALETTE_PANEL,
            foreground=PALETTE_TEXTPRIME,
            fieldbackground=PALETTE_PANEL,
            rowheight=26,
            font=("Consolas", 9),
        )
        sty.configure(
            "Ledger.Treeview.Heading",
            background=PALETTE_BORDER,
            foreground=PALETTE_GLOW_CYAN,
            font=("Consolas", 9, "bold"),
        )
        sty.map("Ledger.Treeview",
                background=[("selected", PALETTE_GLOW_CYAN)],
                foreground=[("selected", PALETTE_CANVAS)])

        sty.configure(
            "TScrollbar",
            background=PALETTE_BORDER,
            troughcolor=PALETTE_PANEL,
            arrowcolor=PALETTE_GLOW_CYAN,
        )

    # ── Layout assembly ───────────────────────────────────────────────────────

    def _assemble_layout(self):
        # ── Header ────────────────────────────────────────────────────────────
        hdr = tk.Frame(self, bg=PALETTE_CANVAS, pady=12)
        hdr.pack(fill="x", padx=20)
        tk.Label(
            hdr, text="🔬  MICROSCOPE SPECIMEN SIZE CALCULATOR",
            bg=PALETTE_CANVAS, fg=PALETTE_GLOW_CYAN,
            font=("Consolas", 15, "bold")
        ).pack()
        tk.Label(
            hdr, text="CSC 442 — Computational Biology & Interdisciplinary Studies  |  Phase C GUI",
            bg=PALETTE_CANVAS, fg=PALETTE_TEXTSUB,
            font=("Consolas", 9)
        ).pack()
        tk.Frame(self, height=1, bg=PALETTE_GLOW_CYAN).pack(fill="x", padx=20, pady=4)

        # ── Two-column work area ──────────────────────────────────────────────
        workspace = tk.Frame(self, bg=PALETTE_CANVAS)
        workspace.pack(fill="both", expand=True, padx=20, pady=6)

        left_panel = tk.Frame(
            workspace, bg=PALETTE_PANEL,
            highlightthickness=1, highlightbackground=PALETTE_BORDER
        )
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 6))

        right_panel = tk.Frame(
            workspace, bg=PALETTE_PANEL,
            highlightthickness=1, highlightbackground=PALETTE_BORDER
        )
        right_panel.pack(side="right", fill="both", expand=True, padx=(6, 0))

        self._build_input_panel(left_panel)
        self._build_result_panel(right_panel)

        # ── Ledger section ────────────────────────────────────────────────────
        tk.Frame(self, height=1, bg=PALETTE_BORDER).pack(fill="x", padx=20, pady=4)
        ledger_area = tk.Frame(self, bg=PALETTE_CANVAS)
        ledger_area.pack(fill="both", expand=True, padx=20, pady=(0, 12))
        self._build_ledger_panel(ledger_area)

    # ── Input panel ───────────────────────────────────────────────────────────

    def _build_input_panel(self, parent):
        PAD = dict(padx=16, pady=5, anchor="w")

        forge_label(
            parent, "INPUT PARAMETERS", pt=12, bold=True, fg=PALETTE_GLOW_CYAN
        ).pack(**PAD, pady=(14, 2))
        tk.Frame(parent, height=1, bg=PALETTE_BORDER).pack(fill="x", padx=16, pady=2)

        # Username
        forge_label(parent, "Analyst Username:").pack(**PAD)
        self._analyst_var = tk.StringVar()
        forge_entry(parent, textvariable=self._analyst_var).pack(padx=16, fill="x", pady=2)

        # Image upload
        forge_label(parent, "Specimen Image:").pack(**PAD)
        img_row = tk.Frame(parent, bg=PALETTE_PANEL)
        img_row.pack(fill="x", padx=16, pady=2)
        tk.Label(
            img_row, textvariable=self._specimen_filepath,
            bg=PALETTE_PANEL, fg=PALETTE_TEXTSUB,
            font=("Consolas", 8), wraplength=230, justify="left"
        ).pack(side="left", fill="x", expand=True)
        forge_button(img_row, "Browse…", self._browse_specimen_image).pack(side="right")

        # Measured size
        forge_label(parent, "Observed Size in Image (mm):").pack(**PAD)
        self._retinal_proj_var = tk.StringVar()
        forge_entry(parent, textvariable=self._retinal_proj_var).pack(padx=16, fill="x", pady=2)

        # Microscope dropdown
        forge_label(parent, "Microscope Type:").pack(**PAD)
        self._apparatus_var = tk.StringVar()
        apparatus_options = list(OPTICAL_APPARATUS_CATALOGUE.keys())
        apparatus_dd = ttk.Combobox(
            parent, textvariable=self._apparatus_var,
            values=apparatus_options, state="readonly",
            font=("Consolas", 9), width=48
        )
        apparatus_dd.pack(padx=16, fill="x", pady=2)
        apparatus_dd.current(0)

        # Amplification coefficient readout
        self._amp_readout_var = tk.StringVar()
        self._refresh_amp_readout()
        apparatus_dd.bind("<<ComboboxSelected>>", lambda _e: self._refresh_amp_readout())
        forge_label(
            parent, "", fg=PALETTE_TEXTSUB, textvariable=self._amp_readout_var, pt=9
        ).pack(padx=16, anchor="w")

        # Output unit dropdown
        forge_label(parent, "Output Unit:").pack(**PAD)
        self._dimensional_unit_var = tk.StringVar(value="µm")
        unit_dd = ttk.Combobox(
            parent, textvariable=self._dimensional_unit_var,
            values=list(DIMENSIONAL_RATIOS.keys()), state="readonly",
            font=("Consolas", 11), width=10
        )
        unit_dd.pack(padx=16, anchor="w", pady=2)

        # Calculate button
        forge_button(
            parent, "  ▶  CALCULATE REAL SIZE  ", self._execute_calculation
        ).pack(pady=18)

    def _refresh_amp_readout(self):
        label = self._apparatus_var.get()
        if label in OPTICAL_APPARATUS_CATALOGUE:
            amp = OPTICAL_APPARATUS_CATALOGUE[label]
            self._amp_readout_var.set(f"  Amplification factor applied: {amp:,}×")

    # ── Result panel ──────────────────────────────────────────────────────────

    def _build_result_panel(self, parent):
        PAD = dict(padx=16, pady=5, anchor="w")

        forge_label(
            parent, "RESULT & PREVIEW", pt=12, bold=True, fg=PALETTE_GLOW_CYAN
        ).pack(**PAD, pady=(14, 2))
        tk.Frame(parent, height=1, bg=PALETTE_BORDER).pack(fill="x", padx=16, pady=2)

        # Image preview canvas
        self._preview_canvas = tk.Canvas(
            parent, width=270, height=195,
            bg="#0d1117", highlightthickness=1,
            highlightbackground=PALETTE_BORDER
        )
        self._preview_canvas.pack(padx=16, pady=10)
        self._preview_canvas.create_text(
            135, 97, text="No specimen image loaded",
            fill=PALETTE_TEXTSUB, font=("Consolas", 9)
        )

        # Breakdown text area
        self._result_textbox = tk.Text(
            parent, height=12, width=40,
            bg="#0d1117", fg=PALETTE_LIME,
            font=("Consolas", 9), relief="flat",
            state="disabled", wrap="word",
            highlightthickness=1, highlightbackground=PALETTE_BORDER,
            insertbackground=PALETTE_GLOW_CYAN, padx=8, pady=6
        )
        self._result_textbox.pack(padx=16, pady=4, fill="both", expand=True)

    # ── Ledger (history) panel ────────────────────────────────────────────────

    def _build_ledger_panel(self, parent):
        ctrl_row = tk.Frame(parent, bg=PALETTE_CANVAS)
        ctrl_row.pack(fill="x", pady=(4, 2))

        tk.Label(
            ctrl_row, text="COMPUTATION LEDGER",
            bg=PALETTE_CANVAS, fg=PALETTE_GLOW_CYAN,
            font=("Consolas", 12, "bold")
        ).pack(side="left")

        btn_grp = tk.Frame(ctrl_row, bg=PALETTE_CANVAS)
        btn_grp.pack(side="right")
        forge_button(btn_grp, "Refresh", self._refresh_ledger_view).pack(side="left", padx=3)
        forge_button(
            btn_grp, "Delete Selected", self._delete_selected_row, destructive=True
        ).pack(side="left", padx=3)
        forge_button(
            btn_grp, "Clear All", self._clear_all_rows, destructive=True
        ).pack(side="left", padx=3)

        # Treeview table
        tree_container = tk.Frame(parent, bg=PALETTE_CANVAS)
        tree_container.pack(fill="both", expand=True)

        column_spec = ("ID", "Analyst", "Microscope", "Observed mm", "Real Size", "Unit", "Timestamp")
        self._ledger_tree = ttk.Treeview(
            tree_container,
            columns=column_spec,
            show="headings",
            height=7,
            style="Ledger.Treeview",
        )

        col_widths = [40, 110, 320, 100, 100, 50, 155]
        for col_name, col_w in zip(column_spec, col_widths):
            self._ledger_tree.heading(col_name, text=col_name)
            self._ledger_tree.column(col_name, width=col_w, anchor="center")

        v_scroll = ttk.Scrollbar(
            tree_container, orient="vertical", command=self._ledger_tree.yview
        )
        self._ledger_tree.configure(yscrollcommand=v_scroll.set)
        self._ledger_tree.pack(side="left", fill="both", expand=True)
        v_scroll.pack(side="right", fill="y")

        self._refresh_ledger_view()

    # ── Event handlers ────────────────────────────────────────────────────────

    def _browse_specimen_image(self):
        chosen_path = filedialog.askopenfilename(
            title="Select Specimen Image",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.bmp *.tif *.tiff *.gif"),
                ("All files", "*.*"),
            ]
        )
        if chosen_path:
            self._specimen_filepath.set(chosen_path)
            self._render_image_preview(chosen_path)

    def _render_image_preview(self, image_path):
        if not PIL_AVAILABLE:
            self._preview_canvas.delete("all")
            self._preview_canvas.create_text(
                135, 97,
                text="Install Pillow for previews\n(pip install Pillow)",
                fill=PALETTE_TEXTSUB, font=("Consolas", 9), justify="center"
            )
            return
        try:
            pil_image = Image.open(image_path)
            pil_image.thumbnail((268, 193))
            self._photoreference = ImageTk.PhotoImage(pil_image)
            self._preview_canvas.delete("all")
            self._preview_canvas.create_image(
                135, 97, anchor="center", image=self._photoreference
            )
        except Exception as exc:
            self._preview_canvas.delete("all")
            self._preview_canvas.create_text(
                135, 97,
                text=f"Preview unavailable:\n{exc}",
                fill=PALETTE_DANGER, font=("Consolas", 9), justify="center"
            )

    def _execute_calculation(self):
        analyst_name = self._analyst_var.get().strip()
        if not analyst_name:
            messagebox.showerror("Input Error", "Username cannot be empty.")
            return

        if not self._specimen_filepath.get():
            messagebox.showerror("Input Error", "Please upload a specimen image before calculating.")
            return

        raw_retinal = self._retinal_proj_var.get().strip()
        try:
            retinal_projection = float(raw_retinal)
            if retinal_projection <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Input Error",
                "Observed size must be a positive numeric value in millimetres."
            )
            return

        apparatus_label  = self._apparatus_var.get()
        amp_quotient      = OPTICAL_APPARATUS_CATALOGUE[apparatus_label]
        dimensional_unit  = self._dimensional_unit_var.get()
        scalar_multiplier = DIMENSIONAL_RATIOS[dimensional_unit]

        raw_mm_result      = retinal_projection / amp_quotient
        corpuscular_mag    = raw_mm_result * scalar_multiplier

        breakdown_text = (
            f"{'═' * 40}\n"
            f"  CALCULATION BREAKDOWN\n"
            f"{'═' * 40}\n"
            f"  Analyst        : {analyst_name}\n"
            f"  Microscope     : {apparatus_label}\n"
            f"  Amplification  : {amp_quotient:,}×\n"
            f"  Observed Size  : {retinal_projection} mm\n"
            f"  Formula        : {retinal_projection} ÷ {amp_quotient}\n"
            f"  Real Size (mm) : {raw_mm_result:.12f}\n"
            f"  Converted      : {corpuscular_mag:.8f} {dimensional_unit}\n"
            f"{'═' * 40}\n"
            f"  ▶ RESULT: {corpuscular_mag:.6g} {dimensional_unit}\n"
            f"{'═' * 40}\n"
        )

        self._result_textbox.config(state="normal")
        self._result_textbox.delete("1.0", "end")
        self._result_textbox.insert("end", breakdown_text)
        self._result_textbox.config(state="disabled")

        inscribe_entry(
            analyst_name, apparatus_label, amp_quotient,
            retinal_projection, corpuscular_mag, dimensional_unit
        )
        self._refresh_ledger_view()

    def _refresh_ledger_view(self):
        for item in self._ledger_tree.get_children():
            self._ledger_tree.delete(item)

        for entry in retrieve_all_entries():
            rec_id, analyst, apparatus, amp, obs, real, unit, ts = entry
            self._ledger_tree.insert(
                "", "end", iid=str(rec_id),
                values=(rec_id, analyst, apparatus, f"{obs:.6g}", f"{real:.6g}", unit, ts)
            )

    def _delete_selected_row(self):
        selection = self._ledger_tree.selection()
        if not selection:
            messagebox.showinfo("Nothing Selected", "Please click a row to select it first.")
            return
        target_id = int(selection[0])
        if messagebox.askyesno("Confirm Delete", f"Delete record ID {target_id}?"):
            excise_entry_by_id(target_id)
            self._refresh_ledger_view()

    def _clear_all_rows(self):
        if messagebox.askyesno("Confirm Clear", "Permanently delete ALL computation records?"):
            expunge_entire_ledger()
            self._refresh_ledger_view()


# ─── Entry point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    gui_app = MicroscopeCalculatorGUI()
    gui_app.mainloop()
