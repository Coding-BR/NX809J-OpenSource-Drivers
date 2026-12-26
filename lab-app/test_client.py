import io
import sys
import unittest
from unittest.mock import MagicMock, patch
import client


class ClientTests(unittest.TestCase):
    def test_read_forwards_and_cleans_up(self):
        token = "a" * 64
        connection = MagicMock()
        connection.__enter__.return_value = connection
        connection.makefile.return_value.__enter__.return_value = io.BytesIO(
            b'{"ok":true,"value":100}\n'
        )
        with patch.object(sys, "argv", ["client.py", "read", "probe", "gyro", "x"]), \
             patch.object(client.shutil, "which", return_value="adb"), \
             patch.object(client.subprocess, "check_output", side_effect=[token, "12345"]), \
             patch.object(client.socket, "create_connection", return_value=connection) as connect, \
             patch.object(client.subprocess, "run") as cleanup, \
             patch("sys.stdout", new_callable=io.StringIO):
            self.assertEqual(client.main(), 0)
            connect.assert_called_once_with(("127.0.0.1", 12345), timeout=40)
            connection.sendall.assert_called_once_with((token + " read probe gyro x\n").encode())
            self.assertEqual(cleanup.call_args.args[0], ["adb", "forward", "--remove", "tcp:12345"])

    def test_cleanup_on_connection_error(self):
        with patch.object(sys, "argv", ["client.py", "status"]), \
             patch.object(client.shutil, "which", return_value="adb"), \
             patch.object(client.subprocess, "check_output", side_effect=["a" * 64, "12345"]), \
             patch.object(client.socket, "create_connection", side_effect=OSError("offline")), \
             patch.object(client.subprocess, "run") as cleanup:
            with self.assertRaises(OSError):
                client.main()
            cleanup.assert_called_once()


if __name__ == "__main__":
    unittest.main()
