from app.storage.blob_storage import (
    upload_file,
    list_files,
    download_file,
)


def test_blob_upload_download_and_list():
    file_name = "test_automated_upload.txt"
    file_content = b"Automated Blob Storage Test"

    upload_file(file_name, file_content)

    files = list_files()
    assert file_name in files

    downloaded_data = download_file(file_name)
    assert downloaded_data == file_content