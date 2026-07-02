"""Moteur CI/CD simplifie : lit pipeline.yml et execute les etapes dans l'ordre."""

import re
import shlex
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import yaml

PIPELINE_FILE = "pipeline.yml"
LOG_FILE = "pipeline.log"
NOTIFICATIONS_FILE = "notifications.log"


def log(message):
    """Affiche le message dans le terminal et l'ecrit dans le fichier de logs."""
    print(message)
    with open(LOG_FILE, "a") as f:
        f.write(f"{datetime.now().isoformat()} {message}\n")


def run_command_step(step):
    name = step["name"].upper()
    command = step["run"]
    result = subprocess.run(shlex.split(command), capture_output=True, text=True)

    if result.stdout.strip():
        for line in result.stdout.strip().splitlines():
            log(f"[{name}] {line}")

    if result.returncode != 0:
        log(f"[{name}] FAILED")
        if result.stderr.strip():
            log(result.stderr.strip())
        return False

    log(f"[{name}] OK")
    return True


def run_validate_step(step, threshold):
    report_path = Path(step["report"])
    if not report_path.exists():
        log("[VALIDATE] FAILED (rapport introuvable)")
        return False

    content = report_path.read_text()
    match = re.search(r"Accuracy\s*=\s*([0-9.]+)", content)
    if not match:
        log("[VALIDATE] FAILED (accuracy introuvable dans le rapport)")
        return False

    accuracy = float(match.group(1))
    if accuracy < threshold:
        log(f"[VALIDATE] FAILED (Accuracy = {accuracy:.2f} < seuil {threshold:.2f})")
        return False

    log(f"[VALIDATE] OK (Accuracy = {accuracy:.2f} >= seuil {threshold:.2f})")
    return True


def run_deploy_step(step):
    model_path = Path(step["model"])
    target_dir = Path(step["target"])
    target_dir.mkdir(exist_ok=True)

    if not model_path.exists():
        log("[DEPLOY] FAILED (modele introuvable)")
        return False

    shutil.copy(model_path, target_dir / model_path.name)
    log(f"[DEPLOY] OK (modele copie dans {target_dir}/)")
    return True


def send_notification():
    message = f"Pipeline terminee avec succes le {datetime.now().isoformat()}"
    log(f"[NOTIFY] {message}")
    with open(NOTIFICATIONS_FILE, "a") as f:
        f.write(f"{message}\n")


def main():
    with open(PIPELINE_FILE, "r") as f:
        pipeline = yaml.safe_load(f)

    threshold = pipeline.get("threshold", 0.90)

    for step in pipeline["steps"]:
        step_type = step.get("type", "command")

        if step_type == "command":
            success = run_command_step(step)
        elif step_type == "validate":
            success = run_validate_step(step, threshold)
        elif step_type == "deploy":
            success = run_deploy_step(step)
        else:
            log(f"[{step['name'].upper()}] FAILED (type d'etape inconnu)")
            success = False

        if not success:
            log("[PIPELINE] FAILED")
            sys.exit(1)

    log("[PIPELINE] SUCCESS")
    send_notification()


if __name__ == "__main__":
    main()
