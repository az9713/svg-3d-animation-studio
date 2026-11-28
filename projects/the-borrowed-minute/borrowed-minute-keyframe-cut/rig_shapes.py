from pathlib import Path
from xml.etree import ElementTree
root=ElementTree.parse(Path(__file__).with_name('puppet-masks.svg')).getroot()
def points(name):
    polygon=root.find(f".//*[@id='{name}']")
    return [tuple(map(int,pair.split(','))) for pair in polygon.attrib['points'].split()]
CART0, EGG, CAP, HEAD1, CHICK, CUP, HEAD2 = map(points, ('CART0','EGG','CAP','HEAD1','CHICK','CUP','HEAD2'))
