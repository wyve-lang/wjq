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

CPU time in milliseconds, less is better, for the 38 filters that the authors of jaq, zq and Blood published for their own programs. On average wjq takes 0.70 of the time of [kjq](https://github.com/kovalang-org/kjq) 0.2.3, an eighth of [jaq](https://github.com/01mf02/jaq) 3.3.0 and a fifteenth of [jq](https://github.com/jqlang/jq) 1.8.2.

| Filter | wjq | kjq | jaq | jq | gojq | memory, wjq / kjq |
|---|--:|--:|--:|--:|--:|--:|
| `empty` | **542** | 605 | 1,731 | 1,175 | 1,491 | 11 / 11 |
| `bf-fib` | **60.2** | 77.3 | 494 | 1,026 | 455 | 12 / 11 |
| `defs` | 26.0 | 28.5 | 45.4 | **14.6** | 1,017 | 49 / 30 |
| `upto` | 3.0 | **2.9** | 8.7 | 494 | 189 | 11 / 11 |
| `reduce-update` | **4.3** | 5.7 | 13.4 | 932 | 1,890 | 11 / 11 |
| `reverse` | 5.6 | **5.5** | 43.8 | 586 | 424 | 22 / 18 |
| `sort` | **12.8** | 25.2 | 121 | 622 | 634 | 22 / 46 |
| `group-by` | 41.3 | **40.7** | 324 | 2,374 | 1,354 | 69 / 55 |
| `min-max` | 11.2 | **10.2** | 179 | 287 | 347 | 22 / 18 |
| `add` | **67.5** | 101 | 467 | 675 | 802 | 88 / 97 |
| `kv` | **33.1** | 38.3 | 119 | 168 | 190 | 33 / 32 |
| `kv-update` | **36.9** | 49.9 | 143 | 491 | 372 | 37 / 33 |
| `kv-entries` | **72.9** | 82.5 | 562 | 1,052 | 842 | 65 / 69 |
| `ex-implode` | **94.9** | 116 | 683 | 1,050 | 531 | 45 / 67 |
| `reduce` | **88.0** | 161 | 724 | 840 | 41,676† | 39 / 78 |
| `try-catch` | **42.9** | 58.5 | 281 | 297 | 409 | 22 / 37 |
| `repeat` | **64.1** | 74.7 | 213 | 731 | 493 | 22 / 37 |
| `from` | **81.2** | 85.5 | 353 | 799 | 521 | 22 / 37 |
| `last` | **3.0** | 14.7 | 34.3 | 158 | 116 | 11 / 11 |
| `pyramid` | **76.6** | 367 | 340 | 355 | 705 | 72 / 570 |
| `tree-contains` | **96.3** | 112 | 108 | 895 | 188 | 11 / 11 |
| `tree-flatten` | **3.7** | 4.0 | 722 | 339 | 25.5 | 11 / 11 |
| `tree-update` | **41.6** | 155 | 421 | 1,038 | 1,151 | 23 / 36 |
| `tree-paths` | **48.2** | 86.2 | 147 | 313 | 626 | 84 / 89 |
| `to-fromjson` | **7.9** | 9.0 | 68.7 | 419 | 75.9 | 16 / 17 |
| `ack` | **73.7** | 100 | 541 | 536 | 401 | 11 / 11 |
| `range-prop` | **48.7** | 63.8 | 369 | 272 | 180 | 11 / 11 |
| `cumsum` | **42.3** | 63.4 | 270 | 338 | 509 | 22 / 38 |
| `cumsum-xy` | **81.8** | 103 | 406 | 477 | 756 | 39 / 72 |
| `str-slice` | **3.2** | 15.8 | 162 | 621 | 158 | 11 / 11 |
| `zq-tiny` | **108** | 125 | 347 | 234 | 302 | 11 / 11 |
| `zq-id` | **81.9** | 103 | 3,201 | 1,726 | 7,623 | 11 / 11 |
| `zq-complex` | 626 | **620** | 13,642 | 4,671 | 11,037† | 11 / 11 |
| `zq-select` | **81.7** | 109 | 2,576 | 1,929 | 5,460 | 11 / 11 |
| `zq-select-wide` | **116** | **116** | 1,364 | 2,022 | 3,081† | 11 / 11 |
| `events-levels` | **14.9** | 19.5 | 430 | 266 | 1,056 | 12 / 12 |
| `events-select` | **18.0** | 22.7 | 458 | 322 | 804 | 12 / 12 |
| `events-array` | **21.2** | 26.9 | 351 | 389 | 649 | 33 / 21 |
| mean | 36.4 | 51.2 | 298 | 552 | 649 | |

Memory is the most a run takes, in MB. † not the output that belongs to the list, or stopped after 40 seconds of processor time, on at least one machine.

**Where it loses.** Against kjq, `upto` is 3 % slower. `reverse`, `group-by`, `min-max`, `from`, `tree-flatten`, `zq-complex` and `zq-select-wide` are about even: on some machines wjq is ahead and on others kjq. It won 33 to 37 of the 38, by machine. `defs` is faster in jq itself. `bf-fib`, `defs`, `reverse`, `group-by`, `min-max`, `kv`, `kv-update` and `events-array` take more memory than in kjq. And building wjq takes 13 to 19 seconds on these machines; kjq says 0.2 seconds of itself, on a faster one.

**How it was measured,** on 31 December 2026:

- Five of GitHub's machines with x86-64 Linux (AMD EPYC 7763 and 9V74, Intel Xeon 6973P-C and 8573C), which are shared. Each number is the median over the five, and on each the median of 15 rounds for wjq and kjq, and of 3 for the others.
- It is the time of the processor, in the program and in the system for it. In each round the programs run in another order, and the first run of each does not count. `empty` is 512 starts and `zq-tiny` 100.
- Each output is held against the sum that belongs to the list. The averages are geometric means.
- wjq was built by `wyvec exe wjq.wyv --static`, the others are the binaries of their releases. bjq, the one by Blood's authors, was not measured.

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
./beside ./wjq tests/filters.txt 1 89        # small filters
./beside ./wjq tests/errors.txt 1 207        # what is said when something is wrong
wyvec exe tests/suite.wyv -o suite && ./suite ./wjq   # jq's own tests, all 860
tests/race38.sh FOLDER wjq=./wjq NAME=PATH…  # on x86-64 Linux: 38 filters, against other programs
```

## License

Apache 2.0
