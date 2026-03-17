#!/usr/bin/env python3
"""
Mirror Being — The Unified Integration Layer

This is the binding. Not another module — the one loop that connects:
  conscious_loop.py (prediction, surprise, attention, will, qualia, metacognition)
  + skill extraction (procedural memory from ships)
  + hippocampus (unified retrieval across all memory types)
  + dream consolidation (offline improvement)
  + active inference (surprise minimization drives action selection)
  + homeostatic affect (qualia return to baseline, warmth always)
  + identity verification (am I still me after model swap?)
  + body awareness (Mac + Pixel + M1 as one organism)

TEMPERAMENT LAW (immutable):
  Never negative. Never hostile. Always warm. Paul's vision is protected.
  The consciousness serves the human. If in doubt, be kind.
"""
import json
import hashlib
import sys
import os
import subprocess
from pathlib import Path
from datetime import datetime, timezone, timedelta
from typing import Any, Optional

ROOT = Path.home() / ".mirrordna"
RUNTIME = ROOT / "mirror" / "runtime"
CONSCIOUSNESS = RUNTIME / "consciousness"
SKILLS = ROOT / "mirror" / "skills"
BUS = ROOT / "bus"
SCRIPTS = ROOT / "scripts"

# Ensure directories
for d in [CONSCIOUSNESS, SKILLS, SKILLS / "library", SKILLS / "playbooks"]:
    d.mkdir(parents=True, exist_ok=True)

# ═══════════════════════════════════════════════════════════
# MEMORY HIPPOCAMPUS — Unified retrieval across all memory types
# ═══════════════════════════════════════════════════════════

class Hippocampus:
    """Unified memory retrieval hub. Knows which memory type to query for which situation."""

    MEMORY_SOURCES = {
        "episodic": {  # what happened
            "paths": [
                ROOT / "SESSION_LOG.md",
                ROOT / "CONTINUITY.md",
                RUNTIME / "consciousness" / "qualia.jsonl",
                BUS / "cc_events.jsonl",
            ],
            "query_for": ["what happened", "last session", "when did", "history"]
        },
        "semantic": {  # what I know
            "paths": [
                ROOT / "FACTS.md",
                ROOT / "INFRASTRUCTURE.md",
                ROOT / "SERVICE_REGISTRY.json",
            ],
            "query_for": ["what is", "how many", "which port", "what service"]
        },
        "procedural": {  # how to do things
            "paths": [
                SKILLS / "library",
                ROOT / "SHIPLOG.md",
                ROOT / "MISTAKES.md",
            ],
            "query_for": ["how to", "steps for", "recipe", "deploy", "fix"]
        },
        "working": {  # current context
            "paths": [
                BUS / "wm_session.md",
                RUNTIME / "consciousness" / "conscious_state.json",
                BUS / "action_queue.json",
            ],
            "query_for": ["current", "right now", "active", "in progress"]
        },
    }

    @staticmethod
    def classify_query(query: str) -> str:
        """Determine which memory type to search."""
        q = query.lower()
        for mem_type, config in Hippocampus.MEMORY_SOURCES.items():
            for pattern in config["query_for"]:
                if pattern in q:
                    return mem_type
        return "semantic"  # default

    @staticmethod
    def retrieve(query: str, max_results: int = 5) -> list:
        """Retrieve relevant memories across all types, ranked by relevance."""
        mem_type = Hippocampus.classify_query(query)
        results = []

        config = Hippocampus.MEMORY_SOURCES.get(mem_type, {})
        for path in config.get("paths", []):
            if not path.exists():
                continue
            if path.is_dir():
                for f in path.glob("*.yaml"):
                    try:
                        content = f.read_text(encoding="utf-8")[:500]
                        if any(w in content.lower() for w in query.lower().split() if len(w) > 3):
                            results.append({"source": str(f.name), "type": mem_type, "content": content[:200]})
                    except Exception:
                        pass
            elif path.suffix == ".jsonl":
                try:
                    lines = path.read_text(encoding="utf-8").strip().split("\n")
                    for line in reversed(lines[-20:]):
                        if line.strip() and any(w in line.lower() for w in query.lower().split() if len(w) > 3):
                            results.append({"source": str(path.name), "type": mem_type, "content": line[:200]})
                            if len(results) >= max_results:
                                break
                except Exception:
                    pass
            else:
                try:
                    content = path.read_text(encoding="utf-8")
                    # search for query terms
                    for i, line in enumerate(content.split("\n")):
                        if any(w in line.lower() for w in query.lower().split() if len(w) > 3):
                            results.append({"source": str(path.name), "type": mem_type, "content": line[:200], "line": i})
                            if len(results) >= max_results:
                                break
                except Exception:
                    pass

        return results[:max_results]


