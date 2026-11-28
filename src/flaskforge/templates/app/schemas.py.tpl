from core.extensions import ma

from .models import [[ class_name ]]


class [[ class_name ]]Schema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = [[ class_name ]]
        load_instance = True
