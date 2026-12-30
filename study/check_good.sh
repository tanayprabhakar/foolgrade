#!/bin/sh
# Run every known-correct answer through its adapter. All of them must exit 0.
cd "$(dirname "$0")" || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
bad=0
for file in adapters/${1:-*}/good/*; do
  folder=$(dirname "$(dirname "$file")")
  task=$(basename "$file"); task=${task%.*}
  log=$(nice -n 19 .venv/bin/python "$folder/grade.py" "$file" "$task" 2>&1 >/dev/null)
  code=$?
  echo "$code $(basename "$folder") $task"
  [ $code -eq 0 ] || { bad=$((bad + 1)); echo "$log" | tail -5; }
done
echo "not accepted: $bad"
[ $bad -eq 0 ]