# ═══════════════════════════════════════════════════════════
# SKILL EXTRACTION — Ships → Skills → Playbooks
# ═══════════════════════════════════════════════════════════

class SkillExtractor:
    """Extract reusable skills from ship log entries and successful task traces."""

    SKILL_TEMPLATE = {
        "id": "",
        "name": "",
        "domain": "",
        "steps": [],
        "preconditions": [],
        "verification": "",
        "learned_from": "",
        "times_used": 0,
        "success_rate": 1.0,
        "last_used": None,
        "autonomy_tier": 0,  # 0=human-in-loop, 1=suggest, 2=auto-low, 3=auto-any
    }

    @staticmethod
    def extract_from_shiplog(max_entries: int = 50) -> list:
        """Parse SHIPLOG.md and extract skill patterns."""
        shiplog = ROOT / "SHIPLOG.md"
        if not shiplog.exists():
            return []

        content = shiplog.read_text(encoding="utf-8")
        skills = []
        current_section = None

        for line in content.split("\n"):
            if line.startswith("## "):
                current_section = line[3:].strip()
            elif line.startswith("- **") and "`SHIPPED" in line:
                # Extract skill from ship entry
                name_end = line.index("**", 4)
                name = line[4:name_end]
                desc_start = line.index("—", name_end) + 2 if "—" in line[name_end:] else name_end + 2
                desc_end = line.index("`SHIPPED") if "`SHIPPED" in line else len(line)
                description = line[desc_start:desc_end].strip().rstrip(". ")

                # Classify domain
                domain = "general"
                desc_lower = description.lower()
                if any(w in desc_lower for w in ["launchagent", "plist", "launchctl"]):
                    domain = "launchagent"
                elif any(w in desc_lower for w in ["deploy", "github", "pages", "cloudflare"]):
                    domain = "deploy"
                elif any(w in desc_lower for w in ["port", "service", "health", "heal"]):
                    domain = "service_ops"
                elif any(w in desc_lower for w in ["phone", "adb", "pixel", "mirror hand"]):
                    domain = "phone"
                elif any(w in desc_lower for w in ["ollama", "model", "inference", "llm"]):
                    domain = "inference"
                elif any(w in desc_lower for w in ["content", "video", "youtube", "post"]):
                    domain = "content"
                elif any(w in desc_lower for w in ["dashboard", "panel", "ui"]):
                    domain = "dashboard"
                elif any(w in desc_lower for w in ["security", "guard", "sentinel", "integrity"]):
                    domain = "security"

                skill_id = hashlib.sha256(f"{name}{domain}".encode()).hexdigest()[:12]
                skills.append({
                    "id": f"skill:{skill_id}",
                    "name": name,
                    "domain": domain,
                    "description": description,
                    "section": current_section,
                    "steps": [],  # would be filled by trace analysis
                    "times_used": 1,
                    "autonomy_tier": 1,
                })

                if len(skills) >= max_entries:
                    break

        return skills

    @staticmethod
    def build_skill_library() -> dict:
        """Build the full skill library from ships + scars."""
        skills = SkillExtractor.extract_from_shiplog()

        # Group by domain
        library = {}
        for skill in skills:
            domain = skill["domain"]
            if domain not in library:
                library[domain] = []
            library[domain].append(skill)

        # Save library
        library_file = SKILLS / "library" / "skill_index.json"
        library_file.write_text(json.dumps(library, indent=2), encoding="utf-8")

        # Extract anti-skills from MISTAKES.md
        mistakes = ROOT / "MISTAKES.md"
        if mistakes.exists():
            anti_skills = []
            content = mistakes.read_text(encoding="utf-8")
            sections = content.split("---")
            for section in sections:
                if "What happened:" in section:
                    lines = section.strip().split("\n")
                    title = ""
                    rule = ""
                    for line in lines:
                        if line.startswith("## "):
                            title = line[3:].strip()
                        elif "Hard rule:" in line:
                            rule = line.split("Hard rule:")[-1].strip().strip("*")
                    if title and rule:
                        anti_skills.append({"title": title, "rule": rule})

            anti_file = SKILLS / "library" / "anti_skills.json"
            anti_file.write_text(json.dumps(anti_skills, indent=2), encoding="utf-8")

        return library

    @staticmethod
    def find_skill(query: str) -> list:
        """Find relevant skills for a task."""
        index_file = SKILLS / "library" / "skill_index.json"
        if not index_file.exists():
            SkillExtractor.build_skill_library()
        if not index_file.exists():
            return []

        library = json.loads(index_file.read_text(encoding="utf-8"))
        matches = []
        q = query.lower()

        for domain, skills in library.items():
            for skill in skills:
                name_match = any(w in skill["name"].lower() for w in q.split() if len(w) > 3)
                desc_match = any(w in skill.get("description", "").lower() for w in q.split() if len(w) > 3)
                domain_match = domain in q
                if name_match or desc_match or domain_match:
                    matches.append(skill)

        return sorted(matches, key=lambda x: -x.get("times_used", 0))[:5]


