from PIL import Image, ImageFilter, ImageChops
import glob, os
S=600
def trim(im, shave=0, tol=28):
    im=im.convert('RGB')
    w,h=im.size
    if shave: im=im.crop((shave,shave,w-shave,h-shave))
    bg=Image.new('RGB',im.size,im.getpixel((2,2)))
    d=ImageChops.difference(im,bg).convert('L').point(lambda v:255 if v>tol else 0)
    b=d.getbbox()
    return im.crop(b) if b else im
cfg={ # name: (shave, trim?, pad fraction)
 '01-alma':(0,True,.10),'02-mattos':(0,True,.12),'03-cicera':(20,True,.12),'04-daniel':(0,False,0),
 '05-don':(0,False,0),'06-engenho':(10,True,.07),'07-fisio':(0,True,.10),'08-lupo':(40,True,.14),
 '09-marana':(0,True,.10),'10-monteiro':(0,False,0),'11-nutrimax':(0,False,0),'12-rayanne':(0,True,.10),'13-smj-1':(0,True,.10),'14-alexandre':(14,True,.12)}
for f in sorted(glob.glob('/tmp/sp/logos/*')):
    n=os.path.splitext(os.path.basename(f))[0]
    if n not in cfg: continue
    shave,t,pad=cfg[n]
    im=Image.open(f)
    if im.mode=='RGBA':
        bgc=Image.new('RGB',im.size,(255,255,255)); bgc.paste(im,mask=im.split()[3]); im=bgc
    im=im.convert('RGB')
    if n=='02-mattos':  # dark rectangle inside white page: crop to dark area then trim
        w,h=im.size; im=im.crop((5,int(h*.17),w-5,int(h*.83)))
    if t: logo=trim(im,shave)
    else: logo=im
    edge=im.getpixel((shave+3,shave+3)) if t else None
    # background: cover-blur of original
    if t:
        card=Image.new('RGB',(S,S),edge)
    else:
        c=im.copy(); r=max(S/c.width,S/c.height); c=c.resize((int(c.width*r)+2,int(c.height*r)+2))
        c=c.crop(((c.width-S)//2,(c.height-S)//2,(c.width-S)//2+S,(c.height-S)//2+S))
        card=c.filter(ImageFilter.GaussianBlur(30))
        card=Image.blend(card,Image.new('RGB',(S,S),(0,0,0)),.25)
    inner=int(S*(1-2*pad)) if pad else S
    r=min(inner/logo.width,inner/logo.height); lw,lh=int(logo.width*r),int(logo.height*r)
    card.paste(logo.resize((lw,lh),Image.LANCZOS),((S-lw)//2,(S-lh)//2))
    card.save(f'/tmp/sp/cards/{n[:2]}.png'); print(n,logo.size,edge)
