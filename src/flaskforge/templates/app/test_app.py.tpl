[% if api %]
def test_[[ app_name ]]_list(client):
    response = client.get("/api/[[ app_name ]]/")
    assert response.status_code == 200
    assert response.get_json() == []
[% if "sqlalchemy" in ext %]


def test_[[ app_name ]]_create_and_get(client):
    created = client.post("/api/[[ app_name ]]/", json={"name": "first"})
    assert created.status_code == 201
    item_id = created.get_json()["id"]
    assert client.get(f"/api/[[ app_name ]]/{item_id}").get_json()["name"] == "first"
    assert client.delete(f"/api/[[ app_name ]]/{item_id}").status_code == 204
    assert client.get(f"/api/[[ app_name ]]/{item_id}").status_code == 404
[% endif %]
[% else %]
def test_[[ app_name ]]_index(client):
    assert client.get("/[[ app_name ]]/").status_code == 200
[% endif %]
