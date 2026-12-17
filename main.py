"""Connected Component Labeling - integrated application.

Examples
--------
    python main.py                              # example from the project brief
    python main.py --random 20 30 40 --seed 1   # random 20x30 image, 40% density
    python main.py --pattern isolated 9 9       # isolated pixels
    python main.py --file my_image.txt          # image stored as 0/1 rows
    python main.py --algo unionfind --conn 8    # a single algorithm / mode
    python main.py --png out.png                # save input + labeled image
    python main.py --plot                       # matplotlib window (if installed)
    python main.py -i                           # interactive menu
"""

import argparse
import os
import sys

import image_generator as gen
import interface as ui


# Largest image still printed in the terminal (bigger ones: summary only).
MAX_TEXT_SIZE = 60


def build_parser():
    p = argparse.ArgumentParser(
        description="Connected Component Labeling (iterative DFS, recursive "
                    "DFS, Union-Find) with verification and comparison.")
    src = p.add_argument_group("image source (default: example of the brief)")
    src.add_argument("--file", metavar="PATH",
                     help="text file with one image row per line (0/1)")
    src.add_argument("--random", nargs=3, type=int,
                     metavar=("H", "W", "DENSITY"),
                     help="random image, density in percent (0-100)")
    src.add_argument("--pattern", nargs=3,
                     metavar=("KIND", "H", "W"),
                     help="KIND = isolated | many | region | spiral | shapes")
    src.add_argument("--seed", type=int, default=42,
                     help="seed of the random generator (default 42)")

    opt = p.add_argument_group("options")
    opt.add_argument("--algo", choices=ui.algorithm_names() + ["all"],
                     default="all", help="algorithm to run (default: all)")
    opt.add_argument("--conn", choices=["4", "8", "both"], default="both",
                     help="connectivity (default: both)")
    opt.add_argument("--repeat", type=int, default=3,
                     help="timing repetitions, best one kept (default 3)")
    opt.add_argument("--no-color", action="store_true",
                     help="disable coloured terminal output")
    opt.add_argument("--plot", action="store_true",
                     help="show the result in a matplotlib window")
    opt.add_argument("--png", metavar="PATH",
                     help="save input and labeled image as PNG "
                          "(one file per connectivity: PATH_4.png, PATH_8.png)")
    opt.add_argument("-i", "--interactive", action="store_true",
                     help="interactive menu")
    return p


def make_image(args):
    """Build the input image selected on the command line."""
    if args.file:
        return ui.load_image_file(args.file), f"file {args.file}"
    if args.random:
        h, w, d = args.random
        return (gen.generate_binary_image(h, w, d, seed=args.seed),
                f"random {h}x{w}, density {d}%, seed {args.seed}")
    if args.pattern:
        kind, h, w = args.pattern[0], int(args.pattern[1]), int(args.pattern[2])
        makers = {
            "isolated": lambda: gen.generate_isolated_pixels(h, w),
            "many": lambda: gen.generate_many_components(h, w),
            "region": lambda: gen.generate_large_region(h, w),
            "spiral": lambda: gen.generate_spiral_pattern(h, w),
            "shapes": lambda: gen.generate_varied_shapes(h, w),
        }
        if kind not in makers:
            raise ValueError(
                "pattern KIND must be isolated, many, region, spiral or shapes")
        return makers[kind](), f"pattern {kind} {h}x{w}"
    return ui.BRIEF_EXAMPLE, "example of the project brief"


def run(image, description, algo="all", conn="both", repeat=3,
        color=True, plot=False, png=None):
    """Run the selected algorithms and print everything."""
    ui.validate_image(image)
    h, w = len(image), len(image[0])
    fg = sum(map(sum, image))
    print(f"Image: {description}  ({h} x {w}, {fg} foreground pixels, "
          f"{100 * fg / (h * w):.1f}% density)")

    small = max(h, w) <= MAX_TEXT_SIZE
    if small:
        print("\nInput image ('#' = foreground):")
        print(ui.format_image(image))

    keys = ui.algorithm_names() if algo == "all" else [algo]
    conns = ui.CONNECTIVITIES if conn == "both" else (int(conn),)
    results = ui.compare(image, keys, conns, repeat)

    for c in conns:
        # Show the labeled image of the first algorithm that succeeded.
        shown = next((r for r in results
                      if r["connectivity"] == c and r["error"] is None), None)
        if shown is None:
            continue
        print(f"\n--- {c}-connectivity: {shown['components']} connected "
              f"components (labeled by {shown['name']}) ---")
        if small:
            print(ui.format_labels(shown["labels"], color))
        if png:
            base, _ = os.path.splitext(png)
            path = f"{base}_{c}.png"
            ui.save_png(path, image, shown["labels"])
            print(f"Saved {path}")
        if plot and not ui.show_matplotlib(
                image, shown["labels"], shown["components"],
                f"{c}-connectivity - {shown['name']}"):
            print("matplotlib is not installed: --plot ignored "
                  "(pip install matplotlib)")
            plot = False

    print("\nComparison:")
    print(ui.format_summary_table(results))

    agree = ui.agreement(results)
    for c, ok in agree.items():
        print(f"{c}-connectivity: algorithms "
              f"{'agree' if ok else 'DISAGREE'} on the component count.")
    return results


def interactive():
    """Very small text menu, handy for the oral presentation."""
    image, desc = ui.BRIEF_EXAMPLE, "example of the project brief"
    while True:
        print("\n=== Connected Component Labeling ===")
        print(f"Current image: {desc}")
        print("1) Brief example     2) Random image     3) Pattern image")
        print("4) Load file         5) Run & compare    0) Quit")
        choice = input("> ").strip()
        try:
            if choice == "1":
                image, desc = ui.BRIEF_EXAMPLE, "example of the project brief"
            elif choice == "2":
                h, w, d = (int(input(f"{n}: ")) for n in
                           ("height", "width", "density %"))
                image = gen.generate_binary_image(h, w, d, seed=42)
                desc = f"random {h}x{w}, density {d}%"
            elif choice == "3":
                kind = input("isolated / many / region / spiral / shapes: ").strip()
                h, w = (int(input(f"{n}: ")) for n in ("height", "width"))
                args = argparse.Namespace(file=None, random=None,
                                          pattern=[kind, h, w], seed=42)
                image, desc = make_image(args)
            elif choice == "4":
                path = input("file path: ").strip()
                image, desc = ui.load_image_file(path), f"file {path}"
            elif choice == "5":
                run(image, desc)
            elif choice == "0":
                return
        except (ValueError, OSError) as exc:
            print(f"Error: {exc}")
        except (EOFError, KeyboardInterrupt):
            return


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.interactive:
        interactive()
        return 0
    try:
        image, desc = make_image(args)
        run(image, desc, args.algo, args.conn, args.repeat,
            color=not args.no_color and sys.stdout.isatty(),
            plot=args.plot, png=args.png)
    except (ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
