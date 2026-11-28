"""Flask extension instances.

They live here (not inside create_app) so any module can do
`from core.extensions import db` without circular imports.

`python manage.py add <extension>` inserts code at the `# forge:` markers below -
please keep those comments.
"""
# forge:imports


# forge:instances


def init_extensions(app):
    """Bind every extension to the application (called by create_app)."""
    # forge:init
