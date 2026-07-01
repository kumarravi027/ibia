
import openslide
from openslide import open_slide
from openslide.deepzoom import DeepZoomGenerator
from PIL import Image
#Image.MAX_IMAGE_PIXELS = None
import matplotlib.pyplot as plt
import base64
from io import StringIO

import numpy as np

from pathlib import Path
import pydicom
from pydicom.uid import ImplicitVRLittleEndian

BASE_DIR = Path(__file__).resolve().parent.parent


def convert_dcm_to_jpg(image, imagebasepath, imagename):

    #dcm_path = f"{base_dir}/{abs_path}/{img_base_path}/{fname}.dcm"
    dcm_path = f"{image}"
    #print("Converting DICOM to JPG...")
    im = pydicom.dcmread(dcm_path, force=True)

    # Manually set the TransferSyntaxUID if it's missing
    if not hasattr(im.file_meta, 'TransferSyntaxUID'):
        im.file_meta.TransferSyntaxUID = ImplicitVRLittleEndian

    im = im.pixel_array.astype(float)
    rescaled_image = (np.maximum(im, 0) / im.max()) * 255
    final_image = np.uint8(rescaled_image)
    final_image = Image.fromarray(final_image)
    jpg_path = f"{imagebasepath}/ConvertedImages/{imagename}.jpg"
    final_image.save(jpg_path)
    #print("Converted DICOM to JPG...")
    #return f"{path}/ConvertedImages/{fname}.jpg"

#basedirpath = '/IBIA/IBDCI_100004/IBIA/IBIAP_1000000003/MAMOS_1000000004/a_data/0001'
#basedirpath = '/IBIA/IBDCI_100004/IBIA/IBIAP_1000000003/MAMOS_1000000004/a_data/0000'
basedirpath = '/IBIA/IBDCI_100095/IBIA/IBIAP_1000000025/MAMOS_1000000030/PGIMER/001_PGI_Org/calc'

for image in Path(basedirpath).glob("*.dcm"):
    imagebasepath = Path(image).parent
    imagename = Path(image).stem

    convert_dcm_to_jpg(image, imagebasepath, imagename)
