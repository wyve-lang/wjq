# wjq

The [jq](https://github.com/jqlang/jq) language, written in [Wyve](https://github.com/wyve-lang/wyve).

It passes 846 of the 860 tests of jq 1.8.2 (`tests/*.test` of jq; two that need its build folder are not run). jq 1.8.2 itself, run the same way, passes 846, too: 12 of the others are about modules, 2 want a certain `PAGER`.

Not there: modules (`import`, `include`, `modulemeta`), colours, `--seq`, `--raw-output0`, and a time zone in `strptime` is read but not used.

```
echo '{"a":[1,2,3]}' | ./wjq -c '.a | map(. * 2)'
[2,4,6]
```

## Build

It needs a Wyve that is newer than 0.4.0: the `develop` branch. The fast form takes about a minute; `--quick` is there for trying things out.

```
wyvec exe wjq.wyv -o wjq
```

`./wjq --help` lists the options.

## How it works

- A filter becomes a tree of nodes in which names are already resolved.
- `eval` gives each result to what comes next. Whatever always has exactly one result is worked out by `one`, without that.
- A value is 16 bytes. Strings, arrays and objects lie in a few long arrays that only grow, and are appended to in place when nobody has gone on from an older state. Memory is given back when the program ends.

## Test

```
python3 tests/compare.py                     # small filters, against the jq that is installed
python3 tests/compare.py tests/errors.txt    # what is said when something is wrong
python3 tests/suite.py ./wjq                 # jq's own tests
```

## License

Apache 2.0
