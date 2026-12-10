import sys

import numpy
import sklearn


def test_python_is_3_13():
    assert sys.version_info[:2] == (3, 13)


def test_scientific_stack_matches_the_pinned_versions():
    assert sklearn.__version__ == "1.6.1"
    assert numpy.__version__ == "2.4.6"
