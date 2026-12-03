#!/usr/bin/env python3
"""Prompt kit for the image MCP: fill JSON brief templates and encode reference images.

Usage:
  promptkit.py fill --template assets/ad-brief.template.json --vars vars.json
  promptkit.py data-uri path/to/reference.jpg
  promptkit.py selftest
"""

import argparse
import base64
import json
import mimetypes
import re
import sys

PLACEHOLDER = re.compile(r"\{\{(\w+)\}\}")


def fill(obj, variables, missing):
    if isinstance(obj, dict):
        return {k: fill(v, variables, missing) for k, v in obj.items()}
    if isinstance(obj, list):
        return [fill(v, variables, missing) for v in obj]
    if isinstance(obj, str):
        def sub(match):
            key = match.group(1)
            if key not in variables:
                missing.append(key)
                return match.group(0)
            return str(variables[key])
        return PLACEHOLDER.sub(sub, obj)
    return obj


def load_vars(source):
    try:
        with open(source) as handle:
            return json.load(handle)
    except OSError:
        return json.loads(source)


def cmd_fill(args):
    template = json.load(open(args.template))
    variables = load_vars(args.vars)
    missing = []
    filled = fill(template, variables, missing)
    if missing:
        print(json.dumps({"error": "unresolved placeholders", "keys": sorted(set(missing))}))
        return 1
    print(json.dumps(filled, indent=2))
    return 0


def cmd_data_uri(args):
    mime = mimetypes.guess_type(args.path)[0] or "image/jpeg"
    with open(args.path, "rb") as handle:
        payload = base64.b64encode(handle.read()).decode()
    print(f"data:{mime};base64,{payload}")
    return 0


def cmd_selftest(_args):
    out = fill({"a": "{{x}} and {{y}}", "b": ["{{x}}"]}, {"x": "car"}, [])
    assert out == {"a": "car and {{y}}", "b": ["car"]}, out
    missing = []
    fill({"a": "{{nope}}"}, {}, missing)
    assert missing == ["nope"], missing
    assert fill(3, {}, []) == 3
    print("ok")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_fill = sub.add_parser("fill", help="substitute {{key}} placeholders in a brief template")
    p_fill.add_argument("--template", required=True)
    p_fill.add_argument("--vars", required=True, help="JSON object mapping placeholder names to values")
    p_fill.set_defaults(func=cmd_fill)

    p_uri = sub.add_parser("data-uri", help="base64 data URI for image_input (remote URLs fail with 7003)")
    p_uri.add_argument("path")
    p_uri.set_defaults(func=cmd_data_uri)

    p_test = sub.add_parser("selftest", help="run assert-based checks")
    p_test.set_defaults(func=cmd_selftest)

    args = parser.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
