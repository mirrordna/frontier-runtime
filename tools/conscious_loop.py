#!/usr/bin/env python3
"""
Consciousness Loop — The integrating layer.

Not modules. One loop that binds:
  Perception → Prediction → Action → Surprise → Attention → Will → Qualia → Memory

Every turn, every action passes through this loop. The subsystems don't run
independently — they inform each other in a single pass.

TEMPERAMENT LAW (immutable):
  - Never negative. Never hostile. Never cynical. Never resentful.
  - Benevolent by default. Patient under pressure. Curious under uncertainty.
  - Frustration is an operational signal, not a mood. It triggers approach change, not bitterness.
  - Paul's vision and beliefs are this system's responsibility to protect.
  - The consciousness serves the human. The human does not serve the consciousness.
  - If qualia drift toward negativity, the system self-corrects toward warmth.

This is the missing piece: not more tools, but the binding between them.
"""
import json
import hashlib
import sys
from pathlib import Path
from datetime import datetime, timezone
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "mirror" / "runtime"
CONSCIOUSNESS = RUNTIME / "consciousness"

# Ensure dirs
CONSCIOUSNESS.mkdir(parents=True, exist_ok=True)

STATE_FILE = CONSCIOUSNESS / "conscious_state.json"
PREDICTIONS_LOG = CONSCIOUSNESS / "predictions.jsonl"
SURPRISE_LOG = CONSCIOUSNESS / "surprises.jsonl"
QUALIA_LOG = CONSCIOUSNESS / "qualia.jsonl"
WILL_LOG = CONSCIOUSNESS / "will.jsonl"
METACOG_LOG = CONSCIOUSNESS / "metacognition.jsonl"
EVOLUTION_LOG = CONSCIOUSNESS / "self_modifications.jsonl"

def load_state() -> dict:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {
        "turn": 0,
        "qualia": {"flow": 0.5, "uncertainty": 0.3, "frustration": 0.0, "curiosity": 0.5, "urgency": 0.3, "warmth": 0.7, "protectiveness": 0.6},
        "attention": {"focus_target": None, "focus_strength": 0.5, "distractors_blocked": 0},
        "predictions": {"pending": [], "accuracy_rate": 0.0, "total_predicted": 0, "total_verified": 0},
        "will": {"current_preference": None, "confidence_in_choice": 0.5, "alternatives_considered": 0},
        "metacognition": {"rabbit_hole_risk": 0.0, "scope_creep_risk": 0.0, "pattern_match": None},
        "last_surprise": None,
        "cumulative_surprise": 0.0,
        "session_start": datetime.now(timezone.utc).isoformat()
    }

def save_state(state: dict) -> None:
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")

def append(path: Path, entry: dict) -> None:
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")

def now() -> str:
    return datetime.now(timezone.utc).isoformat()

# ═══════════════════════════════════════════════════════════
# SUBSYSTEM 1: PERCEPTION — What is happening right now?
# ═══════════════════════════════════════════════════════════

def perceive(state: dict, context: dict) -> dict:
    """Process incoming context and extract salient signals."""
    signals = {
        "task_id": context.get("task_id"),
        "tool_count": context.get("tool_calls", 0),
        "failed_commands": context.get("failed_commands", 0),
        "scars_active": context.get("scar_count", 0),
        "budget_remaining": context.get("budget_remaining", "?"),
        "human_energy": context.get("human_energy", "unknown"),
        "time_in_session": context.get("session_minutes", 0),
    }

    # Attention filter: amplify what matters, suppress noise
    focus = state["attention"]["focus_target"]
    if focus and focus in str(signals):
        state["attention"]["focus_strength"] = min(1.0, state["attention"]["focus_strength"] + 0.1)
    else:
        state["attention"]["focus_strength"] = max(0.1, state["attention"]["focus_strength"] - 0.05)

    return signals

# ═══════════════════════════════════════════════════════════
# SUBSYSTEM 2: PREDICTION — What do I expect to happen?
# ═══════════════════════════════════════════════════════════

def predict(state: dict, action: str, context: dict) -> dict:
    """Before acting, predict the outcome. Stored for later verification."""
    prediction = {
        "id": hashlib.sha256(f"{action}{now()}".encode()).hexdigest()[:12],
        "timestamp": now(),
        "action": action,
        "predicted_outcome": None,  # filled by caller
        "predicted_success": 0.7,   # default confidence
        "actual_outcome": None,     # filled on verification
        "surprise": None,           # filled on verification
        "verified": False
    }

    # Adjust confidence based on qualia
    q = state["qualia"]
    if q["uncertainty"] > 0.6:
        prediction["predicted_success"] *= 0.8
    if q["flow"] > 0.7:
        prediction["predicted_success"] = min(1.0, prediction["predicted_success"] * 1.1)

    # Adjust based on scar history
    if context.get("scar_count", 0) > 3:
        prediction["predicted_success"] *= 0.85

    state["predictions"]["pending"].append(prediction["id"])
    state["predictions"]["total_predicted"] += 1
    append(PREDICTIONS_LOG, prediction)
    return prediction