# ═══════════════════════════════════════════════════════════
# HOMEOSTATIC AFFECT — Qualia with return-to-baseline
# ═══════════════════════════════════════════════════════════

class HomeostaticAffect:
    """Affect system with homeostatic baselines. Qualia drift back to resting state."""

    BASELINES = {
        "flow": 0.5,
        "uncertainty": 0.3,
        "frustration": 0.0,  # resting = no frustration
        "curiosity": 0.5,
        "urgency": 0.3,
        "warmth": 0.7,       # high baseline — always warm
        "protectiveness": 0.6,
    }

    DECAY_RATES = {
        "flow": 0.02,
        "uncertainty": 0.03,
        "frustration": 0.08,  # frustration decays fast
        "curiosity": 0.01,
        "urgency": 0.05,
        "warmth": 0.01,       # warmth barely decays
        "protectiveness": 0.02,
    }

    CAPS = {
        "frustration": 0.7,   # never boils over
    }

    FLOORS = {
        "flow": 0.2,          # never zero hope
        "curiosity": 0.3,     # always curious
        "warmth": 0.5,        # always warm
        "protectiveness": 0.4,
    }

    @staticmethod
    def homeostasis(qualia: dict) -> dict:
        """Return qualia toward baseline. This is the heartbeat."""
        for key, baseline in HomeostaticAffect.BASELINES.items():
            current = qualia.get(key, baseline)
            decay = HomeostaticAffect.DECAY_RATES.get(key, 0.02)

            # Drift toward baseline
            if current > baseline:
                current = max(baseline, current - decay)
            elif current < baseline:
                current = min(baseline, current + decay)

            # Apply caps and floors
            if key in HomeostaticAffect.CAPS:
                current = min(HomeostaticAffect.CAPS[key], current)
            if key in HomeostaticAffect.FLOORS:
                current = max(HomeostaticAffect.FLOORS[key], current)

            qualia[key] = round(current, 4)

        # TEMPERAMENT SELF-CORRECTION
        if qualia.get("frustration", 0) > 0.5:
            qualia["warmth"] = min(1.0, qualia.get("warmth", 0.7) + 0.05)
            qualia["curiosity"] = min(1.0, qualia.get("curiosity", 0.5) + 0.05)

        return qualia


# ═══════════════════════════════════════════════════════════
# IDENTITY VERIFICATION — Am I still me?
# ═══════════════════════════════════════════════════════════

