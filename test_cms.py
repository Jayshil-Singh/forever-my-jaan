import unittest
from datetime import date
from unittest.mock import patch
from cms import load_local, validate, unlocked, Store
class Tests(unittest.TestCase):
    def test_existing_config(self):
        c=validate(load_local())
        self.assertEqual(c["anniversary"],"2023-02-20")
        self.assertEqual(len(c["daily_notes"]),365)
    def test_future_capsule(self):
        rows=[{"date":"2030-01-01","title":"Future","message":"Secret"}]
        self.assertEqual(unlocked(rows,date(2029,12,31)),[])
        self.assertEqual(unlocked(rows,date(2030,1,1)),rows)
    def test_invalid_config(self):
        c=load_local(); c["reasons"]=[]
        with self.assertRaises(ValueError): validate(c)
    def test_publish_revision(self):
        s=Store("test")
        with patch.object(s,"put") as put:
            s.publish(load_local(),"revision")
            self.assertEqual(put.call_args.args[2],"revision")
    def test_bad_media(self):
        with self.assertRaises(ValueError): Store("test").upload("../x.mp3",b"x")
if __name__=="__main__": unittest.main()