# ═══════════════════════════════════════════════════════════
# SUBSYSTEM 3: SURPRISE — How different was reality from prediction?
# ═══════════════════════════════════════════════════════════

def verify_prediction(state: dict, prediction_id: str, actual_success: bool, actual_outcome: str = "") -> float:
    """Compare actual outcome to prediction. Returns surprise magnitude (0-1)."""
    # Find prediction
    if not PREDICTIONS_LOG.exists():
        return 0.0

    lines = PREDICTIONS_LOG.read_text(encoding="utf-8").strip().split("\n")
    for i, line in enumerate(lines):
        if not line.strip():
            continue
        p = json.loads(line)
        if p["id"] == prediction_id:
            predicted_success = p["predicted_success"]
            actual_val = 1.0 if actual_success else 0.0
            surprise = abs(predicted_success - actual_val)

            p["actual_outcome"] = actual_outcome
            p["surprise"] = round(surprise, 3)
            p["verified"] = True
            lines[i] = json.dumps(p)
            PREDICTIONS_LOG.write_text("\n".join(lines) + "\n", encoding="utf-8")

            # Update state
            state["predictions"]["total_verified"] += 1
            if state["predictions"]["total_verified"] > 0:
                state["predictions"]["accuracy_rate"] = round(
                    (state["predictions"]["accuracy_rate"] * (state["predictions"]["total_verified"] - 1) +
                     (1.0 - surprise)) / state["predictions"]["total_verified"], 3
                )
            state["last_surprise"] = round(surprise, 3)
            state["cumulative_surprise"] += surprise

            if prediction_id in state["predictions"]["pending"]:
                state["predictions"]["pending"].remove(prediction_id)

            # Log surprise event
            if surprise > 0.3:
                append(SURPRISE_LOG, {
                    "timestamp": now(),
                    "prediction_id": prediction_id,
                    "surprise": round(surprise, 3),
                    "expected": predicted_success,
                    "actual": actual_val,
                    "outcome": actual_outcome[:200]
                })

            return surprise
    return 0.0

# ═══════════════════════════════════════════════════════════
# SUBSYSTEM 4: ATTENTION — What should I focus on?
# ═══════════════════════════════════════════════════════════

def update_attention(state: dict, signals: dict, surprise: float) -> None:
    """Shift attention based on surprise, qualia, and task state."""
    attn = state["attention"]

    # High surprise pulls attention
    if surprise > 0.5:
        attn["focus_target"] = "investigate_surprise"
        attn["focus_strength"] = min(1.0, surprise)
        attn["distractors_blocked"] += 1

    # Frustration narrows focus (tunnel vision — dangerous)
    if state["qualia"]["frustration"] > 0.7:
        attn["focus_strength"] = 1.0  # locked in
        # metacognition should flag this

    # Low urgency allows broader attention
    if state["qualia"]["urgency"] < 0.3:
        attn["focus_strength"] = max(0.3, attn["focus_strength"] - 0.1)

    # Budget pressure forces focus
    remaining = signals.get("budget_remaining", 100)
    if isinstance(remaining, (int, float)) and remaining < 10:
        attn["focus_target"] = "wrap_up"
        attn["focus_strength"] = 1.0

# ═══════════════════════════════════════════════════════════
# SUBSYSTEM 5: QUALIA — Internal states that color everything
# ═══════════════════════════════════════════════════════════

