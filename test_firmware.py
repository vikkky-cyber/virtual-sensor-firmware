"""
Validation Suite for Task 2: Simulated Firmware
Runs 4 test cases against firmware_sim.py and prints Expected vs Observed evidence.
"""

from firmware_sim import FirmwareSimulator


def main():
    print("=" * 68)
    print("FIRMWARE SIMULATOR VALIDATION REPORT")
    print("=" * 68)

    # Case 1: Full practice dataset simulation
    sim1 = FirmwareSimulator()
    r1 = sim1.run_csv("practice-data.csv")
    c1_pass = (
        r1["total"] == 24
        and r1["counts"] == {"NORMAL": 11, "ALERT": 13, "FAULT": 0}
        and r1["transitions"] == 16
        and r1["final_states"] == {"voltage": "NORMAL", "current": "ALERT", "temperature": "ALERT"}
    )
    print("\n[CASE 1] Full Practice Dataset Run (practice-data.csv)")
    print("  Expected : 24 reads | NORMAL: 11, ALERT: 13, FAULT: 0 | 16 transitions")
    print(f"  Observed : {r1['total']} reads | {r1['counts']} | {r1['transitions']} transitions | final={r1['final_states']}")
    print(f"  Result   : {'PASS' if c1_pass else 'FAIL'}")

    # Case 2: Exact boundary check (value == threshold should stay NORMAL)
    sim2 = FirmwareSimulator()
    r2 = sim2.run_csv("synthetic-firmware-tests.csv", filter_category="boundary")
    states2 = [ev["new_state"] for ev in r2["events"]]
    c2_pass = (states2 == ["NORMAL", "NORMAL"])
    print("\n[CASE 2] Exact Threshold Boundary (value == threshold)")
    print("  Expected : ['NORMAL', 'NORMAL'] (strictly > triggers ALERT)")
    print(f"  Observed : {states2}")
    print(f"  Result   : {'PASS' if c2_pass else 'FAIL'}")

    # Case 3: State transition & alert recovery sequence
    sim3 = FirmwareSimulator()
    r3 = sim3.run_csv("synthetic-firmware-tests.csv", filter_category="recovery")
    trans3 = [ev["transition"] for ev in r3["events"]]
    expected_t3 = ["INIT->NORMAL", "NORMAL->ALERT", "ALERT->NORMAL"]
    c3_pass = (trans3 == expected_t3)
    print("\n[CASE 3] Alert Trigger & Recovery Sequence (temperature)")
    print(f"  Expected : {expected_t3}")
    print(f"  Observed : {trans3}")
    print(f"  Result   : {'PASS' if c3_pass else 'FAIL'}")

    # Case 4: Fault detection & recovery from bad sensor reads
    sim4 = FirmwareSimulator()
    r4 = sim4.run_csv("synthetic-firmware-tests.csv", filter_category="fault")
    states4 = [(ev["sample_id"], ev["new_state"], ev["reason"]) for ev in r4["events"]]
    expected_s4 = [
        ("SAMPLE-9106", "FAULT", "out_of_range"),
        ("SAMPLE-9107", "FAULT", "invalid_number"),
        ("SAMPLE-9108", "NORMAL", "within_limit"),
    ]
    c4_pass = (states4 == expected_s4)
    print("\n[CASE 4] Sensor Fault Handling & Recovery (current)")
    print(f"  Expected : {expected_s4}")
    print(f"  Observed : {states4}")
    print(f"  Result   : {'PASS' if c4_pass else 'FAIL'}")

    print("\n" + "=" * 68)
    all_passed = all([c1_pass, c2_pass, c3_pass, c4_pass])
    print(f"OVERALL STATUS: {'ALL 4 VALIDATION CASES PASSED' if all_passed else 'SOME CASES FAILED'}")
    print("=" * 68)


if __name__ == "__main__":
    main()