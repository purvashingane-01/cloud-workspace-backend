def serialize_file(file_doc):
    return {
        "_id": str(file_doc["_id"]),
        "filename": file_doc.get("filename", ""),
        "originalName": file_doc.get("originalName", ""),
        "filepath": file_doc.get("filepath", ""),
        "size": file_doc.get("size", 0),
        "mimeType": file_doc.get("mimeType", ""),
        "uploadDate": file_doc.get("uploadDate"),
        "userId": str(file_doc.get("userId", "")),
    }
