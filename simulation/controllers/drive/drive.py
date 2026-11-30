import json
import sys
from pathlib import Path

from controller import Supervisor


root = Path(__file__).resolve().parents[3]

sys.path.insert(0, str(root / "simulation" / "package"))

from app.motion import motion_speed  # noqa: E402


TARGET_DISTANCE = 2.0
WHEEL_RADIUS = 0.02
TOLERANCE = 0.1
TIME_LIMIT = 60.0

robot = Supervisor()
timestep = int(robot.getBasicTimeStep())

left = robot.getDevice("left wheel motor")
right = robot.getDevice("right wheel motor")

left.setPosition(float("inf"))
right.setPosition(float("inf"))

left.setVelocity(0.0)
right.setVelocity(0.0)

for _ in range(10):
    robot.step(timestep)

node = robot.getSelf()
start_position = node.getPosition()
start_time = robot.getTime()

distance = 0.0

while robot.step(timestep) != -1:
    position = node.getPosition()
    distance = position[0] - start_position[0]
    remaining = max(0.0, TARGET_DISTANCE - distance)
    speed = motion_speed(remaining, 10.0)
    wheel_speed = speed / WHEEL_RADIUS
    left.setVelocity(wheel_speed)
    right.setVelocity(wheel_speed)

    if speed == 0.0:
        break

    if robot.getTime() - start_time >= TIME_LIMIT:
        break

left.setVelocity(0.0)
right.setVelocity(0.0)
for _ in range(10):
    robot.step(timestep)

position = node.getPosition()
distance = position[0] - start_position[0]
lateral_error = abs(position[1] - start_position[1])

passed = abs(distance - TARGET_DISTANCE) <= TOLERANCE and lateral_error <= TOLERANCE

result = {
    "scenario": "Move forward 2 meters",
    "target_distance_m": TARGET_DISTANCE,
    "actual_distance_m": round(distance, 4),
    "lateral_error_m": round(lateral_error, 4),
    "tolerance_m": TOLERANCE,
    "simulation_time_s": round(robot.getTime() - start_time, 2),
    "result": "PASS" if passed else "FAIL",
}

reports = root / "reports"
reports.mkdir(exist_ok=True)
(reports / "sitl-result.json").write_text(
    json.dumps(result, indent=4),
    encoding="utf-8",
)

print(json.dumps(result, indent=4), flush=True)
robot.simulationQuit(0 if passed else 1)
