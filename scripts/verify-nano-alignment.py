"""Compare shared physical positions/behaviors, then optionally check compiled DTS."""
from pathlib import Path
import argparse,re,sys,pickle,struct
p=argparse.ArgumentParser();p.add_argument('--nano-keymap',type=Path,required=True)
p.add_argument('--workspace',type=Path);p.add_argument('--build-dir',type=Path)
a=p.parse_args();repo=Path(__file__).resolve().parents[1]
totem=(repo/'config/totem.keymap').read_text(encoding='utf-8')
nano=a.nano_keymap.read_text(encoding='utf-8')
keep=list(range(20))+list(range(21,31))+list(range(32,37));index={v:i for i,v in enumerate(keep)}
def block(s,name):
 m=re.search(r'\b'+re.escape(name)+r'\s*\{',s);assert m,name
 start=m.end();end=start;depth=1
 while depth:
  depth+=(s[end]=='{')-(s[end]=='}');end+=1
 return s[start:end-1]
def children(s):return [(m[1],block(s,m[1])) for m in re.finditer(r'^\s{8}(\w+)\s*\{',s,re.M)]
aliases={'LEFT_SHIFT':'LSHIFT','LSHFT':'LSHIFT','LEFT_ARROW':'LEFT','RIGHT_ARROW':'RIGHT','UP_ARROW':'UP','DOWN_ARROW':'DOWN','PAGE_DOWN':'PG_DN','PG_DOWN':'PG_DN'}
def norm(s):return re.sub(r'\b[A-Z][A-Z_0-9]*\b',lambda m:aliases.get(m[0],m[0]),' '.join(s.split()))
def binds(s):return [norm(x) for x in re.findall(r'&[^&<>]+',re.search(r'bindings\s*=\s*([^;]+);',s,re.S)[1])]
tl=children(block(totem,'keymap'));nl=children(block(nano,'keymap'))[:4];assert len(tl)==4
extra=[['&kp LEFT_SHIFT','&kp LSHFT','&mo_NumNav_dt_to_NavNum'],['&trans']*3,['&trans','&kp LSHIFT','&t_dot_dt_to0'],['&bt_in_out','&trans','&trans']]
for layer_id,((tn,tb),(nn,nb)) in enumerate(zip(tl,nl)):
 tk=binds(tb);nk=binds(nb);assert len(tk)==38 and len(nk)==35
 for ni,ti in enumerate(keep):
  if layer_id==3 and ni in [16,17,18,19]:assert tk[ti]=='&trans'
  else:assert tk[ti]==nk[ni],(layer_id,ni,tk[ti],nk[ni])
 assert [tk[i] for i in [20,31,37]]==[norm(s) for s in extra[layer_id]]
print('PASS: 136 shared bindings, four timer exceptions and all 12 extra-key bindings')
def combos(s,is_totem):
 result=set();occupied=set()
 for name,b in children(block(s,'combos')):
  layers=[int(v) for v in re.search(r'layers\s*=\s*<([^>]+)>',b)[1].split()];layers=[v for v in layers if v<4]
  if not layers or re.search(r'&to\s+[4-7]\b',b):continue
  positions=[int(v) for v in re.search(r'key-positions\s*=\s*<([^>]+)>',b)[1].split()]
  if is_totem:positions=[index[v] for v in positions]
  positions=tuple(sorted(positions))
  for layer in layers:
   assert (layer,positions) not in occupied,(name,layer,positions)
   occupied.add((layer,positions))
  result.add((positions,tuple(sorted(layers)),tuple(binds(b))))
 return result
assert combos(totem,True)==combos(nano,False)
assert len(combos(totem,True))==47
print('PASS: 47 shared keyboard combos match semantically, no duplicate triggers')
# All reachable shared behaviors keep the same settings after position conversion.
for name in ['homerow_left','homerow_right','hold_tap','space_shift','mo_dtap_to_NavNum','alt_v_1','alt_w_2','alt_e_3','alt_r_4','alt_t_5','ctrl_guard_alt_v','ctrl_guard_alt_w','ctrl_guard_alt_e','ctrl_g_h']:
 tb=block(totem,name);nb=block(nano,name)
 tb=re.sub(r'(hold-trigger-key-positions\s*=\s*<)([^>]+)(>)',lambda m:m[1]+' '.join(str(index[int(v)]) for v in m[2].split() if int(v) in index)+m[3],tb)
 def clean(s):
  s=re.sub(r'label\s*=\s*"[^"]*";','',s)
  return norm(s).replace('< ','<').replace(' >','>')
 assert clean(tb)==clean(nb),name
for name in ['lt','mt','caps_word']:assert norm(block(totem,name))==norm(block(nano,name))
print('PASS: shared HRM timing/hand triggers, layer taps, tap dance and modifier morphs')
if a.build_dir:
 assert a.workspace
 sys.path.insert(0,str(a.workspace/'zephyr/scripts/dts/python-devicetree/src'))
 z=a.build_dir/'zephyr';e=pickle.load((z/'edt.pickle').open('rb'))
 cfg=dict(l.split('=',1) for l in (z/'.config').read_text().splitlines() if l.startswith('CONFIG_') and '=' in l)
 assert cfg['CONFIG_BOARD_SEEEDUINO_XIAO_BLE']=='y'
 assert cfg['CONFIG_ZMK_SPLIT_ROLE_CENTRAL']=='y' and cfg['CONFIG_ZMK_STUDIO']=='y'
 ls=[n for n in e.get_node('/keymap').children.values() if 'bindings' in n.props]
 assert len(ls)==4 and all(len(l.props['bindings'].val)==38 for l in ls)
 assert len(e.get_node('/combos').children)==47
 for name,pos,layers in [('dtap_to_l2',[11,13],[0]),('dtap_to_l0',[11,13],[2]),('R_c',[11,24],[0]),('question_mark',[18,28],[0]),('exclamation_mark',[17,27],[0])]:
  c=e.get_node('/combos/'+name);assert c.props['key-positions'].val==pos and c.props['layers'].val==layers
 assert all(ls[3].props['bindings'].val[i].controller.name=='transparent' for i in [16,17,18,19])
 data=(z/'zmk.uf2').read_bytes();assert data and len(data)%512==0
 for off in range(0,len(data),512):
  h=struct.unpack_from('<8I',data,off)
  assert h[:2]==(0x0a324655,0x9e5d5157) and h[7]==0xada52840
  assert 0x27000<=h[3]<0xed000 and h[5]==off//512 and h[6]==len(data)//512
  assert struct.unpack_from('<I',data,off+508)[0]==0x0ab16f30
 print('PASS: compiled XIAO BLE central/Studio, 4x38 keymap, combos, timer exceptions and UF2')
print('LIMIT: no hardware validation; this does not change board/radio/power configuration')
