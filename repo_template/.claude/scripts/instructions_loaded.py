#!/usr/bin/env python3
from pathlib import Path
from common import hook_input, append_log
import json

inp = hook_input()
append_log(Path(".state/instructions_loaded.log"), json.dumps(inp))
print(json.dumps({"decision": "allow"}))
