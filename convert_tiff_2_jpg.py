import openslide
from PIL import Image
from pathlib import Path
Image.MAX_IMAGE_PIXELS = None
import os

#def convert_tif_to_thumbnail(tif_path, output_dir, max_size=(2048, 2048), quality=90):##  Used for conversion of Dr. Mani's data
#def convert_tif_to_thumbnail(tif_path, output_dir, max_size=(1024, 1024), quality=90):
def convert_tif_to_thumbnail(tif_path, output_dir, max_size=(1024, 1024), quality=90):##  Used for conversion of IPD-Brain data
    """
    Convert a single TIFF to a JPG thumbnail.
    Supports OpenSlide WSI TIFFs and regular TIFFs.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    tif_path = Path(tif_path)

    # Detect if OpenSlide can handle the file
    if openslide.OpenSlide.detect_format(str(tif_path)):
        slide = openslide.OpenSlide(str(tif_path))
        img = slide.get_thumbnail(max_size)
        slide.close()
    else:
        img = Image.open(tif_path)
        img.thumbnail(max_size)

    img = img.convert("RGB")
    out_path = output_dir / (tif_path.stem + ".jpg")
    img.save(out_path, "JPEG", quality=quality)
    print(f"Saved thumbnail: {out_path}")

# ------------------------
# Batch conversion
# ------------------------
#input_dir = "/IBIA/IBDCI_100098/IBIA/IBIAP_1000000028/HISTOS_1000000033/229E/H_and_E/Inf"
#output_dir = "/IBIA/IBDCI_100098/IBIA/IBIAP_1000000028/HISTOS_1000000033/229E/H_and_E/Inf/ConvertedImages"
#input_dir = "/IBIA/IBDCI_100098/IBIA/IBIAP_1000000028/HISTOS_1000000033/229E/H_and_E/Moc"
#output_dir = "/IBIA/IBDCI_100098/IBIA/IBIAP_1000000028/HISTOS_1000000033/229E/H_and_E/Moc/ConvertedImages"

#input_dir = "/IBIA/IBDCI_100098/IBIA/IBIAP_1000000028/HISTOS_1000000033/229E/MT/Inf"
#output_dir = "/IBIA/IBDCI_100098/IBIA/IBIAP_1000000028/HISTOS_1000000033/229E/MT/Inf/ConvertedImages"
#input_dir = "/IBIA/IBDCI_100098/IBIA/IBIAP_1000000028/HISTOS_1000000033/229E/MT/Moc"
#output_dir = "/IBIA/IBDCI_100098/IBIA/IBIAP_1000000028/HISTOS_1000000033/229E/MT/Moc/ConvertedImages"

#input_dir = "/IBIA/IBDCI_100102/IBIA/IBIAP_1000000030/HISTOS_1000000035/scratch/ekansh.chauhan/Final_data/Unlabeled"
#output_dir = "/IBIA/IBDCI_100102/IBIA/IBIAP_1000000030/HISTOS_1000000035/scratch/ekansh.chauhan/Final_data/Unlabeled/ConvertedImages"

#input_dir = "/IBIA/IBDCI_100102/IBIA/IBIAP_1000000030/HISTOS_1000000035/scratch/ekansh.chauhan/Final_data/L1"
#output_dir = "/IBIA/IBDCI_100102/IBIA/IBIAP_1000000030/HISTOS_1000000035/scratch/ekansh.chauhan/Final_data/L1/ConvertedImages"

#input_dir = "/IBIA/IBDCI_100102/IBIA/IBIAP_1000000030/HISTOS_1000000035/scratch/ekansh.chauhan/Final_data/L2"
#output_dir = "/IBIA/IBDCI_100102/IBIA/IBIAP_1000000030/HISTOS_1000000035/scratch/ekansh.chauhan/Final_data/L2/ConvertedImages"

#input_dir = "/IBIA/IBDCI_100102/IBIA/IBIAP_1000000030/HISTOS_1000000035/scratch/ekansh.chauhan/Final_data/L3"
#output_dir = "/IBIA/IBDCI_100102/IBIA/IBIAP_1000000030/HISTOS_1000000035/scratch/ekansh.chauhan/Final_data/L3/ConvertedImages"

input_dir = "/IBIA/IBDCI_100102/IBIA/IBIAP_1000000030/HISTOS_1000000035/scratch/ekansh.chauhan/Final_data/L4"
output_dir = "/IBIA/IBDCI_100102/IBIA/IBIAP_1000000030/HISTOS_1000000035/scratch/ekansh.chauhan/Final_data/L4/ConvertedImages"

tif_files = Path(input_dir).glob("*.tiff")

for tif_file in tif_files:
    filename = tif_file.name
    new_name = filename.replace(".tiff", ".jpg")
    file_pth = f"{output_dir}/{new_name}"
    if os.path.exists(file_pth):
        #print("File exists ✅", file_pth)
        pass
    else:
        #print("File does not exist ❌", file_pth)
        convert_tif_to_thumbnail(tif_file, output_dir)

