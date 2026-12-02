import unittest

from generate_media_manifest import CDN, build_manifest


class ManifestTests(unittest.TestCase):
    def test_only_objects_are_counted(self):
        url = CDN + "/2018/04/CNN.jpg"
        result = build_manifest([CDN, CDN + "/", CDN + "/2018/", url])
        self.assertEqual(result["assets"], [{"path": "2018/04/CNN.jpg", "url": url}])
        self.assertEqual(result["count"], 1)
