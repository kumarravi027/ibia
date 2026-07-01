import openslide
from openslide import open_slide
from openslide.deepzoom import DeepZoomGenerator

from PIL import Image
Image.MAX_IMAGE_PIXELS = None

import numpy as np
import matplotlib.pyplot as plt

im = Image.open('/home/ibdc/ibia/sample.svs')

im.size

plt.imshow(im)
plt.axis('off');
