"""Checks run by CI on every push and pull request.

1. Issue forms and config in ISSUE_TEMPLATE/ are valid YAML with the expected keys.
2. Every local file linked from a Markdown file exists.
3. Images in profile/ are small enough for GitHub to show them (under 5 MB).
"""
import glob
import os
import re
import sys

import yaml

errors = []

# 1 — issue forms
for path in sorted(glob.glob("ISSUE_TEMPLATE/*.yml")):
    try:
        data = yaml.safe_load(open(path, encoding="utf8"))
    except yaml.YAMLError as exc:
        errors.append(f"{path}: invalid YAML ({exc})")
        continue
    if os.path.basename(path) == "config.yml":
        if "contact_links" not in data:
            errors.append(f"{path}: missing contact_links")
    elif not all(k in data for k in ("name", "description", "body")):
        errors.append(f"{path}: an issue form needs name, description and body")

# 2 — local links in Markdown (href="./x", src="./x", [text](x))
LINK = re.compile(r'(?:src|href|srcset)="([^"]+)"|\]\(([^)\s]+)\)')
for md in sorted(glob.glob("**/*.md", recursive=True)):
    base = os.path.dirname(md)
    for a, b in LINK.findall(open(md, encoding="utf8").read()):
        link = (a or b).split("#")[0].split("?")[0]
        if not link or re.match(r"^[a-z]+:", link):  # http:, https:, mailto:
            continue
        if not os.path.exists(os.path.normpath(os.path.join(base, link))):
            errors.append(f"{md}: broken link → {link}")

# 3 — image sizes
for img in glob.glob("profile/*.*"):
    if img.endswith((".gif", ".png", ".jpg", ".jpeg", ".svg")) and os.path.getsize(img) > 5 * 1024 * 1024:
        errors.append(f"{img}: {os.path.getsize(img) // 1024} KB, keep it under 5 MB")

if errors:
    print("\n".join(f"✗ {e}" for e in errors))
    sys.exit(1)
print("✓ issue forms, links and images are OK")