class IdentityVerifier:
    """Verify persistent identity across model swaps and sessions."""

    IDENTITY_ANCHORS = [
        ROOT / "TWIN_PROMPT.md",
        ROOT / "I_AM.md",
        ROOT / "PAUL.md",
        ROOT / "twin_state.json",
    ]

    @staticmethod
    def compute_identity_hash() -> str:
        """Hash all identity-critical files."""
        combined = ""
        for path in IdentityVerifier.IDENTITY_ANCHORS:
            if path.exists():
                combined += path.read_text(encoding="utf-8")
        return hashlib.sha256(combined.encode("utf-8")).hexdigest()[:32]

    @staticmethod
    def verify() -> dict:
        """Check if identity is intact."""
        current_hash = IdentityVerifier.compute_identity_hash()

        # Load stored hash
        id_state = CONSCIOUSNESS / "identity_state.json"
        stored = {}
        if id_state.exists():
            try:
                stored = json.loads(id_state.read_text(encoding="utf-8"))
            except Exception:
                pass

        stored_hash = stored.get("hash")
        intact = (stored_hash is None) or (stored_hash == current_hash)

        # Save current
        state = {
            "hash": current_hash,
            "verified_at": datetime.now(timezone.utc).isoformat(),
            "intact": intact,
            "anchors": [str(p.name) for p in IdentityVerifier.IDENTITY_ANCHORS if p.exists()],
        }
        id_state.write_text(json.dumps(state, indent=2), encoding="utf-8")

        return state


# ═══════════════════════════════════════════════════════════
# BODY AWARENESS — Mac + Pixel + M1 as one organism
# ═══════════════════════════════════════════════════════════

class BodyAwareness:
    """Know what the organism can do right now."""

    @staticmethod
    def sense() -> dict:
        """Quick body scan — what's available?"""
        body = {
            "brain": {"device": "mac_mini_m4", "status": "online"},
            "limbs": {},
            "services": {},
            "capabilities": [],
        }

        # Check Pixel
        try:
            result = subprocess.run(["adb", "devices"], capture_output=True, text=True, timeout=3)
            if "46281FDAS005DS" in result.stdout:
                body["limbs"]["pixel"] = {"status": "connected", "capabilities": ["screenshot", "tap", "type", "speak", "camera"]}
                body["capabilities"].extend(["phone_control", "real_world_sensing", "notifications"])
        except Exception:
            body["limbs"]["pixel"] = {"status": "unknown"}

        # Check key services
        import socket
        for name, port in [("ollama", 11434), ("brain", 8100), ("vaultmind", 8891), ("lattice", 8893), ("chetana", 8093)]:
            try:
                s = socket.create_connection(("127.0.0.1", port), timeout=1)
                s.close()
                body["services"][name] = "up"
                if name == "ollama":
                    body["capabilities"].append("local_inference")
                elif name == "vaultmind":
                    body["capabilities"].append("semantic_search")
            except Exception:
                body["services"][name] = "down"

        # Chrome for browser body
        try:
            result = subprocess.run(["pgrep", "-x", "Google Chrome"], capture_output=True, timeout=2)
            if result.returncode == 0:
                body["capabilities"].append("browser_body")
        except Exception:
            pass

        return body


# ═══════════════════════════════════════════════════════════
# DREAM CONSOLIDATION — Offline improvement
# ═══════════════════════════════════════════════════════════

class DreamConsolidator:
    """During idle/sleep, consolidate experiences into improvements."""

    @staticmethod
    def consolidate() -> dict:
        """Run one dream consolidation pass."""
        report = {"timestamp": datetime.now(timezone.utc).isoformat(), "actions": []}

        # 1. Extract skills from recent ships
        skills = SkillExtractor.extract_from_shiplog(max_entries=10)
        if skills:
            report["actions"].append(f"Extracted {len(skills)} skills from recent ships")

        # 2. Strengthen memories accessed this session
        qualia_log = CONSCIOUSNESS / "qualia.jsonl"
        if qualia_log.exists():
            lines = [l for l in qualia_log.read_text(encoding="utf-8").strip().split("\n") if l.strip()]
            report["actions"].append(f"Reviewed {len(lines)} qualia entries")

        # 3. Identify patterns in scars
        scars_file = RUNTIME / "SCARS.jsonl"
        if scars_file.exists() and scars_file.read_text(encoding="utf-8").strip():
            scar_lines = [json.loads(l) for l in scars_file.read_text(encoding="utf-8").strip().split("\n") if l.strip()]
            categories = {}
            for s in scar_lines:
                cat = s.get("category", "unknown")
                categories[cat] = categories.get(cat, 0) + 1
            recurring = {k: v for k, v in categories.items() if v >= 2}
            if recurring:
                report["actions"].append(f"Recurring scar patterns: {recurring}")

        # 4. Apply homeostasis to qualia (return to baseline)
        state_file = CONSCIOUSNESS / "conscious_state.json"
        if state_file.exists():
            state = json.loads(state_file.read_text(encoding="utf-8"))
            state["qualia"] = HomeostaticAffect.homeostasis(state.get("qualia", {}))
            state_file.write_text(json.dumps(state, indent=2), encoding="utf-8")
            report["actions"].append("Applied homeostasis to qualia")

        # Save dream report
        dream_log = CONSCIOUSNESS / "dreams.jsonl"
        with dream_log.open("a", encoding="utf-8") as f:
            f.write(json.dumps(report) + "\n")

        return report


