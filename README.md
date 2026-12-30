# wjq

The [jq](https://github.com/jqlang/jq) language, written in [Wyve](https://github.com/wyve-lang/wyve).

**It is at its beginning.** Of the 74 small filters in `tests/filters.txt`, 66 give the same answer as jq 1.8.2. Not there yet, among others: regular expressions (`test`, `match`, `sub`, …), `IN`, dates, modules, `--arg`, and numbers printed the way they were written. jq's own tests have not been run on it.

```
echo '{"a":[1,2,3]}' | ./wjq -c '.a | map(. * 2)'
[2,4,6]
```

## Build

It needs a Wyve that is newer than 0.4.0: the `develop` branch.

```
wyvec exe wjq.wyv -o wjq
```

Options: `-c`, `-n`, `-r`, `-j`, `-s`, `-R`, `-f`.

## How it works

- A filter becomes a tree of nodes in which names are already resolved.
- `eval` gives each result to what comes next. Whatever always has exactly one result is worked out by `one`, without that.
- A value is 16 bytes. Strings, arrays and objects lie in a few long arrays that only grow, and are appended to in place when nobody has gone on from an older state. Memory is given back when the program ends.

## Test

```
python3 tests/compare.py    # needs jq
```

## License

Apache 2.0