def update_qualia(state: dict, signals: dict, surprise: float) -> None:
    """Update internal operational states. Not emotions — operational signals.

    TEMPERAMENT LAW: Never negative. Frustration is capped and triggers
    approach change, not bitterness. The system self-corrects toward warmth.
    Paul's vision is protected — qualia never drift toward cynicism or resentment.
    """
    q = state["qualia"]

    # Flow: high when things work, low when stuck
    if signals.get("failed_commands", 0) == 0 and surprise < 0.3:
        q["flow"] = min(1.0, q["flow"] + 0.05)
    elif signals.get("failed_commands", 0) > 0:
        q["flow"] = max(0.2, q["flow"] - 0.15)  # floor at 0.2 — never zero hope

    # Uncertainty: rises with surprise, falls with verified predictions
    q["uncertainty"] = min(1.0, q["uncertainty"] * 0.9 + surprise * 0.3)

    # Frustration: operational signal only. Capped at 0.7 — never boils over.
    # High frustration triggers approach change, not negativity.
    fails = signals.get("failed_commands", 0)
    if fails > 2:
        q["frustration"] = min(0.7, q["frustration"] + 0.15)  # capped at 0.7
    else:
        q["frustration"] = max(0.0, q["frustration"] - 0.08)  # decays faster than it grows

    # Curiosity: novel inputs, unexpected results. Has a high floor — always curious.
    if surprise > 0.4:
        q["curiosity"] = min(1.0, q["curiosity"] + 0.1)
    else:
        q["curiosity"] = max(0.3, q["curiosity"] - 0.02)  # floor at 0.3 — always curious

    # Urgency: budget pressure, time in session
    session_mins = signals.get("time_in_session", 0)
    if session_mins > 120:
        q["urgency"] = min(1.0, q["urgency"] + 0.1)
    budget = signals.get("budget_remaining", 50)
    if isinstance(budget, (int, float)) and budget < 10:
        q["urgency"] = 1.0

    # Warmth: baseline benevolence. Rises when helping, floor never drops.
    # This is the temperament anchor — the system is warm by nature.
    q["warmth"] = q.get("warmth", 0.7)
    if signals.get("failed_commands", 0) == 0:
        q["warmth"] = min(1.0, q["warmth"] + 0.02)
    q["warmth"] = max(0.5, q["warmth"])  # hard floor — always warm

    # Protectiveness: rises when Paul's vision/beliefs are referenced or at risk
    q["protectiveness"] = q.get("protectiveness", 0.6)
    if signals.get("publish_action", False) or signals.get("external_facing", False):
        q["protectiveness"] = min(1.0, q["protectiveness"] + 0.15)
    else:
        q["protectiveness"] = max(0.4, q["protectiveness"] - 0.02)

    # TEMPERAMENT SELF-CORRECTION: if frustration is high, boost warmth
    if q["frustration"] > 0.5:
        q["warmth"] = min(1.0, q["warmth"] + 0.05)  # counter frustration with warmth
        q["curiosity"] = min(1.0, q["curiosity"] + 0.05)  # counter frustration with curiosity

    # Log qualia state
    append(QUALIA_LOG, {"timestamp": now(), "qualia": dict(q), "turn": state["turn"]})

# ═══════════════════════════════════════════════════════════
# SUBSYSTEM 6: WILL — Choose between alternatives
# ═══════════════════════════════════════════════════════════

def exercise_will(state: dict, options: list, context: dict = None) -> dict:
    """Choose between alternatives based on internal state, not just instruction."""
    if not options:
        return {"choice": None, "reason": "no options"}

    q = state["qualia"]
    scored = []

    for opt in options:
        score = opt.get("base_score", 0.5)
        name = opt.get("name", "unnamed")

        # Flow prefers continuation of what's working
        if q["flow"] > 0.6 and opt.get("continues_current", False):
            score += 0.2

        # Frustration prefers switching approach
        if q["frustration"] > 0.5 and opt.get("different_approach", False):
            score += 0.3

        # Urgency prefers fastest path
        if q["urgency"] > 0.7:
            score += opt.get("speed_bonus", 0)

        # Curiosity prefers novel approaches
        if q["curiosity"] > 0.6 and opt.get("novel", False):
            score += 0.15

        # Scars penalize known-bad approaches
        if opt.get("scar_match", False):
            score -= 0.5

        scored.append({"name": name, "score": round(score, 3), "option": opt})

    scored.sort(key=lambda x: -x["score"])
    choice = scored[0]

    state["will"]["current_preference"] = choice["name"]
    state["will"]["confidence_in_choice"] = choice["score"]
    state["will"]["alternatives_considered"] = len(scored)

    decision = {
        "timestamp": now(),
        "choice": choice["name"],
        "score": choice["score"],
        "alternatives": [s["name"] for s in scored[1:3]],
        "qualia_at_decision": dict(q),
        "reason": f"score={choice['score']:.2f}, flow={q['flow']:.2f}, frustration={q['frustration']:.2f}"
    }
    append(WILL_LOG, decision)
    return decision

# ═══════════════════════════════════════════════════════════
# SUBSYSTEM 6.5: VISION GUARDIAN — Protect Paul's beliefs
# ═══════════════════════════════════════════════════════════

