"""Acceso a la tabla DynamoDB de empresas (una sola tabla, llaves pk + sk).

    COMPANY#<tenant_id> / STATE   datos de la empresa (fuente única de servicios, límites y vigencia)
    TOKEN#<sha256>      / META    solo tenant_id: así se encuentra la empresa con su llave
    UNIQUE#RFC#<rfc>    / GUARD   \
    UNIQUE#SCAC#<scac>  / GUARD    > evitan RFC, SCAC o nombre repetidos
    UNIQUE#NAME#<nombre>/ GUARD   /

La llave nunca se guarda: solo su sha256.

Variables de entorno: DYNAMODB_TABLE (xborder_tenants), DYNAMODB_ENDPOINT (solo DynamoDB Local),
AWS_REGION.
"""

import hashlib
import os
from decimal import Decimal

import boto3
from boto3.dynamodb.types import TypeDeserializer, TypeSerializer
from botocore.exceptions import ClientError

TABLE_NAME = os.environ.get("DYNAMODB_TABLE", "").strip() or "xborder_tenants"
COMPANY_SK, TOKEN_SK, GUARD_SK = "STATE", "META", "GUARD"
GUARD_KINDS = ("RFC", "SCAC", "NAME")

_serializer = TypeSerializer()
_deserializer = TypeDeserializer()
_client = None


def db():
    """Cliente de DynamoDB (se crea al primer uso, así las pruebas pueden cambiar el endpoint)."""
    global _client
    if _client is None:
        _client = boto3.client(
            "dynamodb",
            region_name=os.environ.get("AWS_REGION", "us-east-1"),
            endpoint_url=os.environ.get("DYNAMODB_ENDPOINT", "").strip() or None,
        )
    return _client


def hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode()).hexdigest()


def company_key(tenant_id: str) -> dict:
    return {"pk": f"COMPANY#{tenant_id}", "sk": COMPANY_SK}


def token_key(token_hash: str) -> dict:
    return {"pk": f"TOKEN#{token_hash}", "sk": TOKEN_SK}


def guard_key(kind: str, value: str) -> dict:
    return {"pk": f"UNIQUE#{kind}#{value}", "sk": GUARD_SK}


def _plain(value):
    """DynamoDB devuelve números como Decimal; aquí todos son enteros."""
    if isinstance(value, Decimal):
        return int(value)
    if isinstance(value, list):
        return [_plain(v) for v in value]
    if isinstance(value, set):
        return sorted(_plain(v) for v in value)
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items()}
    return value


def to_item(data: dict) -> dict:
    return {k: _serializer.serialize(v) for k, v in data.items()}


def from_item(item: dict) -> dict:
    return _plain({k: _deserializer.deserialize(v) for k, v in item.items()})


def values(data: dict) -> dict:
    """{":x": 1} -> formato de ExpressionAttributeValues."""
    return {k: _serializer.serialize(v) for k, v in data.items()}


def get(key: dict, consistent: bool = False) -> dict | None:
    reply = db().get_item(TableName=TABLE_NAME, Key=to_item(key), ConsistentRead=consistent)
    item = reply.get("Item")
    return from_item(item) if item else None


def get_company(tenant_id: str, consistent: bool = False) -> dict | None:
    return get(company_key(tenant_id), consistent)


def get_company_by_token(raw_token: str) -> dict | None:
    token = get(token_key(hash_token(raw_token)))
    return get_company(token["tenant_id"]) if token else None


def update(key: dict, expression: str, attr_values: dict, condition: str | None = None,
           names: dict | None = None) -> bool:
    """UpdateItem; False si la condición no se cumple."""
    params = {
        "TableName": TABLE_NAME,
        "Key": to_item(key),
        "UpdateExpression": expression,
        "ExpressionAttributeValues": values(attr_values),
    }
    if condition:
        params["ConditionExpression"] = condition
    if names:
        params["ExpressionAttributeNames"] = names
    try:
        db().update_item(**params)
    except ClientError as exc:
        if exc.response.get("Error", {}).get("Code") == "ConditionalCheckFailedException":
            return False
        raise
    return True
