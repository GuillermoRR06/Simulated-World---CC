"""Generate original, editable pixel-art frames with stable canvas and foot anchor.
Only regeneration requires Pillow. The game loads the included PNGs directly.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/creatures/animated'
SIZE = 64
DIRECTIONS = ('south', 'west', 'east', 'north')

# Palette inspired by the project's original green-cloaked scout, blue-gray
# uniform and brown-haired titan. Not a crop or rotation of the original PNG.
PALETTES = {
    'eldian': dict(out='#292820', hair='#4c382b', hairlight='#73513b', skin='#d5a176', light='#f2c49a', shade='#aa785b', body='#7f6848', bodylight='#a78b60', bodydark='#534b38', pants='#c3b7a0', boot='#4b3e32', accent='#68804b', accentdark='#3c5133'),
    'marleyan': dict(out='#282c33', hair='#404854', hairlight='#65717f', skin='#d5a176', light='#f0c296', shade='#a77456', body='#526174', bodylight='#7c8997', bodydark='#3b4657', pants='#59687b', boot='#41404a', accent='#a3a5a0', accentdark='#414b58'),
    'pure_titan': dict(out='#54352c', hair='#53392c', hairlight='#82533a', skin='#c98b64', light='#e7aa7c', shade='#986044', body='#c98b64', bodylight='#e7aa7c', bodydark='#986044', pants='#c98b64', boot='#b17756', accent='#c98b64', accentdark='#986044'),
}


def make_frame(kind, direction, column):
    if direction == 'east':
        return ImageOps.mirror(make_frame(kind, 'west', column))
    p = PALETTES[kind]
    titan = kind == 'pure_titan'
    side = direction == 'west'
    back = direction == 'north'
    # Transparent canvas and feet on y=60. Body parts have independent poses.
    im = Image.new('RGBA', (SIZE, SIZE))
    d = ImageDraw.Draw(im)
    walking = 1 <= column <= 4
    attacking = column >= 5
    stride = (3, 1, -3, -1)[column-1] if walking else 0
    bob = (0, -1, 0, -1)[column-1] if walking else 0
    if attacking:
        bob = (0, 1, 0)[column-5]
    cx = 32 + ((1, -2, 0)[column-5] if attacking and side else 0)
    wide = 12 if titan else 7
    head_w = 9 if titan else 7
    head_top = (6 if titan else 5) + bob
    head_bottom = head_top + (16 if titan else 15)
    shoulder = head_bottom + 2
    hip = (40 if titan else 39) + bob
    leg_w = 5 if titan else 4
    arm_w = 4 if titan else 3
    def poly(points, fill, outline=True):
        d.polygon(points, fill=p.get(fill, fill), outline=p['out'] if outline else None)
    def rect(box, fill, outline=False):
        d.rectangle(box, fill=p.get(fill, fill), outline=p['out'] if outline else None)
    def limb(a, b, width, fill):
        # Draw a jointed limb with dark edge and one lighter side.
        color = p.get(fill, fill)
        d.line((a,b), fill=p['out'], width=width+2)
        d.line((a,b), fill=color, width=width)
        r = width//2
        d.rectangle((b[0]-r,b[1]-r,b[0]+r,b[1]+r),fill=color,outline=p['out'])
    def leg(sign, swing):
        x = cx + sign * (6 if titan else 4)
        endx = x + (swing * 2 if side else sign * (1 if walking else 0))
        endy = 59 - max(0, swing)
        knee = (x + (swing if side else 0), hip + 10)
        limb((x,hip),knee,leg_w*2-1,'pants')
        limb(knee,(endx,endy-4),leg_w*2-2,'pants' if titan else 'boot')
        # Keep at least one foot grounded, and visible toe for side pose.
        if titan:
            rect((endx-leg_w,endy-4,endx+leg_w,endy+1),'boot',True)
            rect((endx-leg_w+1,endy-4,endx+leg_w-1,endy-3),'light')
        else:
            rect((endx-leg_w-(2 if side else 0),endy-4,endx+leg_w,endy+1),'boot',True)
            if kind == 'eldian':
                d.line((x-2,hip+4,x+2,hip+9), fill=p['bodydark'], width=2)
    def arm(sign, swing, front=True):
        ax = cx + sign*(wide+1)
        ay = shoulder + 3
        ex = ax + (-swing*2 if side else sign)
        ey = hip + 1 - abs(swing)
        if attacking and front:
            stage = column-5
            if side:
                ex = cx + (-5,-26,-13)[stage]
                ey = (shoulder-2,shoulder+9,hip)[stage]
            else:
                ex = cx + sign*(wide+(5,12,4)[stage])
                ey = (shoulder-3,shoulder+4,hip)[stage]
        elbow = ((ax+ex)//2, (ay+ey)//2 + 1)
        limb((ax,ay),elbow,2*arm_w-1,'body')
        limb(elbow,(ex,ey),2*arm_w-2,'bodylight' if titan else 'body')
        rect((ex-arm_w+1,ey-1,ex+arm_w-1,ey+3),'skin',True)
    # Far leg and arm first; near limbs appear in front of the torso.
    leg(-1, -stride)
    leg(1, stride)
    if side:
        arm(1,stride,False)
    # Torso: sloping shoulders and a narrower waist.
    poly([(cx-wide-1,shoulder+3),(cx-head_w+2,shoulder),(cx+head_w-2,shoulder),
          (cx+wide+1,shoulder+3),(cx+wide-2,hip-1),(cx+5,hip+2),
          (cx-5,hip+2),(cx-wide+2,hip-1)],'body')
    if titan:
        poly([(cx-wide+2,shoulder+4),(cx-1,shoulder+3),(cx-1,shoulder+10),(cx-wide+3,shoulder+11)],'bodylight',False)
        poly([(cx+1,shoulder+3),(cx+wide-2,shoulder+4),(cx+wide-3,shoulder+11),(cx+1,shoulder+10)],'bodylight',False)
        d.line((cx,shoulder+10,cx,hip),fill=p['bodydark'],width=1)
        d.line((cx-5,hip-5,cx+5,hip-5),fill=p['shade'],width=2)
    elif kind == 'eldian':
        if back:
            poly([(cx-8,shoulder),(cx+8,shoulder),(cx+10,hip-3),(cx,hip+3),(cx-10,hip-3)],'accent')
            d.line((cx,shoulder+3,cx,hip-2),fill=p['accentdark'],width=2)
            # simple two-tone scout insignia
            poly([(cx-3,shoulder+9),(cx+3,shoulder+9),(cx+2,shoulder+14),(cx,shoulder+16),(cx-2,shoulder+14)],'#d9d5bf')
            d.line((cx,shoulder+10,cx,shoulder+14),fill='#6b86a1')
        else:
            poly([(cx-8,shoulder),(cx+8,shoulder),(cx+5,shoulder+7),(cx-2,shoulder+8)],'accent')
            rect((cx-2,shoulder+9,cx+2,hip-1),'pants')
            d.line((cx-6,shoulder+6,cx+4,hip),fill=p['bodydark'],width=2)
            d.line((cx+5,shoulder+6,cx-4,hip),fill=p['bodydark'],width=2)
    else:
        d.line((cx,shoulder+1,cx,hip-1),fill=p['bodydark'],width=2)
        if not back:
            for y in range(shoulder+4,hip-3,4):
                d.point((cx+1,y),fill='#b0b2ab')
            d.line((cx-5,shoulder+4,cx-2,shoulder+6),fill=p['accentdark'],width=2)
            d.line((cx+5,shoulder+4,cx+2,shoulder+6),fill=p['accentdark'],width=2)
    if not titan:
        rect((cx-wide+2,hip-5,cx+wide-2,hip-3),'bodydark')
        if not back:
            rect((cx-2,hip-5,cx+2,hip-3),'#b8a36f',True)
    if not side:
        arm(-1,stride,True)
        arm(1,-stride,not attacking)
    else:
        arm(-1,-stride,True)
    # Head and hairstyle/helmet, consistent visual identity in four facings.
    rect((cx-2,head_bottom-1,cx+2,shoulder+2),'shade',True)
    poly([(cx-head_w+1,head_top+2),(cx-3,head_top),(cx+4,head_top),
          (cx+head_w,head_top+4),(cx+head_w,head_bottom-5),
          (cx+3,head_bottom),(cx-3,head_bottom),(cx-head_w,head_bottom-5)],
         'hair' if back else 'skin')
    if not back:
        rect((cx-head_w+2,head_top+7,cx-head_w+3,head_bottom-5),'light')
    if kind == 'marleyan':
        poly([(cx-head_w-1,head_top+7),(cx-head_w,head_top+2),(cx-3,head_top),
              (cx+4,head_top),(cx+head_w,head_top+3),(cx+head_w+1,head_top+7)],'hair')
        rect((cx-head_w,head_top+2,cx-2,head_top+3),'hairlight')
        rect((cx-head_w-2,head_top+7,cx+head_w+1,head_top+8),'bodydark')
    else:
        poly([(cx-head_w-1,head_top+8),(cx-head_w,head_top+3),(cx-4,head_top+1),
              (cx,head_top),(cx+4,head_top+1),(cx+head_w,head_top+4),
              (cx+head_w+1,head_top+8),(cx+4,head_top+5),(cx+1,head_top+8),
              (cx-3,head_top+5),(cx-5,head_top+8)],'hair')
        d.line((cx-4,head_top+3,cx,head_top+2,cx+4,head_top+4),fill=p['hairlight'],width=1)
    if not back:
        if side:
            rect((cx+2,head_top+8,cx+head_w-1,head_bottom-5),'hair' if kind != 'marleyan' else 'bodydark')
            rect((cx-head_w+1,head_top+10,cx-head_w+2,head_top+11),'out')
            d.line((cx-head_w-1,head_top+12,cx-head_w+1,head_top+12),fill=p['light'],width=2)
        else:
            for x in (cx-4,cx+3):
                rect((x,head_top+10,x+1,head_top+11),'out')
        if titan:
            if side:
                rect((cx-head_w+1,head_bottom-5,cx-2,head_bottom-3),'out')
                d.line((cx-head_w+2,head_bottom-4,cx-3,head_bottom-4),fill='#e6d3b5')
            else:
                rect((cx-4,head_bottom-5,cx+4,head_bottom-3),'out')
                d.line((cx-3,head_bottom-4,cx+3,head_bottom-4),fill='#e6d3b5')
        else:
            d.point((cx if not side else cx-head_w+2,head_bottom-3),fill=p['shade'])
    return im


def generate():
    OUT.mkdir(parents=True, exist_ok=True)
    for kind in PALETTES:
        sheet = Image.new('RGBA', (8*SIZE,4*SIZE))
        for row, direction in enumerate(DIRECTIONS):
            for column in range(8):
                sheet.paste(make_frame(kind,direction,column),(column*SIZE,row*SIZE))
        sheet.save(OUT / f'{kind}.png')

if __name__ == '__main__':
    generate()
