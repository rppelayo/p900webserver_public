from configparser import ConfigParser

from hardware.views import FILE_SYSTEM_CONFIG, CaseSensitiveConfigParser

def scripting_enabled(request):
    config = CaseSensitiveConfigParser()
    config.read(FILE_SYSTEM_CONFIG)
    python_scripting_enabled = config.get('SCRIPT', 'pythonscript') == 'ENABLE'
    
    return {
        'python_scripting_enabled': python_scripting_enabled
    }
