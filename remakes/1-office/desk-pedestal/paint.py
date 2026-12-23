"""python -X utf8 paint.py [Fittings] [Case] [clean] [worn]"""
import sys;from pathlib import Path
sys.path.insert(0,str(Path.cwd().parents[1]/'Office/Kit'))
import steel_paint;from steel_paint import *
steel_paint.AT.update(paint=(120,121,120),hx=303,hy=438,lock=(255,828.5),plate=828.5,pulls=(648,262),cards=(['GENERAL','CORRESPONDENCE'],['A THRU Z']),dents=((212,88),),
 side_scrapes=((-70,402,190,.02),(-40,392,130,.03),(60,428,90,-.015),(-300,150,120,.05)),front_scrapes=((60,150,120),(74,138,90),(48,166,60)))
run(globals())
