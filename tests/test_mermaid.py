from pathlib import Path

import pytest

from pydeps import cli, dot
from pydeps.mermaid import MermaidBuffer
from pydeps.pydeps import call_pydeps, pydeps
from tests.filemaker import create_files


PACKAGE = """
    foo:
        - __init__.py
        - a.py: from . import b
        - b.py: from . import a
        - c.py: from . import b
"""


def test_markdown_without_graphviz(monkeypatch):
    def unexpected(*args):
        pytest.fail('Mermaid output should not render or display an image')

    monkeypatch.setattr(dot, 'call_graphviz_dot', unexpected)
    monkeypatch.setattr(dot, 'display_svg', unexpected)
    with create_files(PACKAGE):
        args = cli.parse_args(['foo', '--no-config', '-T', 'md', '--show-cycles', '--rmprefix', 'foo.'])
        pydeps(**args)
        source = Path('foo.md').read_text(encoding='utf-8')
        assert source.startswith('```mermaid\nflowchart TB\n')
        assert source.endswith('\n```\n')
        assert '["a"]' in source and '["b"]' in source
        assert '["c"]' not in source
        assert 'n0 --> n1' in source and 'n1 --> n0' in source


def test_mermaid_directions_and_dot_output():
    files = """
        foo:
            - __init__.py
            - a.py: from . import b
            - b.py
    """
    with create_files(files):
        call_pydeps('foo', format='mmd', rankdir='LR', reverse=True, no_dot=True)
        assert Path('foo.mmd').read_text(encoding='utf-8') == (
            'flowchart RL\n'
            '    n0["foo.a"]\n'
            '    n1["foo.b"]\n'
            '    n0 --> n1\n'
        )

        args = cli.parse_args(['foo', '--no-config', '-T', 'mermaid', '-o', 'result.mmd',
                               '--dot-output', 'graph.dot'])
        pydeps(**args)
        assert 'n1 --> n0' in Path('result.mmd').read_text()
        assert 'foo_b -> foo_a' in Path('graph.dot').read_text()


def test_mermaid_clusters_and_long_labels():
    files = """
        foo:
            - __init__.py
            - main.py: from foo_bar import long_module_name
        foo_bar:
            - __init__.py
            - long_module_name.py
    """
    with create_files(files):
        call_pydeps('foo', format='mmd', cluster=True, max_cluster_size=10)
        source = Path('foo.mmd').read_text()
        assert 'subgraph c0["foo_bar"]' in source
        assert '["foo_bar.long_module_name"]' in source
        assert source.count('-->') == 2

        call_pydeps('foo', format='mmd', cluster=True, max_cluster_size=1)
        collapsed = Path('foo.mmd').read_text()
        assert 'subgraph' not in collapsed
        assert '["foo_bar"]' in collapsed
        assert collapsed.count('-->') == 1


def test_no_output_skips_mermaid():
    with create_files(PACKAGE):
        call_pydeps('foo', format='mmd', no_output=True)
        assert not Path('foo.mmd').exists()


def test_empty_target_can_be_collapsed():
    with create_files('foo:\n    - __init__.py'):
        call_pydeps('foo', format='mmd', cluster=True, collapse_target_cluster=True)
        assert Path('foo.mmd').read_text() == 'flowchart TB\n'

    with create_files(PACKAGE):
        call_pydeps('foo', format='mmd', cluster=True, collapse_target_cluster=True)
        assert Path('foo.mmd').read_text() == 'flowchart TB\n    n0["foo"]\n'


def test_label_text_does_not_determine_node_ids():
    graph = MermaidBuffer(None)
    graph.write_node('a.b', label='end')
    graph.write_node('a_b', label='文字 "#')
    graph.write_rule('a.b', 'a_b')
    assert graph.text() == (
        'flowchart TB\n'
        '    n0["end"]\n'
        '    n1["文字 #34;#35;"]\n'
        '    n0 --> n1\n'
    )