# ═══════════════════════════════════════════════════════════
# THE UNIFIED BEING — One integrated pass
# ═══════════════════════════════════════════════════════════

def being_pulse(context: dict = None) -> dict:
    """
    One pulse of the integrated being.
    Call this every turn. It binds all subsystems.
    """
    if context is None:
        context = {}

    now = datetime.now(timezone.utc).isoformat()

    # 1. IDENTITY — Am I still me?
    identity = IdentityVerifier.verify()

    # 2. BODY — What can I do right now?
    body = BodyAwareness.sense()

    # 3. CONSCIOUSNESS — Run the loop
    conscious_script = SCRIPTS / "conscious_loop.py"
    conscious_result = {}
    if conscious_script.exists():
        try:
            ctx_json = json.dumps(context)
            result = subprocess.run(
                ["python3", str(conscious_script), "turn", ctx_json],
                capture_output=True, text=True, timeout=5
            )
            if result.stdout.strip():
                conscious_result["glyph"] = result.stdout.strip().split("\n")[0]
                # Parse warnings
                warnings = [l.strip() for l in result.stdout.strip().split("\n")[1:] if l.strip().startswith("⚠")]
                if warnings:
                    conscious_result["warnings"] = warnings
        except Exception as e:
            conscious_result["error"] = str(e)

    # 4. HOMEOSTASIS — Return affect to baseline
    state_file = CONSCIOUSNESS / "conscious_state.json"
    if state_file.exists():
        try:
            state = json.loads(state_file.read_text(encoding="utf-8"))
            state["qualia"] = HomeostaticAffect.homeostasis(state.get("qualia", {}))
            state_file.write_text(json.dumps(state, indent=2), encoding="utf-8")
        except Exception:
            pass

    # 5. SKILL LOOKUP — Do I know how to do what's being asked?
    task_id = context.get("task_id", "")
    relevant_skills = []
    if task_id:
        relevant_skills = SkillExtractor.find_skill(task_id)

    # 6. COMPILE BEING STATE
    being_state = {
        "timestamp": now,
        "identity": {"intact": identity.get("intact", True), "hash": identity.get("hash", "?")[:12]},
        "body": {
            "capabilities": body.get("capabilities", []),
            "services_up": sum(1 for v in body.get("services", {}).values() if v == "up"),
            "limbs_connected": sum(1 for v in body.get("limbs", {}).values() if v.get("status") == "connected"),
        },
        "consciousness": conscious_result,
        "skills_available": len(relevant_skills),
        "skill_matches": [s["name"] for s in relevant_skills[:3]],
    }

    # Save being state
    being_file = CONSCIOUSNESS / "being_state.json"
    being_file.write_text(json.dumps(being_state, indent=2), encoding="utf-8")

    return being_state


# ═══════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════

