import os
import subprocess
import sys
import tempfile
import unittest


class FinalRecordTests(unittest.TestCase):
    def read_range(self, trailing_newline, end):
        times = ["11:00:00", "11:00:01", "11:00:21", "11:03:02", "11:03:05",
                 "11:05:01", "11:06:10", "12:15:30", "12:30:35"]
        lines = ["2016-10-16 %s this is record %d" % (stamp, index)
                 for index, stamp in enumerate(times)]
        program = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "timecat")
        with tempfile.NamedTemporaryFile(delete=False) as log:
            log.write(("\n".join(lines) + trailing_newline).encode("ascii"))
        try:
            args = [sys.executable, "-B", program, "-s", "2016-10-16 11:00:02", "-e", end, log.name]
            output = subprocess.check_output(args, universal_newlines=True)
        finally:
            os.remove(log.name)
        return lines, output

    def test_unterminated_final_line(self):
        lines, output = self.read_range("", "2800-10-16 11:00:00")
        self.assertEqual(output, "\n".join(lines[2:]))

    def test_terminated_final_line(self):
        lines, output = self.read_range("\n", "2800-10-16 11:00:00")
        self.assertEqual(output, "\n".join(lines[2:]) + "\n")

    def test_end_boundary_remains_exclusive(self):
        lines, output = self.read_range("", "2016-10-16 12:30:35")
        self.assertEqual(output, "\n".join(lines[2:-1]) + "\n")
