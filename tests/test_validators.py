"""Test validators."""

import sys
from unittest import TestCase
from unittest.mock import patch

from pyxform.validators.odk_validate import check_java_available, check_xform
from pyxform.validators.util import PopenResult, run_popen_with_timeout

mock_func = "shutil.which"
msg = "Form validation failed because Java (8+ required) could not be found."


class TestValidatorsUtil(TestCase):
    """Test validators.util."""

    def test_check_java_available__found(self):
        """Should not raise an error when Java is found."""
        with patch(mock_func) as mocked:
            mocked.return_value = "/usr/bin/java"
            check_java_available()

    def test_check_java_available__not_found(self):
        """Should raise an error when java is not found."""
        with patch(mock_func) as mocked:
            mocked.return_value = None
            with self.assertRaises(EnvironmentError) as error:
                check_java_available()
            self.assertIn(msg, str(error.exception))


class TestCheckXform(TestCase):
    """Test check_xform input handling."""

    def test_xform_string__sent_via_stdin_as_utf8(self):
        """Should pass the XForm to Validate via stdin, encoded as UTF-8."""
        ok = PopenResult(return_code=0, timeout=False, stdout=b"", stderr=b"")
        with (
            patch(mock_func, return_value="/usr/bin/java"),
            patch(
                "pyxform.validators.odk_validate.run_popen_with_timeout", return_value=ok
            ) as popen,
        ):
            self.assertEqual([], check_xform(xform="<a>नमस्ते</a>"))
        self.assertEqual("-", popen.call_args.args[0][-1])
        self.assertEqual("<a>नमस्ते</a>".encode(), popen.call_args.kwargs["input_data"])

    def test_requires_exactly_one_input(self):
        """Should raise an error if neither or both of the inputs are provided."""
        with self.assertRaises(ValueError):
            check_xform()
        with self.assertRaises(ValueError):
            check_xform("form.xml", xform="<a/>")


class TestRunPopenWithTimeout(TestCase):
    """Test run_popen_with_timeout."""

    def test_input_data__received_unchanged(self):
        """Should deliver bytes to the process, including input larger than a pipe buffer."""
        data = "नमस्ते £¥§\n".encode() * 20000
        cmd = "import sys; sys.stdout.buffer.write(sys.stdin.buffer.read())"
        result = run_popen_with_timeout([sys.executable, "-c", cmd], 30, input_data=data)
        self.assertEqual(0, result.return_code)
        self.assertFalse(result.timeout)
        self.assertEqual(data.decode("utf-8"), result.stdout)
