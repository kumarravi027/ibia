import os
import pyvips

def convert_tiff_dir_to_jpg(input_dir, output_dir, thumb_size=1024):
    os.makedirs(output_dir, exist_ok=True)

    for filename in os.listdir(input_dir):
        if not filename.lower().endswith((".tif", ".tiff")):
            continue

        input_path = os.path.join(input_dir, filename)
        output_name = os.path.splitext(filename)[0] + ".jpg"
        output_path = os.path.join(output_dir, output_name)

        if os.path.exists(output_path):
            print(f"Skipping (already exists): {output_name}")
            continue

        try:
            image = pyvips.Image.new_from_file(path, access="sequential")
            thumb = image.thumbnail_image(1024)
            thumb.write_to_file(out)
        except Exception as e:
            with open("failed_tiffs.log", "a") as f:
                f.write(f"{output_name}\t{e}\n")

'''
        try:
            image = pyvips.Image.new_from_file(
                input_path,
                access="sequential"
            )

            thumb = image.thumbnail_image(thumb_size)

            thumb.write_to_file(
                output_path,
                Q=90
            )

            print(f"✔ Converted: {filename}")

        except Exception as e:
            print(f"✖ Failed: {filename} | Error: {e}")
'''

# ==========================
# Usage
# ==========================
#input_directory = "/path/to/tiff_files"
#output_directory = "/path/to/output_jpgs"

input_directory = "/IBIA/IBDCI_100102/IBIA/IBIAP_1000000030/HISTOS_1000000035/scratch/ekansh.chauhan/Final_data/L4"
output_directory = "/IBIA/IBDCI_100102/IBIA/IBIAP_1000000030/HISTOS_1000000035/scratch/ekansh.chauhan/Final_data/L4/ConvertedImages"

convert_tiff_dir_to_jpg(input_directory, output_directory)

