# wjq

The [jq](https://github.com/jqlang/jq) language, written in [Wyve](https://github.com/wyve-lang/wyve).

It passes 857 of the 860 tests of jq 1.8.2 (`tests/*.test` of jq), modules included.

Not there: colours, `--seq`, `--raw-output0`, and a time zone in `strptime` is read but not used.

```
echo '{"a":[1,2,3]}' | ./wjq -c '.a | map(. * 2)'
[2,4,6]
```

## Build

It needs a Wyve that is newer than 0.4.0: the `develop` branch. The fast form takes about 12 seconds; `--quick` is there for trying things out.

```
wyvec exe wjq.wyv -o wjq
```

On Linux, `--static` puts the C library into the program. It starts sooner then, and needs nothing else where it runs.

`./wjq --help` lists the options.

## How it works

- A filter becomes a tree of nodes in which names are already resolved.
- `eval` gives each result to what comes next. Whatever always has exactly one result is worked out by `one`, without that.
- A value is 16 bytes. Strings, arrays and objects lie in a few long arrays that only grow, and are appended to in place when nobody has gone on from an older state.
- In `.a += 1 | .b = 2` nobody else sees the object between the two. Such updates are found before the filter runs, and the second changes the object that the first made.
- Files are read in pieces of 256 KB, and what is made for one input is given back before the next, so lines of JSON take about 3 MB, however many there are.
- When a filter only looks at some of the fields of its input, only these become values, in one object that every input fills again. The rest is still checked. An input that is given on as it is, and is written the way jq writes, is copied.

## Test

```
python3 tests/compare.py                     # small filters, against the jq that is installed
python3 tests/compare.py tests/errors.txt    # what is said when something is wrong
python3 tests/suite.py ./wjq                 # jq's own tests
python3 tests/pieces.py ./wjq                # large, broken and odd input
python3 tests/fields.py ./wjq                # some fields of random input, and odd spellings
python3 tests/rows.py ./wjq 1 500            # filters on a few keys over many lines, odd and broken ones among them
python3 tests/stream.py ./wjq 1 500          # `.[] | f` over random arrays, whole and broken
python3 tests/groups.py ./wjq                # sorting, grouping and the like on many values
python3 tests/steps.py ./wjq 1 500           # random arithmetic over arrays
python3 tests/loops.py ./wjq 1 500           # random loops, joins, texts in JSON and entries
python3 tests/letters.py ./wjq 1 400         # bytes that are no letters
python3 tests/gathers.py ./wjq 1 2000        # arrays in arrays, errors and `limit` in the middle of one
python3 tests/shapes.py ./wjq 1 2000         # `{a, b: .c}` over many objects
python3 tests/contains.py ./wjq 1 2000       # `contains`
python3 tests/turns.py ./wjq 1 500           # `last(recurse(f))` and updates; what differs is `path(last(…))`
python3 tests/asks.py ./wjq 1 800            # `.k` and `select(.k < 5) | …` over many objects, also broken ones
python3 tests/doubles.py ./wjq 1             # how doubles are written
python3 tests/keys.py ./wjq 1                # keys that come twice
python3 tests/orders.py ./wjq                # whole numbers of many widths, sorted and grouped
python3 tests/owned.py ./wjq                 # random filters that change objects while older states are held
tests/race38.sh FOLDER wjq=./wjq NAME=PATH…  # on x86-64 Linux: 38 filters, against other programs
```

## License

Apache 2.0
