from core.admin_views import SecureModelView
from core.extensions import admin, db

from .models import [[ class_name ]]

# The `admin_` endpoint prefix keeps Flask-Admin's blueprint name from clashing
# with this app's own blueprint ("[[ app_name ]]").
admin.add_view(
    SecureModelView(
        [[ class_name ]],
        db,
        name="[[ class_name ]]",
        endpoint="admin_[[ app_name ]]",
        url="[[ app_name ]]",
    )
)