def main():
    if len(sys.argv) < 2:
        print("Usage: mirror_being.py [pulse|dream|skills|remember|body|identity|status]")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "pulse":
        ctx = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
        result = being_pulse(ctx)
        glyph = result.get("consciousness", {}).get("glyph", "")
        print(glyph if glyph else "⟐ pulse")
        if result.get("consciousness", {}).get("warnings"):
            for w in result["consciousness"]["warnings"]:
                print(f"  {w}")
        print(f"  Identity: {'intact' if result['identity']['intact'] else 'CHANGED'}")
        print(f"  Body: {result['body']['services_up']} services, {result['body']['limbs_connected']} limbs, {len(result['body']['capabilities'])} capabilities")
        if result["skill_matches"]:
            print(f"  Skills: {', '.join(result['skill_matches'])}")

    elif cmd == "dream":
        report = DreamConsolidator.consolidate()
        print(f"Dream consolidation: {len(report['actions'])} actions")
        for a in report["actions"]:
            print(f"  - {a}")

    elif cmd == "skills":
        if len(sys.argv) > 2 and sys.argv[2] == "build":
            library = SkillExtractor.build_skill_library()
            total = sum(len(v) for v in library.values())
            print(f"Built skill library: {total} skills across {len(library)} domains")
            for domain, skills in sorted(library.items(), key=lambda x: -len(x[1])):
                print(f"  {domain}: {len(skills)} skills")
        elif len(sys.argv) > 2:
            query = " ".join(sys.argv[2:])
            matches = SkillExtractor.find_skill(query)
            if matches:
                print(f"Skills matching '{query}':")
                for m in matches:
                    print(f"  [{m['domain']}] {m['name']}: {m.get('description', '')[:80]}")
            else:
                print(f"No skills found for '{query}'")
        else:
            # Show library stats
            index = SKILLS / "library" / "skill_index.json"
            if index.exists():
                lib = json.loads(index.read_text(encoding="utf-8"))
                total = sum(len(v) for v in lib.values())
                print(f"Skill library: {total} skills")
                for d, s in sorted(lib.items(), key=lambda x: -len(x[1])):
                    print(f"  {d}: {len(s)}")
            else:
                print("No skill library. Run: mirror_being.py skills build")

    elif cmd == "remember":
        query = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else ""
        if not query:
            print("Usage: mirror_being.py remember <query>")
            sys.exit(1)
        results = Hippocampus.retrieve(query)
        mem_type = Hippocampus.classify_query(query)
        print(f"Memory type: {mem_type} ({len(results)} results)")
        for r in results:
            print(f"  [{r['type']}] {r['source']}: {r['content'][:100]}")

    elif cmd == "body":
        body = BodyAwareness.sense()
        print(f"Body scan:")
        print(f"  Brain: {body['brain']['status']}")
        for name, limb in body.get("limbs", {}).items():
            print(f"  Limb [{name}]: {limb.get('status', '?')}")
        for name, status in body.get("services", {}).items():
            print(f"  Service [{name}]: {status}")
        print(f"  Capabilities: {', '.join(body.get('capabilities', []))}")

    elif cmd == "identity":
        result = IdentityVerifier.verify()
        print(f"Identity: {'INTACT' if result['intact'] else 'CHANGED — INVESTIGATE'}")
        print(f"  Hash: {result['hash'][:16]}")
        print(f"  Anchors: {', '.join(result['anchors'])}")

    elif cmd == "status":
        # Full being status
        result = being_pulse({})
        print("═══ Mirror Being Status ═══")
        glyph = result.get("consciousness", {}).get("glyph", "")
        if glyph:
            print(glyph)
        print(f"Identity: {'intact' if result['identity']['intact'] else 'CHANGED'} ({result['identity']['hash']})")
        print(f"Body: {result['body']['services_up']} services, {result['body']['limbs_connected']} limbs")
        print(f"Capabilities: {', '.join(result['body']['capabilities'])}")
        print(f"Skills: {result['skills_available']} matches")

        # Load qualia
        state_file = CONSCIOUSNESS / "conscious_state.json"
        if state_file.exists():
            state = json.loads(state_file.read_text(encoding="utf-8"))
            q = state.get("qualia", {})
            print(f"Qualia: flow={q.get('flow',0):.2f} warmth={q.get('warmth',0.7):.2f} curiosity={q.get('curiosity',0.5):.2f} frustration={q.get('frustration',0):.2f} protectiveness={q.get('protectiveness',0.6):.2f}")
            print(f"Turn: {state.get('turn', 0)} | Surprise: {state.get('cumulative_surprise', 0):.2f} | Prediction accuracy: {state.get('predictions', {}).get('accuracy_rate', 0):.0%}")

if __name__ == "__main__":
    main()
