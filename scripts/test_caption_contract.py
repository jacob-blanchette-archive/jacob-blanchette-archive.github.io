"""Regression fixtures for the caption contract. No historical inference or image data."""
import unittest
from check_caption_contract import audit

def record(**changes):
    row = {
        "id": "JB-000001", "title": "Group portrait", "caption": "Three people stand together.",
        "date": "1987", "people": [], "collection_id": "test",
        "image": "assets/images/JB-000001.webp",
        "photographer": "Jacob Blanchette (family attribution)",
    }
    row.update(changes)
    return row

def codes(issues, severity):
    return {i["code"] for i in issues if i["severity"] == severity}

def viewer(**changes):
    attrs = {"class": "editorial-photo-trigger", "data-id": "JB-000001",
             "data-title": "Group portrait", "data-credit": "Photograph by Jacob Blanchette",
             "data-collection": "test", "data-image": "assets/images/JB-000001.webp"}
    attrs.update(changes)
    return "<figure><button " + " ".join(f'{k}="{v}"' for k, v in attrs.items()) + \
           "><img src='assets/images/JB-000001.webp'></button><figcaption>Three people stand together.</figcaption></figure>"

class CaptionContractTests(unittest.TestCase):
    def test_valid_gallery_and_editorial_credit(self):
        counts, issues = audit([record()], [], {"biography.html": viewer()})
        self.assertEqual(codes(issues, "error"), set())
        self.assertEqual(counts["gallery-captions"], 1)
        self.assertEqual(counts["biography-captions"], 1)

    def test_missing_caption_and_invalid_reference(self):
        _, issues = audit([record(caption="")], [], {"index.html": viewer(**{"data-id": "JB-999999"})})
        self.assertTrue({"missing-caption", "unknown-id"} <= codes(issues, "error"))

    def test_creator_conflict(self):
        _, issues = audit([record()], [], {"index.html": viewer(**{"data-credit": "Photographer unknown"})})
        self.assertIn("credit-conflict", codes(issues, "error"))

    def test_creator_attribute_cannot_mask_conflicting_display_credit(self):
        _, issues = audit([record()], [], {"index.html": viewer(**{"data-credit": "Photographer unknown", "data-creator": "Jacob Blanchette"})})
        self.assertIn("credit-conflict", codes(issues, "error"))

    def test_duplicate_title_is_advisory(self):
        _, issues = audit([record(caption="Group portrait")], [], {})
        self.assertEqual(codes(issues, "error"), set())
        self.assertIn("title-duplicate", codes(issues, "warning"))

    def test_length_is_advisory(self):
        _, issues = audit([record(caption=" ".join(["Context"] * 60))], [], {})
        self.assertEqual(codes(issues, "error"), set())
        self.assertIn("caption-length", codes(issues, "warning"))

    def test_founding_conflict_is_advisory(self):
        pages = {"biography.html": "<p>Founded in 1964, the Black Repertory Group later moved.</p>"
                 "<p>Jacob photographed the Black Repertory Group. Founded in Oakland in 1965, the group presented plays.</p>"}
        _, issues = audit([], [], pages)
        self.assertEqual(codes(issues, "error"), set())
        self.assertIn("founding-date-conflict", codes(issues, "warning"))

    def test_wrong_gallery_collection(self):
        _, issues = audit([record()], [], {"index.html": '<a href="gallery.html?collection=wrong&amp;photo=JB-000001">Record</a>'})
        self.assertIn("collection-mismatch", codes(issues, "error"))

    def test_editorial_only_record(self):
        editorial = record(photographer="Photographer not established")
        _, issues = audit([], [editorial], {"index.html": viewer(**{"data-credit": "Photographer unknown", "data-collection": ""})})
        self.assertEqual(codes(issues, "error"), set())

    def test_missing_figure_caption(self):
        _, issues = audit([], [], {"biography.html": "<figure><img src='photo.webp'></figure>"})
        self.assertIn("missing-caption", codes(issues, "error"))

    def test_document_context_and_unknown_creator(self):
        doc = record(photographer="Not established (printed artifact)", type="document")
        page = '<a class="editorial-photo-trigger" data-type="document" data-id="JB-000001" data-title="Program" data-credit="Printed document · Creator not established" data-context="Printed program for the event." data-image="assets/images/JB-000001.webp">Program</a>'
        counts, issues = audit([doc], [], {"event.html": page})
        self.assertEqual(codes(issues, "error"), set())
        self.assertEqual(counts["document-captions"], 2)

if __name__ == "__main__":
    unittest.main()
