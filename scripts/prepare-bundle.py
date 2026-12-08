
import xml.etree.ElementTree as ET
from pathlib import Path
import sys

# Configuration
SERVICE_ID = "3cb838aa2d51b2d2cf93a3289c8a18c3"

INPUT_FILE = Path("exports/V2-CICD-DEMO.xml")
OUTPUT_FILE = Path("exports/V2-CICD-DEMO-import.xml")

NAMESPACE = "http://ns.l7tech.com/2010/04/gateway-management"
NS = {"l7": NAMESPACE}

ET.register_namespace("l7", NAMESPACE)


def local_name(tag):
    """Return XML element name without its namespace."""
    return tag.split("}", 1)[-1]


def prepare_bundle():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Gateway export not found: {INPUT_FILE}"
        )

    print(f"Reading Gateway export: {INPUT_FILE}")

    tree = ET.parse(INPUT_FILE)
    root = tree.getroot()

    # Extract the inner Bundle from the RESTMAN export response.
    if local_name(root.tag) == "Bundle":
        bundle = root
    else:
        bundle = root.find(".//l7:Bundle", NS)

    if bundle is None:
        raise ValueError("Could not find l7:Bundle in export XML")

    # Locate the bundle mappings.
    mappings = bundle.find("l7:Mappings", NS)

    if mappings is None:
        raise ValueError("No l7:Mappings section found in bundle")

    # Update only the target service mapping.
    service_mapping_found = False

    for mapping in mappings.findall("l7:Mapping", NS):
        entity_type = mapping.get("type")
        source_id = mapping.get("srcId")

        if entity_type == "SERVICE" and source_id == SERVICE_ID:
            old_action = mapping.get("action")

            mapping.set("action", "NewOrUpdate")
            service_mapping_found = True

            print("Service mapping found")
            print(f"Previous action: {old_action}")
            print("Updated action: NewOrUpdate")

    if not service_mapping_found:
        raise ValueError(
            f"Service mapping not found for SERVICE ID: {SERVICE_ID}. "
            "Import bundle was not generated."
        )

    # Save the import-ready bundle, without the RESTMAN Item wrapper.
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    output_tree = ET.ElementTree(bundle)
    output_tree.write(
        OUTPUT_FILE,
        encoding="UTF-8",
        xml_declaration=True
    )

    # Verify the generated XML.
    check_tree = ET.parse(OUTPUT_FILE)
    check_root = check_tree.getroot()

    if local_name(check_root.tag) != "Bundle":
        raise ValueError("Generated XML does not have Bundle as root")

    print()
    print("Bundle prepared successfully")
    print(f"Output file: {OUTPUT_FILE}")
    print(f"Root element: {check_root.tag}")
    print("Service mapping: NewOrUpdate")


if __name__ == "__main__":
    try:
        prepare_bundle()
    except Exception as error:
        print(f"ERROR: {error}")
        sys.exit(1)
