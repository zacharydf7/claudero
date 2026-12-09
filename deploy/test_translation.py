"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import unittest

from translation import SYSTEM_NAMES, client_files, korean_name, layer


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

    def test_layer_should_leave_out_unused_and_removed_files_when_given_them(self):
        layered = layer({
            "Renewal/DATA.ini": b"",
            "Renewal/cps.dll": b"",
            "Renewal/data/clientinfo.xml": b"",
            "Renewal/data/luafiles514/lua files/hateffectinfo/hateffectinfo.lub": b"",
            "Renewal/data/luafiles514/lua files/selectpackage/selectpackageitem.lub": b"",
            "Compatibility/2015-05-13/data/old.txt": b"",
            "Compatibility/2020-01-22/data/unused.txt": b"",
            "Renewal/data/kept.txt": b"kept",
        })

        self.assertEqual(layered, {"data/kept.txt": b"kept"})


class KoreanNameTests(unittest.TestCase):
    def test_korean_name_should_restore_hangul_when_given_euc_kr_read_as_windows_1252(self):
        self.assertEqual(korean_name("À¯ÀúÀÎÅÍÆäÀÌ½º"), "유저인터페이스")

    def test_korean_name_should_keep_the_name_when_given_ascii_or_hangul(self):
        self.assertEqual(korean_name("basic_interface"), "basic_interface")
        self.assertEqual(korean_name("유저인터페이스"), "유저인터페이스")


class ClientFilesTests(unittest.TestCase):
    def test_client_files_should_pack_data_and_copy_lua_files_to_system_names_when_given_layered_files(self):
        layered = {source: source.encode() for source in SYSTEM_NAMES}
        layered["data/texture/À¯ÀúÀÎÅÍÆäÀÌ½º/a.bmp"] = b"bmp"
        layered["tipoftheday.txt"] = b"tip"

        loose, packed = client_files(layered)

        self.assertEqual(packed, {"data\\texture\\유저인터페이스\\a.bmp": b"bmp"})
        self.assertEqual(loose["System/mapInfo_true.lub"], b"SystemEN/mapInfo.lub")
        self.assertEqual(loose["SystemEN/mapInfo.lub"], b"SystemEN/mapInfo.lub")
        self.assertEqual(loose["tipOfTheDay.txt"], b"tip")


if __name__ == "__main__":
    unittest.main()
