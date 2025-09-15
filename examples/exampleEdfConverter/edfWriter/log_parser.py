#!/usr/bin/env python3

from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timedelta
from pytz import timezone

@dataclass
class TStep:
    data: list[int]
    rel_timestamp_ms: int
    step_id: int

@dataclass
class TLoop:
    steps: list[TStep]
    start_time: datetime
    loop_id: int

def parse_steps(file_path: str) -> list[TStep]:
    steps: list[TStep] = []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            int_list = [int(x) for x in line.split(",")]
            if len(int_list) == 10:
                steps.append(TStep(int_list, int_list.pop(0), int_list.pop(-1)))
    return steps

def get_loops(file_path: str) -> list[TLoop]:
    steps = parse_steps(file_path)
    loops: list[TLoop] = []
    loop_id = 0
    initial_time = datetime.now().astimezone(timezone("Europe/Zurich"))
    initial_timestamp_ms = steps[0].rel_timestamp_ms
    loop_initial_timestamp_ms: int
    for step in steps:
        if step.step_id == 1:
            loop_id += 1
            loop_initial_timestamp_ms = step.rel_timestamp_ms
            loop_start_time = initial_time + timedelta(milliseconds=(loop_initial_timestamp_ms - initial_timestamp_ms))
            loops.append(TLoop([], loop_start_time, loop_id))
        if loop_id > 0:
            step.rel_timestamp_ms -= loop_initial_timestamp_ms
            loops[-1].steps.append(step)

    if loops[loop_id - 1].steps[-1].step_id != 80:
        loops.pop(-1)

    return loops