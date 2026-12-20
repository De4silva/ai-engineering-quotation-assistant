"""Bounded Google Drive PDF adapter. Credentials stay in server environment."""
import hashlib
import json
import os
import re
import httpx


class DriveError(RuntimeError):
    pass


class DriveConfigurationError(DriveError):
    pass


REQUIRED = ("GOOGLE_DRIVE_CLIENT_ID", "GOOGLE_DRIVE_CLIENT_SECRET", "GOOGLE_DRIVE_REFRESH_TOKEN")
ID = re.compile(r"^[A-Za-z0-9_-]{10,200}$")
FIELDS = "id,name,mimeType,appProperties,md5Checksum,size,trashed"


def configured():
    return all(os.getenv(key) for key in REQUIRED)


class DriveClient:
    def __init__(self, client_id, client_secret, refresh_token, folder_id="", transport=None):
        if not all((client_id, client_secret, refresh_token)):
            raise DriveConfigurationError("Google Drive authorization is not configured")
        if folder_id and not ID.fullmatch(folder_id):
            raise DriveConfigurationError("Google Drive folder configuration is invalid")
        self.credentials = dict(client_id=client_id, client_secret=client_secret,
            refresh_token=refresh_token, grant_type="refresh_token")
        self.folder_id, self.transport, self.access_token = folder_id, transport, None

    @classmethod
    def from_environment(cls):
        return cls(*(os.getenv(key, "") for key in REQUIRED), os.getenv("GOOGLE_DRIVE_FOLDER_ID", ""))

    def _call(self, method, url, *, authenticated=True, **kwargs):
        if authenticated and self.access_token is None:
            response = self._call("POST", "https://oauth2.googleapis.com/token", authenticated=False,
                                  data=self.credentials)
            try:
                token = response.json()["access_token"]
                if not isinstance(token, str) or not token or len(token) > 16000:
                    raise ValueError()
                self.access_token = token
            except (KeyError, TypeError, ValueError):
                raise DriveError("Google authorization returned an invalid response") from None
        headers = kwargs.pop("headers", {})
        if authenticated:
            headers["Authorization"] = "Bearer " + self.access_token
        try:
            with httpx.Client(transport=self.transport, timeout=15, follow_redirects=False) as client:
                response = client.request(method, url, headers=headers, **kwargs)
        except httpx.HTTPError:
            raise DriveError("Google Drive is unavailable; retry the same quotation revision") from None
        if response.status_code in (401, 403) or (not authenticated and response.status_code == 400):
            raise DriveError("Google Drive authorization needs administrator attention")
        if response.status_code not in (200, 201, 404, 409):
            raise DriveError("Google Drive request failed; retry later or check authorization")
        return response

    def generate_id(self):
        response = self._call("GET", "https://www.googleapis.com/drive/v3/files/generateIds",
                              params={"count": 1, "space": "drive", "type": "files"})
        try:
            value = response.json()["ids"][0]
            if not isinstance(value, str) or not ID.fullmatch(value):
                raise ValueError()
            return value
        except (KeyError, IndexError, TypeError, ValueError):
            raise DriveError("Google Drive returned an invalid file identifier") from None

    def _verify(self, response, file_id, payload, properties):
        try:
            data = response.json()
            expected_md5 = hashlib.md5(payload, usedforsecurity=False).hexdigest()
            if (data["id"] != file_id or data["mimeType"] != "application/pdf" or data.get("trashed")
                    or data.get("appProperties") != properties or int(data["size"]) != len(payload)
                    or data.get("md5Checksum") != expected_md5):
                raise ValueError()
        except (KeyError, TypeError, ValueError):
            raise DriveError("Existing Drive artifact does not match the reserved PDF; no overwrite performed") from None
        # Construct the standard link from the validated ID; never trust provider URLs.
        return {"file_id": file_id, "url": "https://drive.google.com/file/d/" + file_id + "/view"}

    def upload_pdf(self, file_id, filename, payload, properties):
        if not ID.fullmatch(file_id) or not payload.startswith(b"%PDF-") or len(payload) > 5_000_000:
            raise DriveError("Invalid reserved PDF artifact")
        url = "https://www.googleapis.com/drive/v3/files/" + file_id
        params = {"fields": FIELDS, "supportsAllDrives": "true"}
        existing = self._call("GET", url, params=params)
        if existing.status_code == 200:
            return self._verify(existing, file_id, payload, properties)
        if existing.status_code != 404:
            raise DriveError("Google Drive artifact could not be checked")
        metadata = {"id": file_id, "name": filename, "mimeType": "application/pdf", "appProperties": properties}
        if self.folder_id:
            metadata["parents"] = [self.folder_id]
        # multipart/related is required by Drive, rather than multipart/form-data.
        boundary = "quotation_" + hashlib.sha256(payload).hexdigest()
        body = ("--" + boundary + "\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n"
                + json.dumps(metadata) + "\r\n--" + boundary + "\r\nContent-Type: application/pdf\r\n\r\n").encode()
        body += payload + ("\r\n--" + boundary + "--\r\n").encode()
        created = self._call("POST", "https://www.googleapis.com/upload/drive/v3/files",
            params={**params, "uploadType": "multipart"}, content=body,
            headers={"Content-Type": "multipart/related; boundary=" + boundary})
        if created.status_code == 409:
            created = self._call("GET", url, params=params)
        if created.status_code not in (200, 201):
            raise DriveError("Google Drive upload was not confirmed; retry the same revision")
        return self._verify(created, file_id, payload, properties)
