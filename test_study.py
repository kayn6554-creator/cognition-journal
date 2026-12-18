import base64,unittest
from unittest.mock import patch
import study

class SnapshotTests(unittest.TestCase):
    def test_one_commit(self):
        calls=[]
        def api(path):
            calls.append(path)
            if path=="repos/test/journal":return {"default_branch":"unit"}
            if path=="repos/test/journal/commits/unit":return {"sha":"f"*40}
            self.assertTrue(path.endswith("?ref="+"f"*40))
            name=path.split("/contents/")[1].split("?")[0]
            return {"content":base64.b64encode(study.read(name).encode()).decode()}
        with patch.object(study,"get",api):
            sha,fetch=study.remote("test/journal",None)
            data,lesson=study.load(fetch)
            self.assertIn(lesson["title"],fetch(lesson["path"]))
            self.assertTrue(fetch(data["discussion"]))
            self.assertEqual(sha,"f"*40)
            self.assertEqual(len(calls),5)
    def test_no_silent_fallback(self):
        with patch.object(study,"get",side_effect=OSError):
            with self.assertRaises(OSError):study.remote("test/journal","main")
if __name__=="__main__":unittest.main()
