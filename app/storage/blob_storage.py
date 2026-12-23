
import os

from dotenv import load_dotenv
from azure.storage.blob import BlobServiceClient, ContentSettings


load_dotenv()

DEFAULT_CONTAINER_NAME = "datasets"

DEFAULT_AZURITE_CONNECTION_STRING = (
    "DefaultEndpointsProtocol=http;"
    "AccountName=devstoreaccount1;"
    "AccountKey=Eby8vdM02xNOcqFlqUwJPLlmEtlCDXJ1OUzFT50uSRZ6IFsuFq2UVErCz4I6tq/K1SZFPTOtr/KBHBeksoGMGw==;"
    "BlobEndpoint=http://127.0.0.1:10000/devstoreaccount1;"
)


def get_blob_service_client():
    connection_string = (
        os.getenv("AZURE_STORAGE_CONNECTION_STRING", "").strip()
        or DEFAULT_AZURITE_CONNECTION_STRING
    )

    return BlobServiceClient.from_connection_string(
        connection_string
    )


def get_container_client():
    container_name = (
        os.getenv("AZURE_STORAGE_CONTAINER_NAME", "").strip()
        or DEFAULT_CONTAINER_NAME
    )

    service = get_blob_service_client()
    container = service.get_container_client(container_name)

    if not container.exists():
        container.create_container()

    return container


def upload_file(file_name, file_data):
    container = get_container_client()
    blob = container.get_blob_client(file_name)

    blob.upload_blob(
        file_data,
        overwrite=True,
        content_settings=ContentSettings(
            content_type="application/octet-stream"
        ),
    )

    return blob.url


def list_files():
    container = get_container_client()
    return [blob.name for blob in container.list_blobs()]


def download_file(file_name):
    container = get_container_client()
    blob = container.get_blob_client(file_name)

    return blob.download_blob().readall()
