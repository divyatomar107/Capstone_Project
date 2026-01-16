import pytest
import json
from scripts.backup_s3 import backup_to_s3

def test_backup_to_s3(monkeypatch):
    # --- Fake DynamoDB Table ---
    class FakeTable:
        def scan(self, **kwargs):
            # Your script only calls scan once, so just return one set of items
            return {"Items": [{"Region": "East", "Sales": 100}, {"Region": "West", "Sales": 200}]}

    # --- Fake DynamoDB Resource ---
    class FakeDynamoDB:
        def Table(self, name):
            return FakeTable()

    # --- Fake S3 Client ---
    uploaded = {}
    class FakeS3:
        def put_object(self, Bucket, Key, Body):
            uploaded["Bucket"] = Bucket
            uploaded["Key"] = Key
            uploaded["Body"] = Body
            return {"ResponseMetadata": {"HTTPStatusCode": 200}}

    # Monkeypatch boto3.resource and boto3.client
    monkeypatch.setattr("boto3.resource", lambda *a, **k: FakeDynamoDB())
    monkeypatch.setattr("boto3.client", lambda *a, **k: FakeS3())

    # Run backup (no chunk_size argument)
    backup_to_s3("SalesSummary", "test-bucket")

    # --- Assertions ---
    assert uploaded["Bucket"] == "test-bucket"
    assert uploaded["Key"].startswith("backup/")
    assert uploaded["Key"].endswith("SalesSummary.json")

    data = json.loads(uploaded["Body"])
    assert any(item["Region"] == "East" for item in data)
    assert any(item["Region"] == "West" for item in data)
    