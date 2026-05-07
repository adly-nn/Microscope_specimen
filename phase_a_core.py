"""
CSC 442 — Project 1: Microscope Specimen Size Calculator
Phase A: Core Calculation Program
"""

# ── Instrument catalogue: each entry maps a descriptive label to its
#    corresponding optical amplification quotient (the magnification factor).
OPTICAL_APPARATUS_CATALOGUE = {
    "1":  ("Compound Light Microscope — Objective 4x,  Eyepiece 10x  (40×)",   40),
    "2":  ("Compound Light Microscope — Objective 10x, Eyepiece 10x  (100×)",  100),
    "3":  ("Compound Light Microscope — Objective 40x, Eyepiece 10x  (400×)",  400),
    "4":  ("Compound Light Microscope — Objective 100x,Eyepiece 10x  (1000×)", 1000),
    "5":  ("Stereo / Dissecting Microscope                            (45×)",   45),
    "6":  ("Scanning Electron Microscope  — SEM                    (100 000×)", 100_000),
    "7":  ("Transmission Electron Microscope — TEM                 (500 000×)", 500_000),
    "8":  ("Fluorescence Microscope                                  (1000×)",  1000),
    "9":  ("Phase Contrast Microscope                                 (400×)",  400),
    "10": ("Confocal Laser Scanning Microscope                       (1000×)",  1000),
}

# ── Dimensional conversion ratios relative to millimetres (base unit).
DIMENSIONAL_RATIOS = {
    "nm":  1_000_000,
    "µm":  1_000,
    "mm":  1,
    "cm":  0.1,
    "m":   0.001,
}


def prompt_apparatus_selection():
    """Present the predefined instrument list and return the user's choice."""
    print("\n╔══════════════════════════════════════════════════════════╗")
    print("║           SELECT MICROSCOPE / IMAGING APPARATUS          ║")
    print("╚══════════════════════════════════════════════════════════╝")
    for catalogue_key, (apparatus_label, amp_quotient) in OPTICAL_APPARATUS_CATALOGUE.items():
        print(f"  [{catalogue_key:>2}]  {apparatus_label}")

    while True:
        raw_selection = input("\n  Enter the number for your microscope: ").strip()
        if raw_selection in OPTICAL_APPARATUS_CATALOGUE:
            return raw_selection, OPTICAL_APPARATUS_CATALOGUE[raw_selection]
        print("  [!] Invalid entry — please type one of the numbers shown above.")


def prompt_dimensional_unit():
    """Ask the user to choose an output measurement unit from the defined list."""
    unit_roster = list(DIMENSIONAL_RATIOS.keys())
    print("\n╔═══════════════════════════════╗")
    print("║     SELECT OUTPUT UNIT        ║")
    print("╚═══════════════════════════════╝")
    for ordinal, unit_label in enumerate(unit_roster, start=1):
        print(f"  [{ordinal}]  {unit_label}")

    while True:
        raw_choice = input("\n  Enter the number for your desired unit: ").strip()
        if raw_choice.isdigit() and 1 <= int(raw_choice) <= len(unit_roster):
            return unit_roster[int(raw_choice) - 1]
        print("  [!] Invalid selection — choose a number from the list.")


def prompt_retinal_projection():
    """Collect the specimen size as measured from the microscope image (in mm)."""
    while True:
        raw_val = input(
            "\n  Enter the specimen size as observed in the microscope image (mm): "
        ).strip()
        try:
            retinal_projection = float(raw_val)
            if retinal_projection <= 0:
                print("  [!] The measurement must be a positive number.")
                continue
            return retinal_projection
        except ValueError:
            print("  [!] Please enter a valid numeric value (e.g. 0.5, 2.3).")


def derive_corpuscular_magnitude(retinal_projection, amp_quotient, dimensional_unit):
    """
    Core formula:
        Real Size (mm) = Observed Image Size (mm) ÷ Magnification Factor
    Then scale to the chosen output unit.
    Returns (raw_mm_result, converted_result).
    """
    raw_mm_result = retinal_projection / amp_quotient
    scalar_multiplier = DIMENSIONAL_RATIOS[dimensional_unit]
    corpuscular_magnitude = raw_mm_result * scalar_multiplier
    return raw_mm_result, corpuscular_magnitude


def render_computation_breakdown(retinal_projection, apparatus_label, amp_quotient,
                                  raw_mm_result, corpuscular_magnitude, dimensional_unit):
    """Print a formatted breakdown of every step in the calculation."""
    divider = "═" * 60
    print(f"\n  {divider}")
    print("              CALCULATION BREAKDOWN")
    print(f"  {divider}")
    print(f"  Instrument Used     : {apparatus_label}")
    print(f"  Amplification Factor: {amp_quotient}×")
    print(f"  Observed Image Size : {retinal_projection} mm")
    print(f"  Formula Applied     : Real Size = {retinal_projection} ÷ {amp_quotient}")
    print(f"  Raw Real Size (mm)  : {raw_mm_result:.12f} mm")
    print(f"  Unit Conversion     : × {DIMENSIONAL_RATIOS[dimensional_unit]} → {dimensional_unit}")
    print(f"  Converted Result    : {corpuscular_magnitude:.8f} {dimensional_unit}")
    print(f"  {divider}")
    print(f"  ▶  ACTUAL SPECIMEN SIZE :  {corpuscular_magnitude:.6g} {dimensional_unit}")
    print(f"  {divider}\n")


def run_phase_a():
    """Entry point — runs the Phase A command-line calculator loop."""
    print("\n" + "█" * 62)
    print("█  MICROSCOPE SPECIMEN SIZE CALCULATOR  —  Phase A (CLI)  █")
    print("█" * 62)

    while True:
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

        repeat_query = input("  Perform another calculation? (yes / no): ").strip().lower()
        if repeat_query not in ("yes", "y"):
            print("\n  Session ended. Goodbye.\n")
            break


if __name__ == "__main__":
    run_phase_a()
