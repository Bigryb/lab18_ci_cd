import json
import sys
import traceback
from pathlib import Path

from controller import Supervisor


ROOT = Path(__file__).resolve().parents[3]

sys.path.insert(0, str(ROOT / "simulation" / "package"))

TARGET_DISTANCE = 2.0
WHEEL_RADIUS = 0.05
TOLERANCE = 0.1
TIME_LIMIT = 60.0

print("Starting robot controller...", flush=True)

robot = Supervisor()


def run_simulation():
    from app.motion import motion_speed

    timestep = int(robot.getBasicTimeStep())

    motors = [
        robot.getDevice("front left motor"),
        robot.getDevice("rear left motor"),
        robot.getDevice("front right motor"),
        robot.getDevice("rear right motor"),
    ]

    for motor in motors:
        motor.setPosition(float("inf"))
        motor.setVelocity(0.0)

    print("All four motors initialized", flush=True)

    for _ in range(10):
        if robot.step(timestep) == -1:
            raise RuntimeError("Simulation stopped unexpectedly")

    node = robot.getSelf()

    start_position = node.getPosition()
    start_time = robot.getTime()

    print(f"Start position: {start_position}", flush=True)
    print("Starting movement...", flush=True)

    distance = 0.0
    last_report = 0.0

    while robot.step(timestep) != -1:
        position = node.getPosition()

        distance = position[0] - start_position[0]

        elapsed = robot.getTime() - start_time

        remaining = max(0.0, TARGET_DISTANCE - distance)

        speed = motion_speed(remaining, 10.0)

        wheel_speed = speed / WHEEL_RADIUS

        for motor in motors:
            motor.setVelocity(wheel_speed)

        if elapsed - last_report >= 5.0:
            print(
                f"Time: {elapsed:.2f} s | "
                f"Distance: {distance:.3f} m | "
                f"Speed: {speed:.3f} m/s",
                flush=True,
            )

            last_report = elapsed

        if speed == 0.0:
            print("Target reached", flush=True)
            break

        if elapsed >= TIME_LIMIT:
            print("Simulation time limit reached", flush=True)
            break

    for motor in motors:
        motor.setVelocity(0.0)

    for _ in range(10):
        if robot.step(timestep) == -1:
            break

    position = node.getPosition()

    distance = position[0] - start_position[0]

    lateral_error = abs(position[1] - start_position[1])

    passed = (
        abs(distance - TARGET_DISTANCE) <= TOLERANCE
        and lateral_error <= TOLERANCE
    )

    result = {
        "scenario": "Move forward 2 meters",
        "robot": "Custom four-wheel mobile robot",
        "target_distance_m": TARGET_DISTANCE,
        "actual_distance_m": round(distance, 4),
        "lateral_error_m": round(lateral_error, 4),
        "tolerance_m": TOLERANCE,
        "simulation_time_s": round(
            robot.getTime() - start_time, 2
        ),
        "result": "PASS" if passed else "FAIL",
    }

    reports = ROOT / "reports"
    reports.mkdir(exist_ok=True)

    (reports / "sitl-result.json").write_text(
        json.dumps(result, indent=4),
        encoding="utf-8",
    )

    print(json.dumps(result, indent=4), flush=True)

    return passed


try:
    success = run_simulation()

    robot.simulationQuit(0 if success else 1)

except Exception:
    traceback.print_exc()

    robot.simulationQuit(1)