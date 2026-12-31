# wjq

The [jq](https://github.com/jqlang/jq) language, written in [Wyve](https://github.com/wyve-lang/wyve).

It passes all 860 tests of jq 1.8.2 (`tests/*.test` of jq), modules included.

Not there: colours, `--seq`, `--raw-output0`, and a time zone in `strptime` is read but not used.

```
echo '{"a":[1,2,3]}' | ./wjq -c '.a | map(. * 2)'
[2,4,6]
```

## Build

It needs `wyvec` 0.6.1 or later. The fast form takes 5 to 20 seconds; `--quick` is there for trying things out.

```
wyvec exe wjq.wyv -o wjq
```

On Linux, `--static` puts the C library into the program. It starts sooner then, and needs nothing else where it runs.

`./wjq --help` lists the options.

## How fast it is

CPU time in milliseconds, less is better, for the 38 filters that the authors of jaq, zq and Blood published for their own programs. On average wjq takes 0.67 of the time of [kjq](https://github.com/kovalang-org/kjq), 0.36 of that of Blood's [bjq](https://github.com/anomalyco/blood/tree/HEAD/apps/bjq), and a 17th of that of [jq](https://github.com/jqlang/jq).

| Filter | wjq | bjq | kjq | jaq | jq | gojq | memory, wjq / bjq / kjq |
|---|--:|--:|--:|--:|--:|--:|--:|
| `empty` | **493** | 634 | 549 | 1,297 | 975 | 1,283 | 11 / 11 / 11 |
| `bf-fib` | **45.8** | 210 | 57.0 | 379 | 765 | 327 | 12 / 11 / 11 |
| `defs` | **19.6** | 29.6 | 21.2 | 40.4 | fails | 798 | 49 / 40 / 30 |
| `upto` | **1.9** | 3.6 | 2.3 | 6.7 | 330 | 119 | 11 / 11 / 11 |
| `reduce-update` | **3.6** | 7.8 | 4.2 | 10.3 | 779 | 1,517 | 11 / 11 / 11 |
| `reverse` | **4.5** | 60.4 | 5.1 | 35.9 | 417 | 313 | 22 / 87 / 18 |
| `sort` | **13.0** | 150 | 21.5 | 94.0 | 429 | 458 | 22 / 112 / 46 |
| `group-by` | **31.4** | 235 | 33.7 | 244 | 1,723 | 1,030 | 69 / 206 / 55 |
| `min-max` | **6.9** | 107 | 11.7 | 142 | 191 | 283 | 22 / 87 / 18 |
| `add` | **57.8** | 131 | 84.1 | 370 | 488 | 627 | 88 / 108 / 97 |
| `kv` | **26.0** | 28.0 | 29.7 | 94.9 | 120 | 131 | 32 / 21 / 32 |
| `kv-update` | **28.6** | 42.5 | 40.0 | 105 | 357 | 254 | 37 / 34 / 33 |
| `kv-entries` | 57.1 | **40.5** | 64.0 | 420 | 737 | 645 | 65 / 35 / 69 |
| `ex-implode` | **59.7** | 68.1 | 86.3 | 537 | 759 | 419 | 45 / 109 / 67 |
| `reduce` | **71.8** | 392 | 121 | 568 | 614 | fails | 41 / 108 / 78 |
| `try-catch` | **25.9** | 114 | 44.5 | 218 | 209 | 324 | 22 / 11 / 37 |
| `repeat` | 34.4 | **1.7** | 55.5 | 168 | 527 | 387 | 22 / 11 / 37 |
| `from` | **46.1** | fails | 63.9 | 269 | 574 | 419 | 22 / 11 / 37 |
| `last` | 2.4 | **1.6** | 11.1 | 25.8 | 113 | 82.7 | 11 / 11 / 11 |
| `pyramid` | **49.4** | 200 | 305 | 268 | 258 | 608 | 72 / 188 / 569 |
| `tree-contains` | **76.6** | 5,452 | 84.5 | 92.0 | 686 | 140 | 11 / 3413 / 11 |
| `tree-flatten` | **3.6** | 74.3 | 4.0 | 531 | 252 | 19.7 | 11 / 69 / 11 |
| `tree-update` | **28.0** | 472 | 117 | 326 | 758 | 838 | 12 / 465 / 36 |
| `tree-paths` | **41.5** | 144 | 79.2 | 112 | 227 | 466 | 84 / 58 / 89 |
| `to-fromjson` | **6.5** | 9.2 | 6.9 | 53.1 | 324 | 56.2 | 16 / 11 / 17 |
| `ack` | **51.4** | 250 | 67.3 | 432 | 397 | 300 | 11 / 11 / 11 |
| `range-prop` | **38.0** | 88.7 | 48.8 | 286 | 200 | 133 | 11 / 11 / 11 |
| `cumsum` | **31.7** | 201 | 45.5 | 206 | 241 | 385 | 22 / 11 / 37 |
| `cumsum-xy` | **63.1** | 286 | 76.8 | 318 | 344 | 586 | 39 / 11 / 72 |
| `str-slice` | **2.5** | 6.7 | 11.5 | 125 | 483 | 71.5 | 11 / 11 / 11 |
| `zq-tiny` | **99.7** | 123 | 112 | 257 | 188 | 251 | 11 / 11 / 11 |
| `zq-id` | **75.4** | 92.4 | 85.2 | 2,092 | 1,295 | 4,884 | 11 / 11 / 11 |
| `zq-complex` | 415 | **175** | 467 | 7,940 | 3,406 | fails | 11 / 11 / 11 |
| `zq-select` | **73.6** | 91.7 | 89.5 | 1,588 | 1,473 | 3,524 | 11 / 11 / 11 |
| `zq-select-wide` | **87.5** | 110 | 105 | 919 | 1,593 | fails | 11 / 11 / 11 |
| `events-levels` | **13.7** | 21.6 | 15.4 | 270 | 206 | 657 | 11 / 20 / 11 |
| `events-select` | **15.9** | 22.7 | 17.3 | 279 | 250 | 504 | 12 / 20 / 12 |
| `events-array` | **20.3** | 21.5 | 22.0 | 246 | 296 | 486 | 33 / 20 / 21 |
| mean of 33 | **23.4** | 64.6 | 35.0 | 189 | 400 | 363 | |

Memory is the most a run takes, in MB. *Fails* is another output than the one that belongs to the list, an end with an error, or more than 40 seconds of processor time, on at least one machine. jq gives up `defs` after some 10,000 of its 100,000 definitions.

**Where it loses.** bjq is faster in `repeat` (20 times), `zq-complex` (2.4 times, [#4](https://github.com/wyve-lang/wjq/issues/4)), `last` and `kv-entries` (1.4 to 1.5 times). kjq was up to 3 % faster in `empty`, `defs` or `zq-tiny` on the two machines by Intel.

**How it was measured,** on 31 December 2026:

- wjq was built by a `wyvec` in development ([wyve#794](https://github.com/wyve-lang/wyve/pull/794)), which starts a static program sooner than 0.8.0 does. That matters where a run is short: `empty`, `zq-tiny` and those of a few milliseconds.
- Five of GitHub's machines with x86-64 Linux, which are shared. Each number is the median over the five, and on each the median of 5 rounds.
- It is the time of the processor, in the program and in the system for it. In each round the programs run in another order. `empty` is 512 starts and `zq-tiny` 100.
- Each output is held against the sum that belongs to the list. The averages are geometric means of the filters that all six get through.
- wjq was built by `wyvec exe wjq.wyv --static`, bjq from the sources of Blood 0.0.28 with `--release --lto=thin`. The others are the binaries of their releases: kjq 0.2.3, jaq 3.3.0, jq 1.8.2, gojq 0.12.21.

Building all of it from its source, on the 4 processors of such a machine: gojq 7 s, wjq 15 s, jq 18 s, bjq 26 s (without `--lto=thin`), jaq 43 s.

`tests/race38.sh` does it again.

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
./beside ./wjq tests/filters.txt 1 92        # small filters
./beside ./wjq tests/errors.txt 1 207        # what is said when something is wrong
wyvec exe tests/suite.wyv -o suite && ./suite ./wjq   # jq's own tests, all 860
tests/race38.sh FOLDER wjq=./wjq NAME=PATH…  # on x86-64 Linux: 38 filters, against other programs
```

## License

Apache 2.0
