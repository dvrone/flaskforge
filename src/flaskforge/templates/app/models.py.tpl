[% if "sqlalchemy" in ext %]
from core.extensions import db
from core.mixins import TimestampMixin


class [[ class_name ]](TimestampMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)

    def __repr__(self):
        return f"<[[ class_name ]] {self.id} {self.name!r}>"
[% else %]
"""Models of the [[ app_name ]] app.

Run `python manage.py add sqlalchemy` to enable the ORM, then define models here.
"""
[% endif %]
