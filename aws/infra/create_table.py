"""Crea la tabla de empresas si no existe. En AWS normalmente la crea template.yaml (sam deploy);
este script es para DynamoDB Local (pruebas) o para crearla sin SAM.

    python aws/infra/create_table.py          (usa DYNAMODB_TABLE, DYNAMODB_ENDPOINT, AWS_REGION)
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "assignation_notifier"))

import store  # noqa: E402
from botocore.exceptions import ClientError  # noqa: E402


def create_table(wait_seconds: int = 60) -> bool:
    """True si la creó; False si ya existía."""
    try:
        store.db().create_table(
            TableName=store.TABLE_NAME,
            AttributeDefinitions=[
                {"AttributeName": "pk", "AttributeType": "S"},
                {"AttributeName": "sk", "AttributeType": "S"},
            ],
            KeySchema=[
                {"AttributeName": "pk", "KeyType": "HASH"},
                {"AttributeName": "sk", "KeyType": "RANGE"},
            ],
            BillingMode="PAY_PER_REQUEST",
        )
    except ClientError as exc:
        if exc.response.get("Error", {}).get("Code") == "ResourceInUseException":
            return False
        raise
    deadline = time.time() + wait_seconds
    while time.time() < deadline:
        if store.db().describe_table(TableName=store.TABLE_NAME)["Table"]["TableStatus"] == "ACTIVE":
            break
        time.sleep(1)
    return True


if __name__ == "__main__":
    created = create_table()
    print(f"Tabla {store.TABLE_NAME}: {'creada' if created else 'ya existía'}")
