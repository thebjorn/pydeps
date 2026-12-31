# from devtools import debug
from functools import partial

from pydeps import configs
from pydeps.cli import parse_args
from tests.filemaker import create_files
from tests.simpledeps import simpledeps


def test_pydeps_config_ini():
    files = """
        config.ini: |
            [pydeps]
            rankdir = BT
            exclude = 
                a
                c
        relimp:
            - __init__.py
            - a.py: |
                from . import b
            - b.py: |
                from . import c
            - c.py
    """
    with create_files(files) as workdir:
        args = parse_args(['relimp', '--config=config.ini'])
        assert args['rankdir'] == "BT"
        assert args['exclude'] == ['a', 'c']


def test_pydeps_config_setupcfg_ini():
    files = """
        setup.cfg: |
            [pydeps]
            rankdir = BT
            exclude = 
                a
                c
        relimp:
            - __init__.py
            - a.py: |
                from . import b
            - b.py: |
                from . import c
            - c.py
    """
    with create_files(files) as workdir:
        args = parse_args(['relimp'])
        assert args['rankdir'] == "BT"
        assert args['exclude'] == ['a', 'c']


def test_pydeps_config_json():
    files = """
        pydeps.json: |
            {
                "pydeps": {
                    "rankdir": "BT",
                    "exclude": ["a", "c"]
                }
            }
        relimp:
            - __init__.py
            - a.py: |
                from . import b
            - b.py: |
                from . import c
            - c.py
    """
    with create_files(files) as workdir:
        args = parse_args(['relimp', '--config=pydeps.json'])
        assert args['rankdir'] == "BT"
        assert args['exclude'] == ['a', 'c']



def test_pydeps_config_pydeps_yaml():
    files = """
        pydeps.yml: |
            pydeps:
                rankdir: BT
                exclude: 
                    - a
                    - c
        relimp:
            - __init__.py
            - a.py: |
                from . import b
            - b.py: |
                from . import c
            - c.py
    """
    with create_files(files) as workdir:
        args = parse_args(['relimp'])
        # debug(args)
        assert args['rankdir'] == "BT"
        assert args['exclude'] == ['a', 'c']


def test_pydeps_config_yaml():
    files = """
        config.yml: |
            pydeps:
                rankdir: BT
                exclude: 
                    - a
                    - c
        relimp:
            - __init__.py
            - a.py: |
                from . import b
            - b.py: |
                from . import c
            - c.py
    """
    with create_files(files) as workdir:
        args = parse_args(['relimp', '--config=config.yml'])
        # debug(args)
        assert args['rankdir'] == "BT"
        assert args['exclude'] == ['a', 'c']


def test_pydeps_config_pyproject_toml():
    files = """
        pyproject.toml: |
            [tool.pydeps]
                rankdir = "BT"
                exclude = ["a", "c"]
            
        relimp:
            - __init__.py
            - a.py: |
                from . import b
            - b.py: |
                from . import c
            - c.py
    """
    with create_files(files) as workdir:
        args = parse_args(['relimp'])
        assert args['rankdir'] == "BT"
        assert args['exclude'] == ['a', 'c']



def test_pydeps_config_toml():
    files = """
        config.toml: |
            [tool.pydeps]
                rankdir = "BT"
                exclude = ["a", "c"]
            
        relimp:
            - __init__.py
            - a.py: |
                from . import b
            - b.py: |
                from . import c
            - c.py
    """
    with create_files(files) as workdir:
        args = parse_args(['relimp', '--config=config.toml'])
        assert args['rankdir'] == "BT"
        assert args['exclude'] == ['a', 'c']


def test_pydeps_config_toml_reads_utf8(tmp_path, monkeypatch):
    output = 'gr\u00e1fico-\u65e5\u672c.svg'
    config_file = tmp_path / 'pyproject.toml'
    config_file.write_text(
        f'[tool.pydeps]\noutput = "{output}"\nrankdir = "BT"\n',
        encoding='utf-8',
    )
    # Simulate a platform whose default text encoding cannot decode this file.
    monkeypatch.setattr(configs, 'open', partial(open, encoding='ascii'), raising=False)
    monkeypatch.chdir(tmp_path)
    target = tmp_path / 'example.py'
    target.touch()

    args = parse_args([str(target)])

    assert args['output'] == output
    assert args['rankdir'] == 'BT'
