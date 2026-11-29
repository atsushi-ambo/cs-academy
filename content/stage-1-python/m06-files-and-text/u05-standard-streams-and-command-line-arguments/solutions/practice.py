def count_lines(stdin, prefix):
    count = 0
    for line in stdin:
        if line.startswith(prefix):
            count += 1
    return count


def parse_label_args(argv):
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("label")
    parser.add_argument("--repeat", type=int, default=1)
    args = parser.parse_args(argv)
    return args.label, args.repeat


def main(argv, stdin, stdout, stderr):
    if len(argv) != 1:
        print("usage: tally PREFIX", file=stderr)
        return 2

    prefix = argv[0]
    count = 0
    for line in stdin:
        if line.startswith(prefix):
            count += 1
    print(count, file=stdout)
    return 0
