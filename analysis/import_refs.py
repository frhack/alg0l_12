"""Ritaglia le miniature museali (400x267) dagli screenshot del browser.
Le immagini sono state acquisite via browser perche' l'host non e' raggiungibile dalla shell."""
import cv2, sys, glob, os
src = sys.argv[1]
m = {"sv7nrt":("09703_02_profilo_dx",0),"p6e6ms":("09703_01_frontale",0),"1vylo0":("09703_tre_quarti",0),
     "1bsq9m":("09703_03_profilo_sx",0),"p2qkp9":("09703_04_posteriore",0),"m4gqj5":("09703_05_superiore",1)}
for f in glob.glob(src+"/*.jpg"):
    for k,(name,portrait) in m.items():
        if k in f:
            im = cv2.imread(f)
            crop = im[296:696,387:654] if portrait else im[363:630,320:720]
            cv2.imwrite(f"references/original_photos/{name}.png", crop)
            print(name, crop.shape)
