def post(client, **over):
    body = {"customerId": 1, "recipientId": 1, "amount": 100}
    body.update(over)
    return client.post("/transfers", json=body)


def test_health(client):
    assert client.get("/health").get_json() == {"status": "ok"}


def test_health_fails_when_db_down():
    from app import create_app
    r = create_app("sqlite:////nonexistent_dir/x.db").test_client().get("/health")
    assert r.status_code == 503


def test_create_transfer(client):
    r = post(client)
    assert r.status_code == 201
    t = r.get_json()
    assert (t["amount"], t["fee"], t["total"], t["status"]) == (100.0, 3.0, 103.0, "PENDING")


def test_minimum_fee_applied(client):
    t = post(client, amount=50).get_json()
    assert (t["fee"], t["total"]) == (2.0, 52.0)


def test_invalid_input(client):
    for body, msg in [
        ({"amount": 5}, "between 10 and 1000"),
        ({"amount": 1000.01}, "between 10 and 1000"),
        ({"amount": "abc"}, "number"),
        ({"amount": True}, "number"),
        ({"customerId": 99}, "does not exist"),
        ({"recipientId": 2}, "does not belong"),   # recipient 2 belongs to customer 2
        ({"customerId": "1"}, "integers"),
    ]:
        r = post(client, **body)
        assert r.status_code == 400, body
        assert msg in r.get_json()["error"], body


def test_missing_fields_and_bad_json(client):
    assert client.post("/transfers", json={"amount": 20}).status_code == 400
    assert client.post("/transfers", data="nope", content_type="application/json").status_code == 400


def test_get_transfer_and_404(client):
    tid = post(client).get_json()["id"]
    assert client.get(f"/transfers/{tid}").get_json()["id"] == tid
    assert client.get("/transfers/9999").status_code == 404


def test_cancel_flow(client):
    tid = post(client).get_json()["id"]
    r = client.patch(f"/transfers/{tid}/cancel")
    assert r.status_code == 200 and r.get_json()["status"] == "CANCELLED"
    assert client.patch(f"/transfers/{tid}/cancel").status_code == 409
    assert client.patch("/transfers/9999/cancel").status_code == 404


def test_list_newest_first_with_filter(client):
    a = post(client, amount=20).get_json()["id"]
    b = post(client, amount=30).get_json()["id"]
    client.patch(f"/transfers/{a}/cancel")
    ids = [t["id"] for t in client.get("/customers/1/transfers").get_json()]
    assert ids == [b, a]
    only = client.get("/customers/1/transfers?status=cancelled").get_json()
    assert [t["id"] for t in only] == [a]
    assert client.get("/customers/1/transfers?status=BOGUS").status_code == 400
    assert client.get("/customers/99/transfers").status_code == 404
