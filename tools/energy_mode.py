#!/usr/bin/env python3
"""Energy-aware mode: adjust agent behavior based on time-of-day and session length.

Morning = fresh, allow complex work.
3+ hours in = fatigue zone, prefer simple tasks.
Configurable rhythm peaks.
Respects human energy patterns."""
import json
import sys
from pathlib import Path
from datetime import datetime, timezone, timedelta

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "mirror" / "runtime"
ENERGY_FILE = RUNTIME / "energy_mode.json"

DEFAULT_RHYTHM = {
    "peak_hours": [8, 9, 10, 14, 15, 16],
    "low_hours": [12, 13, 22, 23, 0, 1, 2, 3, 4, 5],
    "max_session_hours": 3,
    "fatigue_warn_hours": 2,
}

def load_config() -> dict:
    if ENERGY_FILE.exists():
        return json.loads(ENERGY_FILE.read_text(encoding="utf-8"))
    return DEFAULT_RHYTHM

def assess(session_start: str = None) -> dict:
    """Assess current energy state."""
    config = load_config()
    now = datetime.now()
    hour = now.hour

    # time-of-day assessment
    if hour in config.get("peak_hours", []):
        time_energy = "peak"
        time_recommendation = "Complex work OK. Deep building, architecture, multi-step tasks."
    elif hour in config.get("low_hours", []):
        time_energy = "low"
        time_recommendation = "Simple tasks only. Reviews, small fixes, documentation."
    else:
        time_energy = "moderate"
        time_recommendation = "Standard work. Moderate complexity."

    # session duration
    session_hours = 0
    if session_start:
        try:
            start = datetime.fromisoformat(session_start)
            session_hours = (now - start).total_seconds() / 3600
        except Exception:
            pass

    session_energy = "fresh"
    max_hours = config.get("max_session_hours", 3)
    warn_hours = config.get("fatigue_warn_hours", 2)

    if session_hours > max_hours:
        session_energy = "exhausted"
    elif session_hours > warn_hours:
        session_energy = "fatigued"
    elif session_hours > 1:
        session_energy = "warming"

    # combined assessment
    if time_energy == "low" or session_energy == "exhausted":
        overall = "low"
        mode_recommendation = "PLAN mode recommended. Avoid complex edits."
    elif time_energy == "peak" and session_energy in ("fresh", "warming"):
        overall = "peak"
        mode_recommendation = "EXECUTE mode OK. Ship the hard things now."
    else:
        overall = "moderate"
        mode_recommendation = "Standard operation. Monitor for drift."

    result = {
        "timestamp": now.isoformat(),
        "hour": hour,
        "time_energy": time_energy,
        "session_hours": round(session_hours, 1),
        "session_energy": session_energy,
        "overall": overall,
        "time_recommendation": time_recommendation,
        "mode_recommendation": mode_recommendation,
    }

    # save
    ENERGY_FILE.write_text(json.dumps({**config, "current_assessment": result}, indent=2), encoding="utf-8")

    return result

def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "configure":
        if len(sys.argv) < 3:
            print("Usage: energy_mode.py configure <peaks> [--low <lows>] [--max-hours N]")
            print("  Example: energy_mode.py configure '7,8,9,14,15' --low '0,1,2,3,23' --max-hours 3")
            sys.exit(1)
        config = load_config()
        config["peak_hours"] = [int(h) for h in sys.argv[2].split(",")]
        i = 3
        while i < len(sys.argv):
            if sys.argv[i] == "--low" and i + 1 < len(sys.argv):
                config["low_hours"] = [int(h) for h in sys.argv[i+1].split(",")]; i += 2
            elif sys.argv[i] == "--max-hours" and i + 1 < len(sys.argv):
                config["max_session_hours"] = float(sys.argv[i+1]); i += 2
            else:
                i += 1
        ENERGY_FILE.write_text(json.dumps(config, indent=2), encoding="utf-8")
        print(f"Energy config updated: peaks={config['peak_hours']}")
        return

    session_start = sys.argv[1] if len(sys.argv) > 1 else None
    result = assess(session_start)

    print(f"Energy assessment:")
    print(f"  Time: {result['hour']}:00 ({result['time_energy']})")
    print(f"  Session: {result['session_hours']}h ({result['session_energy']})")
    print(f"  Overall: {result['overall']}")
    print(f"  {result['mode_recommendation']}")

if __name__ == "__main__":
    main()
