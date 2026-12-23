from PIL import Image
S=Image.new('RGB',(768*3,960*2))
for r,k in enumerate((0,1)):
    p=Image.open(f'set/{k}.png').convert('RGB'); c=Image.open(f'view/c{k}.png').convert('RGB')
    S.paste(p,(0,r*960)); S.paste(c,(768,r*960)); S.paste(Image.blend(p,c,.5),(1536,r*960))
S.save('over.jpg',quality=90)
