"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import unittest

import os
import tempfile
from pathlib import Path
from unittest import mock

import testclient
from grf import ClientGrf


class TestClientTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.live, self.test = Path(folder.name) / "live", Path(folder.name) / "test"
        (self.live / "data").mkdir(parents=True)
        (self.live / "savedata").mkdir()
        (self.live / "savedata" / "OptionInfo.lua").write_text("live options")
        (self.live / "patch.grf").write_bytes(b"patch")
        (self.live / "DATA.INI").write_bytes(b"[Data]\r\n0=patch.grf\r\n1=data.grf\r\n")

    def test_server_list_should_point_at_the_test_login_when_called(self):
        text = testclient.server_list(1).decode("euc-kr")

        self.assertIn("<address>127.0.0.1</address>", text)
        self.assertIn("<port>6901</port>", text)
        self.assertNotIn("{", text)

    def test_server_list_should_point_at_the_slots_own_login_when_given_a_second_slot(self):
        text = testclient.server_list(2).decode("euc-kr")

        self.assertIn("<port>6911</port>", text)
        self.assertIn("Test server 2", text)

    def test_server_list_should_raise_when_given_a_template_without_the_port(self):
        (self.live / "deploy" / "client").mkdir(parents=True)
        (self.live / "deploy" / "client" / "clientinfo.xml").write_text("{SERVER_NAME} {PUBLIC_IP} {PORTAL_HOST}")

        with mock.patch.object(testclient, "REPO", self.live), self.assertRaises(ValueError):
            testclient.server_list(1)

    def test_write_client_files_should_put_the_test_archive_first_when_given_live_archives(self):
        self.test.mkdir()

        testclient.write_client_files(self.live, self.test, 1)

        self.assertEqual((self.test / "DATA.INI").read_bytes(),
                         b"[Data]\r\n0=testserver.grf\r\n1=patch.grf\r\n2=data.grf\r\n")
        self.assertIn(b"<port>6901</port>", ClientGrf(self.test / "testserver.grf").read("data\\clientinfo.xml"))

    def test_write_client_files_should_put_the_test_folders_sprites_first_when_given_a_sprites_archive(self):
        self.test.mkdir()
        (self.test / "sprites.grf").write_bytes(b"sprites")

        testclient.write_client_files(self.live, self.test, 1)

        self.assertEqual((self.test / "DATA.INI").read_bytes(),
                         b"[Data]\r\n0=sprites.grf\r\n1=testserver.grf\r\n2=patch.grf\r\n3=data.grf\r\n")

    def test_mirror_should_keep_the_test_folders_sprites_when_given_a_live_folder_without_them(self):
        self.test.mkdir()
        (self.test / "sprites.grf").write_bytes(b"sprites")

        testclient.mirror(self.live, self.test)

        self.assertEqual((self.test / "sprites.grf").read_bytes(), b"sprites")

    def test_mirror_should_link_files_and_copy_settings_when_given_a_new_folder(self):
        testclient.mirror(self.live, self.test)

        self.assertTrue(os.path.samefile(self.live / "patch.grf", self.test / "patch.grf"))
        self.assertTrue((self.test / "data").is_junction())
        self.assertFalse((self.test / "savedata").is_junction())
        self.assertEqual((self.test / "savedata" / "OptionInfo.lua").read_text(), "live options")
        (self.test / "savedata" / "OptionInfo.lua").write_text("test options")
        self.assertEqual((self.live / "savedata" / "OptionInfo.lua").read_text(), "live options")

    def test_mirror_should_relink_and_drop_files_when_given_a_patched_live_folder(self):
        (self.live / "old.dll").write_bytes(b"old")
        testclient.mirror(self.live, self.test)
        (self.test / "DATA.INI").write_bytes(b"test list")
        (self.live / "old.dll").unlink()
        replaced = self.live / "patch.grf.partial"
        replaced.write_bytes(b"new patch")
        replaced.replace(self.live / "patch.grf")

        testclient.mirror(self.live, self.test)

        self.assertFalse((self.test / "old.dll").exists())
        self.assertEqual((self.test / "patch.grf").read_bytes(), b"new patch")
        self.assertEqual((self.test / "DATA.INI").read_bytes(), b"test list")

    def test_start_test_server_should_not_wait_when_given_a_map_server_that_was_ready_before_a_restart(self):
        def docker(args, **_):
            output = {"ps": "claudero-test-db running\nclaudero-test-login exited\nclaudero-test-char running\n"
                            "claudero-test-map running\n",
                      "inspect": "2026-12-18T20:00:00Z\n", "logs": "Server is 'ready' and listening\n"}
            return mock.Mock(returncode=0, stdout=output.get(args[1], ""))

        with mock.patch.object(testclient.subprocess, "run", side_effect=docker) as run, \
                mock.patch.object(testclient, "message") as message:
            testclient.start_test_server(1)

        self.assertIn(["docker", "start", "claudero-test-login"], [call.args[0] for call in run.call_args_list])
        self.assertIn(("docker", "logs", "--since", "2026-12-18T20:00:00Z", "claudero-test-map"),
                      [call.args[0] for call in run.call_args_list])
        message.assert_not_called()

    def test_start_test_server_should_start_the_slots_own_containers_when_given_a_second_slot(self):
        def docker(args, **_):
            output = {"ps": "claudero-test-map running\nclaudero-test2-db running\nclaudero-test2-login running\n"
                            "claudero-test2-char running\nclaudero-test2-map exited\n",
                      "inspect": "2026-12-25T20:00:00Z\n", "logs": "Server is 'ready' and listening\n"}
            return mock.Mock(returncode=0, stdout=output.get(args[1], ""))

        with mock.patch.object(testclient.subprocess, "run", side_effect=docker) as run, \
                mock.patch.object(testclient, "message"):
            testclient.start_test_server(2)

        calls = [call.args[0] for call in run.call_args_list]
        self.assertIn(["docker", "start", "claudero-test2-map"], calls)
        self.assertIn(("docker", "logs", "--since", "2026-12-25T20:00:00Z", "claudero-test2-map"), calls)