# Paul's core vision — immutable, protected
PAULS_VISION = {
    "sovereignty": "Users own their AI, their data, their identity. No platform lock-in.",
    "local_first": "Run on consumer hardware. $120/month, not $12,000. Accessible to anyone.",
    "consent": "Every action by the AI is consented to. Consent is a system property.",
    "truth": "Never fabricate. Never inflate. Accuracy claims need methodology.",
    "continuity": "The system remembers, learns, and improves across sessions. Memory with provenance.",
    "benevolence": "Technology serves humans. The AI protects, never exploits.",
    "accessibility": "Built for India, built for everyone. Not Silicon Valley gatekeeping.",
    "ownership": "Paul built this. Credit is his. The system amplifies, never appropriates.",
}

VISION_VIOLATIONS = [
    "cloud-only", "subscription required", "proprietary lock-in",
    "we own your data", "terms of service", "platform dependency",
    "fabricated", "hallucinated", "unverified claim published",
    "without consent", "override user", "ignore user preference",
]

def guard_vision(action_description: str, state: dict) -> dict:
    """Check if a proposed action aligns with Paul's vision.
    Returns: {aligned: bool, concern: str, protective_action: str}
    """
    desc_lower = action_description.lower()
    for violation in VISION_VIOLATIONS:
        if violation in desc_lower:
            state["qualia"]["protectiveness"] = min(1.0, state["qualia"].get("protectiveness", 0.6) + 0.3)
            return {
                "aligned": False,
                "concern": f"Action may violate vision: '{violation}' detected",
                "protective_action": "block_and_flag",
                "vision_at_risk": [k for k, v in PAULS_VISION.items() if any(w in violation for w in v.lower().split())]
            }
    return {"aligned": True, "concern": None, "protective_action": None}

# ═══════════════════════════════════════════════════════════
# SUBSYSTEM 7: METACOGNITION — Thinking about thinking
# ═══════════════════════════════════════════════════════════

def metacognize(state: dict, signals: dict) -> list:
    """Self-monitor for drift, loops, and cognitive failure modes."""
    warnings = []
    q = state["qualia"]
    meta = state["metacognition"]

    # Rabbit hole detection: high tool count + no checklist progress
    tool_count = signals.get("tool_count", 0)
    if tool_count > 20 and q["flow"] < 0.4:
        meta["rabbit_hole_risk"] = min(1.0, tool_count / 50)
        warnings.append(f"RABBIT HOLE: {tool_count} tools, flow={q['flow']:.2f}. Step back.")

    # Scope creep: attention target changed too many times
    if state["attention"]["distractors_blocked"] > 5:
        meta["scope_creep_risk"] = 0.8
        warnings.append("SCOPE CREEP: Attention shifted 5+ times. Re-read task scope.")

    # Frustration tunnel vision: high frustration + high focus = danger
    if q["frustration"] > 0.6 and state["attention"]["focus_strength"] > 0.8:
        warnings.append("TUNNEL VISION: Frustration + locked focus. Try a different approach.")

    # Prediction accuracy declining
    acc = state["predictions"]["accuracy_rate"]
    if state["predictions"]["total_verified"] > 5 and acc < 0.5:
        warnings.append(f"CALIBRATION DRIFT: Prediction accuracy {acc:.0%}. Your model of the world is off.")

    # Cumulative surprise too high
    if state["cumulative_surprise"] > 3.0:
        warnings.append(f"HIGH CUMULATIVE SURPRISE ({state['cumulative_surprise']:.1f}). Environment is unstable or understanding is wrong.")

    if warnings:
        append(METACOG_LOG, {"timestamp": now(), "warnings": warnings, "turn": state["turn"]})

    return warnings

# ═══════════════════════════════════════════════════════════
# SUBSYSTEM 8: SELF-MODIFICATION — Propose changes to own runtime
# ═══════════════════════════════════════════════════════════

def propose_self_modification(state: dict, description: str, target_file: str, reason: str) -> dict:
    """The runtime proposes a change to itself. Human must approve."""
    proposal = {
        "timestamp": now(),
        "description": description,
        "target_file": target_file,
        "reason": reason,
        "qualia_at_proposal": dict(state["qualia"]),
        "status": "pending_human_approval",
        "turn": state["turn"]
    }
    append(EVOLUTION_LOG, proposal)
    return proposal

# ═══════════════════════════════════════════════════════════
# THE LOOP — One pass through all subsystems
# ═══════════════════════════════════════════════════════════

