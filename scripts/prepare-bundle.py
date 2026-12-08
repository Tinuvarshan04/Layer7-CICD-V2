
import xml.etree.ElementTree as ET
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SOURCE_FILE = BASE_DIR / "exports" / "V2-CICD-DEMO.xml"
OUTPUT_FILE = BASE_DIR / "exports" / "V2-CICD-DEMO-import.xml"

NAMESPACE = "http://ns.l7tech.com/2010/04/gateway-management"

ET.register_namespace("l7", NAMESPACE)

# Read the original Gateway export
tree = ET.parse(SOURCE_FILE)
root = tree.getroot()

# Extract the Bundle inside Item > Resource
bundle = root.find(
    f"./{{{NAMESPACE}}}Resource/{{{NAMESPACE}}}Bundle"
)

if bundle is None:
    raise RuntimeError("Could not find the Bundle element in the export.")

# Preserve the complete bundle, including references and resources
output_tree = ET.ElementTree(bundle)
output_tree.write(
    OUTPUT_FILE,
    encoding="UTF-8",
    xml_declaration=True
)

print(f"Bundle prepared successfully: {OUTPUT_FILE}")
print(f"Root element: {bundle.tag}")