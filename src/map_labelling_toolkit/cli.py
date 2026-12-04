import argparse
import os
from pathlib import Path

from requests import RequestException

from .osrm import DEFAULT_OSRM_BASE_URL


def main(argv=None):
    parser = argparse.ArgumentParser(prog="map-labelling-toolkit")
    commands = parser.add_subparsers(dest="command", required=True)

    label = commands.add_parser("label", help="Generate a CSV of navigation events and an HTML map")
    label.add_argument("--session-name", help="Identifier in the CSV (defaults to the trace file stem)")
    bev = commands.add_parser("bev", help="Render bird's-eye-view road tiles")
    bev.add_argument("--overpass-url", default=os.environ.get("NAVLABEL_OVERPASS_URL"),
                     help="Override the Overpass endpoint")
    for command in (label, bev):
        command.add_argument("trace", type=Path, help="Input GNSS NDJSON file")
        command.add_argument("-o", "--output-dir", type=Path, required=True,
                             help="Directory for the generated outputs")
        command.add_argument(
            "--osrm-url",
            default=os.environ.get("NAVLABEL_OSRM_URL", DEFAULT_OSRM_BASE_URL),
            help="Override the OSRM base URL",
        )

    capture = commands.add_parser("capture", help="Read live eCAL Pose messages into an NDJSON file")
    capture.add_argument("trace", type=Path, help="Output GNSS NDJSON file")
    capture.add_argument("--topic", default="rec_gnss", help="eCAL Pose topic (default: rec_gnss)")
    args = parser.parse_args(argv)
    try:
        if args.command == "label":
            from .viz import generate_labels

            generate_labels(args.trace, args.output_dir, args.session_name or args.trace.stem, args.osrm_url)
        elif args.command == "bev":
            from .sd_map_gen import DEFAULT_OVERPASS_URL, OSRMNav

            OSRMNav(
                args.osrm_url, args.trace, args.output_dir / "sd_map", args.overpass_url or DEFAULT_OVERPASS_URL,
            ).generate_nav()
        else:
            from .subscriber import capture_trace

            capture_trace(args.trace, args.topic)
    except (OSError, ValueError, RuntimeError, RequestException) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
