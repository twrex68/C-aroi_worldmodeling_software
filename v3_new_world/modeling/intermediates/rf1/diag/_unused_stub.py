"""S1 A1 diagnostic: range-density blob (R0) size histogram at RF1 after the pin-hole fix, to re-locate the
lone-peak natural size break (ruling R-S1-2 = 'the natural break'; the RF2-derived 10,000 px no longer maps
because native-window + pin-hole-fixed blobs capture whole glyphs). args: SLUG SRC LSTD"""
import sys, runpy, numpy as np, cv2, json
sys.argv=[ "x", sys.argv[1], sys.argv[2], "--sweep", sys.argv[3] ]
