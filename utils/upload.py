import os
from datetime import datetime, timezone
from uuid import uuid4

from werkzeug.utils import secure_filename


def save_uploaded_file(file_storage, upload_folder):
    """Save a file locally and return metadata.

    This is intentionally isolated so Azure Blob Storage can replace this
    function later without changing the route code.
    """

    original_name = secure_filename(file_storage.filename)
    extension = os.path.splitext(original_name)[1]
    stored_name = f"{uuid4().hex}{extension}"
    os.makedirs(upload_folder, exist_ok=True)

    filepath = os.path.join(upload_folder, stored_name)
    file_storage.save(filepath)

    return {
        "filename": stored_name,
        "originalName": original_name,
        "filepath": filepath,
        "size": os.path.getsize(filepath),
        "mimeType": file_storage.mimetype,
        "uploadDate": datetime.now(timezone.utc).isoformat(),
    }


def delete_uploaded_file(filepath):
    """Delete a locally stored file if it exists."""

    if filepath and os.path.exists(filepath):
        os.remove(filepath)
