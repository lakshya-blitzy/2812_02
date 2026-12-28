
import os
import time
import requests

GHES_URL = "https://ghes.gcp.stage.client-emulation.internal.blitzy.io"
TOKEN = os.environ.get("GHES_TOKEN")

if not TOKEN:
    raise SystemExit("GHES_TOKEN environment variable is missing.")

session = requests.Session()
session.headers.update({
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json"
})

created = []
failed = []
skipped = []

for i in range(1, 101):
    name = f"test-repo-{i:03d}"

    response = session.post(
        f"{GHES_URL}/api/v3/user/repos",
        json={
            "name": name,
            "private": True,
            "auto_init": False
        },
        timeout=30
    )

    if response.status_code == 201:
        created.append(name)
        print(f"CREATED: {name}")

    elif response.status_code == 422:
        skipped.append(name)
        print(f"SKIPPED: {name} (already exists or validation issue)")

    else:
        failed.append(name)
        print(f"FAILED: {name} | {response.status_code} | {response.text}")

    time.sleep(0.5)

print("\n--- SUMMARY ---")
print(f"Created: {len(created)}")
print(f"Skipped: {len(skipped)}")
print(f"Failed:  {len(failed)}")

with open("repo_creation_report.txt", "w") as file:
    file.write("CREATED:\n" + "\n".join(created))
    file.write("\n\nSKIPPED:\n" + "\n".join(skipped))
    file.write("\n\nFAILED:\n" + "\n".join(failed))

