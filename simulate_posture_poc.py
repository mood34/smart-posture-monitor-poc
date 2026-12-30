"""
Smart Workstation Posture Monitor — PoC Simulation Script
Author: Rama Badawi (232803728)
License: MIT

Demonstrates:
1. Baseline neutral sitting (0-59 s)
2. Sustained core-tilt violation > 12 deg (60-209 s)
3. 120-second continuous core angular rule
4. Calendar API focus-block deferral (150-194 s)
5. Anti-gaming rejection of isolated arm fidgeting (210-249 s)
"""

import numpy as np
import pandas as pd

def run_simulation(output_csv="posture_poc_logs.csv"):
    np.random.seed(42)
    t = np.arange(0, 300, 1)
    n = len(t)

    pelvic_tilt_deg = np.zeros(n)
    arm_accel_g = np.random.normal(0.05, 0.02, n)
    calendar_focus_block = np.zeros(n, dtype=int)

    for i in range(n):
        if i < 60:
            pelvic_tilt_deg[i] = 4.0 + np.random.normal(0, 0.4)
        elif i < 210:
            ramp = min(1.0, (i - 60) / 15.0)
            pelvic_tilt_deg[i] = 4.0 + ramp * 14.5 + np.random.normal(0, 0.5)
            if 150 <= i < 195:
                calendar_focus_block[i] = 1
        elif i < 250:
            pelvic_tilt_deg[i] = 5.0 + np.random.normal(0, 0.4)
            arm_accel_g[i] = 0.85 + np.random.normal(0, 0.15)
        else:
            pelvic_tilt_deg[i] = 4.5 + np.random.normal(0, 0.3)

    # Complementary filter smoothing
    filtered_tilt_deg = np.zeros(n)
    alpha = 0.85
    filtered_tilt_deg[0] = pelvic_tilt_deg[0]
    for i in range(1, n):
        filtered_tilt_deg[i] = alpha * filtered_tilt_deg[i-1] + (1 - alpha) * pelvic_tilt_deg[i]

    threshold_deg = 12.0
    continuous_violation_sec = np.zeros(n, dtype=int)
    alert_triggered = np.zeros(n, dtype=int)
    gaming_rejected = np.zeros(n, dtype=int)

    count = 0
    for i in range(n):
        is_core_violation = filtered_tilt_deg[i] > threshold_deg
        is_arm_spike = arm_accel_g[i] > 0.45
        if is_arm_spike and not is_core_violation:
            gaming_rejected[i] = 1
        count = count + 1 if is_core_violation else 0
        continuous_violation_sec[i] = count
        if count >= 120 and calendar_focus_block[i] == 0:
            alert_triggered[i] = 1

    df = pd.DataFrame({
        "time_sec": t,
        "raw_pelvic_tilt_deg": np.round(pelvic_tilt_deg, 2),
        "filtered_tilt_deg": np.round(filtered_tilt_deg, 2),
        "arm_accel_g": np.round(np.clip(arm_accel_g, 0, None), 3),
        "calendar_focus_block": calendar_focus_block,
        "continuous_violation_sec": continuous_violation_sec,
        "gaming_rejected": gaming_rejected,
        "alert_triggered": alert_triggered
    })
    df.to_csv(output_csv, index=False)

    print("=== Smart Workstation Posture Monitor PoC Summary ===")
    print(f"Total samples: {len(df)} (300 s)")
    print(f"Alerts triggered: {int(df['alert_triggered'].sum())} s")
    print(f"Calendar-deferred violation seconds: {int(((df['continuous_violation_sec'] >= 120) & (df['calendar_focus_block'] == 1)).sum())} s")
    print(f"Anti-gaming events rejected: {int(df['gaming_rejected'].sum())} s")
    print(f"Saved raw log to: {output_csv}")

if __name__ == "__main__":
    run_simulation()
