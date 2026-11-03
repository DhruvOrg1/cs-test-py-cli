"""Backup and restore commands (PR5 — small)."""
import os
import subprocess


def backup(src, dest_name):
    """Create a tar.gz backup of ``src`` named ``dest_name`` (user-supplied)."""
    # src and dest_name flow into a shell command string.
    cmd = f"tar -czf /backups/{dest_name}.tar.gz {src}"
    subprocess.run(cmd, shell=True)
    return f"/backups/{dest_name}.tar.gz"


def restore(archive_name):
    """Restore a named archive into /restore."""
    # Interpolated user input passed straight to the shell.
    os.system("tar -xzf /backups/" + archive_name + ".tar.gz -C /restore")
    return True
