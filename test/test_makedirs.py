"""makedirs with a mocked Dropbox client."""
import unittest
from unittest.mock import MagicMock

import dropbox

from dropboxdrivefs import DropboxDriveFileSystem


class TestMakedirs(unittest.TestCase):

    def setUp(self):
        self.client = MagicMock()
        self.fs = DropboxDriveFileSystem(client=self.client, skip_instance_cache=True)

    def test_creates_missing_folder(self):
        self.client.files_get_metadata.side_effect = FileNotFoundError
        self.fs.makedirs("/a/b/")
        self.client.files_create_folder_v2.assert_called_once_with("/a/b")

    def test_existing_folder(self):
        self.client.files_get_metadata.return_value = dropbox.files.FolderMetadata(
            name="a", path_display="/a"
        )
        self.fs.makedirs("/a", exist_ok=True)
        with self.assertRaises(FileExistsError):
            self.fs.makedirs("/a")
        self.client.files_create_folder_v2.assert_not_called()

    def test_existing_file(self):
        self.client.files_get_metadata.return_value = dropbox.files.FileMetadata(
            name="a", path_display="/a", size=1
        )
        with self.assertRaises(FileExistsError):
            self.fs.makedirs("/a", exist_ok=True)

    def test_root(self):
        self.fs.makedirs("", exist_ok=True)
        self.client.files_create_folder_v2.assert_not_called()
