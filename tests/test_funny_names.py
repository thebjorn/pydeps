from xml.etree import ElementTree

import pytest

from pydeps.pydeps import pydeps
from tests.filemaker import create_files
from tests.simpledeps import empty, simpledeps


def test_from_html5lib():
    files = """
        foo:
            - __init__.py
            - a.py: |
                from bar import py
        bar:
            - __init__.py
            - py.py: |
                barpy = 42
    """
    with create_files(files) as workdir:
        assert simpledeps('foo', '--show-deps -LINFO -vv') == {
            'bar -> foo.a',
            'bar.py -> foo.a'
        }


def test_multidot():
    files = """
        foo.bar.py: |
            from math import pi
    """
    with create_files(files) as workdir:
        assert simpledeps('foo.bar.py', '--show-deps --pylib -LINFO -vv') == {
            'math -> foo.bar.py',
        }


@pytest.mark.parametrize('options', ['', '--cluster --keep-target-cluster'])
def test_hyphenated_script(options):
    # Replacing dashes with underscores would merge these two nodes.
    files = """
        my-script.py: |
            import my_script_py
        my_script_py.py: ""
    """
    with create_files(files):
        assert simpledeps('my-script.py') == {'my_script_py -> my-script.py'}
        pydeps(fname='my-script.py', **empty('--no-show ' + options))
        svg = ElementTree.parse('my-script.svg')
        assert 'my_script_py->my-script_py' in {
            title.text for title in svg.findall('.//{*}title')
        }


@pytest.mark.parametrize('target, invalid', [
    ('my-package', 'my-package'),
    ('my-package/my-script.py', 'my-package'),
    ('1-bad.py', '1-bad'),
])
def test_invalid_names_still_report_original_part(target, invalid, capsys):
    files = """
        my-package:
            - __init__.py
            - my-script.py
        1-bad.py: ""
    """
    with create_files(files), pytest.raises(SystemExit):
        simpledeps(target)
    assert f"{invalid!r} is not a valid Python module name" in capsys.readouterr().err
