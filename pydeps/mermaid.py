"""Render the same dependency graph as a Mermaid flowchart."""

from .depgraph2dot import PyDepGraphDot
from .render_context import RenderBuffer


# Mermaid uses decimal entities inside quoted labels. Keep module names out of
# the identifier namespace (e.g. "end", "foo.bar" and "foo_bar").
_ENTITIES = {ord(c): '#%d;' % ord(c) for c in '"#&<>`\r\n'}


class MermaidBuffer(RenderBuffer):
    def text(self):
        if self.cluster:
            self.triage_clusters()

        nodes = dict(self.nodes)
        for group in self.clusters.values():
            nodes.update(group)
        ids = {name: 'n%d' % i for i, name in enumerate(sorted(nodes))}
        lines = ['flowchart ' + self.rankdir.value]

        def write_nodes(items, indent):
            for name, attrs in sorted(items):
                label = (attrs.get('label') or name).translate(_ENTITIES)
                style = ':::cycle' if attrs.get('shape') == 'box' else ''
                lines.append(f'{indent}{ids[name]}["{label}"]{style}')

        write_nodes(self.nodes, '    ')
        for i, (name, group) in enumerate(sorted(self.clusters.items())):
            lines.append(f'    subgraph c{i}["{name.translate(_ENTITIES)}"]')
            write_nodes(group, '        ')
            lines.append('    end')

        for a, b in sorted(self.rules):
            if a == b:
                continue
            if self.reverse:
                a, b = b, a
            lines.append(f'    {ids[a]} --> {ids[b]}')

        if any(attrs.get('shape') == 'box' for attrs in nodes.values()):
            lines.append('    classDef cycle fill:blue,color:white')
        return '\n'.join(lines) + '\n'


def dep2mermaid(target, depgraph, **kw):
    ctx = MermaidBuffer(target, **kw)
    source = PyDepGraphDot(**kw).render(depgraph, ctx, splitlength=0)
    if kw['format'] == 'md':
        return '```mermaid\n' + source + '```\n'
    return source
