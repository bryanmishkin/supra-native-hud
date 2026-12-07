import unittest
from packing import primary_assignments, secondary_assignments, replace_main_initialization

class NativePacking(unittest.TestCase):
    def test_native_text_register_contract(self):
        symbols = [dict(name='color',type=5,cls=6,base=0),
                   dict(name='uv',type=3,cls=6,base=4),
                   dict(name='fade',type=2,cls=6,base=8),
                   dict(name='tex',type=24,cls=3,base=0)]
        rows = [(0,0,0,0xffff0003,1,0,2),(1,0,1,0,1,0,2),
                (0,0,2,0xffff0001,0,0,1)]
        lines = primary_assignments(symbols,rows)
        self.assertEqual(lines,[
            '    pa[0].x = uintBitsToFloat(packHalf2x16(vec2(color.x, color.y)));',
            '    pa[0].y = uintBitsToFloat(packHalf2x16(vec2(color.z, color.w)));',
            '    pa[0].z = uintBitsToFloat(packHalf2x16(vec2(texture(tex, uv).x, texture(tex, uv).y)));',
            '    pa[0].w = uintBitsToFloat(packHalf2x16(vec2(texture(tex, uv).z, texture(tex, uv).w)));',
            '    pa[1].x = fade;'])
        with self.assertRaises(ValueError):primary_assignments(symbols,[(0,0,0,0,1,0,3)])
        with self.assertRaises(ValueError):primary_assignments(symbols,[(0,0,8,0,1,0,2)])
        with self.assertRaises(ValueError):primary_assignments(symbols,[(0,0,0,0,2,0,2)])

    def test_opacity_high_half_is_not_dropped(self):
        self.assertEqual(secondary_assignments({2:'0.0',3:'opacity'},
            [(2,0,9,0,1),(3,0,0x100009,0,1)]),
            ['    sa[2].y = uintBitsToFloat(packHalf2x16(vec2(0.0, opacity)));'])
        with self.assertRaises(ValueError):secondary_assignments({1:'a'},[(1,0,0x80009,0,1)])
        with self.assertRaises(ValueError):secondary_assignments({1:'a'},[(1,0,9,0,1)]*2)
        with self.assertRaises(ValueError):secondary_assignments({},[(1,0,9,0,1)])

    def test_shader_body_and_output_retained(self):
        body='void primary_program() { native_body(); }\n'
        tail='    primary_program();\n    output();\n}\n'
        original=body+'void main()\n{\n    wrong_setup();\n'+tail
        out=replace_main_initialization(original,['    correct_setup();'])
        self.assertTrue(out.startswith(body));self.assertTrue(out.endswith(tail))
        self.assertNotIn('wrong_setup',out)
        with self.assertRaises(ValueError):replace_main_initialization(body,[])

if __name__ == '__main__':unittest.main()
