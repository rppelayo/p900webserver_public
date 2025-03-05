from configparser import ConfigParser

from hardware.views import (
    FILE_SYSTEM_CONFIG,
    CaseSensitiveConfigParser,
    is_password_policy_enabled,
)


def scripting_enabled(request):
    config = CaseSensitiveConfigParser()
    config.read(FILE_SYSTEM_CONFIG)
    python_scripting_enabled = config.get("SCRIPT", "pythonscript") == "ENABLE"

    return {"python_scripting_enabled": python_scripting_enabled}


def password_policy_context(request):
    return {
        "is_password_policy_enabled": is_password_policy_enabled,
    }
