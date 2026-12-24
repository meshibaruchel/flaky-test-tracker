import xml.etree.ElementTree as ET


def parse_junit_xml(xml_text):
    """Read the text of a JUnit XML report and return a list of test results."""
    root = ET.fromstring(xml_text)
    results = []

    for case in root.iter("testcase"):
        if case.find("failure") is not None or case.find("error") is not None:
            status = "failed"
        elif case.find("skipped") is not None:
            status = "skipped"
        else:
            status = "passed"

        class_name = case.get("classname", "")
        test_name = case.get("name", "")
        full_name = f"{class_name}::{test_name}" if class_name else test_name

        results.append({"name": full_name, "status": status})

    return results