import sys
import os
from pathlib import Path

COUNTER_FILE_PATH = os.path.join(sys.path[0])
print("counter file path", COUNTER_FILE_PATH)
data_folder = Path(COUNTER_FILE_PATH)
file_to_open  = data_folder / "access_limit_counter.txt"
api_record_id_file = data_folder / "api_record_id.txt"
script_record_id_file = data_folder / "script_record_id.txt"

if file_to_open.exists():
	with open(os.path.join(sys.path[0], "access_limit_counter.txt"), "r") as f:
		data = f.read()
		if data.isnumeric():
			COUNTER = int(data)
		else:
			COUNTER = 0
else:
	print("Create new global counter file")
	with open(os.path.join(sys.path[0], "access_limit_counter.txt"), "w") as f:
		f.write('0')
	COUNTER = 0

if api_record_id_file.exists():
	with open(os.path.join(sys.path[0], "api_record_id.txt"), "r") as f:
		data = f.read()
		if data.isnumeric():
			API_RECORD_COUNTER = int(data)
		else:
			API_RECORD_COUNTER = -1
else:
	print("Create new global api record id file")
	with open(os.path.join(sys.path[0], "api_record_id.txt"), "w") as f:
		f.write('0')
	API_RECORD_COUNTER = -1
	print('API_RECORD_COUNTER', API_RECORD_COUNTER)

if script_record_id_file.exists():
	with open(os.path.join(sys.path[0], "script_record_id.txt"), "r") as f:
		data = f.read()
		if data.isnumeric():
			SCRIPT_RECORD_COUNTER = int(data)
		else:
			SCRIPT_RECORD_COUNTER = -1
else:
	print("Create new global script record id file")
	with open(os.path.join(sys.path[0], "script_record_id.txt"), "w") as f:
		f.write('0')
	SCRIPT_RECORD_COUNTER = -1
	print('SCRIPT_RECORD_COUNTER', SCRIPT_RECORD_COUNTER)


PREV_COUNTER = COUNTER

print("Previous COUNTER:", PREV_COUNTER)
print("Global COUNTER:", COUNTER)