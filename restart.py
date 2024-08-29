import subprocess
import time
import os
import re
import logging

# Configurations
UWSGI_INI_PATH = "/root/p900webserver/uwsgi.ini"
LOG_FILE_PATH = "/var/log/restart_webserver.log"
RETRY_DELAY = 1
MAX_RETRIES = 10

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE_PATH),
        logging.StreamHandler()
    ]
)

def get_uwsgi_processes():
    try:
        output = subprocess.check_output(["ps", "aux"], universal_newlines=True)
        pattern = re.compile(r"(\d+).*uwsgi\s+--ini\s+" + re.escape(UWSGI_INI_PATH))
        matches = pattern.findall(output)
        return [int(pid) for pid in matches if pid.isdigit()]  # Ensure PID is a digit
    except subprocess.CalledProcessError as e:
        logging.error(f"Error in subprocess: {e.output}")
        return []
    except Exception as e:
        logging.error(f"An error occurred: {e}")
        return []

def is_uwsgi_running():
    return bool(get_uwsgi_processes())

def stop_uwsgi():
    pids = get_uwsgi_processes()
    if pids:
        logging.info("Stopping the current uWSGI processes...")
        for pid in pids:
            try:
                os.kill(pid, 9)
                logging.info(f"Successfully killed uWSGI process with PID: {pid}")
            except OSError as e:
                logging.error(f"Error killing uWSGI process with PID {pid}: {e}")
    else:
        logging.warning("No uWSGI processes found to stop.")

def start_uwsgi():
    logging.info("Starting uWSGI with the updated code...")
    os.makedirs("/var/run/uwsgi", exist_ok=True)
    os.makedirs("/var/log/uwsgi", exist_ok=True)
    os.system("chown www-data:www-data /var/log/uwsgi")
    os.system(f"uwsgi --ini {UWSGI_INI_PATH} &")
    logging.info("uWSGI restarted successfully.")

def main():
    stop_uwsgi()

    # Wait for uWSGI to stop completely
    retries = 0
    while is_uwsgi_running():
        if retries >= MAX_RETRIES:
            logging.error("uWSGI did not stop within the expected time.")
            exit(1)
        logging.info(f"Waiting for uWSGI to stop... retrying in {RETRY_DELAY} second(s)")
        time.sleep(RETRY_DELAY)
        retries += 1

    logging.info("uWSGI has stopped.")
    start_uwsgi()

if __name__ == "__main__":
    main()
