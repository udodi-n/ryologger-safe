"""Basic, non-sensitive platform information for the safe demo."""
import platform
import sys

OS = platform.system()


def get_system_info():
    return {
        "platform": OS,
        "platform_release": platform.release(),
        "python_version": sys.version.split()[0],
    }
