import pathlib
import tempfile
import unittest

from emuble_windows_bridge.netsim import DEFAULT_TRANSPORT, resolve_netsim_transport


class ResolveNetsimTransportTests(unittest.TestCase):
    def test_explicit_transport_wins(self):
        self.assertEqual(
            "android-netsim:127.0.0.1:12345",
            resolve_netsim_transport("android-netsim:127.0.0.1:12345", search_dirs=[]),
        )

    def test_reads_grpc_port_from_netsim_ini(self):
        with tempfile.TemporaryDirectory() as tmp:
            (pathlib.Path(tmp) / "netsim.ini").write_text(
                "[grpc]\ngrpc.port=49876\n", encoding="utf-8"
            )
            self.assertEqual(
                "android-netsim:127.0.0.1:49876",
                resolve_netsim_transport(search_dirs=[tmp], environ={}),
            )

    def test_ignores_invalid_port_and_continues_searching(self):
        with tempfile.TemporaryDirectory() as bad, tempfile.TemporaryDirectory() as good:
            (pathlib.Path(bad) / "netsim.ini").write_text("grpc.port=not-a-port\n", encoding="utf-8")
            (pathlib.Path(good) / "netsim.ini").write_text("grpc.port=50001\n", encoding="utf-8")
            self.assertEqual(
                "android-netsim:127.0.0.1:50001",
                resolve_netsim_transport(search_dirs=[bad, good], environ={}),
            )

    def test_falls_back_when_no_ini_exists(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(DEFAULT_TRANSPORT, resolve_netsim_transport(search_dirs=[tmp], environ={}))


if __name__ == "__main__":
    unittest.main()
