"""Regression checks for publication redaction and media preservation."""
import io, json, unittest
from pathlib import Path
from PIL import Image, PngImagePlugin
from export_final_seven import Privacy

class PublicationPrivacyTests(unittest.TestCase):
    def setUp(self):self.p=Privacy(Path(__file__).resolve().parents[1])
    def test_matrix_operator_is_preserved(self):
        code=b"virtual=objects['Guide'].matrix_world@Matrix.LocRotScale(point,rotation,scale)\npoint=matrix_world@vertex.co\n"
        self.assertEqual(self.p.clean(code,'build.py'),code)
    def test_nested_json_home_is_redacted(self):
        home='C:'+chr(92)+'Users'+chr(92)+'example-user'+chr(92)+'project'
        data=json.dumps({'command':['tool',home]}).encode()
        clean=self.p.clean(data,'receipt.json')
        self.assertNotIn('example-user',clean.decode());json.loads(clean)
    def test_native_string_sizes_preserved(self):
        data=b'BLENDER-v503'+('C:'+'/Users/'+'example-user/file.blend').encode()+b'\x00UNCHANGED_DATA'
        clean=self.p.clean(data,'scene.blend')
        self.assertEqual(len(clean),len(data));self.assertTrue(clean.endswith(b'\x00UNCHANGED_DATA'))
    def test_png_pixels_unchanged(self):
        image=Image.new('RGB',(7,9),(40,80,120));meta=PngImagePlugin.PngInfo()
        meta.add_text('File','C:'+'/Users/'+'example-user/scene.blend');buf=io.BytesIO();image.save(buf,format='PNG',pnginfo=meta)
        clean=self.p.clean(buf.getvalue(),'frame.png')
        self.assertEqual(Image.open(io.BytesIO(clean)).tobytes(),image.tobytes());self.assertNotIn(b'example-user',clean)
    def test_literal_key_rejected(self):
        with self.assertRaises(AssertionError):self.p.audit(json.dumps({'xi-api-key':'0'*32}).encode(),'credential.json')
    def test_film_slug_is_not_a_key(self):
        self.p.audit(b'the-last-desk-lamp-final-source-and-evidence.zip','README.md')

if __name__=='__main__':unittest.main()
