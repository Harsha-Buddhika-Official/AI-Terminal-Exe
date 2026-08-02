from PIL import Image

img = Image.open("assets/icon.ico")
print("Format:", img.format)
print("Size:", img.size)
print("Info:", img.info)