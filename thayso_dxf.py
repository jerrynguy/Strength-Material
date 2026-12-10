import sys, ezdxf
src, dst = sys.argv[1], sys.argv[2]
d = ezdxf.readfile(src)
T = {  # handle: (old, new)
 'A4':   ('64.88 Tons', '76.0 Tons'),
 'A7':   ('11.0m x 2.386 x 2.5634m', '11.018m x 2.507 x 2.972m'),
 '3333': ('Working radius: 7.0m/78.0T', 'Working radius: 6.0m/89.0T'),
 '3369': ('68', '64'),
 '336F': ('17.7', '6.0'), '3370': ('17.7', '6.0'),
 '3373': ('78.0', '89.0'), '3374': ('78.0', '89.0'),
 '3377': ('67.0', '78.76'),
 '337A': ('89.89', '88.49'), '337B': ('85.89', '88.49'),
}
for h, (old, new) in T.items():
    e = d.entitydb[h]; assert e.dxf.text == old, (h, e.dxf.text); e.dxf.text = new
m = d.entitydb['150E']
old = 'XCMG QAY200\\PMain boom: 17.7m\\PCounterweight: 64T\\PWorking radius: 7.0m\\PCapacity: 78.0T'
assert m.text == old
m.text = old.replace('7.0m', '6.0m').replace('78.0T', '89.0T')
dim = d.entitydb['152E']; assert dim.dxf.text == '<>'
dim.dxf.text = '6000'          # override text only, geometry untouched
d.saveas(dst)
print('done')
d = ezdxf.readfile(dst)
b = d.blocks[d.entitydb['152E'].dxf.geometry]
mt = [e for e in b if e.dxftype() == 'MTEXT']; assert len(mt) == 1 and mt[0].text == '7000'
mt[0].text = '6000'
d.saveas(dst); print('dim block text updated')
