"""Separate the far woodland from the nearer tree line in the pond master."""
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

# Guide the colour key around similarly coloured distant foliage, especially
# the sunlit ridge at the right. Heights refer to the 2160 x 720 shot.
GUIDE = [
    (0,209),(29,216),(59,211),(71,201),(93,183),(111,193),(127,205),
    (149,202),(166,209),(187,219),(201,196),(215,202),(226,180),
    (249,165),(269,176),(282,204),(315,202),(340,214),(374,199),
    (401,208),(426,227),(459,228),(483,212),(503,193),(548,198),
    (573,176),(600,169),(620,194),(650,181),(681,194),(694,215),
    (715,179),(750,159),(779,177),(802,155),(828,177),(861,155),
    (895,154),(925,217),(949,222),(975,198),(992,179),(1023,183),
    (1045,211),(1078,197),(1114,210),(1149,184),(1171,205),
    (1191,199),(1208,221),(1255,220),(1305,214),(1334,211),
    (1352,179),(1390,179),(1405,182),(1424,157),(1450,154),
    (1483,160),(1514,195),(1540,190),(1563,215),(1600,215),
    (1641,212),(1676,211),(1708,188),(1725,185),(1744,211),
    (1761,205),(1784,213),(1810,207),(1827,188),(1856,187),
    (1878,207),(1899,186),(1922,186),(1940,205),(1967,207),
    (1981,178),(2000,174),(2027,186),(2045,188),(2080,181),
    (2118,163),(2134,163),(2160,178)
]

def canopy_alpha(plate):
    y,x=np.mgrid[:300,:plate.width]
    r,g,b=np.asarray(plate,dtype=float)[:300].transpose(2,0,1)
    height=np.interp(x,*zip(*GUIDE))
    # Blue atmospheric scatter distinguishes distant leaves from nearby
    # olive foliage. Use luminance too, to retain shadowed limbs and trunks.
    key=np.minimum(b-88,b-.34*r-.15*g-36)
    alpha=np.clip(.5-key/14,0,1)
    alpha*=np.clip((y-height+17)/11,0,1)
    alpha=np.maximum(alpha,np.clip((y-height-53)/13,0,1))
    # Reject loose islands in the colour key. Allow fine branches to
    # bridge one-pixel gaps, then return to the original edge coverage.
    mask=Image.fromarray(np.uint8(alpha*255))
    support=mask.filter(ImageFilter.MaxFilter(3)).point(lambda v: 255 if v>=120 else 0)
    ImageDraw.floodfill(support,(0,support.height-1),128)
    keep=support.point(lambda v:255 if v==128 else 0).filter(ImageFilter.MaxFilter(3))
    alpha*=np.asarray(keep)/255
    return Image.fromarray(np.uint8(alpha*255)).filter(ImageFilter.GaussianBlur(.42))

def distant_woodland(reference,plate):
    """Produce an opaque backing without any of the nearer crowns."""
    # The uninterrupted upper hillside is wide enough to hide the entire
    # pan. Keep its original sky and skyline, broaden the forest below them.
    h,w=272,1456
    y,x=np.mgrid[:h,:w]
    horizon=np.interp(x,[0,175,470,670,800,1040,1200,1455],
                         [189,199,217,202,214,210,201,208])
    source=np.asarray(reference,dtype=float)
    # Leave the original ridge at its native scale. Fill the short
    # occluded band with a neighbouring swathe of the same woodland.
    # Overlap in the haze, always inside the single far layer.
    hill=source[:h,:w].copy()
    # Use intact foliage above the tall trees. Keep its local colour and
    # continue the cooler shadows gradually down the slope.
    v=103+(y-134)*51/(horizon-134)
    row=np.clip(v,103,154).astype(int)
    canopy=source[row,x+87]+(source[row+1,x+87]-source[row,x+87])*(v-row).clip(0,1)[:,:,None]
    join=np.clip((y-131+6*np.sin(x/38)+3*np.sin(x/11))/24,0,1)
    join=np.maximum(join,np.clip((y-147)/8,0,1))[:,:,None]
    # Match the average of the donor and receiving trunks along the join.
    def mean_band(p):
        band=p[137:151].mean(axis=0)
        return np.stack([np.convolve(np.pad(c,45,mode="edge"),np.ones(91)/91,"valid")
                         for c in band.T],axis=1)
    canopy+=mean_band(hill)-mean_band(canopy)
    shade=np.clip((y-142)/58,0,1)[:,:,None]
    canopy=canopy*(1-shade*[.12,.08,.035])+shade*[2,5,0]
    hill=hill*(1-join)+canopy*join
    # Restore the recessed strip of canopy between the two hillsides
    # with overlapping samples from the gaps between the trees.
    donors=[(1210,194,1320,221),(1567,186,1692,212),
            (431,209,478,231),(921,202,968,224)]
    clean=np.asarray(plate,dtype=float)
    valley=np.zeros_like(hill)
    weight=np.zeros_like(y,dtype=float)
    start=-22
    i=0
    while start<w:
        a,b,c,d=donors[[0,2,1,3,0,1,2][i%7]]
        width=c-a
        end=min(w,start+width)
        sl=slice(max(0,start),end)
        u=x[:,sl]-start
        t=y[:,sl]-horizon[:,sl]
        r=np.clip(((t+6)*(d-b-1)/24).astype(int),0,d-b-1)
        block=clean[b+r,a+u if i%3 else c-1-u]
        mix=np.minimum(1,np.minimum(u+1,width-u)/17)
        valley[:,sl]+=block*mix[:,:,None]
        weight[:,sl]+=mix
        start+=width-17
        i+=1
    valley/=weight[:,:,None]
    # The field disappears into the near forest. Use the clean screen of
    # hazy leaves from above the skyline for the shaded lower canopy.
    lower=source[np.int32(112+(y-192)*.39),x+513]
    m=np.clip((y-horizon-6)/12,0,1)[:,:,None]
    valley=valley*(1-m)+(lower*[.89,.95,.79])*m
    f=np.clip((y-horizon+6)/7,0,1)[:,:,None]
    return Image.fromarray((hill*(1-f)+valley*f).clip(0,255).astype(np.uint8))
