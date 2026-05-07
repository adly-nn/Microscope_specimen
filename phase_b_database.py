"""
CSC 442 — Project 1: Microscope Specimen Size Calculator
Phase B: Database Integration  (extends Phase A)
"""

import sqlite3
import datetime

from phase_a_core import (
    OPTICAL_APPARATUS_CATALOGUE,
    DIMENSIONAL_RATIOS,
    prompt_apparatus_selection,
    prompt_retinal_projection,
    prompt_dimensional_unit,
    derive_corpuscular_magnitude,
    render_computation_breakdown,
)

LEDGER_FILEPATH = "calculation_ledger.db"


# ─── Database bootstrap ───────────────────────────────────────────────────────

def bootstrap_computation_ledger():
    """Create the database and the computation_records table if absent."""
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


# ─── CRUD operations ──────────────────────────────────────────────────────────

def inscribe_computation(prism_identifier, apparatus_label, amp_quotient,
                          retinal_proj_mm, corpuscular_mag, dimensional_unit):
    """Insert a completed calculation into the persistent ledger."""
    aperture_conn = sqlite3.connect(LEDGER_FILEPATH)
    aperture_conn.execute("""
        INSERT INTO computation_records
            (prism_identifier, apparatus_label, amp_quotient,
             retinal_proj_mm, corpuscular_mag, dimensional_unit, utc_timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        prism_identifier,
        apparatus_label,
        amp_quotient,
        retinal_proj_mm,
        corpuscular_mag,
        dimensional_unit,
        datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
    ))
    aperture_conn.commit()
    aperture_conn.close()


def retrieve_ledger_entries():
    """Return all rows from the computation ledger, newest first."""
    aperture_conn = sqlite3.connect(LEDGER_FILEPATH)
    cursor = aperture_conn.cursor()
    cursor.execute("SELECT * FROM computation_records ORDER BY record_id DESC")
    all_rows = cursor.fetchall()
    aperture_conn.close()
    return all_rows


def excise_single_entry(target_id):
    """Delete one ledger row by its integer primary key. Returns True if found."""
    aperture_conn = sqlite3.connect(LEDGER_FILEPATH)
    cursor = aperture_conn.cursor()
    cursor.execute("DELETE FROM computation_records WHERE record_id = ?", (target_id,))
    rows_affected = cursor.rowcount
    aperture_conn.commit()
    aperture_conn.close()
    return rows_affected > 0


def expunge_all_entries():
    """Permanently remove every row from the computation ledger."""
    aperture_conn = sqlite3.connect(LEDGER_FILEPATH)
    aperture_conn.execute("DELETE FROM computation_records")
    aperture_conn.commit()
    aperture_conn.close()


# ─── Display helpers ──────────────────────────────────────────────────────────

def render_ledger_table(row_set):
    """Print the ledger contents in a readable tabular format."""
    if not row_set:
        print("\n  [i] The computation ledger is currently empty.\n")
        return

    col_line = "─" * 100
    print(f"\n  {col_line}")
    print(f"  {'ID':>4}  {'Analyst':<18}  {'Microscope':<42}  "
          f"{'Observed mm':<13}  {'Real Size':<14}  Timestamp")
    print(f"  {col_line}")

    for entry in row_set:
        rec_id, analyst, apparatus, amp, obs, real, unit, ts = entry
        print(f"  {rec_id:>4}  {analyst:<18}  {apparatus:<42}  "
              f"{obs:<13.6g}  {real:<10.6g} {unit:<3}  {ts}")

    print(f"  {col_line}\n")


# ─── Records management menu ──────────────────────────────────────────────────

def ledger_management_menu():
    """Sub-menu for inspecting and managing saved computation records."""
    while True:
        print("\n  ╔═══════════════════════════════════╗")
        print("  ║   COMPUTATION LEDGER MANAGEMENT   ║")
        print("  ╚═══════════════════════════════════╝")
        print("  [1]  View all records")
        print("  [2]  Delete a record by ID")
        print("  [3]  Clear all records")
        print("  [4]  Return to main menu")

        nav = input("\n  Select an option: ").strip()

        if nav == "1":
            render_ledger_table(retrieve_ledger_entries())

        elif nav == "2":
            render_ledger_table(retrieve_ledger_entries())
            target_raw = input("  Enter the record ID to delete: ").strip()
            if target_raw.isdigit():
                removed = excise_single_entry(int(target_raw))
                print("  [✓] Record deleted." if removed else "  [!] No record found with that ID.")
            else:
                print("  [!] Invalid ID — please enter a whole number.")

        elif nav == "3":
            confirm = input("  Delete ALL records? This cannot be undone. (yes / no): ").strip().lower()
            if confirm in ("yes", "y"):
                expunge_all_entries()
                print("  [✓] All records have been removed from the ledger.")
            else:
                print("  [i] Operation cancelled.")

        elif nav == "4":
            break

        else:
            print("  [!] Unrecognised option — please enter 1, 2, 3, or 4.")


# ─── Main entry point ─────────────────────────────────────────────────────────

def run_phase_b():
    """Entry point — runs the Phase B calculator with persistent database support."""
    bootstrap_computation_ledger()

    print("\n" + "█" * 62)
    print("█  MICROSCOPE SPECIMEN SIZE CALCULATOR  —  Phase B (DB)   █")
    print("█" * 62)

    prism_identifier = input("\n  Enter your username: ").strip()
    while not prism_identifier:
        print("  [!] Username cannot be blank.")
        prism_identifier = input("  Enter your username: ").strip()

    print(f"\n  Welcome, {prism_identifier}. Your calculations will be saved automatically.")

    while True:
        print("\n  ╔════════════════════╗")
        print("  ║     MAIN MENU      ║")
        print("  ╚════════════════════╝")
        print("  [1]  Perform a calculation")
        print("  [2]  View / manage records")
        print("  [3]  Exit")

        choice = input("\n  Select an option: ").strip()

        if choice == "1":
            _key, (apparatus_label, amp_quotient) = prompt_apparatus_selection()
            retinal_projection = prompt_retinal_projection()
            dimensional_unit = prompt_dimensional_unit()

            raw_mm_result, corpuscular_magnitude = derive_corpuscular_magnitude(
                retinal_projection, amp_quotient, dimensional_unit
            )

            render_computation_breakdown(
                retinal_projection, apparatus_label, amp_quotient,
                raw_mm_result, corpuscular_magnitude, dimensional_unit
            )

            inscribe_computation(
                prism_identifier, apparatus_label, amp_quotient,
                retinal_projection, corpuscular_magnitude, dimensional_unit
            )
            print("  [✓] Calculation saved to the computation ledger.")

        elif choice == "2":
            ledger_management_menu()

        elif choice == "3":
            print("\n  Session ended. Goodbye.\n")
            break

        else:
            print("  [!] Unrecognised option — please enter 1, 2, or 3.")


if __name__ == "__main__":
    run_phase_b()
