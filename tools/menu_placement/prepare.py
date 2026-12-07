"""Write a bench menu descriptor with a different entry point."""
import argparse
from pathlib import Path
import xml.etree.ElementTree as ET


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="existing Performance HUD XML")
    parser.add_argument("placement", choices=("my-vehicle", "connected-services"))
    parser.add_argument("output", type=Path, help="new offline XML file")
    args = parser.parse_args()

    tree = ET.parse(args.source)
    app = tree.getroot().find("pluginApp")
    if app is None or app.get("text") != "Performance HUD":
        parser.error("Expected a Performance HUD plugin descriptor")
    if args.placement == "my-vehicle":
        app.set("applicationType", "VehicleInformation")
        for key in ("entryButtonFocusID", "insertAfterFocusID", "insertStateID"):
            app.attrib.pop(key, None)
    else:
        app.set("applicationType", "Custom")
        app.set("entryButtonFocusID", "32754")
        app.set("insertAfterFocusID", "4475")
        app.set("insertStateID", "50")

    with args.output.open("xb") as output:
        tree.write(output, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