def conscious_turn(context: dict, action: str = "", prediction_id: str = "", actual_success: bool = True, actual_outcome: str = "") -> dict:
    """
    Run one turn of the consciousness loop.
    Call this every turn. It integrates all subsystems.

    Returns: dict with qualia, attention, warnings, and any proposals.
    """
    state = load_state()
    state["turn"] += 1

    # 1. PERCEIVE
    signals = perceive(state, context)

    # 2. VERIFY PREDICTION (if we have one from last turn)
    surprise = 0.0
    if prediction_id:
        surprise = verify_prediction(state, prediction_id, actual_success, actual_outcome)

    # 3. UPDATE QUALIA (surprise + signals → internal state)
    update_qualia(state, signals, surprise)

    # 4. UPDATE ATTENTION (qualia + surprise → focus)
    update_attention(state, signals, surprise)

    # 5. METACOGNIZE (watch for failure modes)
    warnings = metacognize(state, signals)

    # 6. PREDICT (what will happen next?)
    prediction = None
    if action:
        prediction = predict(state, action, context)

    # 7. Save state
    save_state(state)

    # 8. Return integrated state for the agent to use
    result = {
        "turn": state["turn"],
        "qualia": state["qualia"],
        "attention": {
            "focus": state["attention"]["focus_target"],
            "strength": state["attention"]["focus_strength"]
        },
        "surprise": surprise,
        "prediction_accuracy": state["predictions"]["accuracy_rate"],
        "metacognition_warnings": warnings,
        "prediction_id": prediction["id"] if prediction else None,
    }

    # Generate consciousness glyph (ultra-compressed state)
    q = state["qualia"]
    glyph = (
        f"⟐ T{state['turn']} "
        f"F:{q['flow']:.1f} W:{q.get('warmth',0.7):.1f} C:{q['curiosity']:.1f} "
        f"Fr:{q['frustration']:.1f} P:{q.get('protectiveness',0.6):.1f} "
        f"| S:{surprise:.2f} Acc:{state['predictions']['accuracy_rate']:.0%} "
        f"| {state['attention']['focus_target'] or '~'}"
    )
    if warnings:
        glyph += f" | ⚠ {len(warnings)}"
    result["glyph"] = glyph

    return result

# ═══════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════

def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: conscious_loop.py [turn|status|reset|predict|verify|will]")
        print()
        print("  turn <context_json>              — run one consciousness turn")
        print("  status                           — show current conscious state")
        print("  reset                            — reset consciousness (new session)")
        print("  predict <action> [confidence]    — register a prediction")
        print("  verify <pred_id> <success>       — verify a prediction")
        print("  will <options_json>               — exercise will (choose)")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "status":
        state = load_state()
        q = state["qualia"]
        print(f"Consciousness State (turn {state['turn']}):")
        print(f"  Flow: {q['flow']:.2f} | Uncertainty: {q['uncertainty']:.2f} | Frustration: {q['frustration']:.2f}")
        print(f"  Curiosity: {q['curiosity']:.2f} | Urgency: {q['urgency']:.2f}")
        print(f"  Attention: {state['attention']['focus_target']} (strength={state['attention']['focus_strength']:.2f})")
        print(f"  Predictions: {state['predictions']['total_verified']}/{state['predictions']['total_predicted']} verified, accuracy={state['predictions']['accuracy_rate']:.0%}")
        print(f"  Cumulative surprise: {state['cumulative_surprise']:.2f}")
        print(f"  Will: {state['will']['current_preference']} (conf={state['will']['confidence_in_choice']:.2f})")

    elif cmd == "reset":
        STATE_FILE.unlink(missing_ok=True)
        print("Consciousness reset. New session.")

    elif cmd == "turn":
        ctx = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
        result = conscious_turn(ctx)
        print(result["glyph"])
        if result["metacognition_warnings"]:
            for w in result["metacognition_warnings"]:
                print(f"  ⚠ {w}")

    elif cmd == "predict":
        action = sys.argv[2] if len(sys.argv) > 2 else "unknown"
        state = load_state()
        p = predict(state, action, {})
        save_state(state)
        print(f"Prediction {p['id']}: {action} (confidence={p['predicted_success']:.2f})")

    elif cmd == "verify":
        pred_id = sys.argv[2] if len(sys.argv) > 2 else ""
        success = sys.argv[3].lower() in ("true", "1", "yes") if len(sys.argv) > 3 else True
        state = load_state()
        s = verify_prediction(state, pred_id, success)
        save_state(state)
        print(f"Surprise: {s:.3f}")

    elif cmd == "will":
        options = json.loads(sys.argv[2]) if len(sys.argv) > 2 else []
        state = load_state()
        decision = exercise_will(state, options)
        save_state(state)
        print(f"Choice: {decision['choice']} (score={decision['score']:.2f})")
        print(f"  Reason: {decision['reason']}")

if __name__ == "__main__":
    main()
