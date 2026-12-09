"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import unittest

from translation import SYSTEM_NAMES, add_system_copies, client_files, layer


class LayerTests(unittest.TestCase):
    def test_layer_should_apply_pre_renewal_and_dated_folders_over_renewal_when_given_overlapping_files(self):
        layered = layer({
            "Renewal/data/a.txt": b"renewal",
            "Renewal/data/b.txt": b"renewal",
            "Renewal/data/c.txt": b"renewal",
            "Pre-Renewal/data/b.txt": b"pre-renewal",
            "Compatibility/2017-06-14/data/c.txt": b"2017",
            "Compatibility/2025-09-02/data/C.TXT": b"2025",
        })

        self.assertEqual(layered, {"data/a.txt": b"renewal", "data/b.txt": b"pre-renewal", "data/c.txt": b"2025"})

    def test_layer_should_use_only_the_mode_subfolder_when_a_dated_folder_has_one(self):
        layered = layer({
            "Compatibility/2017-12-13/Pre-Renewal/data/a.txt": b"pre-renewal",
            "Compatibility/2017-12-13/Renewal/data/a.txt": b"renewal",
            "Compatibility/2017-12-13/data/b.txt": b"shared",
        })

        self.assertEqual(layered, {"data/a.txt": b"pre-renewal"})

    def test_layer_should_skip_renewal_files_when_a_dated_folder_has_no_mode_subfolder(self):
        layered = layer({
            "Compatibility/2025-12-17/Renewal/data/a.txt": b"renewal",
            "Compatibility/2025-12-17/data/b.txt": b"shared",
        })

        self.assertEqual(layered, {"data/b.txt": b"shared"})

    def test_layer_should_leave_out_unused_files_when_given_them(self):
        layered = layer({
            "Renewal/DATA.ini": b"",
            "Renewal/cps.dll": b"",
            "Compatibility/2015-05-13/data/old.txt": b"",
            "Compatibility/2020-01-22/data/unused.txt": b"",
            "Renewal/data/kept.txt": b"kept",
        })

        self.assertEqual(layered, {"data/kept.txt": b"kept"})


class ClientFilesTests(unittest.TestCase):
    def test_client_files_should_drop_data_and_rename_loose_files_when_given_layered_files(self):
        loose = client_files({"data/msgstringtable.txt": b"msg", "tipoftheday.txt": b"tip", "SystemEN/a.lub": b"a"})

        self.assertEqual(loose, {"tipOfTheDay.txt": b"tip", "SystemEN/a.lub": b"a"})

    def test_add_system_copies_should_copy_each_systemen_file_to_its_system_name_when_called(self):
        loose = {source: source.encode() for source in SYSTEM_NAMES}

        add_system_copies(loose)

        self.assertEqual(loose["System/mapInfo_true.lub"], b"SystemEN/mapInfo.lub")
        self.assertEqual(loose["SystemEN/mapInfo.lub"], b"SystemEN/mapInfo.lub")


if __name__ == "__main__":
    unittest.main()
