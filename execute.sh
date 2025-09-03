#!/usr/bin/env bash

# Usage: ./execute.sh "path/to/file.csv"

CSV_PATH="$1"

if [ -z "$CSV_PATH" ]; then
  echo "Usage: $0 <csv_file_path>"
  exit 1
fi

ROW_COUNT=$(python3 -c "import render; print(render.count_occupied_rows(r'''$CSV_PATH'''))")

echo "Found $ROW_COUNT occupied rows in $CSV_PATH"

# Array to store all job PIDs for waiting
job_pids=()

for ((i=0; i<ROW_COUNT; i++)); do
  python3 main.py "$CSV_PATH" "$i" > "output_row_${i}.log" 2>&1 &
  job_pids+=($!)
  echo "Started main.py for row $i (PID: $!, output: output_row_${i}.log)"
done

echo "All jobs started in background. Waiting for completion..."

# Wait for all background jobs to complete
for pid in "${job_pids[@]}"; do
  wait $pid
done

echo "All jobs completed. Checking log files..."

# Debug: Check what's in the log files
for ((i=0; i<ROW_COUNT; i++)); do
  echo "=== Contents of output_row_${i}.log ==="
  if [ -f "output_row_${i}.log" ]; then
    cat "output_row_${i}.log"
  else
    echo "File does not exist"
  fi
  echo "=== End of output_row_${i}.log ==="
  echo
done

echo "Running analytics..."

# Run analytics by loading serialized ProviderInfo objects from the clean JSON files created by main.py
python3 - <<'PY'
import analytics
from output_enum import ProviderInfo
import json, glob, os

# Look for the clean JSON outputs written by main.py
output_files = sorted(glob.glob('output/output_row_*.json'),
            key=lambda x: int(os.path.basename(x).split('_')[-1].split('.')[0]))

print(f'Found {len(output_files)} JSON files to process')

provider_info_list = []
for output_file in output_files:
  try:
    with open(output_file, 'r', encoding='utf-8') as f:
      data = json.load(f)
    provider_info = ProviderInfo(**data)
    provider_info_list.append(provider_info)
    print(f'Successfully parsed {output_file}')
  except Exception as e:
    print(f'Error processing {output_file}: {e}')

print(f'Successfully parsed {len(provider_info_list)} ProviderInfo objects')

if provider_info_list:
  ana = analytics.overall_count(provider_info_list)
  avg_percent = ana.averge_percent()
  most_empty = ana.most_often_empty_fields()
  print(f'Average filled percentage: {avg_percent:.2f}%')
  print(f'Most often empty fields: {most_empty}')
else:
  print('No valid ProviderInfo data found for analytics')
PY

echo "Analytics complete."