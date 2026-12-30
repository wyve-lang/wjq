#!/bin/bash
# race38.sh FOLDER NAME=PROGRAM…: fetches the 38 filters and their inputs into FOLDER, and races the programs on them. For x86-64 Linux.
# The list of filters and the sums of the inputs come from hirsel-lang/benchmarks, the inputs from Kova's generator. Nothing of it lies here.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); to=$1; shift
list=73c1cf9668dfa65cfe002a5ea4c3cd2237d2e8ab; kova=1a0ea9365aaa1f46d55ded52a994b9f62d01d3c6
if [ ! -f "$to/ready" ]; then
  mkdir -p "$to/b38/gen" "$to/bench"
  for f in cases.json fixtures.sha256; do curl -sSfL --retry 3 -o "$to/b38/$f" "https://raw.githubusercontent.com/hirsel-lang/benchmarks/$list/jq/$f"; done
  git init -q "$to/b38/kova"; git -C "$to/b38/kova" fetch -q --depth=1 https://github.com/kovalang-org/kova.git "$kova"; git -C "$to/b38/kova" checkout -q --detach FETCH_HEAD
  mkdir -p "$to/b38/inputs"
  (cd "$to/b38"; PYTHONPATH=kova/bench python3 -B -c 'from build_vs_run.checks import filters,Path; filters(Path.cwd()/"inputs")' >/dev/null; sha256sum --quiet -c fixtures.sha256)
  src=$to/b38/kova/bench/out/build_vs_run/src
  cp "$src"/jaq-*/examples/bf.jq "$src"/jaq-*/examples/fib.bf "$to/bench/"; cp "$src"/zq-*/benchmarks/data/tiny.json "$to/b38/gen/"
  cp "$here/race38.py" "$to/b38/race.py"; touch "$to/ready"
fi
python3 "$to/b38/race.py" "$@"
