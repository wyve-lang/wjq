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
wyvec exe tests/beside.wyv -o beside         # holds wjq against the jq that is installed
for k in shapes contains turns branches groups keys orders doubles arrays steps loops gathers rows stream asks owned letters lines fields; do
  ./beside ./wjq $k 1 300                    # random filters and input; the file says what each kind is
done
./beside ./wjq raw 1 1428                    # one value after the other, as it is written
./beside ./wjq pieces 1 482                  # large, broken and odd input, and several files
./beside ./wjq tests/filters.txt 1 85        # small filters
./beside ./wjq tests/errors.txt 1 207        # what is said when something is wrong
wyvec exe tests/suite.wyv -o suite && ./suite ./wjq   # jq's own tests, all 860
tests/race38.sh FOLDER wjq=./wjq NAME=PATH…  # on x86-64 Linux: 38 filters, against other programs
```

## License

Apache 2.0
