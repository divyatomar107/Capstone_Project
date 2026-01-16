import pytest
from scripts.load_dynamodb import read_csv, load_records

def test_read_csv(tmp_path):
    # Create a temporary CSV file
    csv_file = tmp_path / "test.csv"
    csv_file.write_text("Region,Total_sales,Avg_sales\nEast,100,50\n")

    records = read_csv(str(csv_file))
    assert len(records) == 1
    assert records[0]["Region"] == "East"
    assert records[0]["Total_sales"] == 100 or str(records[0]["Total_sales"]) == "100"

def test_load_records(monkeypatch):   #monkeypatch is a pytest fixture to modify behavior during tests
    # Mock boto3 DynamoDB resource
    import boto3
    class FakeTable:
        def batch_writer(self):
            class Writer:
                def __enter__(self): return self
                def __exit__(self, *args): pass
                def put_item(self, Item): return True
            return Writer()
    monkeypatch.setattr(boto3, "resource", lambda *a, **k: type("Fake", (), {"Table": lambda self, name: FakeTable()})())

    records = [{"Region": "East", "Total_sales": 100, "Avg_sales": 50}]
    load_records(records, "FakeTable")  # should not raise error

    """
    - monkeypatch.setattr → Pytest’s way of temporarily replacing an attribute (here, boto3.resource) during the test.
- boto3.resource → Normally creates a real DynamoDB resource object that talks to AWS.
- Replacement (lambda *a, **k: ...) → Instead of returning a real resource, you return a fake object.
- type("Fake", (), {...}) → Dynamically creates a new class called "Fake".
- {"Table": lambda self, name: FakeTable()} → Defines a method Table on that fake class.
- Whenever your code calls dynamodb.Table(table_name), it will return a FakeTable() instead of a real DynamoDB table.
- `() at the end → Instantiates the fake class immediately, so the lambda returns a fake resource object.
"""