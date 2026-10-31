import unittest
from streamlit.testing.v1 import AppTest

class WorkflowTest(unittest.TestCase):
    def test_review_edit_and_draft(self):
        app = AppTest.from_file('app.py', default_timeout=20).run()
        app.button[0].click().run()
        self.assertEqual(len(app.error), 1)
        app.text_input[0].set_value('reviewer')
        app.button[0].click().run()
        next(b for b in app.button if b.label == 'Use demo dataset').click().run()
        next(b for b in app.button if b.label == 'Save & Next').click().run()
        self.assertEqual(len(app.error), 1)
        for widget, score in zip(app.selectbox, [2,5,5,5]):
            widget.set_value(score)
        next(b for b in app.button if b.label == 'Save & Next').click().run()
        self.assertEqual(len(app.session_state['saved']), 1)
        app.selectbox[0].set_value(3)
        app.text_area[0].set_value('partial draft')
        next(b for b in app.button if b.label == 'Save & Exit').click().run()
        self.assertEqual(len(app.session_state['saved']), 1)
        app.selectbox[0].set_value(1)
        next(b for b in app.button if b.label == 'Open response').click().run()
        self.assertEqual(app.selectbox[0].value, 3)
        self.assertEqual(app.text_area[0].value, 'partial draft')
        next(b for b in app.button if b.label == 'Back').click().run()
        self.assertEqual(app.selectbox[0].value, 2)
        app.selectbox[0].set_value(5)
        next(b for b in app.button if b.label == 'Save & Exit').click().run()
        self.assertEqual(len(app.session_state['saved']), 1)
        self.assertEqual(app.session_state['saved'][1]['accuracy'], 5)
        self.assertEqual(len(app.exception), 0)

if __name__ == '__main__':
    unittest.main()
