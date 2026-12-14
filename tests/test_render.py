import unittest
from render_report import render

class ReportTests(unittest.TestCase):
    def test_escapes_html(self):
        result=render({'schema':1,'checks':[{'name':'<script>','status':'ok','detail':'A&B'}]})
        self.assertIn('&lt;script&gt;',result)
        self.assertIn('A&amp;B',result)
        self.assertNotIn('<script>',result)
    def test_invalid_status(self):
        with self.assertRaises(ValueError): render({'schema':1,'checks':[{'status':'bad'}]})
    def test_empty_report(self):
        self.assertIn('Farm health report',render({'schema':1,'checks':[]}))
if __name__=='__main__': unittest.main()
