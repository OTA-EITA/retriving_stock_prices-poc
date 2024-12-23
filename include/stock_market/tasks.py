from airflow.hooks.base import BaseHook
import requests
import json
from minio import Minio
from io import BytesIO
from airflow.exceptions import AirflowNotFoundException

BUCKET_NAME = "stock-market"


def _get_minio():
    minio = BaseHook.get_connection("minio")
    client = Minio(
        endpoint=minio.extra_dejson["endpoint_url"].split("//")[1],
        access_key=minio.login,
        secret_key=minio.password,
        secure=False,
    )
    return client


def _get_stock_prices(url: str, symbol: str):
    url = f"{url}{symbol}?metrics=high?&interval=1d&range=1y"
    api = BaseHook.get_connection("stock_api")
    respone = requests.get(url, headers=api.extra_dejson["headers"])
    return json.dumps(respone.json()["chart"]["result"][0])


def _stock_prices(stock):
    client = _get_minio()
    if not client.bucket_exists(BUCKET_NAME):
        client.make_bucket(BUCKET_NAME)
    stock = json.loads(stock)
    symbol = stock["meta"]["symbol"]
    data = json.dumps(stock, ensure_ascii=False).encode("utf8")
    objw = client.put_object(
        bucket_name=BUCKET_NAME,
        object_name=f"{symbol}/prices.json",
        data=BytesIO(data),
        length=len(data),
    )
    return f"{objw.bucket_name}/{symbol}"


def _get_formatted_csv(path):
    # path defined below can only be effective for testing this DAG '_get_formatted_csv' as the returned value of 'stock_prices' DAG is not defined yet when this DAG works alone.
    # path = "stock_market/GOOG"
    prefix_name = f"{path.split('/')[1]}/formatted_prices/"
    client = _get_minio()
    object_name = _get_object_list(client, prefix_name)
    return object_name


def _get_object_list(client, prefix_name):
    objects = client.list_objects(BUCKET_NAME, prefix=prefix_name, recursive=True)
    if not objects:
        raise AirflowNotFoundException(
            f"No objects found in bucket '{BUCKET_NAME}' with prefix '{prefix_name}'"
        )
    for obj in objects:
        print(f"Found object: {obj.object_name}")  # デバッグ用
        if obj.object_name.endswith(".csv"):
            return obj.object_name
    raise AirflowNotFoundException(f"No CSV files found in prefix '{prefix_name}'")


def _generate_path(symbol: str) -> str:
    # Pathの確認用デバッグ出力
    print(f"Input symbol: {symbol}")

    prefix_name = f"{symbol}/formatted_prices/"
    print(f"Generated prefix_name: {prefix_name}")  # デバッグ用

    client = _get_minio()
    object_name = _get_object_list(client, prefix_name)
    print(f"Found object_name: {object_name}")  # デバッグ用

    # 最終パスを返す
    final_path = f"s3://{BUCKET_NAME}/{object_name}"
    print(f"Generated S3 path: {final_path}")  # デバッグ用
    return final_path
