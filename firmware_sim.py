"""
Simulated Sensor Monitor Firmware (Task 2)
Reads sensor data sequentially and tracks per-sensor threshold states (NORMAL, ALERT, FAULT).
Uses Python standard library only.
"""

import csv

SENSOR_LIMITS = {
    "voltage": {"unit": "V", "min": 0.0, "max": 100.0},
    "current": {"unit": "A", "min": 0.0, "max": 100.0},
    "temperature": {"unit": "°C", "min": -40.0, "max": 125.0},
}


class FirmwareSimulator:
    def __init__(self):
        # Each sensor starts in INIT state until its first reading arrives
        self.sensor_states = {}

    def process_reading(self, row):
        sample_id = (row.get("sample_id") or "").strip()
        timestamp = (row.get("timestamp") or "").strip()
        sensor = (row.get("sensor") or "").strip()
        val_raw = (row.get("value") or "").strip()
        thr_raw = (row.get("threshold") or "").strip()

        prev_state = self.sensor_states.get(sensor, "INIT")

        if sensor not in SENSOR_LIMITS:
            new_state = "FAULT"
            reason = "unknown_sensor"
            unit = "N/A"
            val_out = val_raw
            thr_out = thr_raw
        else:
            spec = SENSOR_LIMITS[sensor]
            unit = spec["unit"]
            try:
                val = float(val_raw)
                thr = float(thr_raw)
                val_out = val
                thr_out = thr
                if not (spec["min"] <= val <= spec["max"]) or not (spec["min"] <= thr <= spec["max"]):
                    new_state = "FAULT"
                    reason = "out_of_range"
                elif val > thr:
                    new_state = "ALERT"
                    reason = "threshold_exceeded"
                else:
                    new_state = "NORMAL"
                    reason = "within_limit"
            except ValueError:
                new_state = "FAULT"
                reason = "invalid_number"
                val_out = val_raw
                thr_out = thr_raw

        self.sensor_states[sensor] = new_state
        transition = f"{prev_state}->{new_state}" if prev_state != new_state else "NONE"

        return {
            "sample_id": sample_id,
            "timestamp": timestamp,
            "sensor": sensor,
            "value": val_out,
            "unit": unit,
            "threshold": thr_out,
            "prev_state": prev_state,
            "new_state": new_state,
            "transition": transition,
            "reason": reason,
        }

    def run_csv(self, input_path, output_path=None, filter_category=None):
        events = []
        counts = {"NORMAL": 0, "ALERT": 0, "FAULT": 0}
        transition_count = 0

        with open(input_path, mode="r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if filter_category and row.get("test_category") != filter_category:
                    continue
                event = self.process_reading(row)
                events.append(event)
                counts[event["new_state"]] += 1
                if event["transition"] != "NONE":
                    transition_count += 1

        if output_path:
            fieldnames = [
                "sample_id", "timestamp", "sensor", "value", "unit",
                "threshold", "prev_state", "new_state", "transition", "reason"
            ]
            with open(output_path, mode="w", encoding="utf-8", newline="") as out_f:
                writer = csv.DictWriter(out_f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(events)

        return {
            "total": len(events),
            "counts": counts,
            "transitions": transition_count,
            "final_states": dict(self.sensor_states),
            "events": events,
        }


def main():
    sim = FirmwareSimulator()
    summary = sim.run_csv("practice-data.csv", output_path="sim_output.csv")

    print("=" * 68)
    print("FIRMWARE SIMULATION LOG (practice-data.csv)")
    print("=" * 68)
    for ev in summary["events"]:
        print(
            f"{ev['sample_id']} | {ev['sensor']:<11} | "
            f"{str(ev['value']):>5} {ev['unit']:<2} (thr {ev['threshold']}) | "
            f"{ev['new_state']:<6} | {ev['transition']}"
        )

    print("-" * 68)
    print(f"Total samples : {summary['total']}")
    print(f"State counts  : {summary['counts']}")
    print(f"Transitions   : {summary['transitions']}")
    print(f"Final states  : {summary['final_states']}")
    print("Output saved  : sim_output.csv")
    print("=" * 68)


if __name__ == "__main__":
    main()